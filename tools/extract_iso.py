#!/usr/bin/env python3
"""Extract files from a raw single-track MODE2/2352 PlayStation image.

Reads 2048-byte user-data payloads sector-by-sector (offset +24 inside each
2352-byte MODE2 Form 1 sector) rather than streaming linearly across raw
EDC/ECC and sync/subheader bytes.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


SECTOR_SIZE = 2352
DATA_OFFSET = 24
DATA_SIZE = 2048
SYNC_PATTERN = b"\x00" + (b"\xff" * 10) + b"\x00"
# Conservative ISO9660-style root filename: letters, digits, dot, underscore, hyphen.
# Rejects empty names, ".", "..", separators, and any other punctuation.
_SAFE_ISO_FILENAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def validate_iso_filename(name: str) -> str:
    """Return `name` if it is a single safe path component; otherwise fail closed."""
    if not isinstance(name, str) or not name or name in {".", ".."}:
        raise ValueError(f"Unsafe ISO filename: {name!r}")
    if "/" in name or "\\" in name or "\x00" in name or ".." in name:
        raise ValueError(f"Unsafe ISO filename: {name!r}")
    if Path(name).is_absolute() or not _SAFE_ISO_FILENAME.fullmatch(name):
        raise ValueError(f"Unsafe ISO filename: {name!r}")
    return name


def confined_child_path(root: Path, name: str) -> Path:
    """Join `name` under `root` and require the resolved path to stay inside `root`."""
    safe_name = validate_iso_filename(name)
    root_resolved = root.resolve()
    resolved = (root_resolved / safe_name).resolve()
    try:
        resolved.relative_to(root_resolved)
    except ValueError as exc:
        raise ValueError(
            f"Resolved path {resolved} escapes directory {root_resolved}"
        ) from exc
    if resolved == root_resolved:
        raise ValueError(f"Resolved path {resolved} is not a file inside {root_resolved}")
    return resolved


def u32le(data: bytes) -> int:
    return int.from_bytes(data[:4], "little")


def validate_mode2_form1_sector(sector: bytes, lba: int) -> None:
    if len(sector) != SECTOR_SIZE:
        raise ValueError(f"Unexpected EOF reading sector {lba} (got {len(sector)} bytes)")
    if sector[:12] != SYNC_PATTERN:
        raise ValueError(f"Invalid CD-ROM sync header at LBA {lba}")
    if sector[15] != 2:
        raise ValueError(f"Unsupported CD-ROM mode {sector[15]} at LBA {lba} (expected MODE2)")
    if sector[18] & 0x20:
        raise ValueError(f"Unsupported MODE2 Form 2 sector at LBA {lba} (expected Form 1)")


def read_sector_data(image, lba: int, count: int = 1) -> bytes:
    """Read `count` sectors starting at `lba`, extracting 2048 user bytes per sector."""
    chunks: list[bytes] = []
    image.seek(lba * SECTOR_SIZE)
    for offset_idx in range(count):
        sector = image.read(SECTOR_SIZE)
        validate_mode2_form1_sector(sector, lba + offset_idx)
        chunks.append(sector[DATA_OFFSET : DATA_OFFSET + DATA_SIZE])
    return b"".join(chunks)


def directory_entries(data: bytes):
    pos = 0
    while pos < len(data):
        length = data[pos]
        if length == 0:
            pos = ((pos // DATA_SIZE) + 1) * DATA_SIZE
            continue
        record = data[pos : pos + length]
        name_length = record[32]
        name = record[33 : 33 + name_length].decode("ascii", "replace")
        yield {
            "name": name,
            "lba": u32le(record[2:6]),
            "size": u32le(record[10:14]),
            "flags": record[25],
        }
        pos += length


def list_root(image):
    pvd = read_sector_data(image, 16)
    if pvd[1:6] != b"CD001":
        raise ValueError("ISO9660 primary volume descriptor not found")
    root = pvd[156:]
    root_lba = u32le(root[2:6])
    root_size = u32le(root[10:14])
    return list(directory_entries(read_sector_data(image, root_lba, (root_size + DATA_SIZE - 1) // DATA_SIZE)))


def extract(image_path: Path, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    with image_path.open("rb") as image:
        entries = list_root(image)
        for entry in entries:
            name = entry["name"].split(";", 1)[0]
            if name in ("", "\x00", "\x01") or entry["flags"] & 2:
                continue
            destination = confined_child_path(output_dir, name)
            remaining = entry["size"]
            sector_count = (remaining + DATA_SIZE - 1) // DATA_SIZE
            image.seek(entry["lba"] * SECTOR_SIZE)
            with destination.open("wb") as out:
                for sector_idx in range(sector_count):
                    sector = image.read(SECTOR_SIZE)
                    validate_mode2_form1_sector(sector, entry["lba"] + sector_idx)
                    to_write = min(DATA_SIZE, remaining)
                    out.write(sector[DATA_OFFSET : DATA_OFFSET + to_write])
                    remaining -= to_write
            print(f"{name}: LBA {entry['lba']}, {entry['size']:,} bytes -> {destination}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    extract(args.image, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
