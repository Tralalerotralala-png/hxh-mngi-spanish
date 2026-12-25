# Spanish translation — project status

El submenú de datos conserva «Graba / Lee» porque su bloque reserva 18 bytes. «Guardar / Cargar» supera ese espacio y ocuparía el comienzo del menú siguiente.

En v1.0.15 se restaura la línea de Killua «Ja. Tienes esa misma cara de perdido que yo».

En v1.0.14, el representante de la Asociación de Cazadores ofrece «asesoría» después de superar las Llanuras de Yuni. Al sugerir que se hable con la gente del puerto, dice «Quizá lo orienten».

En v1.0.13, la advertencia de Tonpa dice «Ojo con los espías o te apuñalarán por detrás.». Para encajar en los 48 bytes de `S10_DLG_1102`, se sustituyó el salto al final del texto por el punto. Se conservan el salto entre las dos líneas visibles y el comando de espera de la escena.

La revisión v1.0.11 aplica 167 cambios de texto. Se buscaron en los 17 lotes promesas y advertencias cuyo tiempo verbal afectaba la intención, así como expresiones calcadas del inglés. En el prólogo se lee «Entiendo lo que pide. Nos encargaremos». Tonpa advierte «Ojo con espías o te apuñalarán por detrás». El menú principal de la isla vuelve a mostrar «Hunters».

La revisión v1.0.10 incorporó 364 ajustes de texto y formato tras cotejar las 5,582 entradas con el XLIFF de DeepL. Consulta el [cotejo y su metodología](COTEJO_DEEPL.md). El resumen histórico de v1.0 se conserva abajo.

## Current status

**Phase:** Spanish v1.0.15 release (`patch/hxh-mngi-esp-v1.0.15.xdelta`) complete and deterministically verified  
**Text extraction & reinsertion:** clean logical MODE2/2352 extraction across all text regions; **`5,582 / 5,582`** strings translated, reinserted, and binary-verified (`0` overflows, `0` re-decode mismatches, `0` unknown words)  
**Proportional font & VWF table:** **`16` Spanish glyphs** (`Á É Í Ó Ú Ü Ñ á é í ó ú ü ñ ¿ ¡`) injected cleanly into `FILE.ARC` Slot 2 (`0x001A..0x00B7`) with updated 256-slot widths at `SLPM_866.51 + 0x033918` (`0/100,352` high-2bpp kanji bytes altered)  
**Validation & tests:** `qa_translation.py` (`Errors: 0, Warnings: 1` benign `<PLAYER> Jenny`), `tests/test_pipeline.py` (`10/10` unittest PASS), `build_spanish_patch.py --verify` PASS  
**Playable emulator QA:** Ready for user testing in DuckStation (no live PS1 emulator runtime runs in this headless VM)

## Release deliverable (`patch/`)

- **`patch/hxh-mngi-esp-v1.0.15.xdelta`**: `214,327` bytes (CRC32 `1B4110F4`, MD5 `8ebcd0edaf526362c2c1e60cefe28566`, SHA-1 `5b26d7573025152beb7250df855f9bf5386c53df`, SHA-256 `eae1caf24b2b2b38f418f8569b64d102d7da60254c1ac2be9de65d839eef27e0`) against Redump NTSC-J `SLPM-86651`.
- **Reconstructed `hxh-mngi-esp-v1.0.15.bin`**: `129,124,800` bytes (CRC32 `89D1D953`, MD5 `d5a399350389b0d7684f1833e198c532`, SHA-1 `f07e45ecee13c32b84e16c2c4ae4c5af93288165`, SHA-256 `5f1f56d9baa0d39845439125ec9f347c2790eb61605d90c9f71b0fe1594dc883`).
- Full checksum table: [`patch/README_PATCH.md`](../patch/README_PATCH.md).
- No copyrighted disc image or extracted binary (`SLPM_866.51`, `FILE.ARC`, `3MIN.DAT`) is distributed in the repository, archive bundle, or Drive.

## Target language & scope

- Neutral Latin American Spanish (`tú`/`usted`/`ustedes`; never `vosotros` or *voseo*), covering all executable UI/menus/districts/items/skills/dialogue pools (`Batch 01`–`03`), `Slot 8` creation/score UI & `Slot 9` battle/dungeon messages (`Batch 04`), `Slot 10` hubs/dungeons/quests/shops/dialogue (`Batch 05`–`12`), and `85` changed Event Scripts in `Slots 882..978` (`Batch 13`–`17`).
- Staff credits remain Japanese (same scope as upstream `hxh-mngi` v1.1).

## Source requirements (`SLPM-86651`)

| Property | Required value (`original.bin`) |
| --- | --- |
| Serial | `SLPM-86651` |
| Size | `129,124,800` bytes (`54,900` `MODE2/2352` sectors) |
| CRC32 | `AA4F8A5E` |
| MD5 | `e45f41d921a446d9eeed52c16bbe94e4` |
| SHA-1 | `af7f343cb4b2f3f5055cef78a5238d490c63c7da` |
| SHA-256 | `5cfd55a181fa9a453039487a244c8937f6c348b230c14d9b74eec5373195a87b` |

## Completed engineering & localization milestones

