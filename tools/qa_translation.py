#!/usr/bin/env python3
"""Cross-batch QA gate checking glossary alignment, completeness, and consistency across all 17 batches."""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_batch as vb

# High-value canon/glossary guardrails for cross-batch Spanish prose & dialogue
PROSE_GUARDRAILS = [
    ("Isla Tener", "Greed Island", "Never translate proper title Greed Island"),
    ("Tener Island", "Greed Island", "Never translate proper title Greed Island"),
    ("Vínculo de herrero", "Banda de herrero", "SmithBnd is an accessory band, not a social bond"),
    ("Lente oscura", "Lente oscuro", "Neutral LATAM Spanish uses masculine 'lente'"),
    ("lentes oscuras", "lentes oscuros", "Neutral LATAM Spanish uses masculine 'lentes'"),
    ("PM ", "PA / PN", "Game uses AP (PA) and NP (PN), never PM/MP"),
]


def run_qa(batches_dir: Path) -> int:
    batch_files = sorted(batches_dir.glob("batch_*.json"))
    if not batch_files:
        print(f"No batch files found in {batches_dir}", file=sys.stderr)
        return 1

    widths = vb.load_spanish_widths()
    all_entries: list[dict] = []
    errors: list[str] = []
    warnings: list[str] = []
    en_to_es: dict[str, set[str]] = defaultdict(set)

    for bf in batch_files:
        items = json.loads(bf.read_text(encoding="utf-8"))
        for entry in items:
            all_entries.append(entry)
            errs, warns = vb.validate_entry(entry, widths, strict_empty=True)
            errors.extend(errs)
            warnings.extend(warns)
            es = entry.get("es", "")
            for bad, good, reason in PROSE_GUARDRAILS:
                if bad.lower() in es.lower():
                    errors.append(f"{entry['id']}: glossary violation '{bad}' -> use '{good}' ({reason})")
            if es.strip():
                en_to_es[entry["en"].strip()].add(es.strip())

    # Check identical English strings translated inconsistently across entries (flag informative warnings)
    inconsistent = [(en, sorted(variants)) for en, variants in en_to_es.items() if len(variants) > 1 and len(en) >= 8]

    print(f"QA Summary across {len(batch_files)} batches ({len(all_entries)} entries):")
    print(f"  Errors: {len(errors)}")
    print(f"  Warnings: {len(warnings)}")
    print(f"  Identical EN strings with >1 ES variant (context/gender/room may justify): {len(inconsistent)}")
    for w in warnings[:25]:
        print("  WARN:", w)
    for en, vars_ in inconsistent[:20]:
        print(f"  VAR : {en!r} -> {vars_}")
    for e in errors[:50]:
        print("  ERR :", e)

    return 1 if errors else 0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--batches-dir", type=Path, default=Path("translation_data/batches"))
    args = ap.parse_args()
    raise SystemExit(run_qa(args.batches_dir))


if __name__ == "__main__":
    main()
