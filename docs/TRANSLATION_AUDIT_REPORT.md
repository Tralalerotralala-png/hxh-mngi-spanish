# Translation & Engineering Audit Report — *Hunter × Hunter: Maboroshi no Greed Island* (Spanish)

> **Historical snapshot (2026-12-06).** This report records the pre-release engineering audit. The `6/6` test counts and “no Spanish text has been written to a production disc image yet” statements describe that date only. Current release metrics are v1.0.15, `5,582` strings, and `10/10` tests; see [`STATUS.md`](STATUS.md).

**Audit date:** 2026-12-06  
**Target disc:** `SLPM-86651` (*Hunter × Hunter: Maboroshi no Greed Island*, PlayStation NTSC-J, 129,124,800 bytes)  
**English baseline:** `hxh-mngi` v1.1 (`upstream/hxh-mngi-eng-v1.1.xdelta`)  
**Target language:** Neutral Latin American Spanish (`tú` / `ustedes`, no `vosotros` or regional slang)

---

## 1. Executive summary

A full end-to-end engineering, encoding, and linguistic audit of the Drive project package (`hxh-mngi-spanish-translation-progress.zip` and standalone Drive documents) uncovered **six systemic engineering/translation defects** plus **glossary and documentation drift**. All pipeline scripts, test suites, catalogs, font-width tables, review sheets, and documentation have now been remediated and verified deterministically (`tests/test_pipeline.py`: 6/6 tests passing at this 2026-12-06 snapshot).

