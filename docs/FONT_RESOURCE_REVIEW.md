# Font resource review

## Summary (Resolved — Spanish Font Complete)

1. **VWF width table location & alignment (`SLPM_866.51 + 0x033918`):**
   - Logical offset `0x033918` in cleanly extracted `SLPM_866.51` (raw-interleaved `0x03B368`) stores the 256-byte proportional pixel advance table (`table[0x00..0xFF]`).
   - `table[0x00..0x03]` (`06 10 10 0C`) encodes space (`6` px), `「` (`16` px), `」` (`16` px), and `?` (`12` px) — confirming it is width data, not a MIPS instruction.

2. **Dual-plane 2bpp bitmap font in `FILE.ARC` Slot 2 (`patch_spanish_font.py`):**
   - `FILE.ARC` Slot 2 (`100,352` bytes = `1,568` `16×16` tiles) packs two independent 2bpp planes per nibble-pair byte:
     - **Low-2bpp plane (`byte & 0x33`):** Proportional English/Spanish VWF tiles (`0x0000..0x00FF`).
     - **High-2bpp plane (`byte & 0xCC`):** Japanese kanji bitmap plane (`0x0100..`), untouched by our patch (`0 / 100,352` high-plane bytes modified).

3. **Collision-free Spanish glyph allocation (`16` glyphs added -> `103` total mapped glyphs):**
   All `16` Spanish glyphs occupy unused slots `<= 0x00B7` (safe for `single-16bit`, packed `((c1+6)<<8)|c2 < 0xFFDC`, and the 256-byte `0x033918` VWF table):

| Code | Glyph | VWF width (px) | Code | Glyph | VWF width (px) |
| --- | --- | --- | --- | --- | --- |
| `0x001A` | `á` | `10` | `0x00B0` | `Á` | `14` |
| `0x001B` | `é` | `10` | `0x00B1` | `É` | `11` |
| `0x0036` | `í` | `6` | `0x00B2` | `Í` | `6` |
| `0x0037` | `ó` | `11` | `0x00B3` | `Ó` | `14` |
| `0x0057` | `ú` | `10` | `0x00B4` | `Ú` | `12` |
| `0x0058` | `ü` | `10` | `0x00B5` | `Ü` | `12` |
| `0x00A9` | `ñ` | `10` | `0x00B6` | `Ñ` | `12` |
| `0x00AA` | `¡` | `5` | `0x00B7` | `¿` | `12` |

## Verified output

- [`analysis/GLYPH_MAP.tsv`](../analysis/GLYPH_MAP.tsv): `103` mapped glyphs (`0x0000..0x00B7`), zero duplicate mappings.
- [`analysis/FONT_WIDTH_TABLE.tsv`](../analysis/FONT_WIDTH_TABLE.tsv): updated 256-slot table matching patched `SLPM_866.51` (`0x033918`).
- `build_spanish_patch.py --verify`: confirms `0/100,352` high-2bpp kanji diffs in `roundtrip.bin`, exact width parity for all 16 Spanish slots, and rendered PNG comparison/panel previews visually inspected for crisp acute/tilde/dieresis contrast and kerning.

Last updated: 2026-12-07
