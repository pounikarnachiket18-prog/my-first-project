"""Turn a clean render into an old colour print: faded warm tones, lifted blacks, grain, soft corners, white border.
usage: python3 age_photo.py <in.png> <out.png>"""
import sys

import numpy as np
from PIL import Image, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB").filter(ImageFilter.GaussianBlur(0.8))
a = np.asarray(im).astype(np.float32) / 255.0
h, w, _ = a.shape
lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
a = a * 0.75 + lum[..., None] * 0.25                       # desaturate a little
a = 0.08 + a * 0.84                                         # lifted blacks, softened whites
a *= np.array([1.06, 0.98, 0.84], np.float32)               # yellowed dyes (blue fades first)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
a *= (1 - 0.22 * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]  # soft vignette
rng = np.random.default_rng(418)
a += rng.normal(0, 0.025, (h, w, 1)).astype(np.float32)     # grain
img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
b = int(w * 0.045)
paper = Image.new("RGB", (w + 2 * b, h + 2 * b), (232, 226, 208))
paper.paste(img, (b, b))
paper.save(dst)
print(dst, paper.size)
