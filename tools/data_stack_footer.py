"""Real PNG logos on the purple band — no text placeholders, no brands duplicated in portrait."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OFFICIAL = ROOT / "assets" / "logos" / "official"

# Only data-platform brands (not already repeated in the AI-stack suit collage)
FOOTER_LOGOS = ("databricks", "powerbi", "salesforce", "sap")


def _load_official(name: str) -> Image.Image | None:
    path = OFFICIAL / f"{name}.png"
    if not path.exists():
        return None
    return Image.open(path).convert("RGBA")


def _logo_sticker(icon: Image.Image, max_side: int) -> Image.Image:
    """Sticker like the suit art: logo only, soft shadow — no white card."""
    icon = icon.copy()
    icon.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    iw, ih = icon.size
    pad = max(8, max_side // 14)
    w, h = iw + pad * 2, ih + pad * 2
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (iw, ih), (0, 0, 0, 140))
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    layer.paste(shadow, (pad + 2, pad + 4), shadow)
    layer.paste(icon, (pad, pad), icon)
    return layer


def compose_purple_band_logos(panel: Image.Image, tw: int, th: int) -> Image.Image:
    out = panel.convert("RGBA")
    zone_h = int(th * 0.11)
    zone_top = th - zone_h
    max_side = int(tw * 0.13)

    stickers: list[Image.Image] = []
    for name in FOOTER_LOGOS:
        raw = _load_official(name)
        if raw is None:
            continue
        stickers.append(_logo_sticker(raw, max_side))

    if not stickers:
        return out.convert("RGB")

    gap = int(tw * 0.035)
    total_w = sum(s.size[0] for s in stickers) + gap * (len(stickers) - 1)
    x = (tw - total_w) // 2
    y = zone_top + (zone_h - stickers[0].size[1]) // 2
    for s in stickers:
        out.alpha_composite(s, (x, y))
        x += s.size[0] + gap

    return out.convert("RGB")