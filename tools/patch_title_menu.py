"""Encode Spanish title labels in the original Slot 32 texture rectangles."""

from __future__ import annotations

from hashlib import sha256
from math import ceil, floor
from pathlib import Path

WIDTH = 256
OVERSAMPLE = 4
MENU_BASELINE = 12
ATLASES = (
    (
        0x12E18, 0x8000,
        "3bf7e5e96d067ba35d4a64f1fd773f634704d0461ac4007bd4864704abbc6f6a",
        (
            ((2, 112, 94, 128), "Nueva partida"),
            ((98, 112, 190, 128), "Continuar"),
            ((2, 128, 70, 144), "Configuración"),
            ((74, 128, 164, 144), "Contraseña"),
            ((3, 144, 202, 160), "PRESIONA START"),
        ),
    ),
    (
        0x1AE18, 0x5400,
        "ea4f97fb01ae58cfc72b3fc38fe866f1d009f8688e30ca8129e6aaf1984fa9d1",
        (((83, 16, 172, 32), "Contraseña:"),),
    ),
)


def load_label_font() -> ImageFont.FreeTypeFont:
    from PIL import ImageFont

    try:
        return ImageFont.truetype("arialbd.ttf", size=13 * OVERSAMPLE)
    except OSError:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", size=13 * OVERSAMPLE)


def encode_label(label: str, width: int, height: int, font: ImageFont.FreeTypeFont,
                 horizontal_scale: float, center: float) -> bytes:
    from PIL import Image, ImageDraw, ImageFilter

    left, top, right, bottom = font.getbbox(label, anchor="ls")
    y_top = floor(top / OVERSAMPLE)
    y_bottom = ceil(bottom / OVERSAMPLE)
    # Rasterize at a common baseline. Descenders and accents extend from it
    # without changing the scale of the other letters.
    mask = Image.new("L", (right - left, (y_bottom - y_top) * OVERSAMPLE))
    ImageDraw.Draw(mask).text(
        (-left, -y_top * OVERSAMPLE), label, font=font, fill=255, anchor="ls"
    )
    target_width = max(1, round(mask.width * horizontal_scale / OVERSAMPLE))
    mask = mask.resize((target_width, y_bottom - y_top), Image.Resampling.LANCZOS)
    x = round(center - target_width / 2)
    y = MENU_BASELINE + y_top
    if x < 1 or x + target_width >= width or y < 1 or y + mask.height >= height:
        raise ValueError(f"Title label and outline do not fit the original sprite: {label}")
    cell = Image.new("L", (width, height))
    cell.paste(mask, (x, y))
    fill = cell.point(lambda value: 0 if value < 48 else value)
    border = fill.filter(ImageFilter.MaxFilter(3))
    return bytes(
        0 if not outline else (1 if not value else 2 + (value * 13 + 127) // 255)
        for value, outline in zip(fill.tobytes(), border.tobytes())
    )


def patch_title_menu(arc: bytearray, member: tuple[int, int], preview_dir: Path | None = None) -> None:
    start, length = member
    font = load_label_font()
    for relative, size, expected, labels in ATLASES:
        if relative + size > length:
            raise ValueError("Title texture extends beyond Slot 32")
        offset = start + relative
        original = arc[offset:offset + size]
        if sha256(original).hexdigest() != expected:
            raise ValueError(f"Unexpected Slot 32 title texture at +0x{relative:X}")

        pixels = bytearray(index for value in original for index in (value & 15, value >> 4))
        centers = []
        horizontal_scale = 1.0
        for (left, top, right, bottom), label in labels:
            occupied = [
                x - left for x in range(left, right)
                if any(pixels[y * WIDTH + x] for y in range(top, bottom))
            ]
            # Match the old sprite's ink center, which accounts for its UV placement in game.
            center = (min(occupied) + max(occupied) + 1) / 2
            centers.append(center)
            available = 2 * min(center - 2, right - left - center - 2)
            font_left, _, font_right, _ = font.getbbox(label, anchor="ls")
            horizontal_scale = min(horizontal_scale, available * OVERSAMPLE / (font_right - font_left))
        for ((left, top, right, bottom), label), center in zip(labels, centers):
            width = right - left
            cell = encode_label(label, width, bottom - top, font, horizontal_scale, center)
            for row in range(top, bottom):
                source = (row - top) * width
                target = row * WIDTH + left
                pixels[target:target + width] = cell[source:source + width]

        arc[offset:offset + size] = bytes(
            low | (high << 4) for low, high in zip(pixels[::2], pixels[1::2])
        )
        if preview_dir is not None:
            from PIL import Image

            preview_dir.mkdir(parents=True, exist_ok=True)
            preview = Image.frombytes("L", (WIDTH, len(pixels) // WIDTH), bytes(i * 17 for i in pixels))
            preview.resize((preview.width * 2, preview.height * 2), Image.Resampling.NEAREST).save(
                preview_dir / f"title-atlas-{relative:x}.png"
            )
