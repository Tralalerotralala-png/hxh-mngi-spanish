"""Align translated XLIFF with game records and flag layout and language issues."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from validate_batch import load_spanish_widths, validate_entry


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batches", type=Path)
    parser.add_argument("xliff", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    units = ET.parse(args.xliff).findall(".//{*}trans-unit")
    translations = {unit.attrib["id"]: unit for unit in units}
    if len(units) != len(translations):
        raise ValueError("Duplicate XLIFF IDs")

    rows = []
    counts = Counter()
    seen = set()
    widths = load_spanish_widths()
    for batch in sorted(args.batches.glob("batch_*.json")):
        for entry in json.loads(batch.read_text(encoding="utf-8")):
            record_id = entry["id"]
            if record_id in seen:
                raise ValueError(f"Duplicate batch ID: {record_id}")
            seen.add(record_id)
            unit = translations[record_id]
            source = unit.find("{*}source")
            target = unit.find("{*}target")
            if source is None or len(source) or source.text != entry["en"]:
                raise ValueError(f"English source mismatch: {record_id}")
            if target is None or len(target) or not (target.text or "").strip():
                raise ValueError(f"Missing or structured DeepL target: {record_id}")

            candidate = target.text
            errors, warnings = validate_entry({**entry, "es": candidate}, widths)
            matches = re.sub(r"\s+", " ", entry["es"]).strip() == re.sub(r"\s+", " ", candidate).strip()
            counts["total"] += 1
            counts["same" if matches else "different"] += 1
            counts["deepL_fails_qa" if errors else "deepL_passes_qa"] += 1
            rows.append({
                "id": record_id, "batch": batch.stem, "speaker": entry.get("speaker", ""),
                "en": entry["en"], "es": entry["es"], "deepl": candidate,
                "same_ignoring_whitespace": matches, "deepl_errors": errors,
                "deepl_warnings": warnings,
            })

    if seen != translations.keys():
        raise ValueError("Unexpected XLIFF IDs")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as output:
        for row in rows:
            output.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(dict(counts))


if __name__ == "__main__":
    main()
