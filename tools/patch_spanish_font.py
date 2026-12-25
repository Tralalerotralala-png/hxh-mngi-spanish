#!/usr/bin/env python3
"""Inject crisp 2bpp Spanish glyphs into FILE.ARC Slot 2 and update VWF widths in SLPM_866.51.

Dual-plane packing in FILE.ARC Slot 2 (0x00013800, 100,352 bytes):
- Each byte holds 2 horizontal pixels (4 bits per pixel: low nibble = even x, high nibble = odd x).
- Low 2 bits per nibble (b & 0x33) hold Page 0 (0x00..0xFF, proportional English/Spanish font).
- High 2 bits per nibble (b & 0xCC) hold the Japanese kanji CLUT plane and MUST be preserved bit-for-bit!
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import record_codec as rc

FONT_SLOT_INDEX = 2
WIDTH_TABLE_OFFSET = 0x033918
SLOT2_WIDTH = 256
SLOT2_STRIDE = 0x80
TILE_W = 16
TILE_H = 16

BASE_SOURCES = {
    "á": 0x3C,  # a
    "é": 0x40,  # e
    "í": 0x44,  # i
    "ó": 0x4A,  # o
    "ú": 0x50,  # u
    "ü": 0x50,  # u
    "ñ": 0x49,  # n
    "¡": 0x04,  # !
    "Á": 0x1C,  # A
    "É": 0x20,  # E
    "Í": 0x24,  # I
    "Ó": 0x2A,  # O
    "Ú": 0x30,  # U
    "Ü": 0x30,  # U
    "Ñ": 0x29,  # N
    "¿": 0x03,  # ?
}


def read_low2bpp_tile(slot2: bytes, gid: int) -> list[list[int]]:
    row, col = divmod(gid, 16)
    grid = [[0] * 16 for _ in range(16)]
    for y in range(16):
        base = (row * 16 + y) * SLOT2_STRIDE + col * 8
        for x in range(8):
            b = slot2[base + x]
            grid[y][x * 2] = b & 0x03
            grid[y][x * 2 + 1] = (b >> 4) & 0x03
    return grid


def write_low2bpp_tile(slot2: bytearray, gid: int, grid: list[list[int]]) -> None:
    row, col = divmod(gid, 16)
    for y in range(16):
        base = (row * 16 + y) * SLOT2_STRIDE + col * 8
        for x in range(8):
            p0 = grid[y][x * 2] & 0x03
            p1 = grid[y][x * 2 + 1] & 0x03
            orig_hi = slot2[base + x] & 0xCC
            slot2[base + x] = orig_hi | p0 | (p1 << 4)


def stamp_pattern(grid: list[list[int]], x0: int, y0: int, rows: list[str]) -> None:
    lut = {".": 0, "1": 1, "2": 2, "#": 3}
    for dy, r in enumerate(rows):
        yy = y0 + dy
        if not (0 <= yy < 16):
            continue
        for dx, ch in enumerate(r):
            xx = x0 + dx
            if 0 <= xx < 16 and ch in lut:
                val = lut[ch]
                if val > 0:
                    grid[yy][xx] = val


def rotate_180_crop(src: list[list[int]], y_min: int, y_max: int, x_min: int, x_max: int, dst_y0: int) -> list[list[int]]:
    out = [[0] * 16 for _ in range(16)]
    h = y_max - y_min + 1
    for sy in range(y_min, y_max + 1):
        dy = dst_y0 + (h - 1 - (sy - y_min))
        for sx in range(x_min, x_max + 1):
            dx = x_min + (x_max - sx)
            if 0 <= dy < 16 and 0 <= dx < 16:
                out[dy][dx] = src[sy][sx]
    return out


# Crisp 2bpp accent patterns matching ZeroHash anti-aliasing weight (0=transparent, 1/2=AA, 3=#)
ACUTE_LOW = [
    "..2#",
    ".2#1",
    "1#1.",
]
ACUTE_NARROW = [
    ".2#",
    "2#1",
    "#1.",
]
ACUTE_CAP = [
    "..2##",
    "1##1.",
]
DIAERESIS_LOW = [
    ".##..##.",
    ".12..21.",
]
DIAERESIS_CAP = [
    ".##..##.",
    ".22..22.",
]
TILDE_LOW = [
    ".1##11#.",
    "1#12##1.",
]
TILDE_CAP = [
    "1###11#1",
    "#1.1##2.",
]


def build_spanish_tiles(slot2_orig: bytes) -> dict[int, list[list[int]]]:
    tiles: dict[int, list[list[int]]] = {}

    # Lowercase á, é, ó, ú (body at y=6..13; acute at y=2..4 with 1px gap at y=5)
    for ch, ax in [("á", 2), ("é", 2), ("ó", 3), ("ú", 2)]:
        gid = rc.SPANISH_GLYPH_SLOTS[ch]
        g = read_low2bpp_tile(slot2_orig, BASE_SOURCES[ch])
        stamp_pattern(g, ax, 2, ACUTE_LOW)
        tiles[gid] = g

    # Lowercase í: take 'i', clear its dot at y=4..5, draw crisp acute at y=2..4 over stem (width=6)
    g_i = read_low2bpp_tile(slot2_orig, BASE_SOURCES["í"])
    for y in range(0, 6):
        g_i[y] = [0] * 16
    stamp_pattern(g_i, 0, 2, ACUTE_NARROW)
    tiles[rc.SPANISH_GLYPH_SLOTS["í"]] = g_i

    # Lowercase ü: body at y=6..13; diaeresis at y=3..4 (x=0..7, centered over 8px 'u')
    g_u_lo = read_low2bpp_tile(slot2_orig, BASE_SOURCES["ü"])
    stamp_pattern(g_u_lo, 0, 3, DIAERESIS_LOW)
    tiles[rc.SPANISH_GLYPH_SLOTS["ü"]] = g_u_lo

    # Lowercase ñ: body at y=6..13; tilde at y=3..4 (x=0..7, centered over 8px 'n')
    g_n_lo = read_low2bpp_tile(slot2_orig, BASE_SOURCES["ñ"])
    stamp_pattern(g_n_lo, 0, 3, TILDE_LOW)
    tiles[rc.SPANISH_GLYPH_SLOTS["ñ"]] = g_n_lo

    # Uppercase Á, É, Ó, Ú, Ü, Ñ: body at y=3..13; accent in y=0..1 leaving y=2 clean!
    for ch, ax, pat in [
        ("Á", 4, ACUTE_CAP),
        ("É", 2, ["..12#", "12#1."]),
        ("Ó", 4, ACUTE_CAP),
        ("Ú", 3, ACUTE_CAP),
    ]:
        gid = rc.SPANISH_GLYPH_SLOTS[ch]
        g = read_low2bpp_tile(slot2_orig, BASE_SOURCES[ch])
        stamp_pattern(g, ax, 0, pat)
        tiles[gid] = g

    # Uppercase Í: shift stem right 1 px (x=1..3 inside 6px width), accent x=1..4 at y=0..1
    g_I = read_low2bpp_tile(slot2_orig, BASE_SOURCES["Í"])
    shifted_I = [[0] * 16 for _ in range(16)]
    for y in range(3, 14):
        for x in range(3):
            shifted_I[y][x + 1] = g_I[y][x]
    stamp_pattern(shifted_I, 1, 0, [".2##", "2#1."])
    tiles[rc.SPANISH_GLYPH_SLOTS["Í"]] = shifted_I

    # Uppercase Ü (N/U width 12, glyph cols 0..9 -> center x=1..8)
    g_U = read_low2bpp_tile(slot2_orig, BASE_SOURCES["Ü"])
    stamp_pattern(g_U, 1, 0, DIAERESIS_CAP)
    tiles[rc.SPANISH_GLYPH_SLOTS["Ü"]] = g_U

    # Uppercase Ñ
    g_N = read_low2bpp_tile(slot2_orig, BASE_SOURCES["Ñ"])
    stamp_pattern(g_N, 1, 0, TILDE_CAP)
    tiles[rc.SPANISH_GLYPH_SLOTS["Ñ"]] = g_N

    # Inverted ¿ and ¡: 180-degree rotation of ? and ! shifted +2 px down (y=4..15 descender style)
    g_q = read_low2bpp_tile(slot2_orig, BASE_SOURCES["¿"])
    tiles[rc.SPANISH_GLYPH_SLOTS["¿"]] = rotate_180_crop(g_q, 2, 13, 0, 9, dst_y0=4)

    # Inverted ¡ with crisp 1px gap between top dot and ascending lower stem
    g_exc_inv = [[0] * 16 for _ in range(16)]
    stamp_pattern(
        g_exc_inv,
        0,
        4,
        [
            "##.",
            "##.",
            "...",
            "11.",
            "22.",
            "2#.",
            "##.",
            "##.",
            "##.",
            "##.",
            "##.",
            "11.",
        ],
    )
    tiles[rc.SPANISH_GLYPH_SLOTS["¡"]] = g_exc_inv

    return tiles


def apply_font_patch(slot2_bytes: bytes, exe_bytes: bytes) -> tuple[bytes, bytes]:
    slot2_mut = bytearray(slot2_bytes)
    exe_mut = bytearray(exe_bytes)
    tiles = build_spanish_tiles(slot2_bytes)
    for gid, grid in tiles.items():
        write_low2bpp_tile(slot2_mut, gid, grid)

    # Assert high 2bpp kanji plane (0xCC mask) is 100% untouched across entire Slot 2!
    for i in range(len(slot2_bytes)):
        if (slot2_mut[i] & 0xCC) != (slot2_bytes[i] & 0xCC):
            raise AssertionError(f"High-2bpp kanji plane corrupted at Slot 2 byte 0x{i:X}")

    # Update 256-byte VWF width table in SLPM_866.51 (0x033918)
    for gid, w in rc.SPANISH_GLYPH_WIDTHS.items():
        exe_mut[WIDTH_TABLE_OFFSET + gid] = w

    return bytes(slot2_mut), bytes(exe_mut)


def render_verification_images(
    slot2_patched: bytes,
    widths: bytes,
    out_cmp: Path,
    out_dlg: Path,
) -> None:
    from PIL import Image, ImageDraw

    PALETTE = [
        (18, 16, 36),      # 0: PS1 dialog dark navy background
        (92, 92, 128),     # 1: soft anti-alias halo
        (170, 170, 200),   # 2: mid stroke
        (250, 250, 255),   # 3: crisp white core
    ]

    # 1. Comparison strip (4x zoom)
    pairs = [
        ("A", 0x1C, "Á", 0xB0), ("E", 0x20, "É", 0xB1), ("I", 0x24, "Í", 0xB2),
        ("O", 0x2A, "Ó", 0xB3), ("U", 0x30, "Ú", 0xB4), ("U", 0x30, "Ü", 0xB5),
        ("N", 0x29, "Ñ", 0xB6), ("?", 0x03, "¿", 0xB7),
        ("a", 0x3C, "á", 0x1A), ("e", 0x40, "é", 0x1B), ("i", 0x44, "í", 0x36),
        ("o", 0x4A, "ó", 0x37), ("u", 0x50, "ú", 0x57), ("u", 0x50, "ü", 0x58),
        ("n", 0x49, "ñ", 0xA9), ("!", 0x04, "¡", 0xAA),
    ]
    scale = 4
    cols = 8
    rows = 4
    cell_w, cell_h = 18 * scale, 18 * scale
    img = Image.new("RGB", (cols * cell_w + 8, rows * cell_h + 8), (30, 28, 52))
    draw = ImageDraw.Draw(img)

    for idx, (_, base_gid, _, sp_gid) in enumerate(pairs):
        r_pair, c_pair = divmod(idx, 4)
        for sub, gid in enumerate((base_gid, sp_gid)):
            col = c_pair * 2 + sub
            gx0 = 4 + col * cell_w + scale
            gy0 = 4 + r_pair * cell_h + scale
            # Draw box outline + advance width marker
            adv = widths[gid]
            draw.rectangle([gx0, gy0, gx0 + 16 * scale - 1, gy0 + 16 * scale - 1], outline=(55, 50, 85))
            draw.line([gx0 + adv * scale, gy0, gx0 + adv * scale, gy0 + 16 * scale - 1], fill=(220, 80, 80))
            grid = read_low2bpp_tile(slot2_patched, gid)
            for y in range(16):
                for x in range(16):
                    v = grid[y][x]
                    if v > 0:
                        draw.rectangle(
                            [gx0 + x * scale, gy0 + y * scale, gx0 + (x + 1) * scale - 1, gy0 + (y + 1) * scale - 1],
                            fill=PALETTE[v],
                        )
    out_cmp.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_cmp)

    # 2. Dialogue VWF render preview (2x scale)
    sample_lines = [
        "¿Águila o Ñandú? ¡Éxito único en Greed Island!",
        "ÁÉÍÓÚÜÑ áéíóúüñ ¿¡ Pingüino cigüeña canción!",
        "¡No te confíes, Gon! ♥ Aquí está la última carta◆",
    ]
    sc = 2
    dlg = Image.new("RGB", (440 * sc, 72 * sc), PALETTE[0])
    dd = ImageDraw.Draw(dlg)
    dd.rectangle([4 * sc, 4 * sc, 436 * sc, 68 * sc], outline=(180, 180, 220), width=2)
    for li, line in enumerate(sample_lines):
        cx = 12
        cy = 10 + li * 18
        for ch in line:
            gid = rc.REVERSE_GLYPH_TABLE[ch]
            if gid != 0:
                grid = read_low2bpp_tile(slot2_patched, gid)
                for y in range(16):
                    for x in range(16):
                        v = grid[y][x]
                        if v > 0:
                            dd.rectangle(
                                [(cx + x) * sc, (cy + y) * sc, (cx + x + 1) * sc - 1, (cy + y + 1) * sc - 1],
                                fill=PALETTE[v],
                            )
            cx += widths[gid]
    dlg.save(out_dlg)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file-arc", type=Path, required=True)
    ap.add_argument("--exe", type=Path, required=True)
    ap.add_argument("--out-arc", type=Path)
    ap.add_argument("--out-exe", type=Path)
    ap.add_argument("--preview-cmp", type=Path)
    ap.add_argument("--preview-dlg", type=Path)
    args = ap.parse_args()

    arc_data = bytearray(args.file_arc.read_bytes())
    exe_data = args.exe.read_bytes()
    slot2_off, slot2_sz = struct.unpack_from("<II", arc_data, FONT_SLOT_INDEX * 8)
    slot2_orig = bytes(arc_data[slot2_off : slot2_off + slot2_sz])

    slot2_patched, exe_patched = apply_font_patch(slot2_orig, exe_data)
    arc_data[slot2_off : slot2_off + slot2_sz] = slot2_patched

    if args.out_arc:
        args.out_arc.parent.mkdir(parents=True, exist_ok=True)
        args.out_arc.write_bytes(arc_data)
    if args.out_exe:
        args.out_exe.parent.mkdir(parents=True, exist_ok=True)
        args.out_exe.write_bytes(exe_patched)
    if args.preview_cmp and args.preview_dlg:
        widths = exe_patched[WIDTH_TABLE_OFFSET : WIDTH_TABLE_OFFSET + 256]
        render_verification_images(slot2_patched, widths, args.preview_cmp, args.preview_dlg)
    print(f"Patched 16 Spanish glyphs into FILE.ARC Slot 2 (kanji high-2bpp plane preserved 100%) & widths into {args.exe.name}")


if __name__ == "__main__":
    main()
