"""Shared texture library for the ATM security-ink documentary (all phases).

Draws stylised (not reproduction) Indian currency textures with Pillow:
  note_500_clean.png   - stone-grey/olive Rs 500 note
  note_500_ink.png     - same note soaked in purple security ink
  note_200_clean.png   - bright orange-yellow Rs 200 note
  note_500_back.png    - plain reverse side
  brick_wall.png       - warm orange brick for the bank facade

Usage: python3 make_textures.py <out_dir>
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 2048, 900  # Rs 500 note is 150 x 66 mm (~2.27:1)
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

PURPLE_INK = (132, 28, 196)  # the one purple used everywhere in the project


def font(path, size):
    return ImageFont.truetype(path, size)


def guilloche(draw, box, color, n=26, amp=18, width=3):
    x0, y0, x1, y1 = box
    for k in range(n):
        pts = []
        base = y0 + (y1 - y0) * k / n
        for x in range(x0, x1, 8):
            pts.append((x, base + amp * math.sin(x / 37.0 + k * 0.7) + amp * 0.5 * math.sin(x / 13.0)))
        draw.line(pts, fill=color, width=width)


def rosette(draw, cx, cy, r, color, lobes=18, width=3):
    for k in range(lobes):
        a = 2 * math.pi * k / lobes
        ox, oy = cx + r * 0.45 * math.cos(a), cy + r * 0.45 * math.sin(a)
        draw.ellipse((ox - r * 0.55, oy - r * 0.55, ox + r * 0.55, oy + r * 0.55), outline=color, width=width)


def red_fort(draw, x, y, s, color, hole):
    """Simple monument silhouette (arched gateway with domed pavilions)."""
    draw.rectangle((x, y - 60 * s, x + 420 * s, y), fill=color)
    draw.rectangle((x + 150 * s, y - 150 * s, x + 270 * s, y - 60 * s), fill=color)
    for cx in (x + 160 * s, x + 260 * s, x + 30 * s, x + 390 * s):
        draw.rectangle((cx - 18 * s, y - 120 * s, cx + 18 * s, y - 60 * s), fill=color)
        draw.ellipse((cx - 26 * s, y - 150 * s, cx + 26 * s, y - 104 * s), fill=color)
    draw.ellipse((x + 180 * s, y - 200 * s, x + 240 * s, y - 140 * s), fill=color)
    for k in range(5):
        ax = x + 40 * s + k * 80 * s
        draw.rectangle((ax, y - 40 * s, ax + 34 * s, y), fill=hole)
        draw.ellipse((ax, y - 58 * s, ax + 34 * s, y - 24 * s), fill=hole)


def make_note(base, deep, accent, value, thread=(40, 140, 90)):
    img = Image.new("RGB", (W, H), base)
    d = ImageDraw.Draw(img, "RGBA")
    # soft vertical gradient for paper feel
    for y in range(H):
        t = y / H
        a = int(26 * (0.5 - abs(t - 0.5)) * 2)
        d.line([(0, y), (W, y)], fill=(255, 255, 255, a))
    guilloche(d, (0, 0, W, H), deep + (60,), n=34, amp=14, width=2)
    # outer border
    d.rectangle((14, 14, W - 15, H - 15), outline=deep + (255,), width=10)
    d.rectangle((40, 40, W - 41, H - 41), outline=deep + (170,), width=4)
    # monument on the left half
    red_fort(d, 250, 690, 1.15, deep + (120,), base + (255,))
    # medallion (watermark window / portrait area, kept abstract)
    cx, cy, r = 1160, 430, 230
    d.ellipse((cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18), fill=deep + (90,))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=tuple(min(255, c + 40) for c in base) + (255,))
    rosette(d, cx, cy, r * 0.9, deep + (110,), lobes=20, width=4)
    d.ellipse((cx - r * 0.5, cy - r * 0.5, cx + r * 0.5, cy + r * 0.5), fill=deep + (150,))
    # security thread
    d.rectangle((1480, 40, 1512, H - 40), fill=thread + (230,))
    for y in range(60, H - 60, 70):
        d.rectangle((1484, y, 1508, y + 34), fill=(255, 255, 255, 90))
    # rosette on the right
    rosette(d, 1760, 330, 150, accent + (170,), lobes=16, width=5)
    # value numerals
    d.text((90, 80), f"₹{value}", font=font(FONT_BOLD, 120), fill=deep + (255,))
    d.text((1560, 600), str(value), font=font(FONT_SERIF, 190), fill=deep + (255,))
    d.text((1655, 130), str(value), font=font(FONT_BOLD, 80), fill=accent + (255,))
    # tiny microprint rows
    for y in (H - 90, 96):
        for x in range(520, 1440, 26):
            d.rectangle((x, y, x + 14, y + 6), fill=deep + (90,))
    img = img.filter(ImageFilter.GaussianBlur(0.8))
    return img


def ink_stain(clean, seed=7):
    """Soak a clean note in purple security ink: full tint + darker blotches + wet edges."""
    rnd = random.Random(seed)
    gray = clean.convert("L")
    bright = (176, 72, 226)
    tint = Image.new("RGB", (W, H), bright)
    lo, hi = gray.getextrema()
    lum = gray.point(lambda v: int(70 + 185 * (max(0, v - lo) / max(1, hi - lo)) ** 0.8))
    soaked = ImageChops.multiply(Image.merge("RGB", (lum, lum, lum)), tint)
    blot = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(blot)
    for _ in range(70):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(30, 170)
        bd.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(20, 70))
    # edges soak hardest
    edge = Image.new("L", (W, H), 0)
    ed = ImageDraw.Draw(edge)
    for k in range(60):
        ed.rectangle((k, k, W - k, H - k), outline=int(140 * (1 - k / 60)))
    blot = ImageChops.lighter(blot.filter(ImageFilter.GaussianBlur(40)), edge.filter(ImageFilter.GaussianBlur(10)))
    dark = Image.new("RGB", (W, H), (88, 14, 132))
    out = Image.composite(dark, soaked, blot)
    return out


def brick(path):
    bw, bh = 2048, 2048
    img = Image.new("RGB", (bw, bh), (120, 84, 62))
    d = ImageDraw.Draw(img)
    rnd = random.Random(3)
    rows, bl = 32, 128
    rh = bh // rows
    for r in range(rows):
        off = (bl // 2) if r % 2 else 0
        for c in range(-1, bw // bl + 1):
            x = c * bl + off
            base = rnd.choice([(168, 80, 40), (178, 90, 46), (158, 72, 38), (186, 98, 52), (150, 68, 38)])
            j = rnd.randint(-10, 10)
            col = tuple(max(0, min(255, v + j)) for v in base)
            d.rectangle((x + 4, r * rh + 4, x + bl - 4, r * rh + rh - 4), fill=col)
    img.filter(ImageFilter.GaussianBlur(1.2)).save(path)


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    n500 = make_note((158, 160, 142), (78, 84, 70), (116, 92, 60), 500)
    n500.save(out / "note_500_clean.png")
    ink_stain(n500).save(out / "note_500_ink.png")
    make_note((238, 178, 60), (150, 82, 20), (120, 60, 30), 200, thread=(40, 110, 160)).save(out / "note_200_clean.png")
    back = Image.new("RGB", (W, H), (150, 152, 136))
    bd = ImageDraw.Draw(back, "RGBA")
    guilloche(bd, (0, 0, W, H), (78, 84, 70, 70), n=30)
    bd.rectangle((14, 14, W - 15, H - 15), outline=(78, 84, 70, 255), width=10)
    back.save(out / "note_500_back.png")
    brick(out / "brick_wall.png")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "textures")
