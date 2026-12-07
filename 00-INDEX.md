# Hunter × Hunter: Maboroshi no Greed Island — Source Library Index

Canonical, non-proprietary source mirror and release patch repository for the neutral Latin American Spanish translation project (`SLPM-86651`, targeting the `hxh-mngi` v1.1 English baseline, `v1.0.14`).

- **GitHub Repository:** [Tralalerotralala-png/hxh-mngi-spanish](https://github.com/Tralalerotralala-png/hxh-mngi-spanish) ([v1.0.14 Release](https://github.com/Tralalerotralala-png/hxh-mngi-spanish/releases/tag/v1.0.14))
- **Google Drive Folder:** [Hunter × Hunter — Spanish translation](https://drive.google.com/drive/folders/1dY8o30Mnroh6vWrx_TlyN0NOlhnHOvuo)

**Exclusions:** Copyrighted PlayStation disc dumps, extracted binary game payloads (`SLPM_866.51`, `FILE.ARC`, `3MIN.DAT`), and personal saves are strictly excluded from the repository, ZIP archive, and `Source-Library/`. Standalone patch payloads (`patch/hxh-mngi-esp-v1.0.14.xdelta`) contain only binary delta diffs.

## Subsystem folders

### `01-iso-and-archive/`
- `extract_iso.py` — Sector-stride `MODE2/2352` Form 1 ISO9660 extractor (`2,048` bytes/sector, sync/mode/Form-1 validation).
- `rebuild_iso.py` — Sector-stride `MODE2/2352` Form 1 ISO rebuilder with cross-sector directory size patching and `unecm.eccedc_generate` Form 1 EDC/ECC recalculation.
- `unecm.py` — ECM decoder and MODE2 Form 1 EDC/P-ECC/Q-ECC generator (GPL-2.0-or-later).
- `apply_file_arc_replacements.py` — Variable-length `FILE.ARC` member rebuilder and `0x800`-aligned directory shifter.
- `Validate-Source.ps1` — PowerShell SHA-1/MD5/CRC32/size verifier for the `SLPM-86651` source `.bin`.

### `02-codec-and-font/`
- `record_codec.py` — Lossless dual-mode codec supporting `103` mapped glyphs (`0x0000..0x00B7`, including `16` Spanish diacritics `ÁÉÍÓÚÜÑáéíóúüñ¿¡` + packed 2-char-per-word dialogue `< 0xFFDC`).
- `patch_spanish_font.py` — Dual-plane 2bpp Slot 2 Spanish bitmap font injector (`0` high-2bpp kanji bytes touched) + `0x033918` VWF width updater + comparison PNG renderer.
- `extract_font_width_table.py` — Proportional 256-slot advance-table extractor (`logical 0x033918` / `raw 0x03B368`).
- `GLYPH_MAP.tsv` — Verified `103`-entry glyph map (`0x0000..0x00B7`).
- `FONT_WIDTH_TABLE.tsv` — Updated `256`-entry VWF advance table matching patched `SLPM_866.51 + 0x033918`.

### `03-catalog-and-translation/`
- `extract_all_text.py` — Clean lossless extractor across `SLPM_866.51`, `FILE.ARC Slots 8/9/10`, and `85` Event Scripts (`Slots 882..978`), producing `translation_data/batches/batch_01..17.json` (`5,582` entries).
- `reinsert_all_text.py` — Hybrid slack-absorbing reinserter (`5,582 / 5,582` entries, `0` overflows, pre-`0xFFFE` padding ordering).
- `validate_batch.py` & `qa_translation.py` — Automated byte budget, VWF pixel ceiling, placeholder, `¿?`/`¡!`, and neutral LATAM dialect validators (`0` errors).
- `build_spanish_patch.py` — End-to-end font patcher, reinserter, `MODE2/2352` ISO builder, `xdelta3` patch generator, Form 1 EDC/ECC + binary re-decode verifier, and PNG preview renderer.
- `SPANISH_TRANSLATION_CATALOG.tsv` — Complete `5,582`-row bilingual translation catalog (`batch_01..17`).
- `inventory_text.py`, `export_text_catalog.py`, `validate_glyph_anchors.py`, `validate_translation_review.py`, `encode_translation_review.py`, and historical audit scripts + seed fixture TSVs.

### `04-tests-and-fixtures/`
- `test_pipeline.py` — Deterministic `unittest` suite (`9/9` tests passing: MODE2 extract/rebuild/ECC, 103-glyph codec + fail-closed checks, Slot 2 kanji-plane preservation, reinserter slack/padding order, validator rules, `FILE.ARC` shifts, width alignment, inventory merge).
- `roundtrip_fixture.py`, `record_replace_fixture.py`, `ENCODED_PREVIEW_REBUILD.tsv`, `REBUILD_TEST.tsv`.

### `05-docs-and-governance/` & `patch/`
- `patch/hxh-mngi-esp-v1.0.14.xdelta` & `patch/README_PATCH.md` — Standalone release patch (`214,341` B) and patching guide.
- `GLOSSARY.md` (`667` lines), `STATUS.md`, `STYLE.md`, `FONT_RESOURCE_REVIEW.md`, `ENCODING_NOTES.md`, `TRANSLATION_REVIEW.md`, `PORTFOLIO_ENTRY.md`, `HUNTER_X_HUNTER_SPANISH_TRANSLATION_DRIVE_MANIFEST.md`, `AGENT_CHECKPOINT_HXH.md`, `TRANSLATION_AUDIT_REPORT.md`, `LOCAL_REEXTRACTION_RUNBOOK.md`, `CONTEXT_REVIEW.md`, `ARCHIVE_REBUILD.md`, `ISO_REBUILD.md`, `EXTRACTION_CATALOG.md`, `SOURCE_README.md`, `DRIVE_UPLOAD_README.md`.
- `README.md` (`upstream/README.md`) & `LICENSE` (`upstream/LICENSE`) — Upstream English `hxh-mngi` v1.1 documentation and license.

Last updated: 2026-12-07
