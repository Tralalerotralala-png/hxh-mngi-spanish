#!/usr/bin/env python3
"""End-to-end Spanish patch builder and verifier for Hunter x Hunter: Maboroshi no Greed Island.

Builds:
  1. Font-patched FILE.ARC Slot 2 (16 Spanish glyphs in low-2bpp plane, 0 high-2bpp kanji bits touched)
     + updated 256-byte VWF width table in SLPM_866.51 (+0x033918).
  2. Full Spanish text reinsertion across SLPM_866.51, FILE.ARC Slots 8/9/10, and 85 Event Scripts
     (Slots 882..978) from translation_data/batches/batch_*.json.
  3. Playable MODE2/2352 Form 1 PlayStation image with regenerated EDC/ECC via rebuild_iso.py.
  4. Standalone xdelta3 patch against clean Redump NTSC-J SLPM-86651 (original.bin).

With --verify, reconstructs roundtrip.bin from original.bin + .xdelta and verifies:
  - Exact SHA-256 bit-identity between built ISO and xdelta3-reconstructed roundtrip.bin.
  - MODE2 Form 1 sync/mode/form + regenerated EDC/ECC on every modified sector.
  - Exact SYSTEM.CNF and 3MIN.DAT parity vs original.bin.
  - Exact FILE.ARC directory parity vs English v1.1 baseline and 0 high-2bpp kanji changes in Slot 2.
  - Exact binary re-decode parity across all 5,579 translated records directly from roundtrip.bin.
  - Visual PNG screen previews rendered directly from roundtrip.bin's Slot 2 bitmap font + VWF widths.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import extract_iso
import patch_spanish_font as psf
from patch_title_menu import ATLASES, patch_title_menu
import rebuild_iso
import record_codec as rc
import reinsert_all_text as rein
import unecm

SECTOR_SIZE = 2352
VERIFY_CHUNK_SECTORS = 256
VWF_WIDTH_TABLE_OFFSET = 0x033918
EXTRACT_STAMP_NAME = ".source_sha256"
# Published Redump identity for SLPM-86651 original.bin (README / patch/README_PATCH.md).
REDUMP_ORIGINAL_SIZE = 129_124_800
REDUMP_ORIGINAL_SHA256 = "5cfd55a181fa9a453039487a244c8937f6c348b230c14d9b74eec5373195a87b"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_original_dump(
    path: Path,
    *,
    expected_size: int = REDUMP_ORIGINAL_SIZE,
    expected_sha256: str = REDUMP_ORIGINAL_SHA256,
) -> str:
    """Refuse to proceed unless `path` matches the published Redump size and SHA-256."""
    if not path.is_file():
        raise FileNotFoundError(f"original.bin not found: {path}")
    size = path.stat().st_size
    if size != expected_size:
        raise ValueError(
            f"{path} size {size} does not match published Redump size {expected_size}"
        )
    digest = sha256_file(path)
    if digest.lower() != expected_sha256.lower():
        raise ValueError(
            f"{path} SHA-256 {digest} does not match published Redump SHA-256 {expected_sha256}"
        )
    return digest


def ensure_extracted(bin_path: Path, out_dir: Path) -> dict[str, Path]:
    needed = ("SYSTEM.CNF", "SLPM_866.51", "FILE.ARC", "3MIN.DAT")
    source_sha = sha256_file(bin_path)
    stamp_path = out_dir / EXTRACT_STAMP_NAME
    cached = (
        all((out_dir / name).is_file() for name in needed)
        and stamp_path.is_file()
        and stamp_path.read_text(encoding="utf-8").strip().lower() == source_sha
    )
    if not cached:
        extract_iso.extract(bin_path, out_dir)
        stamp_path.write_text(source_sha + "\n", encoding="utf-8")
    return {name: out_dir / name for name in needed}


def verify_all_modified_sectors_ecc(orig_bin: Path, built_bin: Path) -> tuple[int, int]:
    orig_size = orig_bin.stat().st_size
    built_size = built_bin.stat().st_size
    if orig_size != built_size or built_size % SECTOR_SIZE != 0:
        raise AssertionError(f"ISO size mismatch: orig={orig_size}, built={built_size}")
    total_sectors = built_size // SECTOR_SIZE
    modified = 0
    with orig_bin.open("rb") as fo, built_bin.open("rb") as fb:
        lba = 0
        while lba < total_sectors:
            count = min(VERIFY_CHUNK_SECTORS, total_sectors - lba)
            original_chunk = fo.read(count * SECTOR_SIZE)
            built_chunk = fb.read(count * SECTOR_SIZE)
            if original_chunk == built_chunk:
                lba += count
                continue

            # Only split the relatively rare differing block into sectors.
            # Unchanged blocks avoid Python-level per-sector work while every
            # modified sector still receives the same strict ECC validation.
            for index in range(count):
                start = index * SECTOR_SIZE
                so = original_chunk[start : start + SECTOR_SIZE]
                sb = built_chunk[start : start + SECTOR_SIZE]
                if so == sb:
                    continue
                sector_lba = lba + index
                modified += 1
                extract_iso.validate_mode2_form1_sector(sb, sector_lba)
                recomputed = bytearray(sb)
                unecm.eccedc_generate(recomputed, 2)
                if bytes(recomputed) != sb:
                    raise AssertionError(
                        f"MODE2 Form 1 EDC/ECC mismatch at modified LBA {sector_lba}"
                    )
            lba += count
    return total_sectors, modified


def normalize_decoded_for_compare(text: str, entry: dict) -> str:
    if entry.get("fixed_pad_lines"):
        return "\n".join(line.rstrip(" ") for line in text.split("\n")).rstrip("\n")
    if text.endswith("\n"):
        return text[:-1].rstrip(" ") + "\n"
    return text.rstrip(" ")


def verify_binary_text_redecode(exe_bytes: bytes, arc_bytes: bytes, batches_dir: Path) -> tuple[int, int]:
    members = rein.load_arc_members(arc_bytes)
    slot_cache: dict[int, bytes] = {}
    checked = 0
    unknown_total = 0

    for bp in sorted(batches_dir.glob("batch_*.json")):
        entries = json.loads(bp.read_text(encoding="utf-8"))
        for entry in entries:
            target = entry["target"]
            off = entry["offset"]
            cap = entry["cap_bytes"]
            if target == "SLPM_866.51":
                blob = exe_bytes[off : off + cap]
            elif target.startswith("SLOT_"):
                slot = int(target.split("_")[1])
                if slot not in slot_cache:
                    so, sz = members[slot]
                    slot_cache[slot] = arc_bytes[so : so + sz]
                blob = slot_cache[slot][off : off + cap]
            else:
                raise ValueError(f"Unknown target {target}")

            words = rc.decode_words(blob)
            res = rc.decode_text_detailed(words, glyph_table=rc.GLYPH_TABLE)
            unknown_total += res.unknown_words
            if res.unknown_words > 0:
                raise AssertionError(
                    f"{entry['id']} ({target}+0x{off:X}): decoded {res.unknown_words} unknown words: {res.text!r}"
                )

            expected = entry["es"]
            if entry.get("trailing_nl") and not expected.endswith("\n"):
                expected = expected + "\n"

            got_norm = normalize_decoded_for_compare(res.text, entry)
            exp_norm = normalize_decoded_for_compare(expected, entry)
            if got_norm != exp_norm:
                raise AssertionError(
                    f"Re-decode mismatch at {entry['id']} ({target}+0x{off:X}):\n"
                    f"  expected: {exp_norm!r}\n"
                    f"  decoded : {got_norm!r}\n"
                    f"  raw_dec : {res.text!r}"
                )
            checked += 1
    return checked, unknown_total


def render_text_panel(
    slot2: bytes,
    widths: bytes,
    title: str,
    lines: list[str],
    out_path: Path,
    box_w: int = 340,
    scale: int = 2,
) -> None:
    from PIL import Image

    char_to_gid = {ch: gid for gid, ch in rc.GLYPH_TABLE.items()}
    palette = {
        0: (16, 22, 46),
        1: (244, 246, 252),
        2: (158, 174, 210),
        3: (64, 80, 120),
    }
    title_palette = {
        0: (28, 42, 86),
        1: (255, 226, 122),
        2: (210, 170, 74),
        3: (96, 76, 36),
    }

    pad_x = 14
    pad_y = 12
    line_h = 18
    header_h = 26
    box_h = header_h + pad_y * 2 + max(1, len(lines)) * line_h
    img = Image.new("RGB", (box_w, box_h), (16, 22, 46))
    px = img.load()

    for x in range(box_w):
        for y in range(header_h):
            px[x, y] = (28, 42, 86)
        px[x, 0] = (170, 194, 236)
        px[x, box_h - 1] = (170, 194, 236)
        px[x, header_h] = (110, 134, 182)
    for y in range(box_h):
        px[0, y] = (170, 194, 236)
        px[box_w - 1, y] = (170, 194, 236)

    def draw_str(text: str, x0: int, y0: int, pal: dict[int, tuple[int, int, int]]) -> None:
        cx = x0
        for ch in text:
            if ch == "\n":
                continue
            gid = char_to_gid.get(ch)
            if gid is None:
                cx += 6
                continue
            tile = psf.read_low2bpp_tile(slot2, gid)
            w = widths[gid] if gid < len(widths) else 10
            if w == 0:
                w = 8
            for ty in range(16):
                for tx in range(16):
                    v = tile[ty][tx]
                    if v != 0:
                        dx, dy = cx + tx, y0 + ty
                        if 1 <= dx < box_w - 1 and 1 <= dy < box_h - 1:
                            px[dx, dy] = pal[v]
            cx += w

    draw_str(title, pad_x, 5, title_palette)
    for idx, line in enumerate(lines):
        draw_str(line, pad_x, header_h + pad_y + idx * line_h, palette)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.resize((box_w * scale, box_h * scale), Image.NEAREST).save(out_path)


def render_game_previews(
    exe_bytes: bytes,
    arc_bytes: bytes,
    batches_dir: Path,
    preview_dir: Path,
) -> list[Path]:
    members = rein.load_arc_members(arc_bytes)
    s2_off, s2_sz = members[2]
    slot2 = arc_bytes[s2_off : s2_off + s2_sz]
    widths = exe_bytes[VWF_WIDTH_TABLE_OFFSET : VWF_WIDTH_TABLE_OFFSET + 256]

    by_id: dict[str, str] = {}
    slot_cache: dict[int, bytes] = {}
    for bp in sorted(batches_dir.glob("batch_*.json")):
        for entry in json.loads(bp.read_text(encoding="utf-8")):
            target = entry["target"]
            off = entry["offset"]
            cap = entry["cap_bytes"]
            if target == "SLPM_866.51":
                blob = exe_bytes[off : off + cap]
            else:
                slot = int(target.split("_")[1])
                if slot not in slot_cache:
                    so, sz = members[slot]
                    slot_cache[slot] = arc_bytes[so : so + sz]
                blob = slot_cache[slot][off : off + cap]
            res = rc.decode_text_detailed(rc.decode_words(blob), glyph_table=rc.GLYPH_TABLE)
            by_id[entry["id"]] = normalize_decoded_for_compare(res.text, entry).rstrip("\n")

    def clean_tags(s: str) -> str:
        return (
            s.replace("<VAR><PLAYER>", "Gon")
            .replace("<PLAYER>", "Gon")
            .replace("<VAR>", "")
            .replace("<FFF0>", "120")
            .replace("<FFF1>", "30")
            .replace("<TAG_FFF7>", "Espada")
        )

    screens = [
        (
            "01_menu_y_distritos.png",
            "Menú Principal y Distritos (SLPM_866.51)",
            [
                f"Héroe: {clean_tags(by_id['EXE_HERO_NAME'])}  |  {clean_tags(by_id['EXE_MENU_01'])}",
                f"Dist.: {clean_tags(by_id['EXE_DISTRICT_00'])}, {clean_tags(by_id['EXE_DISTRICT_01'])}, {clean_tags(by_id['EXE_DISTRICT_02'])}, {clean_tags(by_id['EXE_DISTRICT_03'])}",
                f"       {clean_tags(by_id['EXE_DISTRICT_04'])}, {clean_tags(by_id['EXE_DISTRICT_05'])}, {clean_tags(by_id['EXE_DISTRICT_06'])}, {clean_tags(by_id['EXE_DISTRICT_07'])}",
                "---",
                *clean_tags(by_id["EXE_POOL_0002"]).split("\n"),
                "---",
                *clean_tags(by_id["EXE_SQUALA_0005"]).split("\n"),
            ],
        ),
        (
            "02_objetos_y_habilidades.png",
            "Objetos, Habilidades Nen y Combate",
            [
                f"Objeto: {clean_tags(by_id['EXE_ITEM_001_NAME'])}  |  {clean_tags(by_id['EXE_ITEM_025_NAME'])}",
                *clean_tags(by_id["EXE_ITEM_001_DESC"]).split("\n"),
                "---",
                f"Habilidad: {clean_tags(by_id['EXE_SKILL_00_NAME'])} / {clean_tags(by_id['EXE_SKILL_10_NAME'])}",
                *clean_tags(by_id["EXE_SKILL_00_DESC"]).split("\n"),
                "---",
                f"Combate: {clean_tags(by_id['S9_R5_0002'])}  |  {clean_tags(by_id['S9_R6_0039'])}",
            ],
        ),
        (
            "03_misiones_y_tiendas.png",
            "Tablón de Misiones, Pestañas y Tiendas (Slot 10)",
            [
                f"Pestañas: {clean_tags(by_id['S10_TAB_SHOP']).strip()} | {clean_tags(by_id['S10_TAB_TAVRN']).strip()} | {clean_tags(by_id['S10_TAB_DOJO']).strip()}",
                f"Misión 1: {clean_tags(by_id['S10_QUEST_00_TITLE'])}",
                f"Misión 2: {clean_tags(by_id['S10_QUEST_01_TITLE'])}",
                f"Mazmorras: {clean_tags(by_id['S10_DUNGEON_00'])}, {clean_tags(by_id['S10_DUNGEON_31'])}, {clean_tags(by_id['S10_DUNGEON_70'])}",
                "---",
                *clean_tags(by_id["S10_SH2_0001"]).split("\n"),
                *clean_tags(by_id["S10_DLG_0001"]).split("\n"),
            ],
        ),
        (
            "04_dialogo_personajes.png",
            "Diálogos de Personajes (Slot 10)",
            [
                "[Gon / Killua / Wing / Zushi]",
                *clean_tags(by_id["S10_DLG_0871"]).split("\n"),
                "---",
                *clean_tags(by_id["S10_DLG_1308"]).split("\n"),
                *clean_tags(by_id["S10_DLG_1312"]).split("\n"),
                "---",
                *clean_tags(by_id["S10_DLG_1625"]).split("\n"),
            ],
        ),
        (
            "05_informante_y_eventos.png",
            "Mil Oídos y Eventos de Mazmorra (Slots 882-970)",
            [
                *clean_tags(by_id["S10_DLG_2968"]).split("\n"),
                "---",
                *clean_tags(by_id["EV883_0030"]).split("\n"),
                "---",
                *clean_tags(by_id["EV907_0042"]).split("\n"),
                *clean_tags(by_id["EV919_0025"]).split("\n"),
            ],
        ),
        (
            "06_jefe_final_edmond_jel.png",
            "Escena Final: Edmond Jel (Slot 978)",
            [
                *clean_tags(by_id["EV978_0001"]).split("\n"),
                "---",
                *clean_tags(by_id["EV978_0031"]).split("\n"),
                *clean_tags(by_id["EV978_0036"]).split("\n"),
                "---",
                *clean_tags(by_id["EV978_0023"]).split("\n"),
                *clean_tags(by_id["EV978_0024"]).split("\n"),
                *clean_tags(by_id["EV978_0047"]).split("\n"),
            ],
        ),
    ]

    paths: list[Path] = []
    for filename, title, lines in screens:
        out_p = preview_dir / filename
        render_text_panel(slot2, widths, title, lines, out_p)
        paths.append(out_p)

    cmp_p = preview_dir / "00_spanish_glyphs_comparison.png"
    dlg_p = preview_dir / "00_spanish_glyphs_sample.png"
    psf.render_verification_images(slot2, widths, cmp_p, dlg_p)
    paths.extend([cmp_p, dlg_p])
    return paths


def build_and_verify(args: argparse.Namespace) -> dict:
    orig_sha = verify_original_dump(args.original_bin)

    work_dir: Path = args.work_dir
    work_dir.mkdir(parents=True, exist_ok=True)

    orig_ext = ensure_extracted(args.original_bin, work_dir / "extracted_original")
    eng_ext = ensure_extracted(args.english_bin, work_dir / "extracted_english")

    exe_eng = eng_ext["SLPM_866.51"].read_bytes()
    arc_eng = eng_ext["FILE.ARC"].read_bytes()
    arc_orig = orig_ext["FILE.ARC"].read_bytes()

    # Step 1: Patch Spanish bitmap font into FILE.ARC Slot 2 & widths into SLPM_866.51
    eng_members = rein.load_arc_members(arc_eng)
    s2_off, s2_sz = eng_members[2]
    slot2_patched, exe_font_patched = psf.apply_font_patch(arc_eng[s2_off : s2_off + s2_sz], exe_eng)
    arc_font_patched = bytearray(arc_eng)
    arc_font_patched[s2_off : s2_off + s2_sz] = slot2_patched

    patch_title_menu(arc_font_patched, eng_members[32], args.preview_dir)

    # Step 2: Reinsert all 17 Spanish translation batches
    exe_final, arc_final, stats = rein.apply_batches(
        exe_font_patched, bytes(arc_font_patched), args.batches_dir, use_english=False
    )
    if stats["overflows"]:
        raise RuntimeError(f"Reinsertion overflows: {stats['overflows'][:10]}")
    if stats["patched"] != stats["total"] or stats["total"] != 5582:
        raise RuntimeError(f"Expected 5582/5582 patched, got {stats['patched']}/{stats['total']}")
    print(
        f"[BUILD] Reinserted {stats['patched']}/{stats['total']} entries "
        f"(overflows=0, max_pad_words={stats['max_pad_words']})"
    )

    files_dir = work_dir / "files"
    files_dir.mkdir(parents=True, exist_ok=True)
    (files_dir / "SLPM_866.51").write_bytes(exe_final)
    (files_dir / "FILE.ARC").write_bytes(arc_final)

    # Step 3: Rebuild MODE2/2352 Form 1 ISO with regenerated EDC/ECC
    args.out_iso.parent.mkdir(parents=True, exist_ok=True)
    rebuild_iso.rebuild(args.english_bin, args.out_iso, files_dir)
    built_sha = sha256_file(args.out_iso)
    print(f"[BUILD] Original JP BIN SHA-256 : {orig_sha}")
    print(f"[BUILD] Spanish ISO SHA-256     : {built_sha}")

    # Step 4: Generate standalone xdelta3 patch against clean Redump original.bin
    args.out_xdelta.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["xdelta3", "-9", "-f", "-e", "-s", str(args.original_bin), str(args.out_iso), str(args.out_xdelta)],
        check=True,
    )
    xdelta_sha = sha256_file(args.out_xdelta)
    xdelta_size = args.out_xdelta.stat().st_size
    print(f"[BUILD] xdelta3 patch           : {args.out_xdelta} ({xdelta_size:,} bytes, SHA-256 {xdelta_sha})")

    summary: dict = {
        "entries_patched": stats["patched"],
        "entries_total": stats["total"],
        "max_pad_words": stats["max_pad_words"],
        "original_sha256": orig_sha,
        "spanish_iso_sha256": built_sha,
        "xdelta_size": xdelta_size,
        "xdelta_sha256": xdelta_sha,
    }

    if args.verify:
        roundtrip_iso = work_dir / "roundtrip.bin"
        subprocess.run(
            ["xdelta3", "-d", "-f", "-s", str(args.original_bin), str(args.out_xdelta), str(roundtrip_iso)],
            check=True,
        )
        rt_sha = sha256_file(roundtrip_iso)
        if rt_sha != built_sha:
            raise AssertionError(f"xdelta3 roundtrip SHA-256 mismatch: {rt_sha} != {built_sha}")
        print(f"[VERIFY] xdelta3 roundtrip SHA-256 bit-identical: {rt_sha}")

        total_sectors, modified_sectors = verify_all_modified_sectors_ecc(args.original_bin, roundtrip_iso)
        print(f"[VERIFY] MODE2/2352 Form 1 EDC/ECC valid on all {modified_sectors:,}/{total_sectors:,} modified sectors")

        rt_ext = ensure_extracted(roundtrip_iso, work_dir / "extracted_roundtrip")
        for untouched in ("SYSTEM.CNF", "3MIN.DAT"):
            if rt_ext[untouched].read_bytes() != orig_ext[untouched].read_bytes():
                raise AssertionError(f"{untouched} changed vs original.bin!")
        print("[VERIFY] SYSTEM.CNF and 3MIN.DAT match original.bin bit-for-bit")

        rt_exe = rt_ext["SLPM_866.51"].read_bytes()
        rt_arc = rt_ext["FILE.ARC"].read_bytes()

        rt_members = rein.load_arc_members(rt_arc)
        if rt_members != eng_members:
            raise AssertionError("FILE.ARC directory table changed vs English v1.1 baseline!")
        print(f"[VERIFY] FILE.ARC directory intact ({len(rt_members)} members)")
        title_offset = rt_members[32][0]
        for offset, size, _, _ in ATLASES:
            start = title_offset + offset
            end = start + size
            if rt_arc[start:end] != arc_final[start:end] or rt_arc[start:end] == arc_eng[start:end]:
                raise AssertionError(f"Title texture did not survive rebuild at Slot 32 +0x{offset:X}")
        print("[VERIFY] Both Spanish title textures survived the disc round-trip")

        orig_members = rein.load_arc_members(arc_orig)
        os2_off, os2_sz = orig_members[2]
        rs2_off, rs2_sz = rt_members[2]
        if os2_sz != rs2_sz:
            raise AssertionError(f"Slot 2 size mismatch: {rs2_sz} != {os2_sz}")
        orig_s2 = arc_orig[os2_off : os2_off + os2_sz]
        rt_s2 = rt_arc[rs2_off : rs2_off + rs2_sz]
        kanji_diffs = sum(1 for a, b in zip(orig_s2, rt_s2) if (a & 0xCC) != (b & 0xCC))
        if kanji_diffs != 0:
            raise AssertionError(f"Slot 2 high-2bpp kanji bits altered in {kanji_diffs} bytes!")
        print(f"[VERIFY] Slot 2 high-2bpp kanji bits untouched (0/{rs2_sz:,} bytes altered)")

        for ch, gid in rc.SPANISH_GLYPH_SLOTS.items():
            got_w = rt_exe[VWF_WIDTH_TABLE_OFFSET + gid]
            exp_w = rc.SPANISH_GLYPH_WIDTHS[gid]
            if got_w != exp_w:
                raise AssertionError(f"Width mismatch for {ch!r} (0x{gid:02X}): {got_w} != {exp_w}")
        print(f"[VERIFY] All {len(rc.SPANISH_GLYPH_SLOTS)} Spanish VWF widths verified at SLPM_866.51+0x{VWF_WIDTH_TABLE_OFFSET:X}")

        checked, unknown_total = verify_binary_text_redecode(rt_exe, rt_arc, args.batches_dir)
        print(f"[VERIFY] Re-decoded {checked}/{stats['total']} Spanish records directly from roundtrip.bin (mismatches=0, unknown_words={unknown_total})")

        if args.preview_dir:
            previews = render_game_previews(rt_exe, rt_arc, args.batches_dir, args.preview_dir)
            print(f"[VERIFY] Rendered {len(previews)} PNG previews -> {args.preview_dir}")
            summary["previews"] = [str(p) for p in previews]

        summary.update(
            {
                "roundtrip_sha256": rt_sha,
                "total_sectors": total_sectors,
                "modified_sectors": modified_sectors,
                "kanji_diffs": kanji_diffs,
                "redecoded_records": checked,
                "unknown_words": unknown_total,
            }
        )

    return summary


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--original-bin", type=Path, required=True, help="Clean Redump NTSC-J SLPM-86651 .bin")
    ap.add_argument("--english-bin", type=Path, required=True, help="English v1.1 baseline .bin")
    ap.add_argument("--batches-dir", type=Path, default=Path("translation_data/batches"))
    ap.add_argument("--work-dir", type=Path, required=True)
    ap.add_argument("--out-iso", type=Path, required=True)
    ap.add_argument("--out-xdelta", type=Path, required=True)
    ap.add_argument("--preview-dir", type=Path, default=None)
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    summary = build_and_verify(args)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
