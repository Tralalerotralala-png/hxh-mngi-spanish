# Local Re-Extraction & Verification Runbook

> **Historical procedure (2026-12-06).** This runbook records the original clean re-extraction and font-scan steps. The current release is v1.0.15 with `5,582` translated strings and `10/10` unit tests in `tests/test_pipeline.py`. Apply `patch/hxh-mngi-esp-v1.0.15.xdelta` for the shipped patch. The `6/6` test count and “next reverse-engineering step” below are preserved as historical findings from this procedure.

Run these steps in your local workspace where the owner-supplied `SLPM-86651` `.bin` image and English baseline `.bin` reside. Do not commit or upload disc images or extracted game binaries.

> **PowerShell 5.1 safety note:** Every PowerShell command below is single-line (`<200` chars) with a `Test-Path` guard; never paste multi-line `@' ... '@` here-strings into PowerShell 5.1.

---

## 1. Validate source image (`SLPM-86651`)

Verify exact Redump/upstream checksums (`129,124,800` bytes, CRC32 `AA4F8A5E`, SHA-1 `af7f343cb4b2f3f5055cef78a5238d490c63c7da`):

**PowerShell (single-line):**
```powershell
if (-not (Test-Path 'tools\Validate-Source.ps1')) { throw 'Missing Validate-Source.ps1' }; .\tools\Validate-Source.ps1 'source\original.bin'
```

**macOS / Linux bash:**
```sh
sha1sum source/original.bin
```

---

## 2. Extract clean logical files (fixed MODE2/2352 sector stride)

Extract both the Japanese source and English baseline discs using the fixed `tools/extract_iso.py` (2,048 bytes/sector, zero EDC/ECC or sync header leakage):

**PowerShell:**
```powershell
if (-not (Test-Path 'source\english-baseline.bin')) { throw 'Missing english-baseline.bin' }; python tools\extract_iso.py source\english-baseline.bin extracted\english-baseline
```
```powershell
if (-not (Test-Path 'source\original.bin')) { throw 'Missing original.bin' }; python tools\extract_iso.py source\original.bin extracted\original
```

**macOS / Linux bash:**
```sh
python3 tools/extract_iso.py source/english-baseline.bin extracted/english-baseline
python3 tools/extract_iso.py source/original.bin extracted/original
```

---

## 3. Extract aligned proportional font width table (`0x033918`)

Verify the 256-byte proportional advance table at logical offset `0x033918` inside clean `SLPM_866.51`:

**PowerShell:**
```powershell
if (-not (Test-Path 'extracted\english-baseline\SLPM_866.51')) { throw 'Missing SLPM_866.51' }; python tools\extract_font_width_table.py --input extracted\english-baseline\SLPM_866.51
```

**macOS / Linux bash:**
```sh
python3 tools/extract_font_width_table.py --input extracted/english-baseline/SLPM_866.51
```

Expected: `256 width entries -> analysis/FONT_WIDTH_TABLE.tsv (offset 0x033918)`, `0x00=6`, `0x24(I)=5`, `0x47(l)=4`, `0xFC..0xFF=16`.

---

## 4. Regenerate clean logical inventories and full catalog

Run `inventory_text.py` (with `--merge-gap 16`) and `export_text_catalog.py` (`--offset-space logical`) against the clean logical files:

**PowerShell:**
```powershell
if (-not (Test-Path 'extracted\english-baseline\FILE.ARC')) { throw 'Missing FILE.ARC' }; python tools\inventory_text.py --original extracted\original\FILE.ARC --baseline extracted\english-baseline\FILE.ARC --output analysis\FILE_ARC_FULL_INVENTORY.tsv --label FILE.ARC-logical
```
```powershell
if (-not (Test-Path 'analysis\FILE_ARC_FULL_INVENTORY.tsv')) { throw 'Missing inventory' }; python tools\export_text_catalog.py --input analysis\FILE_ARC_FULL_INVENTORY.tsv --output analysis\TEXT_CATALOG_FULL.tsv --offset-space logical
```

Also verify the real anchors in clean `FILE.ARC` and capture their exact logical offsets:

**PowerShell / bash:**
```sh
python3 tools/validate_glyph_anchors.py --archive extracted/english-baseline/FILE.ARC
```

---

## 5. Verify MODE2/2352 Form 1 ISO rebuild round-trip

Confirm that rebuilding the unchanged clean files reproduces the English baseline SHA-256 byte-for-byte:

**PowerShell:**
```powershell
if (-not (Test-Path 'extracted\english-baseline')) { throw 'Missing extracted dir' }; python tools\rebuild_iso.py --source source\english-baseline.bin --output fixtures\english-baseline-rebuilt.bin --files-dir extracted\english-baseline
```

Compare hashes (`Get-FileHash` or `sha256sum`) — they must match identically (`0` modified sectors).

---

## 6. Run automated test suite & locate font bitmap

Run the unit test suite (`6/6` must pass):
```sh
python3 -m unittest discover -s tests -v
```

**Next reverse-engineering step (font bitmap scan):** Once clean `SLPM_866.51` and `FILE.ARC` are extracted, diff `extracted/original/SLPM_866.51` vs `extracted/english-baseline/SLPM_866.51` around `0x033918` and scan changed `FILE.ARC` members for PS1 TIM (`10 00 00 00`) headers or 4bpp planar glyph tiles (`16×16` pixels) to locate where `0x56..0xFF` glyphs live for Spanish `Á É Í Ó Ú Ü Ñ á é í ó ú ü ñ ¿ ¡` injection.

Last updated: 2026-12-06
