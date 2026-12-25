# Spanish translation — Drive upload manifest

Shareable release patch, documentation, tooling, translation batches, and source mirror for *Hunter × Hunter: Maboroshi no Greed Island* (`SLPM-86651`, neutral Latin American Spanish `v1.0.15`).

## Top-level Drive deliverables (`1dY8o30Mnroh6vWrx_TlyN0NOlhnHOvuo`)

- `hxh-mngi-esp-v1.0.15.xdelta` (`214,327` B, SHA-256 `eae1caf24b2b2b38f418f8569b64d102d7da60254c1ac2be9de65d839eef27e0`) — standalone patch against clean Redump `SLPM-86651` `original.bin`. Reconstructed image SHA-256 `5f1f56d9baa0d39845439125ec9f347c2790eb61605d90c9f71b0fe1594dc883`.
- `README_PATCH.md` (`patch/README_PATCH.md`) — patching instructions (Delta Patcher GUI, single-line PowerShell, `xdelta3`, `.cue`), checksums, and verification scope.
- `SPANISH_TRANSLATION_CATALOG.tsv` — exported `5,582`-row bilingual (`en`/`es`) release catalog across `SLPM_866.51`, `FILE.ARC Slots 8/9/10`, and `85` Event Scripts (`Slots 882..978`).
- `STATUS.md` — release metrics (`5,582/5,582` translated, `10/10` tests passing), hashes, and completed milestones.
- `HUNTER_X_HUNTER_SPANISH_GLOSSARY.md` (`docs/GLOSSARY.md`, `667` lines) — complete synchronized Spanish terminology authority.
- `PORTFOLIO_ENTRY.md` & Google Doc `Portfolio — Hunter × Hunter Spanish translation` — updated portfolio summary.
- `FONT_RESOURCE_REVIEW.md` & `FONT_WIDTH_TABLE.tsv` — Slot 2 dual-plane font extension (`16` Spanish glyphs `0x001A..0x00B7`) and calibrated `256`-slot widths at `0x033918`.
- `hxh-mngi-spanish-translation-progress.zip` — complete reproducible bundle (`patch/`, `translation_data/batches/`, `tools/`, `tests/`, `analysis/`, `docs/`, `fixtures/`, `upstream/` metadata).

## Repository layout (this GitHub tree)

The GitHub repository uses `tools/`, `analysis/`, `tests/`, `docs/`, `translation_data/`, `patch/`, `fixtures/`, and `upstream/`. See [`../00-INDEX.md`](../00-INDEX.md).

- `00-INDEX.md` — repository index.
- `tools/` — `extract_iso.py`, `rebuild_iso.py`, `unecm.py`, `apply_file_arc_replacements.py`, `Validate-Source.ps1`, `record_codec.py` (`103` glyphs), `patch_spanish_font.py`, `extract_font_width_table.py`, `extract_all_text.py`, `reinsert_all_text.py`, `validate_batch.py`, `qa_translation.py`, `build_spanish_patch.py`, plus catalog/audit tools.
- `analysis/` — `GLYPH_MAP.tsv`, `FONT_WIDTH_TABLE.tsv`, `SPANISH_TRANSLATION_CATALOG.tsv`.
- `tests/` — `test_pipeline.py` (`10/10` PASS).
- `fixtures/` — `ENCODED_PREVIEW_REBUILD.tsv`, `REBUILD_TEST.tsv`; fixture helpers `roundtrip_fixture.py` and `record_replace_fixture.py` live under `tools/`.
- `docs/` — project `.md` docs; `patch/README_PATCH.md`; upstream metadata (`upstream/README.md`, `upstream/LICENSE`).

## Historical: Spanish v1.0 Drive snapshot (2026-12-07)

The original Drive upload listed `hxh-mngi-esp-v1.0.xdelta` (`210,031` B, SHA-256 `c539030d1c5305577ed15986d8f630a15df0307d4b2948853f112254fbca863b`), a `5,579`-row catalog, `9/9` tests, and a `Source-Library/` mirror with folders `01-iso-and-archive/`, `02-codec-and-font/`, `03-catalog-and-translation/`, `04-tests-and-fixtures/`, and `05-docs-and-governance/`. Those names and counts are historical. They are not the current GitHub layout or the current release.

## Deliberately excluded

Copyrighted disc dumps (`SLPM-86651` `.bin`), extracted binary game payloads (`SLPM_866.51`, `FILE.ARC`, `3MIN.DAT`), and personal saves are strictly excluded from the repository, clean progress ZIP, and any Drive mirror.

Last updated: 2026-12-25
