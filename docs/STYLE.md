# Spanish translation style

Guide for **Hunter × Hunter: Maboroshi no Greed Island** (**neutral Latin American Spanish translation**, `v1.0`).

## 1. Voice and register

- Clear, natural, neutral Latin American Spanish.
- Use informal **`tú`** unless Japanese character dynamics clearly require formal `usted` (e.g., Wing, Zushi to superiors, Satotz, elders, examiners, formal clients, port officials).
- Use **`ustedes`** for plural address; never use `vosotros` or regional *voseo* (`vos`, `-ás`/`-és`/`-ís` imperatives).
- Keep character voices faithful across scenes (e.g., Gon's direct warmth, Killua's dry wit, Leorio's expressive colloquialisms, Kurapika's courteous precision, Zushi's `¡Osu!` / `Maestro` / `señor`, Netero's `Jo, jo, jo`, Hisoka's playful `♥♠♣◆`).

## 2. Localization choices

- For dialogue and narration passes, consult the [Spanish wiki language reference](REFERENCIA_ESTILO_WIKI_ES.md), including terminology variants and original phrasing examples.

- Preserve character names, `Greed Island`, and core Nen terms (`Nen`, `Ten`, `Zetsu`, `Ren`, `Hatsu`, `Gyo`, `In`, `En`, `Shu`, `Ko`, `Ken`, `Ryu`, `Idaten`, `BungeeGum`, `BigBang`).
- Follow [`GLOSSARY.md`](GLOSSARY.md) consistently across prose, UI menus, item/skill names, dungeons, and quest titles (sentence-case generic labels, `Accesorios` for equipment menu, `joyería` for craft quest text, `Banda de herrero` / `BndHerr` for `SmithBnd`, `Lente oscuro` / `LntOscur` for `DarkLens`, `OrbeTele` for `WarpBall`, `Devorasangre` for `Blood Eater`).
- Preserve control placeholders and inline UI symbols (`<PLAYER>`, `<VAR>`, `<FFF0>`, `<FFF1>`, `<TAG_FFF7>`, `♥♠♣◆◯~`) and exact leading cursor spaces on choice menus.
- Do not use ASCII `;` (not present in the 103-glyph font table); punctuate cleanly with `.`, `,`, or `:`.
- Always use paired Spanish punctuation (`¿... ?`, `¡... !`).
- Translate connective adverbs by function, not word-for-word: `finally` in a discovery or realization is `finalmente` (or `por fin` only when the character voice calls for it); `lastly` in a list is `por último`; `at the end` remains `al final`; and `after all` is rendered as `así que sí...` when it marks a conclusion.

## 3. Stat abbreviations

The game uses **`PS`** (`HP`), **`PA`** (`AP`, Aura Points), **`PN`** (`NP`, Nen Points), **`FUE`** (`STR`), **`CON`** (`VIT`), **`AGI`** (`AGL`), **`DES`** (`DEX`), **`ATQ`** (`ATK`), **`DEF`** (`DEF`), **`PUN`** (`HIT`), **`EVA`** (`EVD`), **`RDM`** (`RDM`), **`EXP`**, and **`J`** (`Jenny`) — **never** `MP` or `PM`.

## 4. Fixed-width constraints & layout

- **Roster / UI command labels:** `6`–`8` characters max (`SLPM_866.51` single-16bit).
- **Weapons, armor, accessories, consumables, materials:** `8` characters max in compact equip/item tables; longer prose forms appear in full descriptions and dialogue.
- **Nen ability names:** `10` characters max.
- **Item & ability descriptions:** `16` characters × `3` lines max (`fixed_pad_lines` 100-byte single-16bit blocks).
- Every string in `SLPM_866.51`, `FILE.ARC` Slots `8`/`9`/`10`, and Event Scripts `882..978` is verified automatically against its byte budget (`cap_bytes`), line count (`max_lines`), character cap (`max_chars_per_line`), and proportional VWF pixel ceiling (`max_px_per_line` from `analysis/FONT_WIDTH_TABLE.tsv`).

## 5. Character set and custom Spanish proportional font (implemented)

All player-facing Spanish diacritics and inverted punctuation are supported natively across both `single-16bit` and `packed-8bit` modes:

`Á É Í Ó Ú Ü Ñ á é í ó ú ü ñ ¿ ¡`

These `16` glyphs occupy collision-free low-2bpp bitmap slots `0x001A..0x00B7` inside `FILE.ARC` Slot 2 (`patch_spanish_font.py`), paired with calibrated VWF advance widths at `SLPM_866.51 + 0x033918` (`0` high-2bpp kanji bytes modified).

Last updated: 2026-12-07
