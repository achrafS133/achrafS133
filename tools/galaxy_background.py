"""Replace brick-wall background with a galaxy while keeping the AI-stack portrait."""
from __future__ import annotations

from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "ai-stack-engine-orig.jpg"
OUT = ROOT / "assets" / "ai-stack-engine.jpg"
DISPLAY_W, DISPLAY_H = 480, 580


def cover_resize(im: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Scale and center-crop so the frame is fully filled (no empty bands)."""
    sw, sh = im.size
    scale = max(target_w / sw, target_h / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - target_w) // 2
    top = (nh - target_h) // 2
    return im.crop((left, top, left + target_w, top + target_h))


def make_galaxy(w: int, h: int, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, h)[:, None]
    x = np.linspace(0, 1, w)[None, :]
    img = np.zeros((h, w, 3), dtype=np.float32)
    # deep space gradient
    img[..., 0] = 8 + 35 * y + 20 * (1 - x)
    img[..., 1] = 6 + 18 * y + 12 * x
    img[..., 2] = 28 + 90 * y + 40 * (1 - y) * x
    # nebula blobs
    for cx, cy, rad, col in [
        (0.25, 0.2, 0.35, (55, 20, 95)),
        (0.75, 0.65, 0.4, (30, 45, 110)),
        (0.55, 0.35, 0.25, (80, 25, 70)),
    ]:
        dist = ((x - cx) ** 2 + (y - cy) ** 2) / (rad**2)
        weight = np.clip(1 - dist, 0, 1) * 0.45
        for c in range(3):
            img[..., c] += col[c] * weight
    img = np.clip(img, 0, 255).astype(np.uint8)
    gal = Image.fromarray(img, mode="RGB").filter(ImageFilter.GaussianBlur(2.5))
    arr = np.array(gal)
    # stars
    n = max(400, (w * h) // 1200)
    ys = rng.integers(0, h, n)
    xs = rng.integers(0, w, n)
    br = rng.integers(140, 256, n)
    arr[ys, xs] = np.stack([br, br, np.minimum(255, br + 25)], axis=1)
    bright = rng.integers(0, n // 8)
    for i in range(bright):
        arr[ys[i], xs[i]] = [255, 255, 255]
    return arr


def brick_mask(arr: np.ndarray) -> np.ndarray:
    h, w, _ = arr.shape
    ref = np.median(
        np.concatenate(
            [
                arr[0, :, :],
                arr[-1, :, :],
                arr[:, 0, :],
                arr[:, -1, :],
            ],
            axis=0,
        ),
        axis=0,
    )
    sat = arr.max(axis=2).astype(np.int16) - arr.min(axis=2).astype(np.int16)
    # wall / mortar: low saturation, mid brightness; keep neon + logos
    wall_like = (sat < 48) & (arr.max(axis=2) < 195) & (arr.max(axis=2) > 18)
    dist = np.abs(arr.astype(np.int16) - ref.astype(np.int16)).sum(axis=2)
    wall_like &= dist < 95

    mask = np.zeros((h, w), dtype=bool)
    q = deque()
    for sx, sy in (
        (0, 0),
        (w - 1, 0),
        (0, h - 1),
        (w - 1, h - 1),
        (w // 2, 0),
    ):
        if wall_like[sy, sx] and not mask[sy, sx]:
            mask[sy, sx] = True
            q.append((sx, sy))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not mask[ny, nx] and wall_like[ny, nx]:
                mask[ny, nx] = True
                q.append((nx, ny))
    return mask


def main() -> None:
    src_path = SRC if SRC.exists() else ROOT / "assets" / "ai-stack-engine.jpg"
    im = Image.open(src_path).convert("RGB")
    arr = np.array(im)
    galaxy = make_galaxy(arr.shape[1], arr.shape[0])
    mask = brick_mask(arr)
    out = arr.copy()
    out[mask] = galaxy[mask]
    # soften seam at silhouette edge
    edge = Image.fromarray(out).filter(ImageFilter.UnsharpMask(radius=1.2, percent=35, threshold=3))
    tw, th = DISPLAY_W * 2, DISPLAY_H * 2
    final = cover_resize(edge, tw, th)
    final = final.filter(ImageFilter.UnsharpMask(radius=0.8, percent=28, threshold=4))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    final.save(OUT, quality=93, optimize=True)
    print(f"Wrote {OUT} ({final.size[0]}x{final.size[1]}) display {DISPLAY_W}x{DISPLAY_H}")


if __name__ == "__main__":
    main()