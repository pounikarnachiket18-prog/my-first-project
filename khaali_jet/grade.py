"""Film finish: soft S-curve, cool shadows and warm lights, highlight bloom, vignette, fine grain. usage: grade.py in out [frame]"""
import sys, numpy as np
from PIL import Image, ImageFilter
def grade(im, n=0):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255; h, w, _ = a.shape; L = a @ np.array([.30, .59, .11], np.float32); L = L[..., None]
    a = L + (a - L) * .90; a = a + .16 * (a - .5) * (1 - np.abs(2 * a - 1)); t = np.clip(L, 0, 1); a = a + (1 - t) ** 2 * np.array([-.010, .000, .016], np.float32) + t ** 2 * np.array([.018, .006, -.022], np.float32)
    hi = np.clip((a - .74) / .26, 0, 1); s = max(1, w // 6); b = Image.fromarray((hi * 255).astype(np.uint8)).resize((w // 4, h // 4), 2).filter(ImageFilter.GaussianBlur(w / 130)).resize((w, h), 2); a = 1 - (1 - a) * (1 - .20 * np.asarray(b).astype(np.float32) / 255)
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j].astype(np.float32); a = a * (1 - .20 * np.clip((x * x * .55 + y * y * .75), 0, 1.4) ** 1.5)[..., None]
    g = np.random.default_rng(n).normal(0, .011, (h, w, 1)).astype(np.float32); return Image.fromarray((np.clip(a + g * (1.1 - L), 0, 1) * 255 + .5).astype(np.uint8))
if __name__ == "__main__": grade(Image.open(sys.argv[1]), int(sys.argv[3]) if len(sys.argv) > 3 else 0).save(sys.argv[2])
