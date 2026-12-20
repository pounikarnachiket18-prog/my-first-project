"""Painted Indian goods-truck art (original): decorated side boards, 'HORN OK PLEASE' tailgate,
cab visor and headboard. One set per colour scheme (index into vehicles.TRUCK_COLOURS).

    /root/bpyenv/bin/python tools/make_truck_art.py   ->  assets/textures/truck/<part>_<i>.png
"""
from PIL import Image, ImageDraw, ImageFont
import os, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets/textures/truck")
os.makedirs(OUT, exist_ok=True)
F_EN = os.path.join(ROOT, "assets/fonts/Poppins-ExtraBold.ttf")
F_MR = os.path.join(ROOT, "assets/fonts/Mukta-ExtraBold.ttf")

# (body, trim, accent, ink) per scheme; body colours follow vehicles.TRUCK_COLOURS cargo colours
SCHEMES = [
    ((222, 120, 20), (250, 205, 30), (20, 120, 60), (120, 20, 20)),
    ((30, 105, 190), (240, 240, 240), (250, 190, 20), (230, 40, 40)),
    ((200, 30, 25), (250, 175, 30), (20, 90, 170), (255, 255, 255)),
    ((40, 140, 60), (245, 240, 220), (230, 60, 40), (250, 200, 30)),
]


def font(p, px):
    return ImageFont.truetype(p, int(px), layout_engine=ImageFont.Layout.RAQM)


def centred(d, cx, cy, s, f, fill, stroke=0, sfill=None, lang=None):
    kw = {"language": lang} if lang else {}
    bb = d.textbbox((0, 0), s, font=f, stroke_width=stroke, **kw)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), s, font=f, fill=fill,
           stroke_width=stroke, stroke_fill=sfill, **kw)


def zigzag(d, x0, x1, y0, h, col, n):
    w = (x1 - x0) / n
    for i in range(n):
        d.polygon([(x0 + i * w, y0 + h), (x0 + (i + 0.5) * w, y0), (x0 + (i + 1) * w, y0 + h)], fill=col)


def flower(d, cx, cy, r, petal, centre):
    for k in range(8):
        a = k * math.pi / 4
        px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
        d.ellipse([px - r * 0.42, py - r * 0.42, px + r * 0.42, py + r * 0.42], fill=petal)
    d.ellipse([cx - r * 0.4, cy - r * 0.4, cx + r * 0.4, cy + r * 0.4], fill=centre)


def side(i, body, trim, acc, ink):
    W, H = 2048, 384                                   # 7.0 m x 1.3 m board
    im = Image.new("RGB", (W, H), body)
    d = ImageDraw.Draw(im)
    for y in range(70, H - 40, 46):                    # plank seams
        d.line([(0, y), (W, y)], fill=tuple(int(c * 0.72) for c in body), width=4)
    for x in range(0, W, 256):                         # vertical stanchions
        d.rectangle([x, 0, x + 14, H], fill=tuple(int(c * 0.55) for c in body))
    d.rectangle([0, 0, W, 58], fill=trim)              # top border band with zigzag + dots
    zigzag(d, 0, W, 6, 46, acc, 64)
    d.rectangle([0, H - 34, W, H], fill=acc)
    for x in range(16, W, 32):
        d.ellipse([x - 7, H - 24, x + 7, H - 10], fill=trim)
    # centre medallion + painted lettering
    flower(d, W * 0.5, H * 0.55, 105, acc, trim)
    flower(d, W * 0.5, H * 0.55, 46, trim, ink)
    f_mr = font(F_MR, 120)
    centred(d, W * 0.24, H * 0.55, "राष्ट्रीय परमिट", f_mr, trim, stroke=5, sfill=ink, lang="mr")
    centred(d, W * 0.77, H * 0.55, "NATIONAL PERMIT", font(F_EN, 96), trim, stroke=5, sfill=ink)
    im.save(os.path.join(OUT, f"side_{i}.png"))


def rear(i, body, trim, acc, ink):
    W, H = 1024, 640                                   # 2.4 m x 1.5 m tailgate
    im = Image.new("RGB", (W, H), body)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], outline=trim, width=26)
    zigzag(d, 26, W - 26, 26, 34, acc, 24)
    centred(d, W / 2, 168, "HORN", font(F_EN, 150), trim, stroke=7, sfill=ink)
    d.ellipse([W / 2 - 90, 268, W / 2 + 90, 448], fill=acc, outline=trim, width=10)
    centred(d, W / 2, 358, "OK", font(F_EN, 100), trim, stroke=5, sfill=ink)
    flower(d, 170, 358, 70, acc, trim)
    flower(d, W - 170, 358, 70, acc, trim)
    centred(d, W / 2, 530, "PLEASE", font(F_EN, 140), trim, stroke=7, sfill=ink)
    d.rectangle([26, H - 60, W - 26, H - 26], fill=(250, 250, 250))       # reflective tape
    for x in range(26, W - 26, 80):
        d.rectangle([x, H - 60, x + 40, H - 26], fill=(220, 30, 30))
    im.save(os.path.join(OUT, f"rear_{i}.png"))


def visor(i, body, trim, acc, ink):
    W, H = 1024, 192                                   # 2.5 m x 0.45 m cab visor / headboard strip
    im = Image.new("RGB", (W, H), trim)
    d = ImageDraw.Draw(im)
    d.rectangle([0, H - 40, W, H], fill=acc)
    zigzag(d, 0, W, 0, 34, body, 26)
    for x in range(64, W, 128):
        flower(d, x, 104, 34, acc, ink)
    im.save(os.path.join(OUT, f"visor_{i}.png"))


for i, sc in enumerate(SCHEMES):
    side(i, *sc)
    rear(i, *sc)
    visor(i, *sc)
print("truck art:", sorted(os.listdir(OUT)))
