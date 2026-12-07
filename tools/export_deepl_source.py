"""Export the English script with stable record IDs for DeepL file translation."""

import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batches", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    root = ET.Element("xliff", xmlns="urn:oasis:names:tc:xliff:document:1.2", version="1.2")
    file = ET.SubElement(root, "file", {
        "original": "hxh-mngi-eng-v1.1", "source-language": "en",
        "target-language": "es", "datatype": "plaintext",
    })
    body = ET.SubElement(file, "body")
    seen = {}
    for batch in sorted(args.batches.glob("batch_*.json")):
        for entry in json.loads(batch.read_text(encoding="utf-8")):
            record_id, text = entry["id"], entry["en"]
            if record_id in seen or not text.strip():
                raise ValueError(f"Duplicate ID or empty English text: {record_id}")
            seen[record_id] = text
            unit = ET.SubElement(body, "trans-unit", id=record_id)
            ET.SubElement(unit, "source", {"xml:space": "preserve"}).text = text
            ET.SubElement(unit, "target", {"xml:space": "preserve"})
    if not seen:
        raise ValueError("No English records found")

    ET.indent(root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(args.output, encoding="utf-8", xml_declaration=True)
    actual = {
        unit.attrib["id"]: unit.findtext("{*}source")
        for unit in ET.parse(args.output).findall(".//{*}trans-unit")
    }
    if actual != seen:
        raise ValueError("XLIFF failed source round-trip")
    print(f"Verified {len(seen)} English records and {sum(map(len, seen.values()))} source characters")


if __name__ == "__main__":
    main()
