# FILE.ARC rebuild path

`tools/apply_file_arc_replacements.py` applies a tab-separated manifest of encoded little-endian 16-bit word replacements to `FILE.ARC`, validates every old byte sequence, rebuilds the containing archive member, and shifts later members on `0x800` boundaries while updating all directory alias entries.

## Critical prerequisite: clean logical extraction

**Important (2026-12-06 audit finding):** Prior to the `extract_iso.py` fix, extracted `FILE.ARC` copies contained 304 bytes of raw CD-ROM EDC/ECC + sync headers interleaved every 2,048 bytes, corrupting the `0x1000`-byte archive directory at `0x800..0x92F` and shifting member offsets.

Always extract a clean logical `FILE.ARC` via [`LOCAL_REEXTRACTION_RUNBOOK.md`](LOCAL_REEXTRACTION_RUNBOOK.md) (`extract_iso.py`) before generating or applying any production replacement manifest. Never apply legacy raw-interleaved offsets (such as `0x00141022`..`0x04B55742`) to a clean logical `FILE.ARC`.

## Manifest format

```tsv
offset_hex	old_codes_hex	new_codes_hex
0x00144B26	0029 004A 0049 0040	0029 003C 003F 0044 0040
```

- Offsets are absolute offsets inside a cleanly extracted logical `FILE.ARC`.
- Code words are little-endian 16-bit hex words encoded via `tools/record_codec.py` (`encode_single_glyph` or `encode_packed_dialogue`).

## Safety guarantees

- Old bytes must match verbatim before any replacement is applied.
- Overlapping replacements are rejected.
- Target member must exist in the `FILE.ARC` directory; conflicting alias sizes are rejected.
- Later members shift on `0x800` boundaries only when growth exceeds available padding, updating every alias entry.
- Source files are never overwritten in place.

## Current fixture status

`fixtures/ENCODED_PREVIEW_REBUILD.tsv` (`Potter` → `Alfarero`, `None` → `Nadie`) and `fixtures/REBUILD_TEST.tsv` (`rock` → `roca`, `Speed` → `Prisa`) record verified ASCII-encodable Spanish code sequences replacing the superseded misdecoded fixtures (`BANDERA`/`CUEVA`/`TENER`/`CAVERNA`). They carry `legacy-raw-interleaved-reextract-required` provenance and must be regenerated against clean local logical offsets before rebuilding a playable disc. Variable-length `FILE.ARC` member shifting is unit-verified in `tests/test_pipeline.py`.

Last updated: 2026-12-06
