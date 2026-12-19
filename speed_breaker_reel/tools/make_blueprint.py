"""Procedural engineering blueprint for the speed-hump proposal (portrait A1, road runs vertically).

Writes assets/blueprint.png and prints the normalised (u,v) of the hump centre in plan view so the
Blender scene can place the animated red highlight ring exactly on it.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1700, 2400
BG = (22, 74, 156)
LINE = (225, 236, 255)
FAINT = (70, 120, 196)
RED = (235, 60, 60)
FONT = os.path.join(ROOT, "assets/fonts/Poppins-SemiBold.ttf")
FONTB = os.path.join(ROOT, "assets/fonts/Poppins-Bold.ttf")


def f(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def dim_v(d, x, y0, y1, label, side=1):
    d.line([(x, y0), (x, y1)], fill=LINE, width=3)
    for y in (y0, y1):
        d.line([(x - 14, y), (x + 14, y)], fill=LINE, width=3)
    for y, s in ((y0, 1), (y1, -1)):
        d.polygon([(x, y), (x - 9, y + 22 * s), (x + 9, y + 22 * s)], fill=LINE)
    txt = Image.new("RGBA", (400, 60), (0, 0, 0, 0))
    ImageDraw.Draw(txt).text((0, 0), label, font=f(36), fill=LINE)
    txt = txt.rotate(90, expand=True)
    return txt, (x + (12 if side > 0 else -60), int((y0 + y1) / 2 - 200))


def dim_h(d, y, x0, x1, label):
    d.line([(x0, y), (x1, y)], fill=LINE, width=3)
    for x in (x0, x1):
        d.line([(x, y - 14), (x, y + 14)], fill=LINE, width=3)
    for x, s in ((x0, 1), (x1, -1)):
        d.polygon([(x, y), (x + 22 * s, y - 9), (x + 22 * s, y + 9)], fill=LINE)
    tw = d.textlength(label, font=f(36))
    d.text(((x0 + x1) / 2 - tw / 2, y - 52), label, font=f(36), fill=LINE)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # grid
    for x in range(0, W, 50):
        d.line([(x, 0), (x, H)], fill=FAINT if x % 250 else (90, 140, 214), width=1)
    for y in range(0, H, 50):
        d.line([(0, y), (W, y)], fill=FAINT if y % 250 else (90, 140, 214), width=1)
    # border
    d.rectangle([40, 40, W - 40, H - 40], outline=LINE, width=6)
    d.rectangle([60, 60, W - 60, H - 60], outline=LINE, width=2)

    d.text((100, 90), "PLAN VIEW", font=f(54, True), fill=LINE)
    d.text((100, 155), "PROPOSED SPEED HUMP AT T-JUNCTION   SCALE 1:200", font=f(32), fill=LINE)

    # ---- plan view: main road vertical, side road to the left near the top
    rx0, rx1 = 620, 1080            # carriageway edges (7.0 m)
    py0, py1 = 240, 1430
    d.rectangle([rx0, py0, rx1, py1], outline=LINE, width=5)
    jy0, jy1 = 420, 640             # side road mouth (to the left)
    d.rectangle([rx0, py0, rx0 + 5, py1], fill=BG)
    d.line([(rx0, py0), (rx0, jy0)], fill=LINE, width=5)
    d.line([(rx0, jy1), (rx0, py1)], fill=LINE, width=5)
    d.line([(110, jy0), (rx0, jy0)], fill=LINE, width=5)
    d.line([(110, jy1), (rx0, jy1)], fill=LINE, width=5)
    for x in range(140, rx0 - 40, 90):
        d.line([(x, (jy0 + jy1) // 2), (x + 45, (jy0 + jy1) // 2)], fill=LINE, width=4)
    cx = (rx0 + rx1) // 2
    for y in range(py0 + 20, py1 - 20, 110):
        d.line([(cx, y), (cx, y + 55)], fill=LINE, width=5)
    # hump band (3.7 m deep) just before the junction mouth
    hy0, hy1 = 700, 820
    for k, x in enumerate(range(rx0, rx1, 24)):
        d.line([(x, hy0), (x + 120, hy1)] if False else [(x, hy0), (x, hy1)], fill=(150, 190, 245), width=2)
    d.rectangle([rx0, hy0, rx1, hy1], outline=LINE, width=5)
    # traffic arrows (left-hand traffic: northbound in left lane)
    lx = (rx0 + cx) // 2
    for ay in (1260, 1000):
        d.line([(lx, ay + 110), (lx, ay)], fill=LINE, width=6)
        d.polygon([(lx, ay - 30), (lx - 22, ay + 10), (lx + 22, ay + 10)], fill=LINE)
    # turn arrow
    d.arc([lx - 40, jy1 - 20, lx + 160, jy1 + 180], 180, 270, fill=LINE, width=6)
    # dimensions
    dim_h(d, py1 + 70, rx0, rx1, "7.00 m CARRIAGEWAY")
    t, pos = dim_v(d, rx1 + 60, hy0, hy1, "3.70 m")
    img.paste(t, pos, t)
    d.line([(rx1, hy0), (rx1 + 75, hy0)], fill=LINE, width=2)
    d.line([(rx1, hy1), (rx1 + 75, hy1)], fill=LINE, width=2)
    d.text((rx1 + 120, 690), "SPEED HUMP", font=f(40, True), fill=LINE)
    d.text((rx1 + 120, 740), "H = 100 mm", font=f(34), fill=LINE)
    d.text((rx1 + 120, 785), "CH. 0+052", font=f(34), fill=LINE)
    d.text((110, jy0 - 60), "SIDE ROAD", font=f(34), fill=LINE)
    d.text((rx1 + 120, 1120), "MAIN ROAD", font=f(40, True), fill=LINE)
    d.text((rx1 + 120, 1170), "DESIGN SPEED", font=f(32), fill=LINE)
    d.text((rx1 + 120, 1210), "25 km/h AT HUMP", font=f(32), fill=LINE)
    # the satirical red-pen notes
    d.text((150, 860), "MARKING: NIL", font=f(44, True), fill=RED)
    d.text((150, 915), "COLOUR = ROAD", font=f(44, True), fill=RED)
    d.text((150, 970), "SIGN BOARD: NO", font=f(44, True), fill=RED)
    d.line([(540, 900), (rx0 + 10, 770)], fill=RED, width=5)

    # ---- cross-section
    sy = 1560
    d.text((100, sy), "SECTION A-A", font=f(54, True), fill=LINE)
    base = 1900
    x0, x1 = 260, 1440
    d.line([(100, base), (W - 100, base)], fill=LINE, width=5)
    pts = []
    for i in range(101):
        u = i / 100
        x = x0 + (x1 - x0) * u
        y = base - 170 * (1 - (2 * u - 1) ** 2)
        pts.append((x, y))
    d.line(pts, fill=LINE, width=6)
    for x in range(x0 + 20, x1, 34):
        u = (x - x0) / (x1 - x0)
        top = base - 170 * (1 - (2 * u - 1) ** 2)
        d.line([(x, base), (x + min(30, base - top), max(top, base - 30))], fill=(150, 190, 245), width=2)
    # pavement layers
    for k, (lab, th) in enumerate((("BC 40 mm", 40), ("DBM 50 mm", 60), ("WMM 250 mm", 110))):
        d.line([(100, base + sum(t for _, t in (("", 40), ("", 60), ("", 110))[: k + 1])), (W - 100, base + sum(t for _, t in (("", 40), ("", 60), ("", 110))[: k + 1]))], fill=LINE, width=2)
        d.text((W - 420, base + 4 + sum(t for _, t in (("", 40), ("", 60), ("", 110))[:k])), lab, font=f(28), fill=LINE)
    dim_h(d, base - 230, x0, x1, "W = 3.70 m (PARABOLIC)")
    d.line([(x1 + 40, base), (x1 + 40, base - 170)], fill=LINE, width=3)
    d.text((x1 + 60, base - 120), "H=0.10 m", font=f(34), fill=LINE)

    # ---- title block
    ty = 2170
    d.rectangle([60, ty, W - 60, H - 60], outline=LINE, width=4)
    d.line([(980, ty), (980, H - 60)], fill=LINE, width=3)
    d.line([(980, ty + 85), (W - 60, ty + 85)], fill=LINE, width=3)
    d.text((90, ty + 20), "ROAD WORKS DIVISION (FICTIONAL)", font=f(40, True), fill=LINE)
    d.text((90, ty + 80), "SPEED HUMP - TYPE B", font=f(34), fill=LINE)
    d.text((90, ty + 125), "REF: IRC:99 GUIDELINES", font=f(30), fill=LINE)
    d.text((1005, ty + 22), "DRG. NO. RW/SH/07", font=f(34), fill=LINE)
    d.text((1005, ty + 105), "SCALE 1:200   REV. 0", font=f(32), fill=LINE)

    img = img.filter(ImageFilter.GaussianBlur(0.6))
    # paper texture / slight vignette
    vig = Image.radial_gradient("L").resize((W, H))
    dark = Image.new("RGB", (W, H), (8, 30, 70))
    img = Image.composite(dark, img, vig.point(lambda v: int(max(0, v - 150) * 0.6)))
    out = os.path.join(ROOT, "assets/blueprint.png")
    img.save(out)
    hump_uv = ((rx0 + rx1) / 2 / W, 1 - (hy0 + hy1) / 2 / H)
    meta = {"hump_uv": hump_uv, "hump_w_frac": (rx1 - rx0) / W, "hump_h_frac": (hy1 - hy0) / H}
    json.dump(meta, open(os.path.join(ROOT, "assets/blueprint.json"), "w"), indent=1)
    print(out, meta)


if __name__ == "__main__":
    main()
