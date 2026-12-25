# hxh_text — Blood rewrite evaluation (hxh-mngi-spanish)

Blood v0.0.23 pass. The toolchain is Python (binary codecs, ISO EDC/ECC, glyph tables, xdelta);
only a pure text-validation helper was worth moving.

## Rewritten in Blood

`tools/validate_batch.py` → `check_balanced_spanish_punct(text)` and the short-exclamation
exemption (`"!"`, `"?!"`, `"!?"`):

| Python | Blood (`blood/hxh_text`, namespace `hxh_text`) |
|---|---|
| `check_balanced_spanish_punct(text)` | `check_spanish_punct(text) -> Vec<str>` (identical English messages) |
| `not errs` | `balanced(text) -> bool` |
| — | `main` CLI: `hxh_text check <text>` → `OK` or one error per line |

7 Blood tests mirror the validator's rules (missing `¿`, unclosed `¿`, missing `¡`,
unclosed `¡`, short-exclamation exemption, valid text).

```sh
blood check
blood lint
blood test --engine vm
blood build --release --emit ir -o ir-out
```

## Not worth rewriting in Blood

- **MODE2/2352 extractor/rebuilder, Form-1 EDC/ECC, xdelta patch builder, ECM decoder** —
  byte-level file I/O and CRC math already covered by `tests/test_pipeline.py` (10/10 pass).
- **Dual-mode text codec, VWF width table, font patcher, reinserter** — reads
  `FILE.ARC`/font binaries and `analysis/FONT_WIDTH_TABLE.tsv`; Python + Pillow previews are
  the working toolchain and `validate_batch.py` depends on `reinsert_all_text` for byte
  budgets.
- **Batch JSON validation, TSV catalog export, DeepL comparison** — JSON/CSV I/O and regex
  dialect rules; Blood has no regex in std.
- **PowerShell validator (`Validate-Source.ps1`)** — Windows-specific source hygiene.

## Verification (2026-12-25, node G, Blood v0.0.23)

- `blood check` → `ok: check`
- `blood lint` → `ok: 0 lint findings`
- `blood test --engine vm` → `7 passed, 0 failed`
- `blood build --release --emit ir -o ir-out` → `emit-ir: 33 shards`
- `blood build --release` → native link fails on this machine (missing `msvcrt.lib`, `vcruntime.lib`, `legacy_stdio_definitions.lib`; VS 18 has LLVM but no MSVC C++ toolset libraries).
