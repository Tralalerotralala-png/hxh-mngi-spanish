#!/usr/bin/env python3
"""Lossless codec and dual-mode text encoder/decoder for HxH MNGI records.

The English baseline (SLPM-86651 + upstream hxh-mngi v1.1 patch) uses:
1. Single-glyph 16-bit little-endian codes (0x0000..0x00AF) in tables,
   quest headers/summaries, and menus.
2. Packed 2-character-per-16-bit-word dialogue encoding where two 8-bit glyph
   codes (c1, c2) are packed as:
       word = ((c1 + 6) << 8) | c2
   ensuring packed words stay >= 0x0600 and never collide with single-glyph
   words. Odd trailing characters before a control code are emitted as single
   16-bit words (0x00XX).
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import struct
from pathlib import Path


GLYPH_TABLE: dict[int, str] = {
    0x0000: " ",
    0x0001: "「",
    0x0002: "」",
    0x0003: "?",
    0x0004: "!",
    0x0005: "—",
    0x0006: ".",
    0x0007: ",",
    0x0008: "/",
    0x0009: "·",
    0x000A: ":",
    0x000B: "0",
    0x000C: "1",
    0x000D: "2",
    0x000E: "3",
    0x000F: "4",
    0x0010: "5",
    0x0011: "6",
    0x0012: "7",
    0x0013: "8",
    0x0014: "9",
    0x0015: "+",
    0x0016: "-",
    0x0017: "(",
    0x0018: ")",
    0x0019: "%",
    0x001A: "á",
    0x001B: "é",
    0x0036: "í",
    0x0037: "ó",
    0x0038: "*",
    0x0039: "♥",
    0x003A: "♠",
    0x003B: "♣",
    0x0056: "~",
    0x0057: "ú",
    0x0058: "ü",
    0x0059: "◆",
    0x00A9: "ñ",
    0x00AA: "¡",
    0x00AD: "◯",
    0x00AE: "'",
    0x00AF: '"',
    0x00B0: "Á",
    0x00B1: "É",
    0x00B2: "Í",
    0x00B3: "Ó",
    0x00B4: "Ú",
    0x00B5: "Ü",
    0x00B6: "Ñ",
    0x00B7: "¿",
}
for _i in range(26):
    GLYPH_TABLE[0x001C + _i] = chr(ord("A") + _i)
    GLYPH_TABLE[0x003C + _i] = chr(ord("a") + _i)

SPANISH_GLYPH_SLOTS: dict[str, int] = {
    "á": 0x001A,
    "é": 0x001B,
    "í": 0x0036,
    "ó": 0x0037,
    "ú": 0x0057,
    "ü": 0x0058,
    "ñ": 0x00A9,
    "¡": 0x00AA,
    "Á": 0x00B0,
    "É": 0x00B1,
    "Í": 0x00B2,
    "Ó": 0x00B3,
    "Ú": 0x00B4,
    "Ü": 0x00B5,
    "Ñ": 0x00B6,
    "¿": 0x00B7,
}

# Verified proportional widths in pixels (0x033918 table) matching base glyph widths cleanly
SPANISH_GLYPH_WIDTHS: dict[int, int] = {
    0x001A: 10,  # á (matches a=10)
    0x001B: 10,  # é (matches e=10)
    0x0036: 6,   # í (i=5 + 1px accent clearance)
    0x0037: 11,  # ó (matches o=11)
    0x0057: 10,  # ú (matches u=10)
    0x0058: 10,  # ü (matches u=10)
    0x00A9: 10,  # ñ (matches n=10)
    0x00AA: 5,   # ¡ (matches !=5)
    0x00B0: 14,  # Á (matches A=14)
    0x00B1: 11,  # É (matches E=11)
    0x00B2: 6,   # Í (I=5 + 1px accent clearance)
    0x00B3: 14,  # Ó (matches O=14)
    0x00B4: 12,  # Ú (matches U=12)
    0x00B5: 12,  # Ü (matches U=12)
    0x00B6: 12,  # Ñ (matches N=12)
    0x00B7: 12,  # ¿ (matches ?=12)
}

# Preserve existing base glyphs only where not reassigned above; ASCII + Spanish + common symbols
ENGLISH_GLYPH_TABLE: dict[int, str] = {
    code: ch
    for code, ch in GLYPH_TABLE.items()
    if code not in set(SPANISH_GLYPH_SLOTS.values())
}
ENGLISH_GLYPH_TABLE.update({
    0x001A: "Σ",
    0x001B: "Ω",
    0x0036: "α",
    0x0037: "β",
    0x0057: "『",
    0x0058: "』",
})

REVERSE_GLYPH_TABLE: dict[str, int] = {char: code for code, char in GLYPH_TABLE.items()}

CONTROL_LABELS: dict[int, str] = {
    0xFFE2: "<BOX_E2>",
    0xFFE3: "<BOX_E3>",
    0xFFE4: "<BOX_E4>",
    0xFFE6: "<BOX_E6>",
    0xFFF4: "<VAR>",
    0xFFF5: "<SFX>",
    0xFFF6: "<JENNY>",
    0xFFF7: "<TAG_FFF7>",
    0xFFF9: "<EXPR>",
    0xFFFA: "<CHOICE>",
    0xFFFB: "<PLAYER>",
    0xFFFC: "<SPEAKER>",
    0xFFFD: "<WAIT>",
    0xFFFE: "\n",
    0xFFFF: "<END>",
}

ARG_CONTROLS = {0xFFFC, 0xFFF9, 0xFFF6, 0xFFF5}


@dataclass(frozen=True)
class DecodeResult:
    text: str
    single_glyphs: int
    packed_glyphs: int
    control_words: int
    unknown_words: int
    encoding_mode: str
    sector_splice_detected: bool


def decode_words(blob: bytes) -> tuple[int, ...]:
    if len(blob) % 2:
        raise ValueError("record stream must have an even byte length")
    return tuple(
        struct.unpack_from("<H", blob, offset)[0]
        for offset in range(0, len(blob), 2)
    )


def encode_words(words: tuple[int, ...] | list[int]) -> bytes:
    return b"".join(struct.pack("<H", word) for word in words)


def split_records(words: tuple[int, ...]):
    current: list[int] = []
    for word in words:
        current.append(word)
        if word == 0xFFFF:
            yield tuple(current)
            current = []
    if current:
        yield tuple(current)


def has_mode2_sector_splice(words: tuple[int, ...] | list[int]) -> bool:
    """Detect raw CD-ROM MODE2/2352 sync/MSF headers leaked by non-strided extraction."""
    for i in range(len(words) - 6):
        # Full or partial 12-byte sync (00 FF*10 00) + MSF/Mode (MM SS FF 02)
        if words[i] == 0xFFFF and words[i + 1] == 0xFFFF and words[i + 2] == 0x00FF:
            return True
        # Post-0xFFFF split boundary: 00FF <SSMM> <02FF_or_02SS> 0000 0008 0000 0008
        if (
            words[i] == 0x00FF
            and (words[i + 2] & 0xFF00) == 0x0200
            and words[i + 3] == 0x0000
            and words[i + 4] == 0x0008
            and words[i + 5] == 0x0000
            and words[i + 6] == 0x0008
        ):
            return True
    return False


def unpack_word(word: int) -> tuple[str, str] | None:
    if word < 0x0600 or word >= 0xFFDC:
        return None
    hi = (word >> 8) - 6
    lo = word & 0xFF
    c1 = GLYPH_TABLE.get(hi)
    c2 = GLYPH_TABLE.get(lo)
    if c1 is not None and c2 is not None:
        return c1, c2
    return None


def decode_text_detailed(
    words: tuple[int, ...] | list[int],
    glyph_table: dict[int, str] | None = None,
) -> DecodeResult:
    table = glyph_table or GLYPH_TABLE
    out: list[str] = []
    single_glyphs = 0
    packed_glyphs = 0
    control_words = 0
    unknown_words = 0

    i = 0
    n = len(words)
    while i < n:
        w = words[i]
        if w in ARG_CONTROLS and i + 1 < n:
            arg = words[i + 1]
            label = CONTROL_LABELS[w].strip("<>")
            if w == 0xFFF6:
                out.append(f"<{label}:{arg}>")
            else:
                out.append(f"<{label}:{arg:04X}>")
            control_words += 2
            i += 2
            continue
        if w in CONTROL_LABELS:
            out.append(CONTROL_LABELS[w])
            control_words += 1
            i += 1
            continue
        if w >= 0xFE00 or (0x0100 <= w <= 0x05FF):
            out.append(f"<{w:04X}>")
            control_words += 1
            i += 1
            continue
        if w in table:
            out.append(table[w])
            single_glyphs += 1
            i += 1
            continue
        if 0x0600 <= w < 0xFFDC:
            hi = (w >> 8) - 6
            lo = w & 0xFF
            c1 = table.get(hi)
            c2 = table.get(lo)
            if c1 is not None and c2 is not None:
                out.append(c1 + c2)
                packed_glyphs += 2
                i += 1
                continue
        if w <= 0x00FF:
            out.append(f"<{w:04X}>")
            unknown_words += 1
            i += 1
            continue
        out.append(f"<{w:04X}>")
        unknown_words += 1
        i += 1

    if single_glyphs and packed_glyphs:
        mode = "mixed"
    elif packed_glyphs:
        mode = "packed-8bit"
    elif single_glyphs:
        mode = "single-16bit"
    else:
        mode = "control-or-binary"

    return DecodeResult(
        text="".join(out),
        single_glyphs=single_glyphs,
        packed_glyphs=packed_glyphs,
        control_words=control_words,
        unknown_words=unknown_words,
        encoding_mode=mode,
        sector_splice_detected=has_mode2_sector_splice(words),
    )


def decode_text(
    words: tuple[int, ...] | list[int],
    glyph_table: dict[int, str] | None = None,
) -> str:
    return decode_text_detailed(words, glyph_table=glyph_table).text


def encode_single_glyph(
    text: str,
    reverse_table: dict[str, int] | None = None,
) -> tuple[int, ...]:
    rev = reverse_table or REVERSE_GLYPH_TABLE
    words: list[int] = []
    for ch in text:
        if ch == "\n":
            words.append(0xFFFE)
        elif ch in rev:
            words.append(rev[ch])
        else:
            raise ValueError(f"Unsupported glyph for single-16bit encoding: {ch!r}")
    return tuple(words)


def encode_packed_dialogue(
    text: str,
    reverse_table: dict[str, int] | None = None,
) -> tuple[int, ...]:
    """Encode lines into packed 2-char words ((c1+6)<<8 | c2) with odd trailing single words."""
    rev = reverse_table or REVERSE_GLYPH_TABLE
    words: list[int] = []
    buf: list[int] = []

    def flush_buf() -> None:
        idx = 0
        while idx + 1 < len(buf):
            c1, c2 = buf[idx], buf[idx + 1]
            words.append(((c1 + 6) << 8) | c2)
            idx += 2
        if idx < len(buf):
            words.append(buf[idx])
        buf.clear()

    for ch in text:
        if ch == "\n":
            flush_buf()
            words.append(0xFFFE)
        elif ch in rev:
            buf.append(rev[ch])
        else:
            raise ValueError(f"Unsupported glyph for packed-8bit encoding: {ch!r}")
    flush_buf()
    return tuple(words)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input", type=Path)
    ap.add_argument("--offset", type=lambda value: int(value, 0), required=True)
    ap.add_argument("--length", type=lambda value: int(value, 0), required=True)
    ap.add_argument("--decode", action="store_true", help="Print decoded text stream")
    args = ap.parse_args()
    blob = args.input.read_bytes()[args.offset : args.offset + args.length]
    words = decode_words(blob)
    if encode_words(words) != blob:
        raise SystemExit("lossless round-trip failed")
    print(f"offset=0x{args.offset:X} words={len(words)} records={sum(1 for _ in split_records(words))}")
    print("lossless round-trip: OK")
    if args.decode:
        res = decode_text_detailed(words)
        print(f"mode={res.encoding_mode} single={res.single_glyphs} packed={res.packed_glyphs}")
        print(res.text)


if __name__ == "__main__":
    main()
