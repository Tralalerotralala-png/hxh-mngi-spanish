#!/usr/bin/env python3
"""Emit a reviewable preview using only working glyph-map entries.

HISTORICAL AUDIT TRAIL (superseded 2026-12-06):
Use `tools/export_text_catalog.py` and `tools/record_codec.py`, which decode
full mixed-case single-16bit and packed-8bit records without restricting to
0x20..0x7E. Retained solely as historical audit trail.
"""
from __future__ import annotations

import csv
from pathlib import Path

from map_candidates import END, START, load_map


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "extracted" / "english-baseline" / "FILE.ARC"
OUTPUT = ROOT / "translation" / "PARTIAL_DECODE.tsv"


def main():
    blob = ARCHIVE.read_bytes()
    glyph_map = load_map()
    rows = []
    current: list[int] = []
    current_offset = START

    def flush(end_offset):
        if not current:
            return
        decoded = "".join(glyph_map.get(value, "?") for value in current)
        known = sum(value in glyph_map for value in current)
        if known >= 2:
            rows.append({
                "offset_hex": f"0x{current_offset:08X}",
                "end_hex": f"0x{end_offset:08X}",
                "codes_hex": " ".join(f"{value:04X}" for value in current),
                "decoded_working_map": decoded,
                "known_count": str(known),
            })

    for offset in range(START, END, 2):
        value = int.from_bytes(blob[offset:offset + 2], "little")
        if value < 0x20 or value in (0xFFFE, 0xFFFF):
            flush(offset)
            current = []
            current_offset = offset + 2
        elif value <= 0x7E:
            if not current:
                current_offset = offset
            current.append(value)
        else:
            flush(offset)
            current = []
            current_offset = offset + 2
    flush(END)

    with OUTPUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} partial decodes -> {OUTPUT}")


if __name__ == "__main__":
    main()
