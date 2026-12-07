# Disc rebuild path

`tools/extract_iso.py` and `tools/rebuild_iso.py` operate on raw single-track `MODE2/2352` PlayStation images (`SLPM-86651`) using **sector-stride I/O** (`2,048` user-data bytes per `2,352`-byte MODE2 Form 1 sector).

## 2026-12-06 sector-stride & EDC/ECC fix

- **Previous bug:** Both scripts previously read/wrote linearly from `lba * 2352 + 24`, leaking 304 bytes of CD-ROM EDC/ECC and sync/subheader headers every 2,048 bytes on extraction and corrupting headers/ECC on any modified rebuild.
- **Current contract:**
  - Validates CD-ROM sync (`00 FF*10 00`), `MODE2` (`byte[15] == 2`), and Form 1 (`(byte[18] & 0x20) == 0`) on every sector read or written.
  - Preserves each sector's 24-byte sync/MSF/subheader bytes untouched.
  - Updates ISO9660 root directory little- and big-endian file size fields at the exact sector LBA and intra-sector offset, regenerating Form 1 EDC and P/Q ECC on the directory sector.
  - Leaves unchanged file sectors byte-for-byte identical, and regenerates Form 1 EDC + P/Q ECC via `unecm.eccedc_generate(sector, 2)` on every modified payload sector.
  - Rejects any file whose sector count exceeds its original allocation (`new_sectors > old_sectors`).

## Usage (see [`LOCAL_REEXTRACTION_RUNBOOK.md`](LOCAL_REEXTRACTION_RUNBOOK.md))

```sh
python3 tools/extract_iso.py source/english-baseline.bin extracted/english-baseline
python3 tools/rebuild_iso.py \
  --source source/english-baseline.bin \
  --output fixtures/english-baseline-rebuilt.bin \
  --files-dir extracted/english-baseline
```

Verified in `tests/test_pipeline.py` against a synthesized multi-sector MODE2/2352 image (byte-identical unchanged rebuild, sector-boundary modification + growth within final sector padding, Form 1 EDC/ECC verification, overflow rejection). Emulator boot/rendering QA remains required on real local hardware/DuckStation.

Last updated: 2026-12-06
