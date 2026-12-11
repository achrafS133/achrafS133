"""Sticker-style data analyst / engineer logos for the engine panel footer."""
from __future__ import annotations

import io
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CACHE = Path(__file__).resolve().parents[1] / "assets" / "logos" / "cache"

# (cache_name, optional_png_url, brand_rgb, fallback_label)
DATA_TOOLS: list[tuple[str, str | None, tuple[int, int, int], str]] = [
    ("databricks", "https://upload.wikimedia.org/wikipedia/commons/6/63/Databricks_Logo.png", (255, 54, 33), "DB"),
    ("powerbi", "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/Power_bi_logo_black.svg/240px-Power_bi_logo_black.svg.png", (242, 200, 17), "PBI"),
    ("sap", "https://upload.wikimedia.org/wikipedia/commons/thumb/5/59/SAP_2011_logo.svg/240px-SAP_2011_logo.svg.png", (15, 170, 60), "SAP"),
    ("salesforce", "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f9/Salesforce.com_logo.svg/240px-Salesforce.com_logo.svg.png", (0, 161, 224), "SF"),
    ("snowflake", "https://upload.wikimedia.org/wikipedia/commons/thumb/f/ff/Snowflake_Logo.svg/240px-Snowflake_Logo.svg.png", (41, 181, 232), "SNF"),
    ("tableau", "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/Tableau_Logo.png/240px-Tableau_Logo.png", (228, 112, 48), "TBL"),
    ("airflow", "https://upload.wikimedia.org/wikipedia/commons/thumb/d/de/AirflowLogo.png/240px-AirflowLogo.png", (1, 124, 145), "AF"),
    ("spark", "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f3/Apache_Spark_logo.svg/240px-Apache_Spark_logo.svg.png", (228, 75, 38), "SPK"),
    ("azure", "https://upload.wikimedia.org/wikipedia/commons/thumb/f/fa/Microsoft_Azure.svg/240px-Microsoft_Azure.svg.png", (0, 120, 212), "Az"),
    ("dbt", "https://upload.wikimedia.org/wikipedia/commons/thumb/8/88/Dbt_Logo.svg/240px-Dbt_Logo.svg.png", (255, 105, 0), "dbt"),
    ("fabric", None, (116, 81, 235), "Fabric"),
    ("kafka", "https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/Apache_kafka.svg/240px-Apache_kafka.svg.png", (35, 31, 32), "Kafka"),
]


def _fetch_png(url: str) -> Image.Image | None:
    try:
        r = requests.get(
            url,
            timeout=20,
            headers={"User-Agent": "achrafS133-profile-asset-builder/1.0"},
        )
        r.raise_for_status()
        if "image" not in r.headers.get("content-type", "image/png"):
            return None
        return Image.open(io.BytesIO(r.content)).convert("RGBA")
    except Exception:
        return None


def _load_icon(name: str, url: str | None, color: tuple[int, int, int], label: str) -> Image.Image:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{name}.png"
    if path.exists():
        return Image.open(path).convert("RGBA")
    icon: Image.Image | None = None
    if url:
        icon = _fetch_png(url)
    if icon is None:
        icon = _text_badge(label, color)
    icon.save(path, optimize=True)
    return icon


def _text_badge(label: str, color: tuple[int, int, int]) -> Image.Image:
    size = 128
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    margin = 10
    draw.rounded_rectangle(
        (margin, margin, size - margin, size - margin),
        radius=18,
        fill=(*color, 255),
    )
    try:
        font = ImageFont.truetype("arialbd.ttf", 22 if len(label) > 3 else 28)
    except OSError:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(
        ((size - tw) // 2 - bbox[0], (size - th) // 2 - bbox[1]),
        label,
        fill=(255, 255, 255, 255),
        font=font,
    )
    return img


def _sticker(icon: Image.Image, tile: int) -> Image.Image:
    """Die-cut sticker: white ring + soft shadow on transparent canvas."""
    icon = icon.copy()
    icon.thumbnail((tile - 28, tile - 28), Image.Resampling.LANCZOS)
    iw, ih = icon.size
    pad = 14
    canvas = Image.new("RGBA", (tile + 8, tile + 8), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (tile, tile), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((pad + 3, pad + 5, tile - pad + 3, tile - pad + 5), radius=16, fill=(0, 0, 0, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(4))
    canvas.paste(shadow, (0, 0), shadow)
    base = Image.new("RGBA", (tile, tile), (0, 0, 0, 0))
    bd = ImageDraw.Draw(base)
    bd.rounded_rectangle((pad, pad, tile - pad, tile - pad), radius=16, fill=(255, 255, 255, 255))
    ox, oy = (tile - iw) // 2, (tile - ih) // 2
    base.paste(icon, (ox, oy), icon)
    canvas.paste(base, (0, 0), base)
    return canvas


def compose_data_stickers(panel: Image.Image, tw: int, th: int) -> Image.Image:
    """Fill the empty lower band with data-stack stickers; bottom row clips at frame edge."""
    out = panel.convert("RGBA")
    zone_top = int(th * 0.74)
    footer = th - zone_top
    tile = int(tw * 0.21)
    stickers: list[Image.Image] = []
    for name, url, color, label in DATA_TOOLS:
        raw = _load_icon(name, url, color, label)
        stickers.append(_sticker(raw, tile))

    # x = fraction of width; y = fraction of footer height ( >1.0 = clipped at bottom )
    layout: list[tuple[float, float, int]] = [
        (-0.04, 0.02, 5),
        (0.18, 0.08, -3),
        (0.38, -0.02, 4),
        (0.58, 0.05, -2),
        (0.76, 0.00, 3),
        (0.02, 0.42, -4),
        (0.22, 0.48, 2),
        (0.42, 0.40, -3),
        (0.62, 0.46, 4),
        (0.82, 0.38, -2),
        (-0.02, 0.88, 3),
        (0.28, 0.95, -5),
    ]
    for stick, (xf, yf, rot) in zip(stickers, layout):
        s = stick.rotate(rot, expand=True, resample=Image.Resampling.BICUBIC)
        x = int(xf * tw)
        y = zone_top + int(yf * footer)
        out.alpha_composite(s, (x, y))

    return out.convert("RGB")