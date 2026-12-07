# Spanish translation — Drive upload manifest

Shareable release patch, documentation, tooling, translation batches, and source mirror for *Hunter × Hunter: Maboroshi no Greed Island* (`SLPM-86651`, neutral Latin American Spanish `v1.0`).

- **GitHub Repository:** [Tralalerotralala-png/hxh-mngi-spanish](https://github.com/Tralalerotralala-png/hxh-mngi-spanish) ([v1.0 Release](https://github.com/Tralalerotralala-png/hxh-mngi-spanish/releases/tag/v1.0))
- **Root Documentation:** `README.md` (clean-room patch overview, checksums, test instructions, and Ko-fi support link)

## Top-level Drive deliverables (`1dY8o30Mnroh6vWrx_TlyN0NOlhnHOvuo`)

- `hxh-mngi-esp-v1.0.xdelta` (`210,031` B, SHA-256 `c539030d1c5305577ed15986d8f630a15df0307d4b2948853f112254fbca863b`) — standalone patch against clean Redump `SLPM-86651` `original.bin`.
- `README_PATCH.md` (`patch/README_PATCH.md`) — patching instructions (Delta Patcher GUI, single-line PowerShell, `xdelta3`, `.cue`), checksums, and verification scope.
- `SPANISH_TRANSLATION_CATALOG.tsv` — exported `5,579`-row bilingual (`en`/`es`) release catalog across `SLPM_866.51`, `FILE.ARC Slots 8/9/10`, and `85` Event Scripts (`Slots 882..978`).
- `STATUS.md` — release metrics (`5,579/5,579` translated, `9/9` tests passing), hashes, and completed milestones.
- `HUNTER_X_HUNTER_SPANISH_GLOSSARY.md` (`docs/GLOSSARY.md`, `667` lines) — complete synchronized Spanish terminology authority.
- `PORTFOLIO_ENTRY.md` & Google Doc `Portfolio — Hunter × Hunter Spanish translation` — updated portfolio summary.
- `FONT_RESOURCE_REVIEW.md` & `FONT_WIDTH_TABLE.tsv` — Slot 2 dual-plane font extension (`16` Spanish glyphs `0x001A..0x00B7`) and calibrated `256`-slot widths at `0x033918`.
- `hxh-mngi-spanish-translation-progress.zip` — complete reproducible bundle (`patch/`, `translation_data/batches/`, `tools/`, `tests/`, `analysis/`, `docs/`, `fixtures/`, `upstream/` metadata).

## `Source-Library/` canonical source mirror (`1eCf_CzQUkIG9Ks6sCtWc1TnJNE4EKq91`)

- `00-INDEX.md` — subsystem manifest.
- `01-iso-and-archive/` — `extract_iso.py`, `rebuild_iso.py`, `unecm.py`, `apply_file_arc_replacements.py`, `Validate-Source.ps1`.
- `02-codec-and-font/` — `record_codec.py` (`103` glyphs), `patch_spanish_font.py`, `extract_font_width_table.py`, `GLYPH_MAP.tsv`, `FONT_WIDTH_TABLE.tsv`.
- `03-catalog-and-translation/` — `extract_all_text.py`, `reinsert_all_text.py`, `validate_batch.py`, `qa_translation.py`, `build_spanish_patch.py`, `SPANISH_TRANSLATION_CATALOG.tsv`, plus catalog/audit tools.
- `04-tests-and-fixtures/` — `test_pipeline.py` (`9/9` PASS), `roundtrip_fixture.py`, `record_replace_fixture.py`, fixture TSVs.
- `05-docs-and-governance/` — all updated project `.md` docs, `patch/README_PATCH.md`, and upstream metadata (`upstream/README.md`, `upstream/LICENSE`).

## Deliberately excluded

Copyrighted disc dumps (`SLPM-86651` `.bin`), extracted binary game payloads (`SLPM_866.51`, `FILE.ARC`, `3MIN.DAT`), and personal saves are strictly excluded from the repository, clean progress ZIP, and `Source-Library/`.

Last updated: 2026-12-07
