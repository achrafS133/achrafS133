"""Single left engine card: AI-stack portrait + data-tool stickers, clipped at bottom."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageFilter

from data_stack_footer import compose_data_stickers

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "ai-stack-engine.jpg"
ORIG = ROOT / "assets" / "ai-stack-engine-orig.jpg"
OUT = ROOT / "assets" / "engine-left-panel.jpg"
DISPLAY_W, DISPLAY_H = 480, 620


def cover_top_crop(im: Image.Image, tw: int, th: int, zoom: float = 1.04) -> Image.Image:
    """Cover frame; top-aligned so the lower area can host data-stack stickers."""
    sw, sh = im.size
    scale = max(tw / sw, th / sh) * zoom
    nw, nh = int(sw * scale), int(sh * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = max(0, (nw - tw) // 2)
    return im.crop((left, 0, left + tw, th))


def main() -> None:
    src = ORIG if ORIG.exists() else SRC
    im = Image.open(src).convert("RGB")
    if src == ORIG:
        from galaxy_background import brick_mask, make_galaxy
        import numpy as np

        arr = np.array(im)
        mask = brick_mask(arr)
        galaxy = make_galaxy(arr.shape[1], arr.shape[0])
        out = arr.copy()
        out[mask] = galaxy[mask]
        im = Image.fromarray(out)

    tw, th = DISPLAY_W * 2, DISPLAY_H * 2
    panel = cover_top_crop(im, tw, th)
    panel = compose_data_stickers(panel, tw, th)
    panel = panel.filter(ImageFilter.UnsharpMask(radius=0.9, percent=30, threshold=3))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    panel.save(OUT, quality=93, optimize=True)
    print(f"Wrote {OUT} ({tw}x{th}) display {DISPLAY_W}x{DISPLAY_H}")


if __name__ == "__main__":
    main()