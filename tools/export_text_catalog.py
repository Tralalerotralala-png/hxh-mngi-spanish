#!/usr/bin/env python3
"""Export a FILE.ARC inventory as a reviewable dual-mode translation catalog.

The catalog is lossless: every row retains original record boundaries and raw
little-endian 16-bit code words. Decoding uses `record_codec.decode_text_detailed`
(supporting both single-word 16-bit glyphs and packed 2-character-per-word
dialogue) and flags legacy raw CD-ROM MODE2/2352 sector-header splices.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

try:
    from .record_codec import GLYPH_TABLE, decode_text_detailed
except ImportError:
    from record_codec import GLYPH_TABLE, decode_text_detailed


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "analysis" / "FILE_ARC_ENCODED_INVENTORY.tsv"
DEFAULT_MAP = ROOT / "analysis" / "GLYPH_MAP.tsv"
DEFAULT_OUTPUT = ROOT / "analysis" / "TEXT_CATALOG.tsv"


def load_map(path: Path) -> dict[int, str]:
    result: dict[int, str] = {}
    if not path.is_file():
        return dict(GLYPH_TABLE)
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            status = row["status"].strip()
            if status.startswith("working") or status in {"symbol", "spanish-patched"}:
                result[int(row["source_code"], 16)] = row["candidate_character"]
    return result


def decode(codes: list[int], glyph_map: dict[int, str]):
    res = decode_text_detailed(codes, glyph_table=glyph_map)
    known_glyphs = res.single_glyphs + res.packed_glyphs
    printable_glyphs = known_glyphs + res.unknown_words
    return (
        res.text.replace("\n", "<FFFE>"),
        known_glyphs,
        printable_glyphs,
        res.unknown_words,
        res.control_words,
        res.encoding_mode,
        res.sector_splice_detected,
    )


def classify(known: int, unknown_words: int, text: str, spliced: bool) -> str:
    if spliced:
        return "sector-splice-corrupted"
    alpha = sum(ch.isalpha() for ch in text)
    if alpha == 0 and known == 0:
        return "nontext-or-control-only"
    if unknown_words == 0 and alpha >= 2:
        return "ready-for-translation-review"
    if alpha >= 4 and unknown_words <= max(2, alpha // 3):
        return "needs-glyph-resolution"
    return "nontext-or-control-only"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    ap.add_argument("--map", type=Path, default=DEFAULT_MAP)
    ap.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    ap.add_argument(
        "--offset-space",
        default="logical",
        choices=("logical", "legacy-raw-interleaved-reextract-required"),
        help="Provenance tag describing whether offsets come from clean logical extraction or legacy raw extraction",
    )
    args = ap.parse_args()

    glyph_map = load_map(args.map)
    rows: list[dict[str, str]] = []
    with args.input.open(encoding="utf-8", newline="") as source:
        for record_id, row in enumerate(csv.DictReader(source, delimiter="\t"), 1):
            codes = [int(value, 16) for value in row["codes_hex"].split()]
            partial, known, printable, unknown, controls, mode, spliced = decode(codes, glyph_map)
            status = classify(known, unknown, partial, spliced)
            notes = ""
            if spliced:
                notes = "Contains raw Mode2/2352 sector header/ECC bytes; re-extract with fixed extract_iso.py"
            elif args.offset_space != "logical":
                notes = "Legacy raw-interleaved offset; re-extract before generating production patches"
            rows.append({
                "record_id": str(record_id),
                "region": row["region"],
                "offset_hex": row["offset_hex"],
                "end_hex": row["end_hex"],
                "words": row["words"],
                "codes_hex": row["codes_hex"],
                "decoded_partial": partial,
                "known_glyphs": str(known),
                "printable_glyphs": str(printable),
                "unknown_printable_glyphs": str(unknown),
                "control_words": str(controls),
                "encoding_mode": mode,
                "sector_splice_detected": "yes" if spliced else "no",
                "offset_space": args.offset_space,
                "translation_es": "",
                "translation_status": status,
                "review_notes": notes,
            })

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0]) if rows else [
        "record_id", "region", "offset_hex", "end_hex", "words", "codes_hex",
        "decoded_partial", "known_glyphs", "printable_glyphs",
        "unknown_printable_glyphs", "control_words", "encoding_mode",
        "sector_splice_detected", "offset_space", "translation_es",
        "translation_status", "review_notes",
    ]
    with args.output.open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

    counts: dict[str, int] = {}
    for row in rows:
        counts[row["translation_status"]] = counts.get(row["translation_status"], 0) + 1
    print(f"{len(rows)} records -> {args.output} ({args.offset_space})")
    for key in sorted(counts):
        print(f"  {key}: {counts[key]}")


if __name__ == "__main__":
    main()
