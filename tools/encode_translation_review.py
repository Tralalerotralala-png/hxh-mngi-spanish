#!/usr/bin/env python3
"""Preflight reviewed Spanish proposals against the verified glyph map.

Fails closed on duplicate character mappings in GLYPH_MAP.tsv, preserves case
sensitivity, supports single-16bit and packed-8bit modes, flags unsupported
Spanish accents/punctuation, and withholds production `new_codes_hex` for rows
whose `offset_space` is tagged `legacy-raw-interleaved-reextract-required`.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

try:
    from .record_codec import encode_packed_dialogue, encode_single_glyph
except ImportError:
    from record_codec import encode_packed_dialogue, encode_single_glyph


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MAP = ROOT / "analysis" / "GLYPH_MAP.tsv"
DEFAULT_REVIEW = ROOT / "analysis" / "TRANSLATION_REVIEW.tsv"
DEFAULT_OUTPUT = ROOT / "analysis" / "TRANSLATION_ENCODED_PREVIEW.tsv"


def load_reverse_map(path: Path) -> dict[str, int]:
    result: dict[str, int] = {}
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            status = row["status"].strip()
            if status.startswith("working") or status in {"symbol", "spanish-patched"}:
                char = row["candidate_character"]
                code = int(row["source_code"], 16)
                if char in result and result[char] != code:
                    raise ValueError(
                        f"Duplicate working mapping for character {char!r}: "
                        f"0x{result[char]:04X} vs 0x{code:04X}"
                    )
                result[char] = code
    return result


def encode_text(text: str, reverse_map: dict[str, int], mode: str) -> str:
    if mode == "packed":
        words = encode_packed_dialogue(text, reverse_table=reverse_map)
    elif mode == "single":
        words = encode_single_glyph(text, reverse_table=reverse_map)
    else:
        raise ValueError(f"Unsupported encoding mode: {mode!r}")
    return " ".join(f"{w:04X}" for w in words)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--map", type=Path, default=DEFAULT_MAP)
    ap.add_argument("--review", type=Path, default=DEFAULT_REVIEW)
    ap.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    ap.add_argument("--mode", choices=("single", "packed"), default="single")
    args = ap.parse_args()

    reverse_map = load_reverse_map(args.map)
    with args.review.open(encoding="utf-8", newline="") as fh:
        source_rows = list(csv.DictReader(fh, delimiter="\t"))

    rows: list[dict[str, str]] = []
    for row in source_rows:
        proposal = row["spanish_proposal"]
        row_mode = row.get("encoding_mode", "").strip() or args.mode
        offset_space = row.get("offset_space", "logical").strip() or "logical"
        missing = sorted({ch for ch in proposal if ch != "\n" and ch not in reverse_map})

        is_preserve = (
            row.get("encoding_status", "") == "preserve"
            or proposal == row["source_text"]
        )
        is_legacy = offset_space == "legacy-raw-interleaved-reextract-required"

        if is_preserve:
            status = "preserve-no-replacement"
            preview_codes = ""
            prod_codes = ""
        elif missing and is_legacy:
            status = "reextract-and-accent-gated"
            preview_codes = ""
            prod_codes = ""
        elif missing:
            status = "needs-glyphs"
            preview_codes = ""
            prod_codes = ""
        elif is_legacy:
            status = "reextract-gated-ascii-encodable"
            preview_codes = encode_text(proposal, reverse_map, row_mode)
            prod_codes = ""
        else:
            status = "encoded-preview"
            preview_codes = encode_text(proposal, reverse_map, row_mode)
            prod_codes = preview_codes

        rows.append({
            "offset_hex": row["offset_hex"],
            "offset_space": offset_space,
            "encoding_mode": row_mode,
            "source_text": row["source_text"],
            "spanish_proposal": proposal,
            "source_codes_hex": row["source_codes_hex"],
            "preview_codes_hex": preview_codes,
            "new_codes_hex": prod_codes,
            "missing_glyphs": "".join(missing),
            "decision_status": row["decision_status"],
            "encoding_status": status,
            "notes": row["notes"],
        })

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0]) if rows else [
        "offset_hex", "offset_space", "encoding_mode", "source_text",
        "spanish_proposal", "source_codes_hex", "preview_codes_hex",
        "new_codes_hex", "missing_glyphs", "decision_status",
        "encoding_status", "notes",
    ]
    with args.output.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} translation proposals -> {args.output}")
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["encoding_status"]] = counts.get(r["encoding_status"], 0) + 1
    for status, count in sorted(counts.items()):
        print(f"  {status}: {count}")


if __name__ == "__main__":
    main()
