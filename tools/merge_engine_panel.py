"""Left engine card — full AI-stack portrait (no mid-torso crop) + data logos on purple band."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from data_stack_footer import compose_purple_band_logos
from dedupe_portrait import dedupe_portrait

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "ai-stack-engine.jpg"
ORIG = ROOT / "assets" / "ai-stack-engine-orig.jpg"
OUT = ROOT / "assets" / "engine-left-panel.jpg"
DISPLAY_W = 480


def fit_width(im: Image.Image, tw: int) -> tuple[Image.Image, int]:
    """Scale to panel width; keep full height so suit tools stay visible (like source art)."""
    sw, sh = im.size
    scale = tw / sw
    nh = int(round(sh * scale))
    return im.resize((tw, nh), Image.Resampling.LANCZOS), nh


def main() -> None:
    src = ORIG if ORIG.exists() else SRC
    im = Image.open(src).convert("RGB")
    im = dedupe_portrait(im)
    if src == ORIG:
        from galaxy_background import brick_mask, make_galaxy

        arr = np.array(im)
        mask = brick_mask(arr)
        galaxy = make_galaxy(arr.shape[1], arr.shape[0])
        out = arr.copy()
        out[mask] = galaxy[mask]
        im = Image.fromarray(out)

    tw = DISPLAY_W * 2
    panel, _nh = fit_width(im, tw)
    th = panel.height
    panel = compose_purple_band_logos(panel, tw, th)
    panel = panel.filter(ImageFilter.UnsharpMask(radius=0.9, percent=28, threshold=3))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    panel.save(OUT, quality=93, optimize=True)
    display_h = th // 2
    print(f"Wrote {OUT} ({tw}x{th}) display {DISPLAY_W}x{display_h}")


if __name__ == "__main__":
    main()