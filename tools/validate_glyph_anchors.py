#!/usr/bin/env python3
"""Verify the real English glyph anchors in a cleanly extracted FILE.ARC.

Audit note (2026-12-06):
Earlier documentation misidentified these patterns as uppercase-only aliases
(HUNTER, BANNER, RAID, KARI, GREED, SLEEP, CAVE) at legacy raw-interleaved
offsets. All anchors actually decode to mixed-case single-16bit English tokens
under `record_codec.GLYPH_TABLE`.

Because legacy offsets came from the buggy non-strided extractor, this tool
searches a cleanly extracted logical `FILE.ARC` by default (`--search`) and only
checks legacy fixed offsets if `--legacy-offsets` is passed explicitly.
"""
from __future__ import annotations

import argparse
from pathlib import Path

try:
    from .record_codec import encode_single_glyph
except ImportError:
    from record_codec import encode_single_glyph


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARCHIVE = ROOT / "extracted" / "english-baseline" / "FILE.ARC"

VERIFIED_ANCHORS = (
    ("jewelry", 0x00141022),
    ("Gather", 0x0014104E),
    ("Survey", 0x001410FA),
    ("Potter", 0x0014114A),
    ("rock", 0x001411DA),
    ("from", 0x00141236),
    ("Speed", 0x001412B2),
    ("speed", 0x001412D4),
    ("bugs", 0x001419CA),
    ("Raiz", 0x00143E44),
    ("Worm", 0x00143E68),
    ("Treek", 0x00144AC8),
    ("None", 0x00144B26),
    ("gone", 0x04B55742),
)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    ap.add_argument(
        "--legacy-offsets",
        action="store_true",
        help="Check legacy raw-interleaved offsets instead of scanning logical FILE.ARC",
    )
    args = ap.parse_args()

    blob = args.archive.read_bytes()
    for text, legacy_offset in VERIFIED_ANCHORS:
        needle = b"".join(
            w.to_bytes(2, "little") for w in encode_single_glyph(text)
        )
        if args.legacy_offsets:
            if blob[legacy_offset : legacy_offset + len(needle)] != needle:
                raise SystemExit(
                    f"legacy anchor mismatch for {text!r} at 0x{legacy_offset:08X}"
                )
            print(f"{text:8s}: exact legacy match at 0x{legacy_offset:08X}")
        else:
            hits = []
            start = 0
            while True:
                idx = blob.find(needle, start)
                if idx == -1:
                    break
                if idx % 2 == 0:
                    hits.append(idx)
                start = idx + 2
            if not hits:
                raise SystemExit(f"anchor not found in logical archive: {text!r}")
            print(
                f"{text:8s}: {len(hits):3d} logical hit(s), first 0x{hits[0]:08X} "
                f"(legacy raw was 0x{legacy_offset:08X})"
            )


if __name__ == "__main__":
    main()