**Bottom line:** Every earlier glyph-anchor hypothesis except `Survey` and `jewelry` was decoding the wrong characters because:
1. `extract_iso.py` and `rebuild_iso.py` read/wrote raw 2352-byte CD-ROM sectors linearly without sector striding, leaking 304 bytes of EDC/ECC + sync/subheader headers every 2,048 bytes into `SLPM_866.51` and `FILE.ARC`.
2. `GLYPH_MAP.tsv` forced an uppercase-only model onto a **mixed-case 16-bit single-glyph + 8-bit packed dialogue** encoding, producing nonsense strings on real Spanish test patches (e.g., `BANDERA` encoded to `Potkero`, `CUEVA` encoded to `Nuevo` / `guevo`, and `TENER` encoded to `heter`).
3. `extract_font_width_table.py` skipped `06 10 10 0C` (`table[0x00..0x03]`), mistaking it for a MIPS `jal` instruction (`0x80404018`, outside PS1's 2 MiB RAM) and shifting all 256 font widths by `-4` slots.

All three bugs are now fixed, tested, and documented. No Spanish text has been written to a production disc image yet; the immediate next action is running [`LOCAL_REEXTRACTION_RUNBOOK.md`](LOCAL_REEXTRACTION_RUNBOOK.md) locally against the owner's disc dump to obtain clean logical `SLPM_866.51` and `FILE.ARC` files.

---

## 2. Six critical and major findings

### Finding 1 (CRITICAL) — Raw MODE2/2352 sector-stride bug (`extract_iso.py`, `rebuild_iso.py`, `apply_file_arc_replacements.py`)
- **Defect:** Original `extract_iso.py` L66 executed `image.read(min(1024 * 1024, remaining))` starting at `lba * 2352 + 24`, reading linearly across CD-ROM sector footers (4-byte EDC + 276-byte ECC) and subsequent sector headers (12-byte sync + 4-byte MSF/Mode + 8-byte subheader = 304 non-data bytes per 2,048-byte sector). Similarly, `rebuild_iso.py` wrote linearly across sector boundaries without preserving headers or regenerating MODE2 Form 1 EDC/ECC, and `patch_record_size` ignored multi-sector directory offsets.
- **Concrete evidence:**
  - `TEXT_CATALOG.tsv` contained **65 sector-splice-corrupted rows** displaying raw CD-ROM sync/MSF/Form-1 subheaders (`00FF 1300 0248 0000 0008 0000 0008` at `0x001418F2`, `00FF 1300 0250 ...` at `0x00142B52`, `00FF 1300 0252 ...` at `0x00143DB2`, etc.).
  - `ENCODED_TEXT_INVENTORY.tsv` (`SLPM_866.51`) contained **36 sector-splice-corrupted rows** (e.g., `0x00001252`, `0x00001B82`, `0x00005BD2`, `0x00013852`, `0x00014182`).
  - ~12.9% (`304 / 2352`) of logical file data was truncated from extracted files. Unchanged `rebuild_iso.py` produced an identical SHA-256 only because two symmetric linear-read/linear-write bugs cancelled out; any real size change would corrupt the ISO image.
  - `apply_file_arc_replacements.py` parsed `FILE.ARC`'s `0x1000`-byte directory directly over sector-0 ECC / sector-1 header bytes at `0x800..0x92F`.
- **Remediation:** Fixed `extract_iso.py` and `rebuild_iso.py` to read/write strictly 2048 user-data bytes per 2352-byte sector, validate sync/mode/Form-1 flags, compute exact sector LBA + intra-sector offsets for ISO9660 directory updates, and regenerate Form 1 EDC/ECC via `unecm.eccedc_generate(sector, 2)` on every modified sector. Verified end-to-end in `tests/test_pipeline.py`.

### Finding 2 (CRITICAL) — Solved dual-mode text encoding (`GLYPH_MAP.tsv` & `record_codec.py`)
- **Defect:** Previous analysis assumed printable characters resided solely in single-word uppercase `0x20..0x7E` codes and guessed `0022 003C 004F 0043 0040 004D` = `HUNTER`, creating false duplicate aliases (`I` = `003E`/`0048`, `C` = `0029`/`0042`, `S` = `002E`/`004E`).
- **True verified single-16bit glyph table (proven across 7,051+ records and aligned font widths):**
  - `0x0000` = `' '` (6 px)
  - `0x0003` = `'?'` (12 px), `0x0004` = `'!'` (5 px), `0x0006` = `'.'` (4 px), `0x0007` = `','` (4 px), `0x0008` = `'/'` (14 px), `0x000A` = `':'` (5 px)
  - `0x000B..0x0014` = `'0'..'9'` (`0`=13, `1`=7, `2..6`=12, `7`=13, `8..9`=12 px)
  - `0x0015` = `'+'` (14 px), `0x0016` = `'-'` (13 px), `0x0017` = `'('` (8 px), `0x0018` = `')'` (8 px), `0x0019` = `'%'` (15 px)
  - `0x001C..0x0035` = `'A'..'Z'` (`I`=`0x0024` 5 px, `W`=`0x0032` 15 px)
  - `0x0038` = `'#'` (11 px numeric template slot in `"On hand: ########J"`, `"Comes to #######Jenny."`)
  - `0x003C..0x0055` = `'a'..'z'` (`i`=`0x0044` 5 px, `j`=`0x0045` 6 px, `l`=`0x0047` 4 px, `m`=`0x0048` 13 px, `r`=`0x004D` 7 px, `t`=`0x004F` 8 px, `w`=`0x0052` 15 px, `z`=`0x0055` 9 px)
  - `0x0056` = `'♪'` (16 px), `0x0059` = `'♣'` (16 px), `0x00AD` = `'◯'` (16 px Circle button), `0x00AE` = `"'"` (4 px), `0x00AF` = `'"'` (7 px candidate)
  - **Zero duplicate letter aliases exist.**

#### Claimed vs. actual decoded anchors (`TRANSLATION_REVIEW.tsv` & `CONTEXT_REVIEW.md`)

| Legacy offset | Hex codes (LE words) | Old claimed reading | Actual decoded token | Full decoded game context |
| --- | --- | --- | --- | --- |
| `0x00141022` | `0045 0040 0052 0040 0047 004D 0054` | `JEWELRY` (UI menu) | `jewelry` | `"bronze / horns for / jewelry."` (quest craft text, not menu) |
| `0x0014104E` | `0022 003C 004F 0043 0040 004D` | `HUNTER` | `Gather` | `"Thorn Violet / Gather one thorn / violet for meds."` |
| `0x001410FA` | `002E 0050 004D 0051 0040 0054` | `SURVEY` | `Survey` | `"Floor Survey / Count the floors / of Haido Oasis."` |
| `0x0014114A` | `002B 004A 004F 004F 0040 004D` | `BANNER` → `BANDERA` | `Potter` | `"Potter's Clay / Gather the clay / in Hinoto Cave."` (`BANDERA` encoded `Potkero`) |
| `0x001411DA` | `004D 004A 003E 0046` | `RAID` → `ASALTO` | `rock` | `"Flame Rock / Gather 5 flame / rocks to melt / iron."` |
| `0x001412B2` | `002E 004B 0040 0040 003F` | `SLEEP` → `SUEÑO` | `Speed` | `"Speed Rat / Hunt 2 speed / rats to eat."` |
| `0x001412D4` | `004E 004B 0040 0040 003F` | `SLEEP` alias `004E=S` | `speed` | `"Hunt 2 speed / rats to eat."` |
| `0x00143E68` | `0032 004A 004D 0048` | `KARI` | `Worm` | `"Rock Worm / Gather 5 rock / worms for meds."` |
| `0x00144AC8` | `002F 004D 0040 0040 0046` | `GREED` → `TENER` | `Treek` | `"Neon's Task / Gather: / Toppoi whisker / Karupa leg / Treek branch / Gold Gongoro eye"` (`TENER` encoded `heter`) |
| `0x00144B26` | `0029 004A 0049 0040` | `CAVE` → `CUEVA` | `None` | `"None can join / you yet."` (`CUEVA` encoded `Nuevo`/`guevo`) |
| `0x04B55742` | `0042 004A 0049 0040` | `CAVE` alias `0042=C` | `gone` | `"gone."` (full-catalog record) |
| `0x00141236` | `0041 004D 004A 0048` | `TRAP` collision | `from` | `"Dinosaur Hide / Gather hide from / 5 dinosaurs."` |
| `0x001419CA` | `003D 0050 0042 004E` | `YUNI` / `SUWA` #1 | `bugs` | `"Desert Horn Bug / Gather 5 desert / horn bugs."` |
| `0x00143E44` | `002D 003C 0044 0055` | `YUNI` / `SUWA` #2 | `Raiz` | `"Slime Cull / Cull the slimes / swarming in Raiz / Plains."` |
| `0x0013CBF2` / `0x0013E30A` | `0041 004A 004D` | `TAR` (`CONTEXT_TERM_CANDIDATES`) | `for` | `"for"` / `"for / m"` |
| `0x0014DB74` | `0034 0020 002E` | `MOS` (`CONTEXT_TERM_CANDIDATES`) | `YES` | `"  YES "` |

### Finding 3 (CRITICAL) — Packed 2-character-per-word dialogue encoding
- **Defect:** Over 5,094 rows in `TEXT_CATALOG_FULL.tsv` and 1,280 rows in `TEXT_CATALOG.tsv` were misclassified as `nontext-or-control-only` because dialogue packs two 8-bit glyph codes `(c1, c2)` into one little-endian 16-bit word using `word = ((c1 + 6) << 8) | c2`, keeping all packed words `>= 0x0600` to avoid colliding with single-16bit glyphs. Odd trailing characters before a control code emit as single 16-bit words (`0x00XX`).
- **Control tags verified:** `0xFFFE` (newline), `0xFFFD` (`<WAIT>`), `0xFFFF` (`<END>`), `0xFFFC <id>` (`<SPEAKER>`), `0xFFF9 <id>` (`<EXPR>`), `0xFFF4 0xFFFB` (player name), `0xFFF5 <id>` (item/SFX), `0xFFF6 <val>` (Jenny reward), `0xFFFA <n>` (choice list + RAM pointers), `0xFFE2`/`0xFFE3`/`0xFFE4`/`0xFFE6` (box/layout markers).
- **Remediation:** Upgraded `record_codec.py` and `export_text_catalog.py`. Re-decoding `TEXT_CATALOG_FULL.tsv` raised `ready-for-translation-review` rows from 649 to **6,193** (and `TEXT_CATALOG.tsv` to **1,434**).

### Finding 4 (CRITICAL) — 4-byte misalignment & misidentified "hook" in `FONT_WIDTH_TABLE.tsv`
- **Defect:** `extract_font_width_table.py` pointed at `SLPM_866.5` (missing trailing `1`) and treated `06 10 10 0C` at raw offset `0x03B368` as a MIPS `jal` (`0x0C101006` -> `0x80404018`, impossible outside PS1's 2 MiB `0x80000000..0x801FFFFF` RAM), reading 256 bytes starting at `0x03B36C`. That shifted every glyph width by `-4` slots and swallowed 4 trailing `00 00 00 00` sentinel bytes into slots `0xFC..0xFF`.
- **Proof:** Prepending `[0x06, 0x10, 0x10, 0x0C]` aligns every single proportional letter width cleanly (`0x00` space = 6, `0x03` `?` = 12, `0x04` `!` = 5, `0x06` `.` = 4, `0x07` `,` = 4, `0x0C` `1` = 7, `0x24` `I` = 5, `0x32` `W` = 15, `0x44` `i` = 5, `0x47` `l` = 4, `0x48` `m` = 13, `0x4D` `r` = 7, `0x4F` `t` = 8, `0x52` `w` = 15, `0xAE` `'` = 4, `0xAF` `"` = 7, `0x56..0xAD` & `0xB0..0xFF` = 16 px full-width Japanese/symbol slots).
- **Exact logical offset:** Raw offset `0x03B368` is `103 * 2352 + 280`; inside a cleanly extracted `SLPM_866.51` (2048 bytes/sector), `103 * 2048 + 280` = **`0x033918`**.
- **Spanish diacritic implication:** Slots `0x56..0xFF` are 16 px Japanese/symbol slots (`ÁÉÍÓÚÜÑáéíóúüñ¿¡` do NOT exist natively in the proportional Latin font). Font bitmap localization is mandatory before inserting accented Spanish text.

### Finding 5 (MAJOR) — Secondary tool & Drive drift defects
- `encode_translation_review.py` L25 silently overwrote duplicate character mappings; now fails closed.
- `inventory_text.py` `changed_runs()` fragmented words on unchanged spaces/newlines; now supports `--merge-gap 16`.
- Standalone Drive `HUNTER_X_HUNTER_TEXT_CATALOG_FULL.tsv` (`621/406`) and `HUNTER_X_HUNTER_TRANSLATION_ENCODED_PREVIEW.tsv` (`0029`) had drifted from the ZIP (`649/378` and `0042`); resynchronized identically.
- `PORTFOLIO_ENTRY.md` and the Portfolio Google Doc contained stacked duplicate bullets and broken mid-sentence fragments.

### Finding 6 (MAJOR) — Glossary, fixed-width UI, and scope defects (`GLOSSARY.md`)
- Documented `252` entries when actual row count was 315 (+ 7 avoid rows), omitting the 63 dungeon rows and breaking table structure at `Central Horn` (3 columns inside a 2-column table).
- Contained 4 duplicate terms (`spell card`, `item card`, `free slot`, `antidote`/`Antidote`).
- Mistranslated `SmithBnd` (`Defense: 2 / Special: No wear`, wrist-band accessory) as `Vínculo de herrero` instead of `Banda de herrero` (`BndHerr`); used feminine `Lente oscura` (`DarkLens`) instead of neutral LATAM `Lente oscuro` (`LntOscur`); confused quest `jewelry` (`joyería`) with `Accessories` (`Accesorios`).
- Listed `MP -> PM` when the game uses `HP`, `AP`, `NP`, `ATK`, `DEF`, `AGL`, `RDM`, `EXP`, `J`/`Jenny`.
- Misclassified 10-char Nen Abilities (`Lullaby`, `Cleansing`, `BlackSheep`, `SnakeGlare`, `EraserEdge`, `Prison`, `AngelBreth`) under cures/traps/story.
- Omitted verified `SLPM_866.51` buffer limits (**8 chars** items/equipment/roster/categories, **10 chars** Nen abilities, **16 chars × 3 lines** descriptions) and real in-game characters (`Ogyu`, `Hanzo`, `Ponzu`, `Menchi`, `Netero`, `Basho`, `Squala`, `Dalzollene`, `Cameri`, `Toro-chan`).
- Mixed ~55+ post-2000 manga-only Greed Island / Chimera Ant / Dark Continent entries (`Biscuit`, `Razor`, `Genthru`, `Book`, `Gain` card command, `Jajanken`, `Skill Hunter`, `Royal Guards`, `Zodiac`, `Dark Continent` — all 0 occurrences in the 2000 PS1 game) into active game translation tables; isolated into Section 11.

---

## 3. Verification summary

- `python3 -m unittest discover -s tests -v`: **6/6 tests passing** at this 2026-12-06 snapshot (synthesized MODE2/2352 extract + Form 1 EDC/ECC rebuild round-trip, dual-mode codec & fail-closed accent gate, aligned `0x033918` width table check, `FILE.ARC` member shift, duplicate-map fail-closed & offline review validation, inventory gap merge). The current suite has 10 tests.
- `tools/validate_translation_review.py`: **11/11 rows passing** offline codec decode match (`source_codes_hex` → `source_text`).
- `tools/roundtrip_fixture.py`: all ASCII single-16bit, packed-8bit, and fail-closed negative accent checks pass.
- `GLOSSARY.md` validator: **315 active entries**, 0 duplicates, 0 malformed table rows.

## 4. Remaining local/hardware gates

1. Run [`LOCAL_REEXTRACTION_RUNBOOK.md`](LOCAL_REEXTRACTION_RUNBOOK.md) on the owner's local `SLPM-866.51` Japanese + English baseline `.bin` files to produce clean logical `SLPM_866.51` and `FILE.ARC`.
2. Locate the proportional font bitmap table inside cleanly extracted `SLPM_866.51` / `FILE.ARC` and verify width/glyph slots for `Á É Í Ó Ú Ü Ñ á é í ó ú ü ñ ¿ ¡`.
3. Translate reviewed clean logical records within fixed UI widths (8/10/16 chars), run `rebuild_iso.py`, and verify rendered screens in DuckStation/emulator.
