#!/usr/bin/env python3
"""Extract the embedded English-patch 256-byte glyph advance table.

Audit finding (2026-12-06):
Previously, this tool read from raw-extracted offset 0x03B36C and misidentified
`06 10 10 0C` at 0x03B368 as a MIPS `jal` hook (`0x0C101006` -> `0x80404018`,
outside PS1 2 MiB RAM). In reality, `06 10 10 0C` is `table[0x00..0x03]`
(space=6, slot 0x01=16, slot 0x02=16, '?'=12), and reading from +4 shifted all
256 widths by -4 slots while swallowing 4 trailing `00 00 00 00` bytes into
slots 0xFC..0xFF.

On a cleanly extracted logical SLPM_866.51 (2048 bytes/sector), raw offset
0x03B368 (sector 103, byte 280) maps to logical offset `0x033918`
(`103 * 2048 + 280`), followed by a 4-byte zero sentinel at `0x033A18`.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "extracted" / "english-baseline" / "SLPM_866.51"
DEFAULT_MAP = ROOT / "analysis" / "GLYPH_MAP.tsv"
DEFAULT_OUTPUT = ROOT / "analysis" / "FONT_WIDTH_TABLE.tsv"
LOGICAL_TABLE_OFFSET = 0x033918
LEGACY_RAW_TABLE_OFFSET = 0x03B368
TABLE_LENGTH = 0x100
EXPECTED_HEADER = bytes.fromhex("06 10 10 0C")
EXPECTED_TRAILER = b"\x00\x00\x00\x00"


def load_map(path: Path) -> dict[int, tuple[str, str]]:
    result: dict[int, tuple[str, str]] = {}
    if not path.is_file():
        return result
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            status = row["status"].strip()
            if status.startswith("working") or status in {"symbol", "spanish-patched"}:
                result[int(row["source_code"], 16)] = (row["candidate_character"], status)
    return result


def build_rows(
    table: bytes,
    glyph_map: dict[int, tuple[str, str]],
    evidence: str,
) -> list[dict[str, str]]:
    if len(table) != TABLE_LENGTH:
        raise ValueError(f"Expected {TABLE_LENGTH} width bytes, got {len(table)}")
    if table[:4] != EXPECTED_HEADER:
        raise ValueError(
            f"Unexpected width-table header bytes: {table[:4].hex(' ')} "
            f"(expected {EXPECTED_HEADER.hex(' ')})"
        )
    if max(table) > 0x10:
        raise ValueError("Width table contains a value larger than 0x10")

    rows: list[dict[str, str]] = []
    for code, width in enumerate(table):
        mapped = glyph_map.get(code)
        if mapped is not None:
            glyph, status = mapped
        elif code >= 0x56:
            glyph, status = "", "fullwidth-16px-japanese-or-symbol"
        else:
            glyph, status = "", "unresolved"
        rows.append(
            {
                "source_code": f"{code:02X}",
                "advance_hex": f"{width:02X}",
                "advance_decimal": str(width),
                "mapped_glyph": glyph,
                "mapping_status": status,
                "evidence": evidence,
            }
        )
    return rows


def extract_from_executable(
    exe_path: Path,
    map_path: Path,
    offset: int = LOGICAL_TABLE_OFFSET,
    require_trailer: bool = True,
) -> list[dict[str, str]]:
    blob = exe_path.read_bytes()
    if len(blob) < offset + TABLE_LENGTH + (4 if require_trailer else 0):
        raise SystemExit("executable is shorter than the expected width-table span")
    table = blob[offset : offset + TABLE_LENGTH]
    if table[:4] != EXPECTED_HEADER:
        raise SystemExit(
            f"unexpected width-table header at 0x{offset:X}: {table[:4].hex(' ')} "
            f"(expected {EXPECTED_HEADER.hex(' ')})"
        )
    if require_trailer:
        trailer = blob[offset + TABLE_LENGTH : offset + TABLE_LENGTH + 4]
        if trailer != EXPECTED_TRAILER:
            raise SystemExit(
                f"unexpected zero sentinel after width table at 0x{offset + TABLE_LENGTH:X}: "
                f"{trailer.hex(' ')}"
            )
    glyph_map = load_map(map_path)
    return build_rows(
        table,
        glyph_map,
        f"embedded English-patch table at logical offset 0x{offset:06X} (raw 0x{LEGACY_RAW_TABLE_OFFSET:06X})",
    )


def realign_legacy_tsv(legacy_tsv: Path, map_path: Path) -> list[dict[str, str]]:
    """Reconstruct the aligned 256-slot table from the legacy shifted TSV."""
    with legacy_tsv.open(encoding="utf-8", newline="") as fh:
        old_rows = list(csv.DictReader(fh, delimiter="\t"))
    if len(old_rows) != TABLE_LENGTH:
        raise ValueError(f"Expected 256 legacy rows, found {len(old_rows)}")
    old_bytes = bytes(int(r["advance_hex"], 16) for r in old_rows)
    if old_bytes[252:] != EXPECTED_TRAILER:
        raise ValueError("Legacy TSV does not end with expected 4 zero sentinel bytes")
    table = EXPECTED_HEADER + old_bytes[:252]
    glyph_map = load_map(map_path)
    return build_rows(
        table,
        glyph_map,
        f"aligned English-patch table at logical offset 0x{LOGICAL_TABLE_OFFSET:06X} (raw 0x{LEGACY_RAW_TABLE_OFFSET:06X})",
    )


def write_rows(rows: list[dict[str, str]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    ap.add_argument("--map", type=Path, default=DEFAULT_MAP)
    ap.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    ap.add_argument("--offset", type=lambda v: int(v, 0), default=LOGICAL_TABLE_OFFSET)
    ap.add_argument(
        "--legacy-raw-offset",
        action="store_true",
        help="Use legacy raw-interleaved offset 0x03B368 instead of logical 0x033918",
    )
    ap.add_argument(
        "--realign-legacy-tsv",
        type=Path,
        default=None,
        help="Deterministically realign a previously exported -4-shifted TSV without the EXE",
    )
    args = ap.parse_args()

    if args.realign_legacy_tsv is not None:
        rows = realign_legacy_tsv(args.realign_legacy_tsv, args.map)
        write_rows(rows, args.output)
        print(f"{len(rows)} realigned width entries -> {args.output}")
        return

    offset = LEGACY_RAW_TABLE_OFFSET if args.legacy_raw_offset else args.offset
    rows = extract_from_executable(args.input, args.map, offset=offset)
    write_rows(rows, args.output)
    print(f"{len(rows)} width entries -> {args.output} (offset 0x{offset:06X})")


if __name__ == "__main__":
    main()
