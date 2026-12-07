#!/usr/bin/env python3
"""Lossless full-game text extractor for Hunter x Hunter: Maboroshi no Greed Island.

Extracts 100% of translatable English strings across:
  - SLPM_866.51 (menus, Hero, 365 items/weapons/armor/notes, 65 Nen skills,
                 ZeroHash relocated pool, 8 districts, ally dismissals, Squala/Mayu quest)
  - FILE.ARC Slot 8 (name entry, weapon/Nen quiz, ending score UI)
  - FILE.ARC Slot 9 (battle & dungeon UI)
  - FILE.ARC Slot 10 (pre-pool UI/shops/dojo/memcard, 67 dungeons, Cyber Page,
                      66 Quest Board titles, and main dialogue pool +0x04B67A..+0x0790B8)
  - FILE.ARC Slots 882..978 (85 event scripts)

Every extracted record carries exact byte offset, in-place byte capacity, encoding mode
constraint (single-16bit vs packed-8bit allowed), speaker context, and baseline
per-line char/pixel width budgets measured directly from the VWF table.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import record_codec as rc

EG = rc.ENGLISH_GLYPH_TABLE

# Opcode total 16-bit word lengths (opcode + fixed arguments) in text streams
# Anything >= 0xFFD0 not listed here is treated as 1 word (and any following
# non-text words/RAM pointers are skipped before the next text run begins).
FIXED_ARG_OPCODES: dict[int, int] = {
    0xFFDC: 1,
    0xFFDD: 4,
    0xFFDE: 2,
    0xFFDF: 8,   # FFFD-like branch: 1 arg + 3 RAM pointers (6 words)
    0xFFE1: 2,   # SFX / window portrait arg
    0xFFE5: 5,   # E5 arg ptr(2) arg
    0xFFE7: 6,   # 0000 + 2 RAM pointers
    0xFFE8: 2,   # password/dialog UI arg (e.g. 0007/0003)
    0xFFE9: 1,   # password check end
    0xFFEA: 2,   # timer wait (e.g. 0078)
    0xFFEB: 2,
    0xFFEC: 2,
    0xFFED: 1,   # immediate text follows
    0xFFEE: 2,
    0xFFEF: 6,
    0xFFF2: 2,
    0xFFF3: 4,   # 0000 + RAM pointer
    0xFFF5: 2,   # SFX ID
    0xFFF6: 2,   # Jenny amount
    0xFFF7: 2,   # script var tag
    0xFFF8: 2,   # record marker index
    0xFFF9: 2,   # expression ID
    0xFFFC: 2,   # speaker ID
}

SPEAKER_NAMES: dict[int, str] = {
    0x0000: "Narrador/Otro",
    0x0001: "Gon",
    0x0002: "Killua",
    0x0003: "Kurapika",
    0x0004: "Leorio",
    0x0005: "Ogyu",
    0x0006: "Hisoka",
    0x0007: "Zushi",
    0x0008: "Wing",
    0x0009: "Kastro",
    0x000A: "Hanzo",
    0x000B: "Pokkle",
    0x000C: "Satotz",
    0x000D: "Ponzu",
    0x000E: "Menchi",
    0x000F: "Netero",
    0x0010: "Kite",
    0x0028: "Squala",
    0x002E: "Posadero/Aguas Termales",
    0x002F: "Tendero/Herrería",
    0x0032: "Tabernero",
    0x0035: "Maestro de Dojo",
    0x0038: "Mil Oídos / Informante",
    0x0039: "Recepcionista Gremio",
    0x003E: "Mayu",
}


def load_arc_members(arc: bytes) -> dict[int, tuple[int, int]]:
    members: dict[int, tuple[int, int]] = {}
    for slot in range(1024):
        off, sz = struct.unpack_from("<II", arc, slot * 8)
        if off == 0 and sz == 0 and slot > 0:
            continue
        if off + sz > len(arc):
            break
        if sz > 0:
            members[slot] = (off, sz)
    return members


STRICT_ENG_CODES: set[int] = (
    {0x0000, 0x0003, 0x0004, 0x0006, 0x0007, 0x0008, 0x000A}
    | set(range(0x000B, 0x001A))
    | set(range(0x001C, 0x0036))
    | {0x0038, 0x0039, 0x003A, 0x003B}
    | set(range(0x003C, 0x0056))
    | {0x0056, 0x0059, 0x00AD, 0x00AE, 0x00AF}
)


def is_packed_eng(w: int) -> bool:
    if 0x0600 <= w < 0xFFDC:
        hi = (w >> 8) - 6
        lo = w & 0xFF
        return (hi in STRICT_ENG_CODES) and (lo in STRICT_ENG_CODES)
    return False


def is_single_eng(w: int) -> bool:
    return w in STRICT_ENG_CODES


def decode_span_en(words: list[int]) -> tuple[str, str]:
    """Decode a pure English+inline-placeholder word run using ENGLISH_GLYPH_TABLE."""
    res = rc.decode_text_detailed(words, EG)
    return res.text, res.encoding_mode


def measure_metrics(text: str, widths: bytes, max_lines_floor: int = 0) -> dict[str, int]:
    """Measure line count, max chars per line, and max pixel width per line."""
    # Ignore inline placeholder angle tags when counting printed length
    cleaned = text
    for tag, rep in (("<PLAYER>", "Gon"), ("<VAR>", ""), ("<FFF0>", "1"), ("<FFF1>", "1")):
        cleaned = cleaned.replace(tag, rep)
    lines = cleaned.split("\n")
    # Drop empty trailing lines caused by trailing spaces? Keep structural newlines!
    max_c = 0
    max_px = 0
    for ln in lines:
        s = ln.rstrip(" ")
        if not s:
            s = ln
        max_c = max(max_c, len(s))
        px = 0
        for ch in s:
            gid = rc.REVERSE_GLYPH_TABLE.get(ch)
            if gid is None:
                # fallback for removed English-only symbols like Σ Ω α β 『 』
                px += 16
            else:
                px += widths[gid]
        max_px = max(max_px, px)
    return {
        "max_lines": max(len(lines), max_lines_floor),
        "en_max_chars": max_c,
        "en_max_px": max_px,
    }


def make_fixed_entry(
    eid: str,
    target: str,
    region: str,
    blob: bytes,
    offset: int,
    byte_len: int,
    widths: bytes,
    allow_packed: bool = False,
    max_chars_cap: int | None = None,
    max_px_cap: int | None = None,
    max_lines_cap: int | None = None,
    keep_trailing_space: bool = False,
    context: str = "",
) -> dict | None:
    sub = blob[offset : offset + byte_len]
    words = list(rc.decode_words(sub))
    # Strip trailing 0xFFFF ONLY if outside byte_len — caller passes exact editable span before 0xFFFF
    raw_text, mode = decode_span_en(words)
    # Trim pure right-side padding spaces on fixed space-padded buffers if single-16bit lines
    if not keep_trailing_space and "\n" not in raw_text:
        text = raw_text.rstrip(" ")
        lead_spaces = len(raw_text) - len(raw_text.lstrip(" "))
    elif "\n" in raw_text:
        # Preserve newlines; rstrip spaces at end of lines only if fixed 3x16 block
        text = "\n".join(line.rstrip(" ") for line in raw_text.split("\n"))
    else:
        text = raw_text

    if not text.strip():
        return None

    m = measure_metrics(text, widths)
    n_lines = max_lines_cap if max_lines_cap is not None else len(raw_text.split("\n"))
    if max_chars_cap is None:
        max_c = max((len(l) for l in raw_text.split("\n")), default=len(raw_text))
        # Give reasonable margin for VWF text if trailing slack existed
        max_c = max(max_c, m["en_max_chars"])
    else:
        max_c = max_chars_cap

    if max_px_cap is None:
        # Fixed box width: max of (raw slot char width * ~11px) or actual en pixel width + headroom
        raw_px = measure_metrics(raw_text, widths)["en_max_px"]
        max_px = max(m["en_max_px"] + 24, raw_px + 8)
    else:
        max_px = max_px_cap

    return {
        "id": eid,
        "target": target,
        "region": region,
        "offset": offset,
        "cap_bytes": byte_len,
        "orig_mode": mode,
        "allow_packed": allow_packed,
        "fixed_pad_lines": ("\n" in raw_text and byte_len == 100 and region.endswith("_desc")),
        "max_lines": n_lines,
        "max_chars_per_line": max_c,
        "max_px_per_line": max_px,
        "speaker": context,
        "en": text,
        "es": "",
    }


def is_meaningful_english_run(text: str) -> bool:
    """Filter out single stray control/coordinate tokens while keeping every real English word/phrase."""
    stripped = text.strip()
    if not stripped:
        return False
    # Remove placeholders
    tmp = stripped.replace("<PLAYER>", "").replace("<VAR>", "").replace("<FFF0>", "").replace("<FFF1>", "").strip()
    if not tmp:
        return False
    # Exclude pure numeric password notes or placeholders like '????' / 'TBD' handled explicitly
    # Keep anything with >= 2 ASCII letters or punctuation+letter
    alpha = sum(1 for c in tmp if ("A" <= c <= "Z") or ("a" <= c <= "z"))
    if alpha >= 2:
        # Exclude lone random 2-char binary junk like 'GU', 'C?', 'Og', 'Ew', 'Fu', 'Ou' that aren't in a sentence
        # Wait: real short English words are: 'OK', 'No', 'Go', 'Hi', 'Oh', 'Ah', 'Hm', 'Do', 'On', 'Of', 'In', 'To'
        if len(tmp) <= 2 and tmp not in {"OK", "No", "NO", "Go", "Hi", "Oh", "Ah", "Hm", "ON", "On", "OR"}:
            return False
        # Exclude weird mixed symbol gibberish like 'a*<END>' or '.! ' with control fragments
        weird = sum(1 for c in tmp if c in "「」『』ΣΩαβ")
        if weird > 0 and alpha < 4:
            return False
        return True
    # Single ellipsis '...' or '?!' in dialogue
    if tmp in {"...", "......", "...!", "...?", "?!", "!?", "—", "-"}:
        return True
    return False


def scan_stream_entries(
    blob_orig: bytes,
    blob_eng: bytes,
    start: int,
    end: int,
    target: str,
    region: str,
    widths: bytes,
    id_prefix: str,
    allow_packed_dialogue: bool = True,
    require_diff_overlap: bool = True,
) -> list[dict]:
    """Scan a binary stream for all clean text runs separated by control opcodes & RAM ptrs."""
    entries: list[dict] = []
    n_bytes = min(end, len(blob_eng))
    i = start
    current_speaker = ""
    has_box = False
    is_choice_block = False
    idx_counter = 0

    while i + 2 <= n_bytes:
        w = struct.unpack_from("<H", blob_eng, i)[0]

        # 1. Check 32-bit RAM pointer pair (lo16, 0x8001..0x801F)
        if i + 4 <= n_bytes:
            w_next = struct.unpack_from("<H", blob_eng, i + 2)[0]
            if 0x8001 <= w_next <= 0x801F:
                i += 4
                continue

        # 2. Check CHOICE block: 0xFFFA <cnt 1..8> <0000> <cnt ptrs>
        if w == 0xFFFA and i + 6 <= n_bytes:
            cnt = struct.unpack_from("<H", blob_eng, i + 2)[0]
            pad = struct.unpack_from("<H", blob_eng, i + 4)[0]
            if 1 <= cnt <= 8 and pad == 0:
                is_choice_block = True
                i += 6 + cnt * 4
                continue

        # 3. Known fixed-length opcodes
        if w in FIXED_ARG_OPCODES:
            step_words = FIXED_ARG_OPCODES[w]
            if w == 0xFFFC and i + 4 <= n_bytes:
                sp_id = struct.unpack_from("<H", blob_eng, i + 2)[0]
                current_speaker = SPEAKER_NAMES.get(sp_id, f"ID_{sp_id:04X}")
            i += step_words * 2
            continue

        if w in (0xFFE2, 0xFFE3, 0xFFE4, 0xFFE6):
            has_box = True
            i += 2
            continue

        if w in (0xFFFD, 0xFFFF):
            if w == 0xFFFF:
                is_choice_block = False
                has_box = False
            i += 2
            continue

        # 4. Can this word start a text run?
        # Inline tags 0xFFFB (<PLAYER>), 0xFFF4 (<VAR>), 0xFFF0, 0xFFF1, single eng, packed eng
        # Skip pure leading 0x0000 padding word between opcodes unless inside run
        def can_be_text_word(pos: int) -> bool:
            if pos + 2 > n_bytes:
                return False
            # Don't consume the low word of a RAM pointer!
            if pos + 4 <= n_bytes:
                hn = struct.unpack_from("<H", blob_eng, pos + 2)[0]
                if 0x8001 <= hn <= 0x801F:
                    return False
            ww = struct.unpack_from("<H", blob_eng, pos)[0]
            if ww in (0xFFFE, 0xFFFB, 0xFFF4, 0xFFF0, 0xFFF1):
                return True
            return is_single_eng(ww) or is_packed_eng(ww)

        # Skip runs of multiple 0x0000 padding between opcodes, EXCEPT keep a single 0x0000
        # if it directly precedes printable non-space text (e.g. " and", " is read", " Jenny")!
        if not can_be_text_word(i):
            i += 2
            continue
        if w == 0x0000 and not is_choice_block:
            if i + 2 >= n_bytes or not can_be_text_word(i + 2):
                i += 2
                continue
            w_nxt = struct.unpack_from("<H", blob_eng, i + 2)[0]
            if w_nxt in (0x0000, 0xFFFE, 0xFFFD, 0xFFFF):
                i += 2
                continue
            # Also skip leading 0x0000 after 0xFFFF / 0xFFEC / 0xFFEF / 0xFFF3 / 0xFFE1 / RAM ptrs unless immediately preceding real phrase
            prev_w2 = struct.unpack_from("<H", blob_eng, i - 2)[0] if i >= 2 else 0xFFFF
            if prev_w2 in (0xFFFF, 0xFFFD, 0xFFFE, 0x0000, 0xFFF3, 0xFFEC, 0xFFEE):
                i += 2
                continue

        # Collect maximal contiguous text run!
        run_start = i
        j = i
        while j + 2 <= n_bytes and can_be_text_word(j):
            j += 2

        # Do not include trailing spaces belonging to structural padding EXCEPT as cap_bytes!
        cap_bytes = j - run_start
        # Check if any byte changed vs original (or if not required)
        changed = (blob_eng[run_start:j] != blob_orig[run_start:j])
        words = list(rc.decode_words(blob_eng[run_start:j]))

        # Strip purely trailing space/FFFE ONLY if all-space padding at end before WAIT/END,
        # OR for dialogue preserve internal spacing and trim trailing ' ' after last newline/sentence
        raw_text, mode = decode_span_en(words)
        # Keep leading indentation on lines, strip ONLY trailing pure spaces at very end of run
        trimmed = "\n".join(ln.rstrip(" ") for ln in raw_text.split("\n")).rstrip("\n")
        # Wait: what if trailing `\n` was significant before `<WAIT>` or `<CHOICE>` or `<END>`?
        # Check if original run ended with `\n`! Preserve trailing `\n` if present before `<END>`/`<WAIT>`/`<CHOICE>`!
        had_trailing_nl = raw_text.rstrip(" ").endswith("\n")
        if had_trailing_nl:
            trimmed = raw_text.rstrip(" ")
        else:
            # rstrip spaces per line unless leading indent matters, keep clean text
            lines_t = raw_text.split("\n")
            trimmed = "\n".join(l.rstrip(" ") for l in lines_t).rstrip(" ")

        if (changed or not require_diff_overlap) and is_meaningful_english_run(trimmed):
            # Also exclude known untranslatable tokens or false positives
            idx_counter += 1
            next_w = struct.unpack_from("<H", blob_eng, j)[0] if j + 2 <= n_bytes else 0xFFFF
            prev_w = struct.unpack_from("<H", blob_eng, run_start - 2)[0] if run_start >= 2 else 0xFFFF
            is_dialogue_ctx = (
                mode in ("packed-8bit", "mixed")
                or has_box
                or next_w == 0xFFFD
                or (region in ("slot10_dialogue", "event_script", "exe_ally_dismiss", "exe_squala_mayu") and prev_w != 0xFFFA)
            )
            allow_pk = bool(mode in ("packed-8bit", "mixed") or (allow_packed_dialogue and is_dialogue_ctx))
            if is_choice_block and mode == "single-16bit":
                allow_pk = False

            m = measure_metrics(trimmed, widths)
            # Enforce PS1 dialogue box ceiling (<=3 lines, <=32 chars/line, <=224..256 px) when dialogue
            if region in ("slot10_dialogue", "event_script", "exe_ally_dismiss", "exe_squala_mayu") and not is_choice_block:
                max_c = 32
                max_l = max(3, m["max_lines"])
                max_px = max(224, m["en_max_px"] + 16)
            elif is_choice_block:
                max_c = max(16, m["en_max_chars"] + 2)
                max_l = max(m["max_lines"], len(raw_text.split("\n")))
                max_px = max(192, m["en_max_px"] + 16)
            else:
                max_c = max(m["en_max_chars"], cap_bytes // 2 if not allow_pk else cap_bytes)
                max_l = m["max_lines"]
                max_px = max(m["en_max_px"] + 16, 160 if m["en_max_px"] <= 160 else m["en_max_px"] + 8)

            # Determine safe pointer relocation info if record is in Slot 10 pool or Event Script
            entries.append({
                "id": f"{id_prefix}_{idx_counter:04d}",
                "target": target,
                "region": region,
                "offset": run_start,
                "cap_bytes": cap_bytes,
                "orig_mode": mode,
                "allow_packed": allow_pk,
                "trailing_nl": had_trailing_nl,
                "is_choice": is_choice_block,
                "max_lines": max_l,
                "max_chars_per_line": max_c,
                "max_px_per_line": max_px,
                "speaker": current_speaker,
                "en": trimmed,
                "es": "",
            })
        i = j

    return entries


def extract_all(orig_dir: Path, eng_dir: Path, out_dir: Path) -> None:
    orig_exe = (orig_dir / "SLPM_866.51").read_bytes()
    eng_exe = (eng_dir / "SLPM_866.51").read_bytes()
    orig_arc = (orig_dir / "FILE.ARC").read_bytes()
    eng_arc = (eng_dir / "FILE.ARC").read_bytes()
    widths = eng_exe[0x033918 : 0x033A18]
    arc_members = load_arc_members(eng_arc)

    batches: dict[str, list[dict]] = {f"b{k:02d}": [] for k in range(1, 18)}

    # =========================================================================
    # BATCH 01: SLPM_866.51 Menus, Hero, Districts, Pool, Ally Dismissals, Squala
    # =========================================================================
    b1: list[dict] = []
    fixed_exe_menus = [
        ("EXE_MENU_01", 0x000A28, 8,  True,  1, 6,  False),  # "Auto  " (packed)
        ("EXE_MENU_02", 0x000A30, 10, False, 1, 5,  False),  # "Items"
        ("EXE_MENU_03", 0x000A3C, 10, False, 1, 5,  False),  # "Equip"
        ("EXE_MENU_04", 0x000A48, 10, False, 1, 5,  False),  # "Skill"
        ("EXE_MENU_05", 0x000A54, 10, False, 1, 5,  False),  # "Stats"
        ("EXE_MENU_06", 0x000A60, 10, False, 1, 5,  False),  # "File "
        ("EXE_MENU_07", 0x000A6C, 10, False, 1, 5,  False),  # "Setup"
        ("EXE_MENU_08", 0x000A78, 10, False, 1, 5,  False),  # "Quest"
        ("EXE_MENU_09", 0x000A84, 30, False, 1, 15, True),   # "Equip?   Yes No"
        ("EXE_MENU_10", 0x000ACC, 8,  True,  1, 6,  False),  # "Reset " (packed)
        ("EXE_MENU_11", 0x000B28, 24, False, 1, 12, False),  # "Remove this?"
        ("EXE_HERO_NAME", 0x000FA8, 16, False, 1, 8, False), # "Hero    "
    ]
    for eid, off, blen, allow_pk, lines, maxc, keep_sp in fixed_exe_menus:
        e = make_fixed_entry(
            eid, "SLPM_866.51", "exe_menu", eng_exe, off, blen, widths,
            allow_packed=allow_pk, max_chars_cap=maxc, max_lines_cap=lines,
            keep_trailing_space=keep_sp,
        )
        if e:
            b1.append(e)

    # 8 Districts at 0x034700..0x03477F (16B each; NEVER touch 0x034780+!)
    for idx in range(8):
        off = 0x034700 + idx * 16
        # Find length up to 0xFFFF or 16 bytes (editable capacity = all 16 bytes ending at 0xFFFF? Wait: keep terminator at last 0xFFFF if room needed!)
        # Actually, let's check where 0xFFFF is or cap at 14 bytes (7 chars) leaving final 0xFFFF intact!
        w_d = list(rc.decode_words(eng_exe[off : off + 16]))
        end_w = w_d.index(0xFFFF) if 0xFFFF in w_d else 8
        e = make_fixed_entry(
            f"EXE_DISTRICT_{idx:02d}", "SLPM_866.51", "exe_district", eng_exe, off, end_w * 2, widths,
            allow_packed=False, max_chars_cap=7, max_px_cap=88, max_lines_cap=1,
        )
        if e:
            b1.append(e)

    b1.extend(scan_stream_entries(orig_exe, eng_exe, 0x033FFC, 0x034590, "SLPM_866.51", "exe_pool", widths, "EXE_POOL"))
    b1.extend(scan_stream_entries(orig_exe, eng_exe, 0x08245C, 0x082F70, "SLPM_866.51", "exe_ally_dismiss", widths, "EXE_ALLY"))
    b1.extend(scan_stream_entries(orig_exe, eng_exe, 0x088116, 0x08899E, "SLPM_866.51", "exe_squala_mayu", widths, "EXE_SQUALA"))
    batches["b01"] = b1

    # =========================================================================
    # BATCH 02: SLPM_866.51 Items/Weapons/Armor/Accessories/Notes (0x001AA4, 365)
    # =========================================================================
    b2: list[dict] = []
    for idx in range(365):
        base = 0x001AA4 + idx * 0xA4
        e_name = make_fixed_entry(
            f"EXE_ITEM_{idx:03d}_NAME", "SLPM_866.51", "item_name", eng_exe, base, 16, widths,
            allow_packed=False, max_chars_cap=8, max_px_cap=96, max_lines_cap=1,
        )
        if e_name and e_name["en"].strip() not in ("????", "TBD", ""):
            b2.append(e_name)
        desc_words = list(rc.decode_words(eng_exe[base + 0x14 : base + 0x78]))
        desc_txt, _ = decode_span_en(desc_words)
        cleaned_d = desc_txt.replace("\n", "").replace("?", "").strip()
        # Skip numeric password body ('18383') or '????' placeholders
        if cleaned_d and not cleaned_d.isdigit() and cleaned_d not in ("TBD",):
            e_desc = make_fixed_entry(
                f"EXE_ITEM_{idx:03d}_DESC", "SLPM_866.51", "item_desc", eng_exe, base + 0x14, 100, widths,
                allow_packed=False, max_chars_cap=16, max_px_cap=192, max_lines_cap=3,
                context=e_name["en"] if e_name else "",
            )
            if e_desc:
                b2.append(e_desc)
    batches["b02"] = b2

    # =========================================================================
    # BATCH 03: SLPM_866.51 65 Nen Skills & Descriptions (0x0108F0, 65)
    # =========================================================================
    b3: list[dict] = []
    for idx in range(65):
        base = 0x0108F0 + idx * 0x94
        e_name = make_fixed_entry(
            f"EXE_SKILL_{idx:02d}_NAME", "SLPM_866.51", "skill_name", eng_exe, base, 20, widths,
            allow_packed=False, max_chars_cap=10, max_px_cap=112, max_lines_cap=1,
        )
        if e_name:
            b3.append(e_name)
        e_desc = make_fixed_entry(
            f"EXE_SKILL_{idx:02d}_DESC", "SLPM_866.51", "skill_desc", eng_exe, base + 0x20, 100, widths,
            allow_packed=False, max_chars_cap=16, max_px_cap=192, max_lines_cap=3,
            context=e_name["en"] if e_name else "",
        )
        if e_desc:
            b3.append(e_desc)
    batches["b03"] = b3

    # =========================================================================
    # BATCH 04: FILE.ARC Slot 8 (Creation/Ending UI) & Slot 9 (Battle/Dungeon UI)
    # =========================================================================
    b4: list[dict] = []
    off8, sz8 = arc_members[8]
    eo8 = eng_arc[off8 : off8 + sz8]
    oo8 = orig_arc[off8 : off8 + sz8]
    # Exact UI prompt spans in Slot 8 (skipping keyboard grids, Kain, and MIPS hooks)
    b4.extend(scan_stream_entries(oo8, eo8, 0x000BB4, 0x000CC0, "SLOT_008", "slot8_ui", widths, "S8_UI", allow_packed_dialogue=False))
    b4.extend(scan_stream_entries(oo8, eo8, 0x004728, 0x004738, "SLOT_008", "slot8_ui", widths, "S8_YN", allow_packed_dialogue=False))
    b4.extend(scan_stream_entries(oo8, eo8, 0x0047DC, 0x004814, "SLOT_008", "slot8_ui", widths, "S8_WPN", allow_packed_dialogue=False))
    b4.extend(scan_stream_entries(oo8, eo8, 0x0048A0, 0x004A14, "SLOT_008", "slot8_ui", widths, "S8_END", allow_packed_dialogue=False))
    # Force all Slot 8 UI to single-16bit and drop pure numbers/placeholders if any slipped in
    b4 = [e for e in b4 if not e["en"].strip().isdigit()]
    for e in b4:
        e["allow_packed"] = False

    off9, sz9 = arc_members[9]
    eo9 = eng_arc[off9 : off9 + sz9]
    oo9 = orig_arc[off9 : off9 + sz9]
    s9_ranges = [
        (0x0004D0, 0x0004E0),
        (0x000A60, 0x000A72),
        (0x005D56, 0x005D7C),
        (0x0075BE, 0x007600),
        (0x0086C8, 0x0086E2),
        (0x05B758, 0x05B782),
        (0x05C038, 0x05C96E),
        (0x05D248, 0x05D2F6),
    ]
    for ri, (rs, re) in enumerate(s9_ranges):
        b4.extend(scan_stream_entries(oo9, eo9, rs, re, "SLOT_009", "slot9_battle", widths, f"S9_R{ri}"))
    batches["b04"] = b4

    # =========================================================================
    # BATCH 05: FILE.ARC Slot 10 Pre-Pool (UI, MemCard, Dungeons, Shops, Quests)
    # =========================================================================
    off10, sz10 = arc_members[10]
    eo10 = eng_arc[off10 : off10 + sz10]
    oo10 = orig_arc[off10 : off10 + sz10]
    b5: list[dict] = []

    # Dungeon names @ +0x0146B0 (stride 0x2C, first 16B) up to C. Horn
    for idx in range(72):
        d_off = 0x0146B0 + idx * 0x2C
        if eo10[d_off : d_off + 16] == oo10[d_off : d_off + 16]:
            continue
        w_d = list(rc.decode_words(eo10[d_off : d_off + 18]))
        end_w = w_d.index(0xFFFF) if 0xFFFF in w_d else 8
        e = make_fixed_entry(
            f"S10_DUNGEON_{idx:02d}", "SLOT_010", "slot10_dungeon", eo10, d_off, min(end_w, 8) * 2, widths,
            allow_packed=False, max_chars_cap=8, max_px_cap=96, max_lines_cap=1,
        )
        if e:
            b5.append(e)

    # 66 Quest Board titles @ +0x019800 (stride 0x5C, +0x04..+0x24 = 32B)
    for idx in range(66):
        q_off = 0x019800 + idx * 0x5C + 4
        if eo10[q_off : q_off + 32] != oo10[q_off : q_off + 32]:
            e = make_fixed_entry(
                f"S10_QUEST_{idx:02d}_TITLE", "SLOT_010", "slot10_quest_title", eo10, q_off, 32, widths,
                allow_packed=False, max_chars_cap=16, max_px_cap=160, max_lines_cap=1,
            )
            if e:
                b5.append(e)

    # Fix ZeroHash leftover kanji `0x0124` in 'I see<0124>' at +0x016032..0x016EF0 before extracting!
    eo10_clean = bytearray(eo10)
    for k_off in (0x016034, 0x01604C, 0x016064, 0x016ECC, 0x016EE0, 0x016EF4):
        for p in range(k_off - 8, k_off + 12, 2):
            if struct.unpack_from("<H", eo10_clean, p)[0] == 0x0124:
                struct.pack_into("<H", eo10_clean, p, 0x0000)

    # Fixed 12-byte hub tab labels (+0x0054..+0x00B4, preserving 2-byte spacing words before each!)
    hub_tabs = [
        ("S10_TAB_SHOP",  0x000054),
        ("S10_TAB_TAVRN", 0x000064),
        ("S10_TAB_DOJO",  0x000074),
        ("S10_TAB_ASSOC", 0x000084),
        ("S10_TAB_BAR",   0x000094),
        ("S10_TAB_INFO",  0x0000A4),
        ("S10_TAB_PAGE",  0x0000B4),
    ]
    for tid, toff in hub_tabs:
        e = make_fixed_entry(
            tid, "SLOT_010", "slot10_ui", eo10, toff, 12, widths,
            allow_packed=False, max_chars_cap=6, max_lines_cap=1,
        )
        if e:
            b5.append(e)

    s10_pre_ranges = [
        ("UI", 0x0000C4, 0x0003B0, False),
        ("MC", 0x00087A, 0x001176, False),
        ("SH1", 0x0154D4, 0x01552C, False),
        ("SH2", 0x01556E, 0x0172B2, False),
        ("PWD", 0x01895C, 0x018B5C, False),
        ("CYB", 0x0191B0, 0x0196B6, False),
        ("RMV", 0x046024, 0x046074, False),
        ("BAG", 0x0481A0, 0x0484B8, False),
    ]
    for tag, rs, re, allow_pk in s10_pre_ranges:
        b5.extend(scan_stream_entries(oo10, bytes(eo10_clean), rs, re, "SLOT_010", f"slot10_{tag.lower()}", widths, f"S10_{tag}", allow_packed_dialogue=allow_pk))
    # Info-source names live in zero-padded fields, outside the script text pools.
    for index, offset in enumerate((0x18FA4, 0x1909C, 0x19154), 1):
        entry = make_fixed_entry(
            f"S10_TAVERN_SOURCE_{index:02}", "SLOT_010", "slot10_tavern_source",
            eo10, offset, 14, widths, allow_packed=False, max_chars_cap=7,
            max_px_cap=83, max_lines_cap=1,
        )
        if entry:
            b5.append(entry)
    batches["b05"] = b5

    # =========================================================================
    # BATCHES 06..12: FILE.ARC Slot 10 Dialogue Pool (+0x04B67A..+0x0790B8)
    # =========================================================================
    s10_pool = scan_stream_entries(oo10, eo10, 0x04B67A, 0x0790B8, "SLOT_010", "slot10_dialogue", widths, "S10_DLG", allow_packed_dialogue=True)
    n6 = (len(s10_pool) + 6) // 7
    for k in range(7):
        batches[f"b{6+k:02d}"] = s10_pool[k * n6 : (k + 1) * n6]

    # =========================================================================
    # BATCHES 13..17: FILE.ARC Event Scripts (Slots 882..978, 85 changed scripts)
    # =========================================================================
    BASE_EV = 0x80173FF8
    ev_all: list[dict] = []
    for slot in range(882, 979):
        if slot not in arc_members:
            continue
        off, sz = arc_members[slot]
        eo = eng_arc[off : off + sz]
        oo = orig_arc[off : off + sz]
        if eo == oo:
            continue
        c_ptrs = [
            struct.unpack_from("<I", eo, o)[0] - BASE_EV
            for o in range(0, sz - 4, 4)
            if oo[o : o + 4] != eo[o : o + 4]
            and 0x80174000 <= struct.unpack_from("<I", eo, o)[0] < 0x80174000 + sz
        ]
        if c_ptrs:
            t_start = max(0, min(c_ptrs) - 4)
        else:
            diffs = [idx for idx in range(sz) if eo[idx] != oo[idx]]
            t_start = diffs[0] & ~1
        ev_all.extend(
            scan_stream_entries(
                oo, eo, t_start, sz, f"SLOT_{slot:03d}", "event_script", widths,
                f"EV{slot}", allow_packed_dialogue=True, require_diff_overlap=True,
            )
        )
    n5 = (len(ev_all) + 4) // 5
    for k in range(5):
        batches[f"b{13+k:02d}"] = ev_all[k * n5 : (k + 1) * n5]

    batches_dir = out_dir / "batches"
    batches_dir.mkdir(parents=True, exist_ok=True)
    names = {
        "b01": "batch_01_exe_core.json",
        "b02": "batch_02_exe_items.json",
        "b03": "batch_03_exe_skills.json",
        "b04": "batch_04_slot8_slot9_ui.json",
        "b05": "batch_05_slot10_prepool.json",
        "b06": "batch_06_slot10_dlg1.json",
        "b07": "batch_07_slot10_dlg2.json",
        "b08": "batch_08_slot10_dlg3.json",
        "b09": "batch_09_slot10_dlg4.json",
        "b10": "batch_10_slot10_dlg5.json",
        "b11": "batch_11_slot10_dlg6.json",
        "b12": "batch_12_slot10_dlg7.json",
        "b13": "batch_13_events1.json",
        "b14": "batch_14_events2.json",
        "b15": "batch_15_events3.json",
        "b16": "batch_16_events4.json",
        "b17": "batch_17_events5.json",
    }
    total = 0
    for key, fname in names.items():
        items = batches[key]
        for entry in items:
            if any(ch in entry["en"] for ch in "「」『』ΣΩαβ—·"):
                raise AssertionError(f"Non-English/header noise symbol leaked into {entry['id']}: {entry['en']!r}")
        total += len(items)
        (batches_dir / fname).write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  {fname:30s}: {len(items):4d} entries")
    print(f"Total extracted entries: {total} (0 noise/header leaks)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig-dir", type=Path, required=True)
    ap.add_argument("--eng-dir", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    extract_all(args.orig_dir, args.eng_dir, args.out_dir)


if __name__ == "__main__":
    main()
