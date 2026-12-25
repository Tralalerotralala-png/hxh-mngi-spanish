# Hunter × Hunter — Spanish translation

## Project summary

Complete, patch-only neutral Latin American **Spanish translation (`v1.0.15`)** for *Hunter × Hunter: Maboroshi no Greed Island* (PlayStation NTSC-J, serial `SLPM-86651`), built over the `hxh-mngi` v1.1 English baseline and distributed as a standalone `xdelta3` patch against the clean Redump Japanese retail disc image.

## What has been accomplished

- **Dual-plane PS1 VWF font localization (`patch_spanish_font.py`):** Mapped and verified `FILE.ARC` Slot 2 (`100,352` bytes), where low-2bpp nibbles store proportional glyphs (`0x0000..0x00FF`) and high-2bpp nibbles store Japanese kanji (`0x0100..`). Injected **16 Spanish glyphs** (`Á É Í Ó Ú Ü Ñ á é í ó ú ü ñ ¿ ¡`) into collision-free slots `0x001A..0x00B7` and calibrated the 256-slot VWF advance table at `SLPM_866.51 + 0x033918` while leaving **0 / 100,352** high-2bpp kanji bytes altered (`103` total mapped glyphs).
- **100% full-game translation (`5,582 / 5,582` records):** Localized every readable string across `SLPM_866.51` (UI menus, 8 districts, 365 items/equipment + un-abbreviated descriptions, 65 Nen skills + descriptions, party/Squala scenes), `FILE.ARC Slot 8` (character creation/ending score UI), `Slot 9` (battle/dungeon system prompts), `Slot 10` (67 dungeons, 65 quest-title records / 64 unique English titles, hub tabs, MemCard/shop/bank/dojo/tavern/password/Cyber Page UI, core story & Informant dialogue), and `85` changed Event Scripts (`Slots 882..978`), fixing leftover kanji artifacts (`0x0124`) and English baseline typos in Spanish.
- **Overhauled terminology authority (`docs/GLOSSARY.md` & `docs/STYLE.md`):** Rebuilt a synchronized `667`-line neutral Latin American Spanish glossary (`tú`/`usted`/`ustedes`, zero `vosotros`/*voseo*, stats `PS/PA/PN/FUE/CON/AGI/DES/ATQ/DEF/PUN/EVA/RDM`, character register matrix, 67 dungeons, 65 quest-title records / 64 unique English titles, 65 Nen skills, 365 items, and avoid rules).
- **Hybrid slack-absorbing reinsertion & automated QA (`reinsert_all_text.py`, `validate_batch.py`, `qa_translation.py`):** Solved in-place mixed packed-8bit (`((c1+6)<<8)|c2 < 0xFFDC`) / single-16bit fitting with `0` overflows (`5,582 / 5,582` patched), pre-newline `0x0000` padding ordering, pixel-width verification against patched `0x033918` widths, balanced `¿?`/`¡!`, and neutral LATAM dialect checks (`Errors: 0, Warnings: 1` benign `<PLAYER> Jenny`).
- **Playable ISO rebuild, `.xdelta` patch, & deterministic verification (`build_spanish_patch.py`, `tests/test_pipeline.py`):**
  - Produced `patch/hxh-mngi-esp-v1.0.15.xdelta` (`214,327` bytes, SHA-256 `eae1caf24b2b2b38f418f8569b64d102d7da60254c1ac2be9de65d839eef27e0`) against Redump `original.bin`.
  - Verified bit-identical `xdelta3 -d` round-trip reconstruction (`hxh-mngi-esp-v1.0.15.bin`, SHA-256 `5f1f56d9baa0d39845439125ec9f347c2790eb61605d90c9f71b0fe1594dc883`), `MODE2/2352` Form 1 EDC/ECC validity across all `396 / 54,900` modified sectors, untouched `SYSTEM.CNF`/`3MIN.DAT`, intact `FILE.ARC` (`866` members), `0` high-plane kanji diffs, direct binary re-decoding of all `5,582` records (`0` mismatches, `0` unknown words), visual inspection of rendered PNG font/screen previews, and `10 / 10` `unittest` checks passing.

## Verification boundary

All binary, sector EDC/ECC, `xdelta3` round-trip, codec, font rendering, and `unittest` checks are automated and 100% passing. Live interactive gameplay testing inside DuckStation on the patched `.bin`/`.cue` remains for end-user verification.

## Context-aware revision (v1.0.1)

The follow-up pass standardized connective adverbs by scene function: `Finalmente` for Menchi's discovery, `Último / Tipo de Nen` for the fixed final affinity row, `Por último` for narrated list endings, `al final` for temporal position, and `Así que sí...` / `Después de todo` for concluding realizations. The separate title-screen labels (`Presiona START`, `Nueva partida`, `Continuar`, `Configuración`) are specified in `MENU_RESOURCE_REVIEW.md` and remain a distinct resource-identification task rather than being falsely counted as patched text.

## Deliverable set

- Standalone patch (`patch/hxh-mngi-esp-v1.0.15.xdelta` + `patch/README_PATCH.md`), translation batches (`translation_data/batches/batch_01..17.json`), exported catalog (`analysis/SPANISH_TRANSLATION_CATALOG.tsv`), toolchain (`tools/`), tests (`tests/`), and documentation (`docs/`). Copyrighted disc images and game binaries remain strictly excluded.

## Historical: Spanish v1.0 (2026-12-07)

The original v1.0 portfolio figures were `5,579 / 5,579` records, `9/9` tests, `patch/hxh-mngi-esp-v1.0.xdelta` (`210,031` bytes, SHA-256 `c539030d1c5305577ed15986d8f630a15df0307d4b2948853f112254fbca863b`), reconstructed SHA-256 `90917efae942b71e0cffe4c7777f659014cd6a9391c070cf7f051f93bca71954`, and `390 / 54,900` modified sectors. Those numbers are not the current release.

## Sources

- [Upstream English patch (`hxh-mngi`)](https://github.com/zerohash/hxh-mngi)
- [RIBAIAN Japanese walkthrough](https://gaming.main.jp/hxhmaborosi/)
- [ZeroHash game guide](https://www.zerohash.net/hunter-x-hunter/hunter-x-hunter-maboroshi-no-greed-island-dungeons/)
- [HxH Wiki terms](https://www.hxhwiki.com/terms)
- [Drive project folder](https://drive.google.com/drive/folders/1dY8o30Mnroh6vWrx_TlyN0NOlhnHOvuo)

Last updated: 2026-12-25
