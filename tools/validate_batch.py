#!/usr/bin/env python3
"""Strict automated validator for Spanish translation batch JSON files."""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reinsert_all_text as ins

WIDTH_TSV = Path(__file__).resolve().parent.parent / "analysis" / "FONT_WIDTH_TABLE.tsv"

# Peninsular / vosotros and voseo banned patterns (Neutral LATAM Spanish policy)
BANNED_PATTERNS = [
    re.compile(r"\bvosotr[oa]s\b", re.I),
    re.compile(r"\bvuestr[oa]s?\b", re.I),
    re.compile(r"\b(sois|estáis|tenéis|podéis|queréis|sabéis|hacéis|decís|venís|vais|habéis|debéis)\b", re.I),
    re.compile(r"\b(tenés|podés|querés|sabés|vení|andá|decime|haceme|tomá|mirá)\b", re.I),
    re.compile(r"(?<!\S)os\s+(?=(lo|la|los|las|digo|pido|ruego|veremos|ayudaré)\b)", re.I),
]

# English leakage detector (careful not to trigger on Spanish words or loanwords like Fan/No/Ok/Auto)
ENGLISH_STOPWORDS = re.compile(
    r"\b(?:[Tt]he|[Aa]nd|[Ww]ith|[Ff]rom|[Tt]his|[Tt]hat|[Tt]hese|[Tt]hose|[Yy]ou|[Yy]our|[Yy]ours|"
    r"[Hh]ave|[Hh]as|[Hh]ad|will|[Ww]ould|[Ww]hat|[Ww]here|[Ww]hen|[Ww]hich|[Ww]ho|[Ww]hy|[Hh]ow|"
    r"[Hh]ere|[Tt]here|[Ss]orry|[Ww]elcome|[Pp]lease|[Tt]hank|[Tt]hanks|[Ss]hould|[Cc]ould|[Mm]ust|"
    r"don't|can't|won't|isn't|aren't|wasn't|haven't|didn't|I'm|you're|there's|that's|what's|it's|"
    r"[Tt]hey|[Tt]hem|[Tt]heir|[Aa]bout|[Aa]gain|[Bb]ecause|[Bb]efore|[Aa]fter|[Aa]round|[Aa]cross|"
    r"[Ss]omeone|[Aa]nyone|[Nn]othing|[Ss]omething|[Ee]verything|[Mm]aybe|[Pp]erhaps|[Aa]nyway|"
    r"[Dd]ungeon|[Qq]uest|[Ss]kills|[Ss]tats|[Ee]quip|[Ii]tems|[Rr]eset|[Ff]ormat|memory card|[Ww]ithdraw|[Dd]eposit)\b"
)


def load_spanish_widths() -> dict[int, int]:
    widths: dict[int, int] = {i: 16 for i in range(256)}
    if WIDTH_TSV.exists():
        with WIDTH_TSV.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                code = int(row["source_code"], 16)
                widths[code] = int(row["advance_decimal"])
    return widths


def pixel_width_line(line: str, widths: dict[int, int], menu_mode: bool = False) -> int:
    """Compute exact VWF width in pixels using the 256-byte table + leading-space rule."""
    # Expand tags to representative display width
    s = line.replace("<PLAYER>", "Killua").replace("<VAR>", "").replace("<FFF0>", "99").replace("<FFF1>", "99").replace("<TAG_FFF7>", "")
    px = 0
    seen_nonspace = False
    for ch in s:
        gid = ins.rc.REVERSE_GLYPH_TABLE[ch]
        if gid == 0 and menu_mode and not seen_nonspace and px == 0:
            # First leading space in fixed menu renderer advances 16 px (0x800435A4)
            px += 16
        else:
            if gid != 0:
                seen_nonspace = True
            px += widths.get(gid, 16)
    return px


# Documented short-UI exceptions that may keep ASCII !/? without inverted marks.
SHORT_UI_PUNCT_EXCEPTIONS = frozenset({"!", "?!", "!?"})


def check_balanced_spanish_punct(text: str) -> list[str]:
    errs: list[str] = []
    # Check per paragraph/chunk separated by \n? Actually sentences span across \n in 3-line boxes!
    if text.strip() in SHORT_UI_PUNCT_EXCEPTIONS:
        return errs
    q_open = text.count("¿")
    q_close = text.count("?")
    e_open = text.count("¡")
    e_close = text.count("!")
    if q_close > q_open:
        errs.append("missing opening '¿' for '?'")
    if q_open > q_close:
        errs.append("unclosed '¿' without '?'")
    if e_close > e_open:
        # Short UI strings like "AP 15!" rarely happen, flag so translator ensures "¡...!"
        errs.append("missing opening '¡' for '!'")
    if e_open > e_close:
        errs.append("unclosed '¡' without '!'")
    return errs


