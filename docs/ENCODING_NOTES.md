# Encoding analysis notes

## Verified dual-mode text format (`103`-glyph Spanish font & `hxh-mngi` v1.1 structure)

Text in `SLPM_866.51`, `FILE.ARC` (`Slots 8, 9, 10`), and Event Scripts (`Slots 882..978`) uses two complementary little-endian 16-bit encodings supported by `tools/record_codec.py`:

1. **Single-16bit glyph codes (`0x0000..0x00B7`)** — used in `SLPM_866.51` menus/item/skill tables, `Slot 8/9` UI, `Slot 10` hubs/dungeons/quests, and choice menus:
   - `0x0000` `' '` (6 px), `0x0001` `'「'`, `0x0002` `'」'`, `0x0003` `'?'`, `0x0004` `'!'`, `0x0005` `'—'`, `0x0006` `'.'`, `0x0007` `','`, `0x0008` `'/'`, `0x0009` `'·'`, `0x000A` `':'`
   - `0x000B..0x0014` `'0'..'9'`, `0x0015` `'+'`, `0x0016` `'-'`, `0x0017` `'('`, `0x0018` `')'`, `0x0019` `'%'`
   - `0x001C..0x0035` `'A'..'Z'`, `0x003C..0x0055` `'a'..'z'`
   - Symbols: `0x0038` `'*'`, `0x0039` `'♥'`, `0x003A` `'♠'`, `0x003B` `'♣'`, `0x0056` `'~'`, `0x0059` `'◆'`, `0x00AD` `'◯'`, `0x00AE` `"'"`, `0x00AF` `'"'`
   - **16 Custom Spanish Glyphs (`0x001A..0x00B7`):** `á` (`0x1A`), `é` (`0x1B`), `í` (`0x36`), `ó` (`0x37`), `ú` (`0x57`), `ü` (`0x58`), `ñ` (`0xA9`), `¡` (`0xAA`), `Á` (`0xB0`), `É` (`0xB1`), `Í` (`0xB2`), `Ó` (`0xB3`), `Ú` (`0xB4`), `Ü` (`0xB5`), `Ñ` (`0xB6`), `¿` (`0xB7`).
   - All `103` mapped glyph IDs are `<= 0x00B7`, preserving strict separation from kanji words (`>= 0x0100`).

2. **Packed 2-character-per-word dialogue (`0x0600 <= word < 0xFFDC`)**:
   - Two 8-bit glyph codes `(c1, c2)` pack as `word = ((c1 + 6) << 8) | c2`.
   - Because `max(Spanish c1) = 0xB7`, `(0xB7 + 6) = 0xBD < 0xF9`, guaranteeing packed Spanish pairs never reach control space `>= 0xFFDC` or collide with single-16bit words (`0x0000..0x05FF`).
   - **Hybrid slack absorption (`reinsert_all_text.py`):** When compact packed encoding leaves Slack, `encode_tokens_fitted` keeps leading words single-16bit up to `cap_bytes` (while preserving leading packed spaces and placing any `0x0000` padding *before* trailing `0xFFFE`), achieving `0` overflows and safe line wrapping across all `5,582` records.

## Verified control opcodes and argument lengths

- `0xFFFF` — record terminator (`<END>`), `0xFFFE` — newline (`\n`), `0xFFFD` — wait (`<WAIT>`)
- `0xFFF4` (`<VAR>`), `0xFFFB` (`<PLAYER>`), `0xFFE2`/`0xFFE3`/`0xFFE4`/`0xFFE6` (box markers)
- 1-arg opcodes (`+2` B): `0xFFF5` (`<SFX>`), `0xFFF6` (`<JENNY>`), `0xFFF7` (`<TAG_FFF7>`), `0xFFF9` (`<EXPR>`), `0xFFFC` (`<SPEAKER>`), `0xFFE9` (`1` word arg)
- Multi-arg opcodes: `0xFFE1:2`, `0xFFE8:2`, `0xFFF3:4`, `0xFFDD:4`, `0xFFE5:5`, `0xFFE7:6`, `0xFFEF:6`, `0xFFDF:8`, `0xFFFA <n> <0000> <n RAM jump pointers>`

## Fixed-width & pixel ceilings

- `SLPM_866.51`: items/equipment `8` chars (`<= 96 px`), skills `10` chars (`<= 112 px`), 3-line item/skill descriptions (`16` chars × `3`, `fixed_pad_lines`).
- `FILE.ARC Slot 10`: hub tabs `12` B (`88 px`), dungeons `<= 96 px`, quest titles `<= 160 px`, dialogue `max_lines`/`max_chars_per_line`/`max_px_per_line` validated per entry using patched widths at `SLPM_866.51 + 0x033918`.

Last updated: 2026-12-07
