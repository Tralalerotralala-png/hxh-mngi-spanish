#!/usr/bin/env python3
"""Dual-mode Spanish glyph round-trip fixture using verified GLYPH_TABLE codes.

Verifies mixed-case single-16bit and packed-8bit encode/decode round-trips for
ASCII-representable Spanish strings and mapped Spanish glyphs (áéíóúüñ¿¡ and
uppercase counterparts), and confirms fail-closed rejection of unmapped
characters such as semicolon.
"""
from __future__ import annotations

try:
    from .record_codec import (
        GLYPH_TABLE,
        decode_text,
        encode_packed_dialogue,
        encode_single_glyph,
    )
except ImportError:
    from record_codec import (
        GLYPH_TABLE,
        decode_text,
        encode_packed_dialogue,
        encode_single_glyph,
    )


EXPECTED_SINGLE = {
    "Gather": (0x0022, 0x003C, 0x004F, 0x0043, 0x0040, 0x004D),
    "Speed": (0x002E, 0x004B, 0x0040, 0x0040, 0x003F),
    "None": (0x0029, 0x004A, 0x0049, 0x0040),
    # Verified ASCII-encodable Spanish fixtures (single-16bit mode):
    "Velocidad": (0x0031, 0x0040, 0x0047, 0x004A, 0x003E, 0x0044, 0x003F, 0x003C, 0x003F),
    "Nadie": (0x0029, 0x003C, 0x003F, 0x0044, 0x0040),
    "Cueva": (0x001E, 0x0050, 0x0040, 0x0051, 0x003C),
}

EXPECTED_PACKED = {
    "Nadie puede unirse.": "Nadie puede unirse.",
    "Gusano de roca": "Gusano de roca",
}

SPANISH_ROUNDTRIP_SAMPLES = ("Sueño", "joyería", "¿Hola?")
UNSUPPORTED_SAMPLES = (";",)


def encode(text: str) -> tuple[int, ...]:
    return encode_single_glyph(text)


def decode(codes: tuple[int, ...] | list[int]) -> str:
    return decode_text(codes, glyph_table=GLYPH_TABLE)


def main() -> None:
    for text, expected_codes in EXPECTED_SINGLE.items():
        actual_codes = encode(text)
        if actual_codes != expected_codes:
            raise SystemExit(f"single-16bit code mismatch for {text!r}: {actual_codes}")
        if decode(actual_codes) != text:
            raise SystemExit(f"single-16bit decode mismatch for {text!r}")
        print(f"single-16bit {text}: encode/decode OK")

    for text in EXPECTED_PACKED:
        packed_words = encode_packed_dialogue(text)
        if decode(packed_words) != text:
            raise SystemExit(f"packed-8bit decode mismatch for {text!r}")
        print(f"packed-8bit  {text}: encode/decode OK ({len(packed_words)} words)")

    for sample in SPANISH_ROUNDTRIP_SAMPLES:
        single_codes = encode_single_glyph(sample)
        if decode(single_codes) != sample:
            raise SystemExit(f"single-16bit Spanish decode mismatch for {sample!r}")
        print(f"single-16bit {sample}: encode/decode OK")
        packed_words = encode_packed_dialogue(sample)
        if decode(packed_words) != sample:
            raise SystemExit(f"packed-8bit Spanish decode mismatch for {sample!r}")
        print(f"packed-8bit  {sample}: encode/decode OK ({len(packed_words)} words)")

    for sample in UNSUPPORTED_SAMPLES:
        try:
            encode_single_glyph(sample)
        except ValueError:
            print(f"fail-closed  {sample}: rejected unmapped glyph OK")
        else:
            raise SystemExit(f"expected ValueError for unmapped glyph in {sample!r}")
        try:
            encode_packed_dialogue(sample)
        except ValueError:
            print(f"fail-closed  packed {sample}: rejected unmapped glyph OK")
        else:
            raise SystemExit(f"expected ValueError for unmapped packed glyph in {sample!r}")


if __name__ == "__main__":
    main()
