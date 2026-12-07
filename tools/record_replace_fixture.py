#!/usr/bin/env python3
"""Exercise a same-length Spanish replacement on a cleanly extracted FILE.ARC copy.

Audit note (2026-12-06):
Replaces the superseded `GREED -> TENER` and `JEWELRY -> CAVERNA` fixtures
(which corrupted English text under the old misidentified glyph map and relied
on legacy raw-interleaved offsets). This fixture locates real logical occurrences
of `Speed` -> `Prisa` and `None.` -> `Nadie` in a cleanly extracted `FILE.ARC`.
"""
from __future__ import annotations

import argparse
from pathlib import Path

try:
    from .record_codec import decode_text, decode_words, encode_single_glyph, encode_words
except ImportError:
    from record_codec import decode_text, decode_words, encode_single_glyph, encode_words


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "extracted" / "english-baseline" / "FILE.ARC"
SAME_LENGTH_FIXTURES = (
    ("Speed", "Prisa", "FILE_ARC_PRISA_fixture.bin"),
    ("rock", "roca", "FILE_ARC_ROCA_fixture.bin"),
)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    args = ap.parse_args()

    source = args.source.read_bytes()
    for old_text, new_text, filename in SAME_LENGTH_FIXTURES:
        old_codes = encode_single_glyph(old_text)
        new_codes = encode_single_glyph(new_text)
        old_bytes = encode_words(old_codes)
        new_bytes = encode_words(new_codes)
        if len(old_bytes) != len(new_bytes):
            raise SystemExit(f"{old_text}->{new_text} is not same-length")
        offset = source.find(old_bytes)
        if offset == -1 or offset % 2:
            raise SystemExit(f"expected single-16bit token {old_text!r} not found in {args.source}")

        updated = bytearray(source)
        updated[offset : offset + len(new_bytes)] = new_bytes
        output = ROOT / "fixtures" / filename
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(updated)

        changed = [i for i, (a, b) in enumerate(zip(source, updated)) if a != b]
        expected = [offset + i for i, (a, b) in enumerate(zip(old_bytes, new_bytes)) if a != b]
        if changed != expected:
            raise SystemExit(f"unexpected changed byte range: {changed[:12]}")
        if decode_text(decode_words(bytes(updated[offset : offset + len(new_bytes)]))) != new_text:
            raise SystemExit(f"new record does not decode as {new_text!r}")
        print(f"replaced {old_text} -> {new_text} at logical 0x{offset:08X} -> {output}")


if __name__ == "__main__":
    main()
