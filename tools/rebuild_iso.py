#!/usr/bin/env python3
"""Rebuild root files in a raw MODE2/2352 ISO with sector-stride writes and EDC/ECC.

Reads and writes 2048 user-data bytes per 2352-byte MODE2 Form 1 sector,
preserving 24-byte sector sync/MSF/subheader bytes, updating ISO9660 directory
sizes across sector boundaries, and regenerating Form 1 EDC/ECC on every
modified sector.
"""
from __future__ import annotations

import argparse
import shutil
import struct
from pathlib import Path

try:
    from .extract_iso import confined_child_path
    from .unecm import eccedc_generate
except ImportError:
    from extract_iso import confined_child_path
    from unecm import eccedc_generate


SECTOR_SIZE = 2352
DATA_OFFSET = 24
DATA_SIZE = 2048
SYNC_PATTERN = b"\x00" + (b"\xff" * 10) + b"\x00"


def u32le(data: bytes) -> int:
    return int.from_bytes(data[:4], "little")


def validate_mode2_form1_sector(sector: bytes | bytearray, lba: int) -> None:
    if len(sector) != SECTOR_SIZE:
        raise ValueError(f"Unexpected EOF reading sector {lba} (got {len(sector)} bytes)")
    if sector[:12] != SYNC_PATTERN:
        raise ValueError(f"Invalid CD-ROM sync header at LBA {lba}")
    if sector[15] != 2:
        raise ValueError(f"Unsupported CD-ROM mode {sector[15]} at LBA {lba} (expected MODE2)")
    if sector[18] & 0x20:
        raise ValueError(f"Unsupported MODE2 Form 2 sector at LBA {lba} (expected Form 1)")


def read_sector_data(image, lba: int, count: int = 1) -> bytes:
    chunks: list[bytes] = []
    image.seek(lba * SECTOR_SIZE)
    for offset_idx in range(count):
        sector = image.read(SECTOR_SIZE)
        validate_mode2_form1_sector(sector, lba + offset_idx)
        chunks.append(sector[DATA_OFFSET : DATA_OFFSET + DATA_SIZE])
    return b"".join(chunks)


def directory_entries(image):
    pvd = read_sector_data(image, 16)
    if pvd[1:6] != b"CD001":
        raise ValueError("ISO9660 primary volume descriptor not found")
    root = pvd[156:]
    root_lba = u32le(root[2:6])
    root_size = u32le(root[10:14])
    root_data = read_sector_data(image, root_lba, (root_size + DATA_SIZE - 1) // DATA_SIZE)
    pos = 0
    while pos < root_size:
        length = root_data[pos]
        if length == 0:
            pos = ((pos // DATA_SIZE) + 1) * DATA_SIZE
            continue
        record = root_data[pos : pos + length]
        name_length = record[32]
        name = record[33 : 33 + name_length].decode("ascii", "replace")
        yield {
            "name": name,
            "short_name": name.split(";", 1)[0],
            "lba": u32le(record[2:6]),
            "size": u32le(record[10:14]),
            "flags": record[25],
            "dir_lba": root_lba + (pos // DATA_SIZE),
            "dir_sector_pos": pos % DATA_SIZE,
        }
        pos += length


def patch_record_size(image, dir_lba: int, dir_sector_pos: int, size: int) -> None:
    sector_offset = dir_lba * SECTOR_SIZE
    image.seek(sector_offset)
    sector = bytearray(image.read(SECTOR_SIZE))
    validate_mode2_form1_sector(sector, dir_lba)
    encoded_le = struct.pack("<I", size)
    encoded_be = struct.pack(">I", size)
    data_pos = DATA_OFFSET + dir_sector_pos + 10
    sector[data_pos : data_pos + 8] = encoded_le + encoded_be
    eccedc_generate(sector, 2)
    image.seek(sector_offset)
    image.write(sector)


def write_file_sectors(target, start_lba: int, allocated_sectors: int, data: bytes) -> int:
    padded = data + bytes(allocated_sectors * DATA_SIZE - len(data))
    modified_sectors = 0
    for sector_idx in range(allocated_sectors):
        lba = start_lba + sector_idx
        sector_offset = lba * SECTOR_SIZE
        target.seek(sector_offset)
        sector = bytearray(target.read(SECTOR_SIZE))
        validate_mode2_form1_sector(sector, lba)
        chunk = padded[sector_idx * DATA_SIZE : (sector_idx + 1) * DATA_SIZE]
        if sector[DATA_OFFSET : DATA_OFFSET + DATA_SIZE] == chunk:
            continue
        sector[DATA_OFFSET : DATA_OFFSET + DATA_SIZE] = chunk
        eccedc_generate(sector, 2)
        target.seek(sector_offset)
        target.write(sector)
        modified_sectors += 1
    return modified_sectors


def rebuild(source: Path, output: Path, files_dir: Path) -> None:
    if source.resolve() == output.resolve():
        raise ValueError("output must be different from source")
    shutil.copyfile(source, output)
    with source.open("rb") as source_image, output.open("r+b") as target:
        entries = list(directory_entries(source_image))
        rebuilt = 0
        modified_sectors_total = 0
        for entry in entries:
            if entry["flags"] & 2 or entry["short_name"] in ("", "\x00", "\x01"):
                continue
            replacement = confined_child_path(files_dir, entry["short_name"])
            if not replacement.is_file():
                continue
            data = replacement.read_bytes()
            old_size = entry["size"]
            old_sectors = (old_size + DATA_SIZE - 1) // DATA_SIZE
            new_sectors = (len(data) + DATA_SIZE - 1) // DATA_SIZE
            if new_sectors > old_sectors:
                raise ValueError(
                    f"{entry['short_name']} grows from {old_size} to {len(data)} bytes "
                    f"({new_sectors} > {old_sectors} sectors) and exceeds its allocated sectors"
                )
            modified_sectors_total += write_file_sectors(
                target, entry["lba"], old_sectors, data
            )
            if len(data) != old_size:
                patch_record_size(
                    target, entry["dir_lba"], entry["dir_sector_pos"], len(data)
                )
            rebuilt += 1
        target.flush()
    print(f"rebuilt root files: {rebuilt} (modified sectors: {modified_sectors_total})")
    print(f"output: {output}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--files-dir", type=Path, required=True)
    args = ap.parse_args()
    rebuild(args.source, args.output, args.files_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
