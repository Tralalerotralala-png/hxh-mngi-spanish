#!/usr/bin/env python3
"""Validate translation review rows via codec decode and optional baseline check.

Always validates offline that `source_codes_hex` decodes via `record_codec` to
match `source_text`, preventing hallucinated glyph assignments. When `--baseline`
is supplied (with `--check-bytes`), also verifies exact byte placement.
"""
from __future__ import annotations

import argparse
import csv
import struct
from pathlib import Path

try:
    from .record_codec import decode_text
except ImportError:
    from record_codec import decode_text


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BASELINE = ROOT / "extracted" / "english-baseline" / "FILE.ARC"
DEFAULT_MANIFEST = ROOT / "analysis" / "TRANSLATION_REVIEW.tsv"


def parse_words(field: str) -> list[int]:
    return [int(value, 16) for value in field.split() if value]


def encode_words(field: str) -> bytes:
    return b"".join(struct.pack("<H", value) for value in parse_words(field))


def validate_manifest(manifest_path: Path, baseline_path: Path | None = None) -> int:
    with manifest_path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    if not rows:
        raise ValueError(f"Empty translation review manifest: {manifest_path}")

    blob = baseline_path.read_bytes() if baseline_path is not None else None
    seen: set[int] = set()
    for row in rows:
        offset = int(row["offset_hex"], 0)
        if offset in seen:
            raise SystemExit(f"duplicate review offset: 0x{offset:X}")
        seen.add(offset)

        words = parse_words(row["source_codes_hex"])
        decoded = decode_text(words)
        if decoded != row["source_text"]:
            raise SystemExit(
                f"decode mismatch at 0x{offset:X}: source_text={row['source_text']!r} "
                f"but codec decoded {decoded!r}"
            )

        if blob is not None:
            expected = encode_words(row["source_codes_hex"])
            if blob[offset : offset + len(expected)] != expected:
                raise SystemExit(
                    f"source bytes do not match {row['source_text']} at 0x{offset:X}"
                )
    return len(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--baseline", type=Path, default=None)
    ap.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    ap.add_argument(
        "--check-bytes",
        action="store_true",
        help="Also verify raw bytes against --baseline FILE.ARC",
    )
    args = ap.parse_args()

    baseline = None
    if args.check_bytes:
        baseline = args.baseline or DEFAULT_BASELINE
    count = validate_manifest(args.manifest, baseline_path=baseline)
    mode = "offline-decode + byte-check" if baseline else "offline-decode"
    print(f"translation review anchors: {count} validated ({mode})")


if __name__ == "__main__":
    main()
