"""Procedural Indian rupee note textures (Mahatma Gandhi New Series look).

Stylised artwork for a 3D animation: colours, layout and motifs follow the
real ₹500 (stone grey) and ₹200 (bright yellow) notes, but the portrait and
monuments are drawn as simple engraved-style graphics, not copied artwork.

Usage:  python textures.py  -> writes PNGs into ./textures/
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "textures")
FONT_DEVA = os.path.join(HERE, "..", "fonts", "NotoSansDevanagari.ttf")
FONT_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

W, H = 1500, 660  # 150 x 66 mm at 10 px/mm

NOTES = {
    "500": dict(
        base=(176, 172, 160), light=(205, 201, 189), dark=(84, 86, 80),
        ink=(70, 74, 66), accent=(128, 120, 96), thread=(70, 150, 120),
        deva="५००", monument="redfort",
    ),
    "200": dict(
        base=(236, 170, 62), light=(250, 206, 120), dark=(150, 84, 20),
        ink=(118, 62, 14), accent=(200, 110, 30), thread=(60, 130, 120),
        deva="२००", monument="stupa",
    ),
}


def font(path, size, deva=False):
    f = ImageFont.truetype(path, size)
    if deva:
        try:
            f.set_variation_by_axes([600, 100])
        except Exception:
            pass
    return f


def paper(c, seed):
    rnd = random.Random(seed)
    img = Image.new("RGB", (W, H), c["base"])
    d = ImageDraw.Draw(img)
    # soft gradient bands like offset-printed underprint
    for x in range(0, W, 4):
        t = 0.5 + 0.5 * math.sin(x / W * math.pi * 2.0 + 0.6)
        col = tuple(int(c["base"][i] * (1 - 0.18 * t) + c["light"][i] * 0.18 * t) for i in range(3))
        d.line([(x, 0), (x, H)], fill=col, width=4)
    # guilloche rosettes / wave underprint
    for k in range(70):
        amp = 18 + k * 0.6
        pts = []
        for x in range(0, W + 10, 10):
            y = H * 0.5 + amp * math.sin(x * 0.012 + k * 0.33) + (k - 35) * 7
            pts.append((x, y))
        col = tuple(int(c["base"][i] * 0.88 + c["dark"][i] * 0.12) for i in range(3))
        d.line(pts, fill=col, width=1)
    # micro noise
    px = img.load()
    for _ in range(W * H // 6):
        x, y = rnd.randrange(W), rnd.randrange(H)
        r, g, b = px[x, y]
        n = rnd.randint(-10, 10)
        px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    return img


def rosette(d, cx, cy, r, col, n=36, w=1):
    for k in range(n):
        a = k / n * math.pi * 2
        pts = []
        for s in range(0, 361, 6):
            t = math.radians(s)
            rr = r * (0.55 + 0.45 * math.cos(3 * t + a))
            pts.append((cx + rr * math.cos(t + a), cy + rr * math.sin(t + a)))
        d.line(pts, fill=col, width=w)


def portrait(img, cx, cy, c):
    """Engraved-style medallion: bald head with round spectacles (hatching)."""
    layer = Image.new("L", (W, H), 0)
    m = ImageDraw.Draw(layer)
    # head + shoulders silhouette mask
    m.ellipse([cx - 120, cy - 190, cx + 120, cy + 70], fill=255)          # head
    m.ellipse([cx - 160, cy - 60, cx - 110, cy + 20], fill=255)           # ear L
    m.ellipse([cx + 110, cy - 60, cx + 160, cy + 20], fill=255)           # ear R
    m.polygon([(cx - 90, cy + 40), (cx + 90, cy + 40), (cx + 70, cy + 120), (cx - 70, cy + 120)], fill=255)  # neck
    m.pieslice([cx - 260, cy + 90, cx + 260, cy + 460], 180, 360, fill=255)  # shoulders
    hatch = Image.new("L", (W, H), 0)
    hd = ImageDraw.Draw(hatch)
    for y in range(cy - 200, cy + 280, 6):
        hd.line([(cx - 280, y), (cx + 280, y + 40)], fill=255, width=2)
    tone = Image.composite(hatch, Image.new("L", (W, H), 0), layer)
    d = ImageDraw.Draw(img)
    inkimg = Image.new("RGB", (W, H), c["ink"])
    img.paste(inkimg, (0, 0), tone.point(lambda v: int(v * 0.75)))
    # facial lines + spectacles
    d.ellipse([cx - 120, cy - 190, cx + 120, cy + 70], outline=c["ink"], width=4)
    for ex in (-48, 48):
        d.ellipse([cx + ex - 34, cy - 70, cx + ex + 34, cy - 10], outline=c["ink"], width=5)
    d.line([(cx - 14, cy - 42), (cx + 14, cy - 42)], fill=c["ink"], width=5)
    d.line([(cx - 82, cy - 46), (cx - 128, cy - 56)], fill=c["ink"], width=4)
    d.line([(cx + 82, cy - 46), (cx + 128, cy - 56)], fill=c["ink"], width=4)
    d.line([(cx, cy - 30), (cx - 10, cy + 8), (cx + 6, cy + 12)], fill=c["ink"], width=3)  # nose
    for k in range(-30, 31, 6):
        d.line([(cx + k, cy + 18), (cx + k * 1.1, cy + 30)], fill=c["ink"], width=2)  # moustache
    d.line([(cx - 22, cy + 40), (cx + 22, cy + 40)], fill=c["ink"], width=2)
    d.line([(cx - 20, cy - 120), (cx - 60, cy - 150)], fill=c["ink"], width=2)
    # mantle folds
    for k in range(-3, 4):
        d.arc([cx - 230 + k * 18, cy + 110, cx + 230 + k * 18, cy + 520], 200, 340, fill=c["dark"], width=2)


def ashoka(d, cx, cy, s, col):
    """Lion-capital emblem, simplified."""
    d.rectangle([cx - 30 * s, cy + 40 * s, cx + 30 * s, cy + 52 * s], fill=col)        # abacus
    d.ellipse([cx - 8 * s, cy + 40 * s, cx + 8 * s, cy + 52 * s], outline=(255, 255, 255), width=1)
    d.polygon([(cx - 26 * s, cy + 52 * s), (cx + 26 * s, cy + 52 * s), (cx + 16 * s, cy + 66 * s), (cx - 16 * s, cy + 66 * s)], fill=col)
    for ox in (-18, 0, 18):  # three visible lions
        d.ellipse([cx + (ox - 11) * s, cy + 2 * s, cx + (ox + 11) * s, cy + 26 * s], fill=col)
        d.polygon([(cx + (ox - 9) * s, cy + 20 * s), (cx + (ox + 9) * s, cy + 20 * s), (cx + (ox + 7) * s, cy + 40 * s), (cx + (ox - 7) * s, cy + 40 * s)], fill=col)
        d.ellipse([cx + (ox - 13) * s, cy - 6 * s, cx + (ox + 13) * s, cy + 14 * s], fill=col)


def redfort(d, x0, y0, w, h, col, colL):
    d.rectangle([x0, y0 + h * 0.45, x0 + w, y0 + h], fill=col)
    for k in range(9):
        x = x0 + w * (0.05 + 0.1 * k)
        d.rectangle([x, y0 + h * 0.55, x + w * 0.05, y0 + h * 0.85], fill=colL)
        d.pieslice([x, y0 + h * 0.5, x + w * 0.05, y0 + h * 0.62], 180, 360, fill=colL)
    d.rectangle([x0 + w * 0.42, y0 + h * 0.25, x0 + w * 0.58, y0 + h * 0.5], fill=col)
    d.pieslice([x0 + w * 0.44, y0 + h * 0.1, x0 + w * 0.56, y0 + h * 0.4], 180, 360, fill=col)
    for xx in (0.02, 0.9):
        d.rectangle([x0 + w * xx, y0 + h * 0.2, x0 + w * (xx + 0.08), y0 + h * 0.5], fill=col)
        d.pieslice([x0 + w * xx, y0 + h * 0.05, x0 + w * (xx + 0.08), y0 + h * 0.32], 180, 360, fill=col)
    d.line([(x0 + w * 0.5, y0), (x0 + w * 0.5, y0 + h * 0.12)], fill=col, width=3)
    d.polygon([(x0 + w * 0.5, y0), (x0 + w * 0.56, y0 + h * 0.03), (x0 + w * 0.5, y0 + h * 0.06)], fill=(230, 120, 30))
    for k in range(40):  # brick hatching
        yy = y0 + h * 0.45 + k * h * 0.0137
        d.line([(x0, yy), (x0 + w, yy)], fill=colL, width=1)


def stupa(d, x0, y0, w, h, col, colL):
    d.rectangle([x0, y0 + h * 0.75, x0 + w, y0 + h], fill=col)
    d.pieslice([x0 + w * 0.12, y0 + h * 0.25, x0 + w * 0.88, y0 + h * 1.25], 180, 360, fill=col)
    d.rectangle([x0 + w * 0.44, y0 + h * 0.12, x0 + w * 0.56, y0 + h * 0.27], fill=col)
    d.rectangle([x0 + w * 0.40, y0 + h * 0.08, x0 + w * 0.60, y0 + h * 0.12], fill=col)
    for k in range(12):
        x = x0 + w * (0.02 + k * 0.08)
        d.rectangle([x, y0 + h * 0.62, x + w * 0.018, y0 + h], fill=colL)
    d.line([(x0, y0 + h * 0.66), (x0 + w, y0 + h * 0.66)], fill=colL, width=4)
    # torana gateway
    gx = x0 + w * 0.06
    d.rectangle([gx, y0 + h * 0.35, gx + w * 0.02, y0 + h], fill=col)
    d.rectangle([gx + w * 0.16, y0 + h * 0.35, gx + w * 0.18, y0 + h], fill=col)
    for k in range(3):
        d.rectangle([gx - w * 0.02, y0 + h * (0.3 + k * 0.07), gx + w * 0.2, y0 + h * (0.33 + k * 0.07)], fill=col)


def text(d, xy, s, f, fill, anchor="la"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def front(denom):
    c = NOTES[denom]
    img = paper(c, int(denom))
    d = ImageDraw.Draw(img)
    # watermark window (lighter, blank) on the right
    d.rounded_rectangle([1090, 110, 1300, 500], 60, fill=c["light"])
    rosette(d, 1195, 305, 95, tuple(int(v * 0.95) for v in c["light"]), n=24)
    # central portrait medallion
    rosette(d, 780, 330, 260, tuple(int(c["base"][i] * 0.8 + c["dark"][i] * 0.2) for i in range(3)), n=48)
    portrait(img, 780, 335, c)
    d = ImageDraw.Draw(img)
    # headings
    text(d, (780, 40), "भारतीय रिज़र्व बैंक", font(FONT_DEVA, 42, True), c["ink"], "ma")
    text(d, (780, 96), "RESERVE BANK OF INDIA", font(FONT_SERIF_B, 34), c["ink"], "ma")
    text(d, (780, 140), "GUARANTEED BY THE CENTRAL GOVERNMENT", font(FONT_SANS, 16), c["ink"], "ma")
    # big Devanagari numeral bottom-left; latent "500" left
    text(d, (60, 330), c["deva"], font(FONT_DEVA, 120, True), c["ink"], "lm")
    text(d, (60, 120), denom, font(FONT_SANS_B, 64), c["dark"], "lm")
    # colour-shift numeral bottom right
    text(d, (1440, 600), "₹" + denom, font(FONT_DEVA, 110, True), (60, 120, 90) if denom == "500" else (40, 110, 80), "rs")
    # small numerals top-right
    text(d, (1300, 40), denom, font(FONT_SANS_B, 48), c["ink"], "ra")
    # security thread (windowed) left of portrait
    for y in range(0, H, 42):
        d.rectangle([1010, y, 1026, y + 26], fill=c["thread"])
    # emblem bottom right of portrait + serial numbers
    ashoka(d, 1385, 300, 1.5, c["ink"])
    sn = "7GK 4" + ("38219" if denom == "500" else "61057")
    text(d, (60, 205), sn, font(FONT_SANS_B, 30), (150, 30, 30), "lm")
    text(d, (1440, 495), sn, font(FONT_SANS_B, 30), (150, 30, 30), "rm")
    text(d, (780, 590), "मैं धारक को " + denom + " रुपये अदा करने का वचन देता हूँ", font(FONT_DEVA, 20, True), c["ink"], "mm")
    text(d, (780, 625), "I PROMISE TO PAY THE BEARER THE SUM OF " + ("FIVE HUNDRED" if denom == "500" else "TWO HUNDRED") + " RUPEES", font(FONT_SANS, 15), c["ink"], "mm")
    # bleed lines (angular lines for visually impaired)
    for k in range(4 if denom == "200" else 5):
        d.line([(10, 200 + k * 26), (40, 220 + k * 26)], fill=c["ink"], width=4)
        d.line([(W - 40, 200 + k * 26), (W - 10, 220 + k * 26)], fill=c["ink"], width=4)
    d.rectangle([0, 0, W - 1, H - 1], outline=tuple(int(v * 0.8) for v in c["base"]), width=6)
    return img.filter(ImageFilter.GaussianBlur(0.6))


def back(denom):
    c = NOTES[denom]
    img = paper(c, int(denom) + 7)
    d = ImageDraw.Draw(img)
    rosette(d, 300, 300, 200, tuple(int(c["base"][i] * 0.8 + c["dark"][i] * 0.2) for i in range(3)), n=40)
    colL = tuple(int(c["base"][i] * 0.6 + c["light"][i] * 0.4) for i in range(3))
    if c["monument"] == "redfort":
        redfort(d, 520, 180, 700, 330, c["dark"], colL)
    else:
        stupa(d, 560, 170, 620, 340, c["dark"], colL)
    d.rounded_rectangle([60, 90, 300, 520], 60, fill=c["light"])
    text(d, (1440, 600), denom, font(FONT_SANS_B, 150), c["ink"], "rs")
    text(d, (180, 600), "2025", font(FONT_SANS_B, 28), c["ink"], "mm")
    text(d, (880, 60), "भारतीय रिज़र्व बैंक", font(FONT_DEVA, 30, True), c["ink"], "ma")
    text(d, (880, 105), "RESERVE BANK OF INDIA", font(FONT_SERIF_B, 26), c["ink"], "ma")
    # language panel
    for k in range(8):
        d.line([(330, 200 + k * 28), (500, 200 + k * 28)], fill=c["accent"], width=6)
    # Swachh Bharat spectacles logo
    for ex in (-36, 36):
        d.ellipse([170 + ex - 30, 560 - 22, 170 + ex + 30, 560 + 22], outline=c["ink"], width=4)
    text(d, (1440, 70), "₹" + denom, font(FONT_DEVA, 60, True), c["ink"], "ra")
    d.rectangle([0, 0, W - 1, H - 1], outline=tuple(int(v * 0.8) for v in c["base"]), width=6)
    return img.filter(ImageFilter.GaussianBlur(0.6))


def edge(denom):
    """Side of a 100-note bundle: fine paper layers, slightly varied."""
    c = NOTES[denom]
    rnd = random.Random(int(denom) * 3)
    img = Image.new("RGB", (1024, 256), c["base"])
    d = ImageDraw.Draw(img)
    y = 0.0
    while y < 256:
        t = rnd.random()
        col = tuple(max(0, min(255, int(c["light"][i] * (0.75 + 0.3 * t)))) for i in range(3))
        d.line([(0, int(y)), (1024, int(y))], fill=col, width=1)
        if rnd.random() < 0.5:
            d.line([(0, int(y) + 1), (1024, int(y) + 1)], fill=tuple(int(v * 0.7) for v in c["base"]), width=1)
        y += 2.56
    return img


def band(denom):
    """Paper strap around a bundle with printed denomination."""
    img = Image.new("RGB", (1024, 256), (236, 230, 214))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1024, 18], fill=(170, 40, 40))
    d.rectangle([0, 238, 1024, 256], fill=(170, 40, 40))
    for k in range(4):
        text(d, (128 + k * 256, 128), "₹" + denom + " × 100", font(FONT_DEVA, 54, True), (70, 50, 40), "mm")
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    for denom in NOTES:
        front(denom).save(os.path.join(OUT, f"inr{denom}_front.png"))
        back(denom).save(os.path.join(OUT, f"inr{denom}_back.png"))
        edge(denom).save(os.path.join(OUT, f"inr{denom}_edge.png"))
        band(denom).save(os.path.join(OUT, f"inr{denom}_band.png"))
    print("textures written to", OUT)


if __name__ == "__main__":
    main()
