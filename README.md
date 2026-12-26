# Hunter × Hunter: Maboroshi no Greed Island — Spanish Translation (v1.0.15)

Patch-only neutral Latin American **Spanish translation (`v1.0.15`)** and full localization toolchain for *Hunter × Hunter: Maboroshi no Greed Island* (PlayStation NTSC-J, serial `SLPM-86651`), built on top of the [`hxh-mngi`](https://github.com/zerohash/hxh-mngi) v1.1 English baseline.

> [!IMPORTANT]
> **Clean-Room & Patch-Only Distribution:** This repository contains **only** the `xdelta3` binary patch, translation text batches, font/codec/ISO tools, unit tests, and documentation. Copyrighted disc images, extracted game binaries (`SLPM_866.51`, `FILE.ARC`, `3MIN.DAT`), and personal saves are strictly excluded. You must supply your own legally dumped Redump Japanese retail disc image (`SLPM-86651`).

## Highlights

- **100% Translated (`5,582 / 5,582` strings):** Neutral Latin American Spanish (`tú` / `usted` / `ustedes`; no `vosotros` or *voseo*) covering `SLPM_866.51`, `FILE.ARC` `Slots 8/9/10`, and `85` event scripts (`Slots 882..978`), including all `67` dungeons, `65` quest-title records (`64` unique English titles), `65` Nen skills, and `365` items/equipment.
- **Dual-Plane PS1 VWF Font Extension:** Injects `16` Spanish glyphs (`Á É Í Ó Ú Ü Ñ á é í ó ú ü ñ ¿ ¡`) into collision-free low-2bpp slots (`0x001A..0x00B7`) of `FILE.ARC` Slot 2 and updates the 256-slot advance table at `SLPM_866.51 + 0x033918` while leaving `0 / 100,352` high-2bpp kanji bytes altered (`103` total mapped glyphs).
- **Deterministic Verification (`10 / 10` unit tests passing):** Verified bit-identical `xdelta3 -d` round-trip reconstruction, `MODE2/2352` Form 1 EDC/ECC integrity across all `396 / 54,900` modified sectors, intact `FILE.ARC` (`866` members), direct binary re-decoding of all `5,582` records (`0` mismatches, `0` overflows, `0` unknown words), and `qa_translation.py` (`0` errors).

## Quick Start (Patching)

Download [`patch/hxh-mngi-esp-v1.0.15.xdelta`](patch/hxh-mngi-esp-v1.0.15.xdelta) (SHA-256 `eae1caf24b2b2b38f418f8569b64d102d7da60254c1ac2be9de65d839eef27e0`; or grab it from the [v1.0.15 Release](https://github.com/Tralalerotralala-png/hxh-mngi-spanish/releases/tag/v1.0.15)) and apply it to a clean Redump `SLPM-86651` single-track `.bin` (`129,124,800` bytes, SHA-256 `5cfd55a181fa9a453039487a244c8937f6c348b230c14d9b74eec5373195a87b`).

See [`patch/README_PATCH.md`](patch/README_PATCH.md) for full Spanish patching instructions, Delta Patcher steps, `.cue` sheet creation, and checksums.

```powershell
# PowerShell 5.1+ (with xdelta3.exe in PATH or current directory)
xdelta3 -d -s .\original.bin .\patch\hxh-mngi-esp-v1.0.15.xdelta .\hxh-mngi-esp-v1.0.15.bin
(Get-FileHash .\hxh-mngi-esp-v1.0.15.bin).Hash
# Expected SHA-256: 5f1f56d9baa0d39845439125ec9f347c2790eb61605d90c9f71b0fe1594dc883
```

## Repository Layout

- [`patch/`](patch/) — Standalone `hxh-mngi-esp-v1.0.15.xdelta` patch (`214,327` bytes) and patching guide (`README_PATCH.md`).
- [`translation_data/batches/`](translation_data/batches/) — Translated JSON batches (`batch_01`–`batch_17`, `5,582` entries).
- [`tools/`](tools/) — `MODE2/2352` extractor/rebuilder, Form 1 EDC/ECC generator, dual-mode codec, Slot 2 font patcher, reinserter, QA validators, and end-to-end patch builder.
- [`tests/`](tests/) — Deterministic `unittest` suite (`python -m unittest discover -s tests`).
- [`analysis/`](analysis/) — Glyph map (`GLYPH_MAP.tsv`), VWF widths (`FONT_WIDTH_TABLE.tsv`), and full bilingual catalog (`SPANISH_TRANSLATION_CATALOG.tsv`).
- [`docs/`](docs/) — Glossary (`GLOSSARY.md`), style guide (`STYLE.md`), status (`STATUS.md`), audit report, and technical notes.
- [`fixtures/`](fixtures/) & [`upstream/`](upstream/) — Fixture test helpers and upstream `hxh-mngi` v1.1 metadata/license.

## Running Tests

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests
```

The pinned dependency file is only for the optional preview and font QA tools;
the core extraction, patching, and verification helpers use the Python standard
library and the external tools documented in the patching guide.

## Documentation & Links

- [Project Index](00-INDEX.md)
- [Status & Release Metrics](docs/STATUS.md)
- [Spanish Glossary (667 lines)](docs/GLOSSARY.md) & [Style Guide](docs/STYLE.md)
- [Patching Guide (Español)](patch/README_PATCH.md)
- [Security Policy](SECURITY.md)
- [Google Drive Project Folder](https://drive.google.com/drive/folders/1dY8o30Mnroh6vWrx_TlyN0NOlhnHOvuo)

## Support

If you find these open-source tools and utilities helpful, voluntary support for general open-source development is always appreciated on [Ko-fi](https://ko-fi.com/jukenews). Donations are completely optional and never required to use, build, or contribute to this project.

- **[GoFundMe](https://gofund.me/267a0abd9)** — help me pay for my medical bills (optional and never required).

## Credits & License

- Upstream English v1.1 baseline: [`zerohash/hxh-mngi`](https://github.com/zerohash/hxh-mngi) (see [`upstream/README.md`](upstream/README.md) and [`upstream/LICENSE`](upstream/LICENSE)).
- Mode 2 Form 1 EDC/ECC generation in `tools/unecm.py` is derived from `unecm` (`GPL-2.0-or-later`).
- Project-original tooling is licensed under the MIT + NO CLAUDE License (`MITNC-1.0`); see [`LICENSE`](LICENSE) for the component boundaries.
