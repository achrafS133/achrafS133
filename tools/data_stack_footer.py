"""Data analyst / engineer logos on the purple footer band (full portrait kept above)."""
from __future__ import annotations

import io
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CACHE = Path(__file__).resolve().parents[1] / "assets" / "logos" / "cache"

# Hero row (user-requested) first, then supporting tools
DATA_TOOLS: list[tuple[str, str | None, tuple[int, int, int], str]] = [
    (
        "databricks",
        "https://upload.wikimedia.org/wikipedia/commons/6/63/Databricks_Logo.png",
        (255, 54, 33),
        "DB",
    ),
    (
        "powerbi",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cf/New_Power_BI_Logo.svg/320px-New_Power_BI_Logo.svg.png",
        (242, 200, 17),
        "PBI",
    ),
    (
        "salesforce",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f9/Salesforce.com_logo.svg/320px-Salesforce.com_logo.svg.png",
        (0, 161, 224),
        "SF",
    ),
    (
        "sap",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/5/59/SAP_2011_logo.svg/240px-SAP_2011_logo.svg.png",
        (15, 170, 60),
        "SAP",
    ),
    (
        "snowflake",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/f/ff/Snowflake_Logo.svg/240px-Snowflake_Logo.svg.png",
        (41, 181, 232),
        "SNF",
    ),
    (
        "tableau",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/Tableau_Logo.png/240px-Tableau_Logo.png",
        (228, 112, 48),
        "TBL",
    ),
    (
        "spark",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f3/Apache_Spark_logo.svg/240px-Apache_Spark_logo.svg.png",
        (228, 75, 38),
        "SPK",
    ),
    (
        "airflow",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/d/de/AirflowLogo.png/240px-AirflowLogo.png",
        (1, 124, 145),
        "AF",
    ),
]

FORCE_REFRESH = {"powerbi", "salesforce"}


def _fetch_png(url: str) -> Image.Image | None:
    try:
        r = requests.get(
            url,
            timeout=25,
            headers={"User-Agent": "achrafS133-profile-asset-builder/1.0"},
        )
        r.raise_for_status()
        ct = r.headers.get("content-type", "")
        if "svg" in ct:
            return None
        return Image.open(io.BytesIO(r.content)).convert("RGBA")
    except Exception:
        return None


def _load_icon(name: str, url: str | None, color: tuple[int, int, int], label: str) -> Image.Image:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{name}.png"
    if name in FORCE_REFRESH and path.exists():
        path.unlink(missing_ok=True)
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
    lines = label.replace("_", " ").split() if " " in label else [label]
    if label == "PBI":
        lines = ["Power", "BI"]
    if label == "SF":
        lines = ["Sales", "force"]
    try:
        font = ImageFont.truetype("arialbd.ttf", 20 if len(lines) > 1 else 26)
    except OSError:
        font = ImageFont.load_default()
    total_h = 0
    sizes = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        sizes.append(bbox)
        total_h += bbox[3] - bbox[1]
    total_h += 4 * (len(lines) - 1)
    y = (size - total_h) // 2
    for line, bbox in zip(lines, sizes):
        tw = bbox[2] - bbox[0]
        draw.text(((size - tw) // 2 - bbox[0], y - bbox[1]), line, fill=(255, 255, 255, 255), font=font)
        y += (bbox[3] - bbox[1]) + 4
    return img


def _mini_sticker(icon: Image.Image, tile: int) -> Image.Image:
    icon = icon.copy()
    icon.thumbnail((tile - 20, tile - 20), Image.Resampling.LANCZOS)
    iw, ih = icon.size
    pad = 10
    tile = max(tile, iw + pad * 2)
    base = Image.new("RGBA", (tile, tile), (0, 0, 0, 0))
    draw = ImageDraw.Draw(base)
    draw.rounded_rectangle((pad, pad, tile - pad, tile - pad), radius=12, fill=(20, 18, 40, 200))
    draw.rounded_rectangle((pad + 1, pad + 1, tile - pad - 1, tile - pad - 1), radius=11, fill=(255, 255, 255, 235))
    base.paste(icon, ((tile - iw) // 2, (tile - ih) // 2), icon)
    return base.filter(ImageFilter.UnsharpMask(radius=0.6, percent=40, threshold=2))


def compose_purple_band_logos(panel: Image.Image, tw: int, th: int) -> Image.Image:
    """Stickers only on the bottom purple band; portrait + suit logos stay intact."""
    out = panel.convert("RGBA")
    # Native purple band at bottom of source art (~bottom 12%)
    zone_h = int(th * 0.12)
    zone_top = th - zone_h
    tile = int(tw * 0.17)

    icons = [_mini_sticker(_load_icon(*t), tile) for t in DATA_TOOLS]

    # Row 1: Databricks · Power BI · Salesforce (center)
    heroes = icons[:3]
    gap = int(tw * 0.03)
    total_w = sum(h.size[0] for h in heroes) + gap * (len(heroes) - 1)
    x = (tw - total_w) // 2
    y = zone_top + int(zone_h * 0.12)
    for h in heroes:
        out.alpha_composite(h, (x, y))
        x += h.size[0] + gap

    # Row 2: supporting tools, slightly clipped at bottom edge
    rest = icons[3:]
    xs = [0.06, 0.28, 0.50, 0.72, 0.88]
    for icon, xf in zip(rest, xs[: len(rest)]):
        s = icon.rotate(4 if xf > 0.5 else -4, expand=True, resample=Image.Resampling.BICUBIC)
        px = int(xf * tw) - s.size[0] // 2
        py = zone_top + int(zone_h * 0.52)
        out.alpha_composite(s, (px, py))

    return out.convert("RGB")