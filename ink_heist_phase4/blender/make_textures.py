"""Procedural textures for Phase 4: stylised Indian Rs 500 / Rs 200 notes,
their ink-stained versions, bundle-edge strips and panel/sign art.

Notes are deliberately stylised (no issuer text, no real portrait, no serials)
in the same cartoon style as the reference's notes.

Run:  python make_textures.py   (needs Pillow + numpy)
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "textures")
os.makedirs(OUT, exist_ok=True)

W, H = 1360, 600  # ~150 x 66 mm
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def guilloche(d, cx, cy, r0, r1, col, n=34, width=2):
    for k in range(n):
        pts = []
        for i in range(181):
            t = i / 180 * 2 * math.pi
            r = r0 + (r1 - r0) * (0.5 + 0.5 * math.sin(7 * t + k * 0.37))
            pts.append((cx + r * math.cos(t + k * 0.05), cy + r * 0.62 * math.sin(t + k * 0.05)))
        d.line(pts, fill=col, width=width)


def make_note(value, base, dark, mid, light, motif):
    img = Image.new("RGB", (W, H), base)
    d = ImageDraw.Draw(img)
    rnd = random.Random(value)
    # fine background line pattern
    for y in range(0, H, 6):
        d.line([(0, y), (W, y + 18 * math.sin(y * 0.05))], fill=mid, width=1)
    # outer border + inner frame
    d.rectangle([10, 10, W - 11, H - 11], outline=dark, width=10)
    d.rectangle([34, 34, W - 35, H - 35], outline=mid, width=4)
    # rosettes in corners
    for cx, cy in [(120, 120), (W - 120, H - 120)]:
        guilloche(d, cx, cy, 40, 78, dark, n=18, width=2)
    # watermark window (light oval) on the right
    d.ellipse([W - 430, 120, W - 250, 420], fill=light, outline=mid, width=4)
    # portrait medallion (stylised, abstract bust) centre-right
    cx, cy = 690, 300
    guilloche(d, cx, cy, 150, 205, mid, n=26, width=2)
    d.ellipse([cx - 150, cy - 150, cx + 150, cy + 150], fill=light, outline=dark, width=8)
    d.ellipse([cx - 62, cy - 112, cx + 62, cy + 30], fill=mid, outline=dark, width=5)  # head
    d.pieslice([cx - 120, cy + 10, cx + 120, cy + 250], 180, 360, fill=mid, outline=dark, width=5)  # shoulders
    d.arc([cx - 44, cy - 60, cx - 6, cy - 32], 200, 340, fill=dark, width=5)  # spectacles
    d.arc([cx + 6, cy - 60, cx + 44, cy - 32], 200, 340, fill=dark, width=5)
    # security thread
    for y in range(20, H - 20, 26):
        d.rectangle([470, y, 482, y + 16], fill=dark)
    # motif silhouette left (Red Fort style arches for 500, stupa dome for 200)
    if motif == "fort":
        x0, y0 = 120, 420
        d.rectangle([x0, y0 - 70, x0 + 300, y0], fill=mid, outline=dark, width=4)
        for i in range(5):
            ax = x0 + 18 + i * 56
            d.pieslice([ax, y0 - 60, ax + 40, y0 - 20], 180, 360, fill=dark)
            d.rectangle([ax, y0 - 40, ax + 40, y0], fill=dark)
        for tx in (x0 + 10, x0 + 250):
            d.rectangle([tx, y0 - 130, tx + 40, y0 - 70], fill=mid, outline=dark, width=3)
            d.pieslice([tx - 6, y0 - 160, tx + 46, y0 - 110], 180, 360, fill=dark)
    else:
        x0, y0 = 130, 430
        d.pieslice([x0, y0 - 180, x0 + 280, y0 + 100], 180, 360, fill=mid, outline=dark, width=5)
        d.rectangle([x0 - 20, y0 - 40, x0 + 300, y0], fill=mid, outline=dark, width=4)
        d.rectangle([x0 + 125, y0 - 215, x0 + 155, y0 - 175], fill=dark)
        for i in range(8):
            d.line([(x0 + 10 + i * 38, y0 - 40), (x0 + 10 + i * 38, y0)], fill=dark, width=3)
    # numerals
    f_big = font(BOLD, 170)
    f_sm = font(BOLD, 78)
    txt = str(value)
    d.text((W - 70, H - 60), txt, font=f_big, fill=dark, anchor="rs")
    d.text((70, 70), "₹" + txt, font=f_sm, fill=dark, anchor="lt")
    d.text((W - 70, 70), txt, font=font(BOLD, 64), fill=mid, anchor="rt")
    # micro-lettering (abstract dashes, no real issuer text)
    for row in range(3):
        y = 175 + row * 26
        x = 860
        while x < W - 470:
            w = rnd.randint(8, 26)
            d.rectangle([x, y, x + w, y + 10], fill=mid)
            x += w + 7
    # paper grain
    a = np.asarray(img).astype(np.float32)
    a += np.random.default_rng(value).normal(0, 6, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def stain(img, seed):
    """Ink-soaked version: purple security ink embedded in the paper; the
    printed design survives as darker purple; blotchy, darker at the edges."""
    a = np.asarray(img).astype(np.float32) / 255.0
    lum = (0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2])
    rng = np.random.default_rng(seed)
    h, w = lum.shape
    blot = rng.random((h // 40 + 2, w // 40 + 2)).astype(np.float32)
    blot = np.asarray(Image.fromarray((blot * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.minimum.reduce([xx / w, 1 - xx / w, yy / h, 1 - yy / h])
    edge = np.clip(1 - edge / 0.12, 0, 1)
    dark = np.array([0.22, 0.03, 0.36])
    bright = np.array([0.72, 0.16, 0.95])
    t = np.clip(lum * 1.15 - 0.15 * blot - 0.25 * edge, 0, 1)[..., None]
    out = dark * (1 - t) + bright * t
    # little un-inked flecks show it soaked in unevenly
    fleck = (rng.random((h, w)) > 0.9985)
    fl = Image.fromarray((fleck * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    fl = np.asarray(fl).astype(np.float32)[..., None] / 255 * 0.35
    out = out * (1 - fl) + np.array([0.55, 0.38, 0.62]) * fl
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def edge_strip(n_layers, inked):
    """Side texture of a stack of notes: horizontal paper edges."""
    h = n_layers * 16
    img = Image.new("RGB", (512, h), (150, 40, 210) if inked else (245, 240, 225))
    d = ImageDraw.Draw(img)
    for i in range(n_layers):
        y = i * 16
        if inked:
            d.rectangle([0, y, 511, y + 2], fill=(70, 10, 110))
        else:
            d.rectangle([0, y, 511, y + 11], fill=(250, 246, 236))
            d.rectangle([0, y + 12, 511, y + 15], fill=(120, 30, 170))
    return img


n500 = make_note(500, (176, 178, 160), (70, 72, 64), (128, 132, 114), (214, 214, 200), "fort")
n200 = make_note(200, (238, 186, 64), (120, 70, 20), (200, 140, 40), (250, 222, 150), "stupa")
n500.save(os.path.join(OUT, "note500.png"))
n200.save(os.path.join(OUT, "note200.png"))
stain(n500, 1).save(os.path.join(OUT, "note500_ink.png"))
stain(n200, 2).save(os.path.join(OUT, "note200_ink.png"))
edge_strip(16, True).save(os.path.join(OUT, "edge_ink.png"))
edge_strip(16, False).save(os.path.join(OUT, "edge_paper.png"))
print("textures ->", os.path.abspath(OUT))
