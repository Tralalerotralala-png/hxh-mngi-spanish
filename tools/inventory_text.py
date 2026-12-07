#!/usr/bin/env python3
"""Inventory changed 16-bit records without splitting across small unchanged gaps.

Maintains lossless raw little-endian code words alongside a compact projection.
Supports `--merge-gap` (default 16 bytes) so changed-region diffs do not chop
strings at unchanged spaces, punctuation, or control bytes.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

try:
    from .record_codec import decode_text
except ImportError:
    from record_codec import decode_text


def changed_runs(original: bytes, baseline: bytes, min_run: int = 8, merge_gap: int = 16):
    if len(original) != len(baseline):
        raise ValueError("comparison files must have equal length")
    raw_runs: list[tuple[int, int]] = []
    i = 0
    while i < len(original):
        if original[i] == baseline[i]:
            i += 1
            continue
        start = i
        i += 1
        while i < len(original) and original[i] != baseline[i]:
            i += 1
        raw_runs.append((start, i))

    if not raw_runs:
        return

    merged: list[tuple[int, int]] = []
    cur_start, cur_end = raw_runs[0]
    for start, end in raw_runs[1:]:
        if start - cur_end <= merge_gap:
            cur_end = end
        else:
            if cur_end - cur_start >= min_run:
                merged.append((cur_start & ~1, (cur_end + 1) & ~1))
            cur_start, cur_end = start, end
    if cur_end - cur_start >= min_run:
        merged.append((cur_start & ~1, min(len(baseline) & ~1, (cur_end + 1) & ~1)))

    for run in merged:
        yield run


def records(blob: bytes, start: int, end: int):
    # Records in the observed text/data sections are little-endian 16-bit
    # streams. Keep a record when a FFFF word or a long zero run closes it.
    start &= ~1
    end &= ~1
    cur: list[int] = []
    rec_start: int | None = None
    zero_words = 0
    for off in range(start, end, 2):
        value = int.from_bytes(blob[off : off + 2], "little")
        if rec_start is None:
            rec_start = off
        cur.append(value)
        if value == 0xFFFF:
            yield rec_start, off + 2, cur
            cur, rec_start, zero_words = [], None, 0
        elif value == 0:
            zero_words += 1
            if zero_words >= 4 and len(cur) > zero_words:
                cut = len(cur) - zero_words
                yield rec_start, rec_start + 2 * cut, cur[:cut]
                cur, rec_start, zero_words = [], None, 0
        else:
            zero_words = 0
    if cur and rec_start is not None:
        yield rec_start, end, cur


def projection(values: list[int]) -> str:
    return decode_text(values).replace("\n", "<FFFE>")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--baseline", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--original", type=Path)
    ap.add_argument("--start", type=lambda value: int(value, 0))
    ap.add_argument("--end", type=lambda value: int(value, 0))
    ap.add_argument("--min-run", type=int, default=8)
    ap.add_argument("--merge-gap", type=int, default=16)
    args = ap.parse_args()
    baseline = args.baseline.read_bytes()
    rows = []
    if (args.start is None) != (args.end is None):
        ap.error("--start and --end must be supplied together")
    if args.start is not None:
        ranges = [(args.start, args.end)]
    else:
        if args.original is None:
            ap.error("--original is required when no focused range is supplied")
        original = args.original.read_bytes()
        ranges = changed_runs(original, baseline, min_run=args.min_run, merge_gap=args.merge_gap)
    for run_start, run_end in ranges:
        for rec_start, rec_end, values in records(baseline, run_start, run_end):
            rows.append({
                "region": args.label,
                "offset_hex": f"0x{rec_start:08X}",
                "end_hex": f"0x{rec_end:08X}",
                "words": str(len(values)),
                "codes_hex": " ".join(f"{v:04X}" for v in values),
                "projection": projection(values),
            })
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as fh:
        fields = list(rows[0]) if rows else [
            "region", "offset_hex", "end_hex", "words", "codes_hex", "projection"
        ]
        writer = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{args.label}: {len(rows)} records -> {args.output}")


if __name__ == "__main__":
    main()
