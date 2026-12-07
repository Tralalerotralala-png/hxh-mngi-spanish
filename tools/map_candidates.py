#!/usr/bin/env python3
"""Find game-vocabulary words that fit the current provisional glyph map.

HISTORICAL AUDIT TRAIL (superseded 2026-12-06):
Both single-16bit and packed-8bit encodings are now solved in
`tools/record_codec.py` and `analysis/GLYPH_MAP.tsv`. This uppercase-only
0x20..0x7E pattern matcher is retained solely as historical audit trail.
"""
from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "extracted" / "english-baseline" / "FILE.ARC"
MAP_FILE = ROOT / "translation" / "GLYPH_MAP.tsv"
OUTPUT = ROOT / "translation" / "GLYPH_MAP_CANDIDATES.tsv"
START, END = 0x141000, 0x166C08

KNOWN_TERMS = """
HUNTER BANNER GREED KARI CAVE RAID JEWELRY
YUNI KAMI HITO KARIDO RAIZ MOS TARU RAGU MITSUMI KATSUMI KLEIDO AARU APU
KARUBU KANRO SHIKURO HAI HAIDO SEKUDO SEKDORO BUG TSUTAN KEM YANUS HAKUJI
SUZUNO TOWN JEL TAR AZUMA SENDA KITAMORI KITAYAMA AKANO SHIRONO SUWA SOUTH
HINOTO GIROFU NORO NORODO CROSS DARK RIUMU SAUZU PURU ROBE CENTRAL WILL TIMU
KUSATSU RADDO BONE BAURU RABI NECK MIYASE
SLEEP PALSY POISON CHAOS NEN SEAL SALTS TOADOIL DARKLENS ANTIDOTE ANTIPOSN
COOLHERB MAGEBEAD PANACEA GODSBRTH CLEANSING LULLABY SLEEPBMB STUNGRND
SNAKEGLARE ERASEREDGE BLACKSHEEP PRISON SMITHBND GYO TRAPSCAN TIGRBOOT HELMET
WARDCOAT PIT MAGNETIC FIELD BOMB WIND ROCKFALL BLIZZARD WINDBOMB POISONDART
DULL ITEM TRAP BOLT FLAME WATER EARTH IMP CONJURER DAMAGE EFFECT ELEMENT
WEAPON ARMOR SKILL QUEST SHOP CASTLE JUNGLE DESERT TOWER RUINS ISLAND
""".split()


def pattern(values):
    ids = {}
    return tuple(ids.setdefault(value, len(ids)) for value in values)


def load_map():
    result = {}
    with MAP_FILE.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["status"].startswith("working"):
                result[int(row["source_code"], 16)] = row["candidate_character"]
    return result


def compatible(codes, word, glyph_map):
    return all(code not in glyph_map or glyph_map[code] == char
               for code, char in zip(codes, word))


def main():
    blob = ARCHIVE.read_bytes()
    glyph_map = load_map()
    counts = Counter()
    offsets = defaultdict(list)
    current = []

    def flush(offset):
        if 3 <= len(current) <= 14 and all(value <= 0x7E for value in current):
            key = tuple(current)
            counts[key] += 1
            offsets[key].append(offset - 2 * len(current))

    for offset in range(START, END, 2):
        value = int.from_bytes(blob[offset:offset + 2], "little")
        if value < 0x20 or value in (0xFFFE, 0xFFFF):
            flush(offset)
            current = []
        elif value <= 0x7E:
            current.append(value)
        else:
            flush(offset)
            current = []

    rows = []
    for term in KNOWN_TERMS:
        candidates = []
        for codes, count in counts.items():
            if pattern(codes) != pattern(map(ord, term)):
                continue
            if compatible(codes, term, glyph_map):
                candidates.append((codes, count, offsets[codes][0]))
        candidates.sort(key=lambda row: (-row[1], row[2]))
        for codes, count, offset in candidates:
            rows.append({
                "term": term,
                "codes_hex": " ".join(f"{code:04X}" for code in codes),
                "occurrences": str(count),
                "first_offset": f"0x{offset:08X}",
                "status": "candidate",
            })
    with OUTPUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} vocabulary/code candidates -> {OUTPUT}")


if __name__ == "__main__":
    main()
