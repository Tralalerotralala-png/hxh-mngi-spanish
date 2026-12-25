# Translation review & full release summary

`analysis/TRANSLATION_REVIEW.tsv` and `analysis/TRANSLATION_ENCODED_PREVIEW.tsv` document the **11 audited seed records** fixed during the encoding audit, while **`analysis/SPANISH_TRANSLATION_CATALOG.tsv`** (`5,582` rows) and **`translation_data/batches/batch_01..batch_17.json`** contain the complete, shipped Spanish translation (`v1.0.15`).

## Audited seed decisions (reconciled with the shipped Spanish translation)

| Legacy offset | Actual decoded token | Decoded game context | Shipped Spanish v1.0 form | Final status |
| --- | --- | --- | --- | --- |
| `0x00141022` | `jewelry` | `"bronze / horns for / jewelry."` | `joyería` | **Shipped** (`í` via `0x0036`) |
| `0x0014104E` | `Gather` | `"Thorn Violet / Gather one thorn / violet for meds."` | `Reúne` | **Shipped** (`ú` via `0x0057`) |
| `0x001410FA` | `Survey` | `"Floor Survey / Count the floors / of Haido Oasis."` | `Inspección` / `Contar pisos` | **Shipped** (`ó` via `0x0037`) |
| `0x0014114A` | `Potter` | `"Potter's Clay / Gather the clay / in Hinoto Cave."` | `Arcilla fina` (quest title `Alfarero`) | **Shipped** |
| `0x001411DA` | `rock` | `"Flame Rock / Gather 5 flame / rocks to melt / iron."` | `roca` | **Shipped** |
| `0x001412B2` | `Speed` | `"Speed Rat / Hunt 2 speed / rats to eat."` | `Velocidad` / `veloz` | **Shipped** |
| `0x001412D4` | `speed` | `"Hunt 2 speed / rats to eat."` | `velocidad` / `veloz` | **Shipped** |
| `0x00143E68` | `Worm` | `"Rock Worm / Gather 5 rock / worms for meds."` | `Gusano` | **Shipped** |
| `0x00144AC8` | `Treek` | `"Neon's Task / Gather: ... Treek branch ..."` | `Treek` | **Shipped** (preserved) |
| `0x00144B26` | `None` | `"None can join / you yet."` | `Nadie` | **Shipped** |
| `0x04B55742` | `gone` | `"gone."` | `ido` | **Shipped** |

## Final QA & binary re-decode verification (`5,582 / 5,582` records)

- `tools/validate_batch.py` & `tools/qa_translation.py` across `batch_01..batch_17`: **`5,582 / 5,582` translated, `Errors: 0, Warnings: 1`** (the sole warning is benign `S9_R2_0002: '<PLAYER> Jenny'`).
- `tools/build_spanish_patch.py --verify`: re-decoded all `5,582 / 5,582` Spanish entries directly from `xdelta3`-reconstructed `roundtrip.bin` (`SLPM_866.51` + `FILE.ARC` Slots `8, 9, 10, 882..978`) with **`0` mismatches** and **`0` unknown words**.
- Note: `analysis/TRANSLATION_REVIEW.tsv` and `TRANSLATION_ENCODED_PREVIEW.tsv` remain preserved as regression fixtures for `tests/test_pipeline.py` (`test_review_validator_and_fail_closed_encoder`), while production Spanish encoding across the full game is governed by `translation_data/batches/`, `tools/reinsert_all_text.py`, and `analysis/SPANISH_TRANSLATION_CATALOG.tsv`.

Last updated: 2026-12-25