1. **MODE2/2352 sector-stride & Form 1 EDC/ECC pipeline (`extract_iso.py`, `rebuild_iso.py`, `unecm.py`)**: Clean 2,048-byte sector extraction/rebuilding with Form 1 sync/subheader validation and regenerated EDC/ECC verified across all `396` modified sectors (`396/54,900`).
2. **103-glyph dual-mode codec & dual-plane bitmap font (`record_codec.py`, `patch_spanish_font.py`)**:
   - Extended the verified 87 base glyphs (`0x0000..0x00AF`, including `0x0038='*'`, `0x0039='♥'`, `0x003A='♠'`, `0x003B='♣'`, `0x0056='~'`, `0x0059='◆'`, `0x0001='「'`, `0x0002='」'`, `0x0005='—'`, `0x0009='·'`) with `16` collision-free Spanish glyphs (`0x001A..0x00B7`) compatible with both single-16bit words and packed 2-char-per-word encoding (`< 0xFFDC`).
   - Preserved `0/100,352` high-2bpp kanji nibble bytes in `FILE.ARC` Slot 2 while updating the 256-slot VWF table at `SLPM_866.51 + 0x033918` (`analysis/GLYPH_MAP.tsv`, `analysis/FONT_WIDTH_TABLE.tsv`).
3. **Full extraction, hybrid Slack-absorbing reinsertion, & automated validation (`extract_all_text.py`, `reinsert_all_text.py`, `validate_batch.py`, `qa_translation.py`)**:
   - Extracted `5,582` clean logical strings across `SLPM_866.51`, `Slots 8/9/10`, and `85` event scripts (`Slots 882..978`), keeping control opcodes (`0xFFE8:2`, `0xFFE9:1`, `0xFFFA`, etc.) and pointer tables intact, and cleaning `0x0124` leftover kanji in `Slot 10` `"I see"` lines.
   - Reinserted `5,582 / 5,582` entries (`0` overflows) using hybrid packed/single slack absorption and placing `0x0000` padding before trailing `0xFFFE` so dialogue boxes never wrap extra blank lines.
4. **Glossary & full translation catalog (`docs/GLOSSARY.md`, `analysis/SPANISH_TRANSLATION_CATALOG.tsv`)**:
   - Complete 667-line `GLOSSARY.md` synchronized with Batches 01–05 (districts, 67 dungeons, 65 quest-title records / 64 unique English titles, 65 Nen skills, 365 items/weapons/armor/orbs/keys, stats, character registers, and avoid rules).
   - Full `5,582`-row `analysis/SPANISH_TRANSLATION_CATALOG.tsv` (`en`/`es` pairs with exact targets, logical offsets, caps, and speaker tags).
5. **End-to-end build, xdelta3 round-trip, visual PNG inspection, & test suite (`build_spanish_patch.py`, `tests/test_pipeline.py`)**:
   - `xdelta3 -d` reconstruction from `original.bin` + `patch/hxh-mngi-esp-v1.0.15.xdelta` matches the built ISO SHA-256 bit-for-bit.
   - `SYSTEM.CNF` and `3MIN.DAT` match `original.bin` bit-for-bit; `FILE.ARC` directory (`866` members) intact; all `5,582` binary records re-decoded directly from `roundtrip.bin` with `0` mismatches and `0` unknown words.
   - Rendered PNG font comparison and 6 screen panels from `roundtrip.bin` visually inspected for crisp diacritics, kerning, and wrapping; `10/10` `unittest` checks pass in `tests/test_pipeline.py`.

## Progress checklist

- [x] Validate supplied Redump `SLPM-86651` source dump and reproduce English v1.1 baseline.
- [x] Fix MODE2/2352 sector-stride extraction, rebuild, and Form 1 EDC/ECC recalculation.
- [x] Solve complete single-16bit and packed-8bit encodings (`record_codec.py`, `GLYPH_MAP.tsv`).
- [x] Locate Slot 2 dual-plane font, inject `Á É Í Ó Ú Ü Ñ á é í ó ú ü ñ ¿ ¡`, and update `0x033918` VWF widths (`0` kanji bytes altered).
- [x] Overhaul complete glossary (`docs/GLOSSARY.md`) and translate all `5,582 / 5,582` strings (`batch_01..17`).
- [x] Build playable Spanish ISO, generate `patch/hxh-mngi-esp-v1.0.15.xdelta`, verify xdelta3 round-trip / Form 1 ECC / binary re-decode / rendered PNG previews / `10/10` unit tests.
- [x] Apply the context pass: `Finalmente` for the early discovery line, list-final `Último / Tipo de Nen` in both fixed affinity panels, and contextual `Así que sí...` for the fake reveal.
- [x] Patch the title-screen textures for `Presiona START`, `Nueva partida`, `Continuar`, `Configuración`, and `Contraseña` (tracked in `MENU_RESOURCE_REVIEW.md`).
- [ ] Playtest the patched `.bin` + `.cue` live in DuckStation (user hardware/emulator verification).

## Historical: Spanish v1.0 release (2026-12-07)

These figures describe the original v1.0 patch only. They are not the current release.

- **Phase:** Spanish v1.0 release (`patch/hxh-mngi-esp-v1.0.xdelta`) complete and deterministically verified.
- **Strings:** `5,579 / 5,579` translated, reinserted, and binary-verified.
- **Tests:** `9/9` unittest PASS.
- **Patch:** `patch/hxh-mngi-esp-v1.0.xdelta`, `210,031` bytes, SHA-256 `c539030d1c5305577ed15986d8f630a15df0307d4b2948853f112254fbca863b`.
- **Reconstructed `hxh-mngi-esp-v1.0.bin`:** `129,124,800` bytes (CRC32 `C8943723`, MD5 `440ff3ed8c033171bf97e8937f56b6c5`, SHA-1 `e6bd83126ba1ab67af66b7cbd243985c4619e536`, SHA-256 `90917efae942b71e0cffe4c7777f659014cd6a9391c070cf7f051f93bca71954`).
- **Modified sectors at v1.0:** `390 / 54,900`.

Last updated: 2026-12-25
