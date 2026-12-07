#!/usr/bin/env python3
"""Find vocabulary/code candidates inside catalog records.

HISTORICAL AUDIT TRAIL (superseded 2026-12-06):
Its three legacy matches (`TAR`, `MOS`) decoded via `tools/record_codec.py` as
`for`, `for`, and `YES` respectively. Retained solely as historical audit trail;
use `tools/export_text_catalog.py` instead.
"""
from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ROOT / "translation" / "GLYPH_MAP_CANDIDATES.tsv"
CATALOG = ROOT / "translation" / "TEXT_CATALOG_FULL.tsv"
OUTPUT = ROOT / "translation" / "CONTEXT_TERM_CANDIDATES.tsv"


def words(field: str) -> list[int]:
    return [int(value, 16) for value in field.split() if value]


def main() -> None:
    terms: list[tuple[str, str, tuple[int, ...]]] = []
    seen: set[tuple[str, tuple[int, ...]]] = set()
    with CANDIDATES.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            code_words = tuple(words(row["codes_hex"]))
            key = (row["term"], code_words)
            if key not in seen:
                terms.append((row["term"], row["codes_hex"], code_words))
                seen.add(key)

    output_rows: list[dict[str, str]] = []
    with CATALOG.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            record_words = words(row["codes_hex"])
            for term, codes_hex, code_words in terms:
                width = len(code_words)
                for index in range(len(record_words) - width + 1):
                    if tuple(record_words[index:index + width]) != code_words:
                        continue
                    output_rows.append({
                        "term": term,
                        "codes_hex": codes_hex,
                        "record_id": row["record_id"],
                        "offset_hex": row["offset_hex"],
                        "sequence_index": str(index),
                        "decoded_partial": row["decoded_partial"],
                        "translation_status": row["translation_status"],
                        "review_notes": row["review_notes"],
                        "evidence_class": "record-bounded-advisory",
                    })

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "term", "codes_hex", "record_id", "offset_hex", "sequence_index",
        "decoded_partial", "translation_status", "review_notes",
        "evidence_class",
    ]
    with OUTPUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(output_rows)
    print(f"{len(output_rows)} record-bounded candidate matches -> {OUTPUT}")


if __name__ == "__main__":
    main()
