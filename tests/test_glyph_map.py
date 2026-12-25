#!/usr/bin/env python3
"""GLYPH_MAP.tsv must round-trip every production codec glyph, including quote."""
from __future__ import annotations

import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import encode_translation_review  # noqa: E402
import export_text_catalog  # noqa: E402
import extract_font_width_table  # noqa: E402
import record_codec  # noqa: E402

GLYPH_MAP = ROOT / "analysis" / "GLYPH_MAP.tsv"
SPANISH_GLYPHS = (
    "á",
    "é",
    "í",
    "ó",
    "ú",
    "ü",
    "ñ",
    "¡",
    "Á",
    "É",
    "Í",
    "Ó",
    "Ú",
    "Ü",
    "Ñ",
    "¿",
)


class GlyphMapRoundTripTests(unittest.TestCase):
    def test_glyph_map_round_trips_all_codec_glyphs(self) -> None:
        self.assertEqual(len(record_codec.GLYPH_TABLE), 103)

        with GLYPH_MAP.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        parsed = {
            int(row["source_code"], 16): row["candidate_character"] for row in rows
        }
        self.assertEqual(len(parsed), 103)
        self.assertEqual(parsed, record_codec.GLYPH_TABLE)
        self.assertEqual(parsed[0x00AF], '"')

        reverse_map = encode_translation_review.load_reverse_map(GLYPH_MAP)
        self.assertEqual(len(reverse_map), 103)
        self.assertEqual(reverse_map['"'], 0x00AF)
        for char in SPANISH_GLYPHS:
            self.assertEqual(reverse_map[char], record_codec.REVERSE_GLYPH_TABLE[char])
        for code, char in record_codec.GLYPH_TABLE.items():
            self.assertEqual(reverse_map[char], code)

        catalog_map = export_text_catalog.load_map(GLYPH_MAP)
        self.assertEqual(catalog_map, record_codec.GLYPH_TABLE)
        self.assertEqual(catalog_map[0x00AF], '"')

        width_map = extract_font_width_table.load_map(GLYPH_MAP)
        self.assertEqual(len(width_map), 103)
        self.assertEqual(width_map[0x00AF], ('"', "working"))
        for char in SPANISH_GLYPHS:
            code = record_codec.REVERSE_GLYPH_TABLE[char]
            self.assertEqual(width_map[code], (char, "spanish-patched"))
        for code, char in record_codec.GLYPH_TABLE.items():
            self.assertEqual(width_map[code][0], char)


if __name__ == "__main__":
    unittest.main()
