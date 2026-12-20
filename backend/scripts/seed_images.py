from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PALETTES: dict[str, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
    "naturaleza": ((20, 68, 46), (46, 125, 82), (217, 155, 38)),
    "arqueologia": ((92, 52, 36), (184, 93, 59), (235, 198, 132)),
    "cultura": ((74, 48, 86), (168, 86, 62), (242, 189, 89)),
    "termal": ((22, 82, 94), (56, 146, 152), (240, 178, 102)),
    "aventura": ((34, 58, 76), (168, 82, 48), (229, 172, 72)),
    "gastronomia": ((104, 46, 32), (192, 102, 48), (245, 206, 120)),
    "guia": ((27, 94, 58), (64, 142, 92), (236, 186, 86)),
    "hospedaje": ((72, 56, 42), (146, 106, 72), (238, 205, 148)),
    "restaurante": ((118, 48, 34), (196, 98, 52), (246, 200, 112)),
    "experiencia": ((62, 72, 104), (156, 92, 68), (238, 194, 96)),
    "transporte": ((42, 68, 78), (92, 134, 142), (226, 176, 84)),
}


def generate_seed_image(
    output_dir: Path,
    slug: str,
    title: str,
    subtitle: str,
    category: str,
) -> str:
    """Genera una imagen WebP optimizada (800x500) con estética andina para el seed local."""
    output_dir.mkdir(parents=True, exist_ok=True)
    file_path = output_dir / f"{slug}.webp"
    if file_path.exists() and file_path.stat().st_size > 0:
        return f"/uploads/seed/{slug}.webp"

    c_top, c_mid, c_accent = PALETTES.get(category, PALETTES["naturaleza"])
    width, height = 800, 500
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)

    # Gradiente vertical del cielo andino
    for y in range(height):
        ratio = y / height
        r = int(c_top[0] * (1 - ratio) + c_mid[0] * ratio)
        g = int(c_top[1] * (1 - ratio) + c_mid[1] * ratio)
        b = int(c_top[2] * (1 - ratio) + c_mid[2] * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # Sol andino decorativo
    sun_x, sun_y, sun_r = 635, 120, 48
    draw.ellipse(
        [sun_x - sun_r, sun_y - sun_r, sun_x + sun_r, sun_y + sun_r],
        fill=c_accent,
    )

    # Siluetas de cordillera en tres planos
    draw.polygon(
        [(0, 350), (130, 210), (260, 310), (410, 175), (570, 295), (710, 200), (800, 285), (800, 500), (0, 500)],
        fill=(max(c_top[0] - 8, 10), max(c_top[1] - 8, 15), max(c_top[2] - 8, 12)),
    )
    draw.polygon(
        [(0, 405), (170, 290), (330, 365), (500, 275), (680, 360), (800, 315), (800, 500), (0, 500)],
        fill=(max(c_top[0] - 18, 8), max(c_top[1] - 18, 10), max(c_top[2] - 18, 10)),
    )

    # Banda inferior de lectura
    draw.rectangle([0, 375, width, height], fill=(18, 24, 21))
    draw.rectangle([0, 375, width, 381], fill=c_accent)

    font_title = ImageFont.load_default(size=28)
    font_sub = ImageFont.load_default(size=18)
    font_badge = ImageFont.load_default(size=14)

    draw.text((34, 398), title[:44], fill=(250, 247, 242), font=font_title)
    draw.text((34, 440), subtitle[:62], fill=(215, 222, 218), font=font_sub)
    draw.text((34, 24), f"APURIMAC · {category.upper()}", fill=(250, 247, 242), font=font_badge)

    img.save(file_path, format="WEBP", quality=82, method=4)
    return f"/uploads/seed/{slug}.webp"
