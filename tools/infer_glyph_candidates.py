#!/usr/bin/env python3
"""Suggest glyph assignments from English word-shape evidence.

HISTORICAL AUDIT TRAIL (superseded 2026-12-06):
Both single-16bit and packed-8bit encodings are now solved and verified in
`tools/record_codec.py` and `analysis/GLYPH_MAP.tsv`. This uppercase-only
0x20..0x7E word-shape solver is retained solely for audit reproducibility and is
no longer used for glyph discovery.
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

from wordfreq import top_n_list, zipf_frequency


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "extracted" / "english-baseline" / "FILE.ARC"
MAP_FILE = ROOT / "translation" / "GLYPH_MAP.tsv"
OUTPUT = ROOT / "translation" / "GLYPH_SOLVER_CANDIDATES.tsv"
START, END = 0x141000, 0x166C08


def pattern(values: tuple[int, ...] | tuple[str, ...]) -> tuple[int, ...]:
    ids: dict[object, int] = {}
    return tuple(ids.setdefault(value, len(ids)) for value in values)


def load_map() -> dict[int, str]:
    result: dict[int, str] = {}
    with MAP_FILE.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["status"].startswith("working"):
                result[int(row["source_code"], 16)] = row["candidate_character"]
    return result


def observed_sequences(blob: bytes) -> tuple[Counter[tuple[int, ...]], dict[tuple[int, ...], int]]:
    counts: Counter[tuple[int, ...]] = Counter()
    first_offset: dict[tuple[int, ...], int] = {}
    current: list[int] = []
    current_offset = START

    def flush() -> None:
        nonlocal current
        if 3 <= len(current) <= 14:
            key = tuple(current)
            counts[key] += 1
            first_offset.setdefault(key, current_offset)
        current = []

    for offset in range(START, END, 2):
        value = int.from_bytes(blob[offset:offset + 2], "little")
        if 0x20 <= value <= 0x7E:
            if not current:
                current_offset = offset
            current.append(value)
        else:
            flush()
    flush()
    return counts, first_offset


def dictionary_index(limit: int) -> dict[tuple[int, tuple[int, ...]], list[str]]:
    index: dict[tuple[int, tuple[int, ...]], list[str]] = defaultdict(list)
    seen: set[str] = set()
    for word in top_n_list("en", limit):
        upper = word.upper()
        if not upper.isalpha() or not upper.isascii() or not 3 <= len(upper) <= 14:
            continue
        if upper in seen:
            continue
        seen.add(upper)
        index[(len(upper), pattern(tuple(upper)))].append(upper)
    for key in index:
        index[key].sort(key=lambda word: (-zipf_frequency(word.lower(), "en"), word))
    return index


def compatible(codes: tuple[int, ...], word: str, glyph_map: dict[int, str]) -> bool:
    return all(code not in glyph_map or glyph_map[code] == char
               for code, char in zip(codes, word))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dictionary-size", type=int, default=50000)
    ap.add_argument("--output", type=Path, default=OUTPUT)
    args = ap.parse_args()

    glyph_map = load_map()
    index = dictionary_index(args.dictionary_size)
    counts, first_offsets = observed_sequences(ARCHIVE.read_bytes())
    rows: list[dict[str, str]] = []

    for codes, occurrences in counts.most_common():
        candidates = index.get((len(codes), pattern(codes)), [])
        candidates = [word for word in candidates if compatible(codes, word, glyph_map)]
        for word in candidates[:12]:
            mappings = []
            for code, character in zip(codes, word):
                if code not in glyph_map:
                    mappings.append(f"{code:04X}={character}")
            if not mappings:
                continue
            rows.append({
                "codes_hex": " ".join(f"{code:04X}" for code in codes),
                "occurrences": str(occurrences),
                "first_offset": f"0x{first_offsets[codes]:08X}",
                "candidate_word": word,
                "zipf_frequency": f"{zipf_frequency(word.lower(), 'en'):.3f}",
                "new_assignments": ";".join(mappings),
                "status": "advisory",
            })

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as fh:
        fieldnames = [
            "codes_hex", "occurrences", "first_offset", "candidate_word",
            "zipf_frequency", "new_assignments", "status",
        ]
        writer = csv.DictWriter(fh, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} advisory candidates -> {args.output}")


if __name__ == "__main__":
    main()
