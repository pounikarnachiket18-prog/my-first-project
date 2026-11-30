#!/usr/bin/env python3
"""Extract the white JUST KNOW IT mark from the red brand artwork into
transparent PNGs (alpha from the green channel: red bg has G≈0, white has G≈255,
so anti-aliased edges are preserved)."""
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = np.asarray(Image.open(os.path.join(ROOT, "assets/justknowit-logo-source.png")).convert("RGB")).astype(np.float32)
alpha = np.clip((src[..., 1] - 18) / (235 - 18), 0, 1)  # green channel → coverage
out = np.zeros((*alpha.shape, 4), np.uint8)
out[..., :3] = 255
out[..., 3] = (alpha * 255).astype(np.uint8)

def crop(a, pad=12):
    ys, xs = np.where(a[..., 3] > 8)
    return a[max(0, ys.min() - pad): ys.max() + pad, max(0, xs.min() - pad): xs.max() + pad]

dst = os.path.join(ROOT, "public/jki/logo")
os.makedirs(dst, exist_ok=True)
full = crop(out)
Image.fromarray(full).save(os.path.join(dst, "justknowit-white.png"))
# brain icon only (upper part of the lockup)
h = alpha.shape[0]
ys, xs = np.where(alpha > 0.03)
split = 690  # gap between icon (ends ~y=665) and wordmark (starts ~y=712) in the 1254px source
brain = out.copy(); brain[split:] = 0
Image.fromarray(crop(brain)).save(os.path.join(dst, "brain-white.png"))
word = out.copy(); word[:split] = 0
Image.fromarray(crop(word)).save(os.path.join(dst, "wordmark-white.png"))
for f in ("justknowit-white.png", "brain-white.png", "wordmark-white.png"):
    print(f, Image.open(os.path.join(dst, f)).size)
