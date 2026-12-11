"""Paint over repeated logos in the source portrait (768×1024)."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageFilter

# (dest_box, sample_box) — remove the *second* copy, keep the hero placement above
PATCHES: list[tuple[tuple[int, int, int, int], tuple[int, int, int, int]]] = [
    # Second PostgreSQL (left lapel)
    ((108, 748, 212, 852), (548, 598, 652, 702)),
    # Second OpenAI (lower tie)
    ((328, 872, 432, 976), (548, 598, 652, 702)),
    # Second Llama / Meta sticker (tie, right)
    ((508, 808, 608, 908), (548, 598, 652, 702)),
    # Extra small Hugging Face pup on suit (right)
    ((618, 778, 698, 858), (548, 598, 652, 702)),
]


def _feather_mask(w: int, h: int, feather: int = 10) -> np.ndarray:
    mask = np.ones((h, w), dtype=np.float32)
    if feather <= 0:
        return mask
    for i in range(feather):
        t = (i + 1) / feather
        mask[i, :] *= t
        mask[-i - 1, :] *= t
        mask[:, i] *= t
        mask[:, -i - 1] *= t
    return mask


def dedupe_portrait(im: Image.Image) -> Image.Image:
    base = im.convert("RGB")
    arr = np.array(base, dtype=np.float32)
    for dest, sample in PATCHES:
        x0, y0, x1, y1 = dest
        sx0, sy0, sx1, sy1 = sample
        patch = arr[sy0:sy1, sx0:sx1]
        dh, dw = y1 - y0, x1 - x0
        if patch.size == 0 or dh <= 0 or dw <= 0:
            continue
        patch_img = Image.fromarray(patch.astype(np.uint8)).resize((dw, dh), Image.Resampling.LANCZOS)
        patch_img = patch_img.filter(ImageFilter.GaussianBlur(0.8))
        patch = np.array(patch_img, dtype=np.float32)
        mask = _feather_mask(dw, dh, feather=max(8, min(dw, dh) // 7))
        mask = mask[:, :, np.newaxis]
        region = arr[y0:y1, x0:x1]
        arr[y0:y1, x0:x1] = region * (1 - mask) + patch * mask
    return Image.fromarray(arr.astype(np.uint8))