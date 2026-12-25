# Hunter × Hunter: Maboroshi no Greed Island — Project Index

Patch-only repository for the neutral Latin American Spanish translation (`SLPM-86651`, targeting the `hxh-mngi` v1.1 English baseline, current release `v1.0.15`).

**Exclusions:** Copyrighted PlayStation disc dumps, extracted binary game payloads (`SLPM_866.51`, `FILE.ARC`, `3MIN.DAT`), and personal saves are strictly excluded from the repository. Standalone patch payloads (`patch/hxh-mngi-esp-v1.0.15.xdelta`) contain only binary delta diffs.

**Current release:** `v1.0.15` — `5,582 / 5,582` strings, `10/10` tests, patch `patch/hxh-mngi-esp-v1.0.15.xdelta` (`214,327` B, SHA-256 `eae1caf24b2b2b38f418f8569b64d102d7da60254c1ac2be9de65d839eef27e0`). Reconstructed image SHA-256 `5f1f56d9baa0d39845439125ec9f347c2790eb61605d90c9f71b0fe1594dc883`. Full checksums: [`patch/README_PATCH.md`](patch/README_PATCH.md). Status: [`docs/STATUS.md`](docs/STATUS.md).

## Repository paths

### `tools/`
- `extract_iso.py` — Sector-stride `MODE2/2352` Form 1 ISO9660 extractor (`2,048` bytes/sector, sync/mode/Form-1 validation).
- `rebuild_iso.py` — Sector-stride `MODE2/2352` Form 1 ISO rebuilder with cross-sector directory size patching and `unecm.eccedc_generate` Form 1 EDC/ECC recalculation.
- `unecm.py` — ECM decoder and MODE2 Form 1 EDC/P-ECC/Q-ECC generator (GPL-2.0-or-later).
- `apply_file_arc_replacements.py` — Variable-length `FILE.ARC` member rebuilder and `0x800`-aligned directory shifter.
- `Validate-Source.ps1` — PowerShell SHA-1/MD5/CRC32/size verifier for the `SLPM-86651` source `.bin`.
- `record_codec.py` — Lossless dual-mode codec supporting `103` mapped glyphs (`0x0000..0x00B7`, including `16` Spanish diacritics `ÁÉÍÓÚÜÑáéíóúüñ¿¡` + packed 2-char-per-word dialogue `< 0xFFDC`).
- `patch_spanish_font.py` — Dual-plane 2bpp Slot 2 Spanish bitmap font injector (`0` high-2bpp kanji bytes touched) + `0x033918` VWF width updater + comparison PNG renderer.
- `extract_font_width_table.py` — Proportional 256-slot advance-table extractor (`logical 0x033918` / `raw 0x03B368`).
- `extract_all_text.py` — Clean lossless extractor across `SLPM_866.51`, `FILE.ARC Slots 8/9/10`, and `85` Event Scripts (`Slots 882..978`), producing `translation_data/batches/batch_01..17.json` (`5,582` entries).
- `reinsert_all_text.py` — Hybrid slack-absorbing reinserter (`5,582 / 5,582` entries, `0` overflows, pre-`0xFFFE` padding ordering).
- `validate_batch.py` & `qa_translation.py` — Automated byte budget, VWF pixel ceiling, placeholder, `¿?`/`¡!`, and neutral LATAM dialect validators (`0` errors).
- `build_spanish_patch.py` — End-to-end font patcher, reinserter, `MODE2/2352` ISO builder, `xdelta3` patch generator, Form 1 EDC/ECC + binary re-decode verifier, and PNG preview renderer.
- `inventory_text.py`, `export_text_catalog.py`, `validate_glyph_anchors.py`, `validate_translation_review.py`, `encode_translation_review.py`, and historical audit scripts.

### `analysis/`
- `GLYPH_MAP.tsv` — Verified `103`-entry glyph map (`0x0000..0x00B7`).
- `FONT_WIDTH_TABLE.tsv` — Updated `256`-entry VWF advance table matching patched `SLPM_866.51 + 0x033918`.
- `SPANISH_TRANSLATION_CATALOG.tsv` — Complete `5,582`-row bilingual translation catalog (`batch_01..17`).

### `translation_data/batches/`
- `batch_01`–`batch_17` JSON — production Spanish translation (`5,582` entries).

### `tests/`
- `test_pipeline.py` — Deterministic `unittest` suite (`10/10` tests passing: MODE2 extract/rebuild/ECC, chunked changed-sector verification, 103-glyph codec + fail-closed checks, Slot 2 kanji-plane preservation, reinserter slack/padding order, validator rules, `FILE.ARC` shifts, width alignment, inventory merge).

### `fixtures/`
- `ENCODED_PREVIEW_REBUILD.tsv`, `REBUILD_TEST.tsv` — fixture tables used by review/rebuild checks. Helper scripts `tools/roundtrip_fixture.py` and `tools/record_replace_fixture.py` live under `tools/`.

### `docs/`
- `GLOSSARY.md` (`667` lines), `STATUS.md`, `STYLE.md`, `MENU_RESOURCE_REVIEW.md`, `FONT_RESOURCE_REVIEW.md`, `ENCODING_NOTES.md`, `TRANSLATION_REVIEW.md`, `PORTFOLIO_ENTRY.md`, `HUNTER_X_HUNTER_SPANISH_TRANSLATION_DRIVE_MANIFEST.md`, `AGENT_CHECKPOINT_HXH.md`, `TRANSLATION_AUDIT_REPORT.md`, `LOCAL_REEXTRACTION_RUNBOOK.md`, `CONTEXT_REVIEW.md`, `ARCHIVE_REBUILD.md`, `ISO_REBUILD.md`, `EXTRACTION_CATALOG.md`, `SOURCE_README.md`, `DRIVE_UPLOAD_README.md`.

### `patch/` & `upstream/`
- `patch/hxh-mngi-esp-v1.0.15.xdelta` & `patch/README_PATCH.md` — Standalone current release patch (`214,327` B) and patching guide.
- `upstream/README.md` & `upstream/LICENSE` — Upstream English `hxh-mngi` v1.1 documentation and license.

## Historical: Spanish v1.0 (2026-12-07)

These figures describe the original v1.0 release only.

- `5,579` entries, `9/9` tests.
- `patch/hxh-mngi-esp-v1.0.xdelta` (`210,031` B, SHA-256 `c539030d1c5305577ed15986d8f630a15df0307d4b2948853f112254fbca863b`).

Last updated: 2026-12-25
