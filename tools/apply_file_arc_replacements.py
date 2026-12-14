#!/usr/bin/env python3
"""Apply validated encoded replacements and rebuild a FILE.ARC member.

The archive is a table of little-endian (offset, size) pairs in the first
0x1000 bytes. Replacements are expressed in absolute FILE.ARC offsets so a
translation manifest remains auditable. Variable-length replacements are
supported inside one member; if the member outgrows the gap before the next
member, later member offsets are shifted on 0x800-byte boundaries and their
directory entries are updated.
"""
from __future__ import annotations

import argparse
import csv
import struct
from dataclasses import dataclass
from pathlib import Path


TABLE_LIMIT = 0x1000
ALIGNMENT = 0x800
DEFAULT_MEMBER = 0x141000


def parse_offset(value: str) -> int:
    try:
        offset = int(value, 0)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid member offset: {value!r}") from exc
    if offset < TABLE_LIMIT or offset % ALIGNMENT:
        raise argparse.ArgumentTypeError(
            f"member offset must be an aligned value at or above 0x{TABLE_LIMIT:X}"
        )
    return offset


@dataclass(frozen=True)
class Entry:
    table_offset: int
    start: int
    size: int


def align_up(value: int, alignment: int = ALIGNMENT) -> int:
    return (value + alignment - 1) & ~(alignment - 1)


def parse_entries(blob: bytes) -> list[Entry]:
    entries: list[Entry] = []
    for table_offset in range(0, TABLE_LIMIT, 8):
        start, size = struct.unpack_from("<II", blob, table_offset)
        if not start or not size:
            continue
        if start < TABLE_LIMIT or start + size > len(blob):
            continue
        if start % ALIGNMENT:
            continue
        entries.append(Entry(table_offset, start, size))
    if not entries:
        raise ValueError("no FILE.ARC directory entries found")
    sizes_by_start: dict[int, set[int]] = {}
    for entry in entries:
        sizes_by_start.setdefault(entry.start, set()).add(entry.size)
    inconsistent = {start: sizes for start, sizes in sizes_by_start.items()
                    if len(sizes) != 1}
    if inconsistent:
        raise ValueError(f"directory aliases disagree on sizes: {inconsistent}")
    return entries


def encode_words(field: str) -> bytes:
    values = [int(value, 16) for value in field.split() if value]
    return b"".join(struct.pack("<H", value) for value in values)


def read_replacements(path: Path) -> list[tuple[int, bytes, bytes]]:
    replacements: list[tuple[int, bytes, bytes]] = []
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            offset = int(row["offset_hex"], 0)
            old_bytes = encode_words(row["old_codes_hex"])
            new_bytes = encode_words(row["new_codes_hex"])
            if not old_bytes or not new_bytes:
                raise ValueError(f"empty replacement at {row['offset_hex']}")
            replacements.append((offset, old_bytes, new_bytes))
    if not replacements:
        raise ValueError("replacement manifest is empty")
    return replacements


def apply_member_replacements(
    member: bytes,
    member_start: int,
    replacements: list[tuple[int, bytes, bytes]],
) -> bytes:
    updated = bytearray(member)
    occupied: list[tuple[int, int]] = []
    for absolute, old_bytes, new_bytes in sorted(replacements, reverse=True):
        relative = absolute - member_start
        if relative < 0 or relative + len(old_bytes) > len(updated):
            raise ValueError(f"replacement outside target member: 0x{absolute:X}")
        if bytes(updated[relative:relative + len(old_bytes)]) != old_bytes:
            raise ValueError(f"old bytes do not match at 0x{absolute:X}")
        for start, end in occupied:
            if relative < end and relative + len(old_bytes) > start:
                raise ValueError(f"overlapping replacement at 0x{absolute:X}")
        occupied.append((relative, relative + len(old_bytes)))
        updated[relative:relative + len(old_bytes)] = new_bytes
    return bytes(updated)


def rebuild_member(blob: bytes, entries: list[Entry], target_start: int,
                   new_member: bytes) -> tuple[bytes, int, int]:
    starts = sorted({entry.start for entry in entries})
    if target_start not in starts:
        raise ValueError(f"target member 0x{target_start:X} is not in the directory")
    target_index = starts.index(target_start)
    old_size = next(entry.size for entry in entries if entry.start == target_start)
    old_end = target_start + old_size
    next_start = starts[target_index + 1] if target_index + 1 < len(starts) else len(blob)
    if old_end > next_start:
        raise ValueError("target member overlaps the next directory member")

    capacity = next_start - target_start
    if len(new_member) <= capacity:
        replacement_region = new_member + bytes(capacity - len(new_member))
        result = blob[:target_start] + replacement_region + blob[next_start:]
        delta = 0
    else:
        shifted_next = align_up(target_start + len(new_member))
        padding = shifted_next - (target_start + len(new_member))
        result = blob[:target_start] + new_member + bytes(padding) + blob[next_start:]
        delta = shifted_next - next_start

    updated = bytearray(result)
    for entry in entries:
        if entry.start == target_start:
            new_start, new_size = target_start, len(new_member)
        elif delta and entry.start >= next_start:
            new_start, new_size = entry.start + delta, entry.size
        else:
            new_start, new_size = entry.start, entry.size
        struct.pack_into("<II", updated, entry.table_offset, new_start, new_size)
    return bytes(updated), delta, old_size


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--member-offset", type=parse_offset,
                    default=DEFAULT_MEMBER)
    args = ap.parse_args()

    if not args.input.is_file():
        ap.error(f"input file not found: {args.input}")
    if not args.manifest.is_file():
        ap.error(f"replacement manifest not found: {args.manifest}")
    if args.output.resolve() == args.input.resolve():
        ap.error("output must be different from input")

    try:
        blob = args.input.read_bytes()
        entries = parse_entries(blob)
        target_size = next((entry.size for entry in entries
                            if entry.start == args.member_offset), None)
        if target_size is None:
            raise ValueError(f"target member 0x{args.member_offset:X} not found")
        replacements = read_replacements(args.manifest)
        member_end = args.member_offset + target_size
        member = blob[args.member_offset:member_end]
        new_member = apply_member_replacements(member, args.member_offset, replacements)
        rebuilt, delta, old_size = rebuild_member(blob, entries, args.member_offset, new_member)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(rebuilt)
    except (OSError, ValueError, struct.error) as exc:
        ap.error(str(exc))
    print(f"applied replacements: {len(replacements)}")
    print(f"target member: 0x{args.member_offset:X}")
    print(f"member size: {old_size} -> {len(new_member)} bytes")
    print(f"later-member shift: {delta} bytes")
    print(f"output: {args.output}")


if __name__ == "__main__":
    main()
