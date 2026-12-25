# Spanish translation — Drive upload manifest

Shareable documentation, analysis, and source package for *Hunter × Hunter: Maboroshi no Greed Island* (`SLPM-86651`, neutral Latin American Spanish).

See [`HUNTER_X_HUNTER_SPANISH_TRANSLATION_DRIVE_MANIFEST.md`](HUNTER_X_HUNTER_SPANISH_TRANSLATION_DRIVE_MANIFEST.md) for the current Drive deliverable inventory and the historical v1.0 `Source-Library/` snapshot.

## Historical snapshot (2026-12-06)

The figures below record the pre-release Drive package from 2026-12-06. They are not the current release metrics. Current production state is v1.0.15 with `5,582` strings and `10/10` tests; see [`STATUS.md`](STATUS.md) and [`../patch/README_PATCH.md`](../patch/README_PATCH.md).

- **Automated tests (`tests/test_pipeline.py`):** `6/6` passing at that snapshot (MODE2/2352 extract + Form 1 EDC/ECC rebuild, dual-mode codec, aligned `0x033918` font table, `FILE.ARC` member shifts, fail-closed duplicate detection, inventory gap merging).
- **Glyph map (`analysis/GLYPH_MAP.tsv`):** `80` verified single-16bit glyph/symbol entries (`0x0000..0x00AF`, zero duplicate aliases).
- **Font advance table (`analysis/FONT_WIDTH_TABLE.tsv`):** `256` aligned slots (`0x033918` logical / `0x03B368` raw); `0x56..0xFF` are 16 px full-width slots lacking Spanish accents.
- **Catalogs (`legacy-raw-interleaved-reextract-required`):**
  - `TEXT_CATALOG.tsv` (`2,179` rows): `1,434` ready, `626` needs-glyph-resolution, `65` sector-splice-corrupted, `54` nontext-or-control-only.
  - `TEXT_CATALOG_FULL.tsv` (`7,707` rows): `6,193` ready, `212` needs-glyph-resolution, `1,302` nontext-or-control-only.
- **Review seed (`TRANSLATION_REVIEW.tsv`):** `11` audited rows (`11/11` offline-decode validated; `1` preserve, `3` reextract-and-accent-gated, `7` reextract-gated-ascii-encodable).
- **Glossary (`docs/GLOSSARY.md`):** `315` active entries (`+8` avoid-list rules, `+10` out-of-scope later-manga reference entries), 0 duplicates, 0 malformed tables, 0 fixed-width overflows.

Last updated: 2026-12-06