def validate_entry(entry: dict, widths: dict[int, int], strict_empty: bool = True) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    eid = entry["id"]
    en = entry["en"]
    es = entry.get("es", "")

    if not es or not es.strip():
        if strict_empty:
            errors.append(f"{eid}: empty 'es' translation")
        return errors, warnings

    text_to_encode = es
    if entry.get("trailing_nl") and not text_to_encode.endswith("\n"):
        text_to_encode = text_to_encode + "\n"

    # 1. Glyph / encoding check
    try:
        tokens = ins.tokenize_text(text_to_encode, use_english_table=False)
    except ValueError as exc:
        errors.append(f"{eid}: {exc}")
        return errors, warnings

    # 2. Byte-budget check using exact same packer as reinserter!
    try:
        ins.encode_tokens_fitted(
            tokens,
            entry["cap_bytes"],
            allow_packed=bool(entry["allow_packed"]),
            fixed_pad_lines=bool(entry.get("fixed_pad_lines", False)),
        )
    except ValueError as exc:
        errors.append(f"{eid}: byte overflow -> {exc}")

    # 3. Line count, chars/line, pixel width
    disp = es.rstrip("\n") if entry.get("trailing_nl") else es
    lines = disp.split("\n")
    max_l = entry["max_lines"]
    max_c = entry["max_chars_per_line"]
    max_px = entry["max_px_per_line"]
    if len(lines) > max_l:
        errors.append(f"{eid}: too many lines ({len(lines)} > max {max_l}): {es!r}")

    is_menu = not entry["allow_packed"] or bool(entry.get("is_choice"))
    for li, ln in enumerate(lines, start=1):
        # Measure effective displayed char count (replacing control syntax tags like <PLAYER>)
        has_inline_tag = any(t in ln for t in ("<PLAYER>", "<VAR>", "<FFF0>", "<FFF1>", "<TAG_FFF7>"))
        ln_len_est = len(ln.replace("<PLAYER>", "Gon").replace("<VAR>", "").replace("<FFF0>", "1").replace("<FFF1>", "1").replace("<TAG_FFF7>", ""))
        chk_len = ln_len_est if (has_inline_tag and entry["region"] != "slot10_dialogue" and entry["region"] != "event_script") else (len(ln) if not has_inline_tag else ln_len_est)
        if chk_len > max_c:
            errors.append(f"{eid}: line {li} chars {chk_len} > max {max_c}: {ln!r}")

        px = pixel_width_line(ln, widths, menu_mode=is_menu)
        if px > max_px:
            # Fixed menus & items must NEVER exceed px limit; dialogue > max_px warn if extreme
            if entry["region"] in ("exe_menu", "item_name", "item_desc", "skill_name", "skill_desc", "exe_district", "slot10_dungeon", "slot10_quest_title", "slot8_ui"):
                errors.append(f"{eid}: line {li} pixel width {px}px > max {max_px}px: {ln!r}")
            else:
                warnings.append(f"{eid}: line {li} pixel width {px}px > {max_px}px: {ln!r}")

    # 4. Placeholder & special-symbol parity
    for tag in ("<PLAYER>", "<VAR>", "<FFF0>", "<FFF1>", "<TAG_FFF7>"):
        if en.count(tag) != es.count(tag):
            errors.append(f"{eid}: tag count mismatch for {tag} (en={en.count(tag)}, es={es.count(tag)})")

    for sym in ("♥", "♠", "♣", "◆", "◯", "~"):
        if sym in en and sym not in es:
            warnings.append(f"{eid}: emotive symbol {sym!r} in en missing in es ({es!r})")

    # 5. Neutral Latin American Spanish & orthography
    for pat in BANNED_PATTERNS:
        m = pat.search(es)
        if m:
            errors.append(f"{eid}: non-neutral dialect form '{m.group(0)}' in {es!r}")

    for perr in check_balanced_spanish_punct(es):
        # For tight 8-char / 10-char fixed names or 1-word UI headers never needing ¿¡, allow if no !/?; otherwise flag
        errors.append(f"{eid}: punctuation -> {perr} ({es!r})")

    # 6. Untranslated English check (skip short proper nouns/brand names)
    m_eng = ENGLISH_STOPWORDS.search(es)
    if m_eng:
        # Allow "And" only in non-Spanish? No, Spanish is "Y"; warn/error!
        errors.append(f"{eid}: probable untranslated English word '{m_eng.group(0)}' in {es!r}")

    if es.strip() == en.strip() and len(en.strip()) > 12 and not any(x in en for x in ("Greed Island", "Hisoka", "Killua", "Kurapika", "Central Horn")):
        warnings.append(f"{eid}: 'es' identical to 'en': {es!r}")

    return errors, warnings


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("batch_files", nargs="+", type=Path)
    ap.add_argument("--allow-empty", action="store_true")
    ap.add_argument("--max-errors", type=int, default=40)
    args = ap.parse_args()

    widths = load_spanish_widths()
    total_err: list[str] = []
    total_warn: list[str] = []
    total_entries = 0
    translated = 0

    for bf in args.batch_files:
        items = json.loads(bf.read_text(encoding="utf-8"))
        for entry in items:
            total_entries += 1
            if (entry.get("es") or "").strip():
                translated += 1
            errs, warns = validate_entry(entry, widths, strict_empty=not args.allow_empty)
            total_err.extend(errs)
            total_warn.extend(warns)

    print(f"Validated {total_entries} entries ({translated} translated): errors={len(total_err)}, warnings={len(total_warn)}")
    for w in total_warn[:25]:
        print("  WARN:", w)
    for e in total_err[:args.max_errors]:
        print("  ERR :", e)
    if total_err:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
