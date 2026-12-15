"""Procedural textures for the camp-stove reel (PIL only).

Outputs into ../assets/textures:
  can_label.png      colour of the printed can wrap (original "ALPINE VOLT" design, red + silver)
  can_label_ink.png  ink mask: black = bare tinted aluminium (metallic), white = opaque ink
  cutting_mat.png    green self-healing cutting mat with grid + ruler marks
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "textures")
os.makedirs(OUT, exist_ok=True)

FONT_X = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_S = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"

BLUE = (178, 16, 26)      # can base colour (now a deep red; name kept for the layout code)
BLUE_D = (96, 8, 14)
SILVER = (214, 218, 224)
ORANGE = (255, 184, 28)   # gold accent
WHITE = (246, 248, 248)


def can_label(W=2400, H=1110):
    """Deep-blue + brushed-silver wrap (original ALPINE VOLT design, horizontal layout).
    Wrap covers z = 0.012 .. 0.108 m on the can (v = 0 at the bottom).
    Ink mask: black = metal showing through (blue-tinted or bare silver), white = opaque ink.
    The bottom ~22 % is blue with a silver pinstripe: that part becomes the stove."""
    img = Image.new("RGB", (W, H), BLUE)
    ink = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    di = ImageDraw.Draw(ink)
    for y in range(H):
        t = y / H
        k = 1.0 - 0.22 * abs(t - 0.5) ** 1.4
        d.line([(0, y), (W, y)], fill=tuple(int(v * k) for v in BLUE))

    def band(y0, y1, col, inkv=0):
        d.rectangle([0, H - y1, W, H - y0], fill=col)
        di.rectangle([0, H - y1, W, H - y0], fill=inkv)

    # wide brushed-silver band carrying the wordmark (bare aluminium: ink 0)
    band(int(H * 0.30), int(H * 0.56), SILVER)
    band(int(H * 0.285), int(H * 0.30), ORANGE, 255)
    band(int(H * 0.11), int(H * 0.125), SILVER)     # pinstripe on the stove part
    band(int(H * 0.965), int(H * 0.98), SILVER)

    fX = ImageFont.truetype(FONT_X, 170)
    fB = ImageFont.truetype(FONT_B, 52)
    fS = ImageFont.truetype(FONT_S, 40)

    def logo(cx):
        # silver mountain mark with an orange bolt, above the band
        base = int(H * 0.40)            # image y of the band top edge
        top = int(H * 0.06)
        pk = [(cx - 210, base), (cx - 40, top + 40), (cx + 30, top + 120), (cx + 90, top + 70), (cx + 210, base)]
        d.polygon(pk, fill=SILVER)
        inner = [(cx - 150, base), (cx - 40, top + 120), (cx + 20, top + 175), (cx + 90, top + 140), (cx + 150, base)]
        d.polygon(inner, fill=BLUE_D)
        di.polygon(inner, fill=0)
        bolt = [(cx + 5, top), (cx - 55, top + 170), (cx - 5, top + 170), (cx - 40, base + 10),
                (cx + 70, top + 130), (cx + 15, top + 130), (cx + 60, top)]
        d.polygon(bolt, fill=ORANGE)
        di.polygon(bolt, fill=255)
        t1 = "ALPINE VOLT"
        w1 = d.textlength(t1, font=fX)
        y1 = int(H * 0.47)
        d.text((cx - w1 / 2, y1), t1, font=fX, fill=BLUE_D)
        di.text((cx - w1 / 2, y1), t1, font=fX, fill=255)
        s = "MOUNTAIN ENERGY"
        ws = d.textlength(s, font=fB)
        d.text((cx - ws / 2, int(H * 0.735)), s, font=fB, fill=SILVER)
        di.text((cx - ws / 2, int(H * 0.735)), s, font=fB, fill=255)

    logo(W * 0.25)
    logo(W * 0.75)
    for cx in (W * 0.0, W * 0.5, W * 1.0):
        for i, s in enumerate(["355 ml  ·  CAFFEINATED", "GLACIER WATER"]):
            ws = d.textlength(s, font=fS)
            y = int(H * 0.725) + i * 50
            d.text((cx - ws / 2, y), s, font=fS, fill=SILVER)
            di.text((cx - ws / 2, y), s, font=fS, fill=255)

    img.save(os.path.join(OUT, "can_label.png"))
    ink.save(os.path.join(OUT, "can_label_ink.png"))


def cutting_mat(N=2048, cm=30):
    """30 x 30 cm mat; 1 cm grid, bold every 5 cm, ruler ticks along two edges."""
    rnd = random.Random(3)
    base = (22, 128, 74)
    img = Image.new("RGB", (N, N), base)
    d = ImageDraw.Draw(img)
    # subtle mottling
    for _ in range(9000):
        x, y = rnd.randrange(N), rnd.randrange(N)
        r = rnd.randrange(2, 10)
        k = rnd.uniform(-8, 8)
        c = tuple(max(0, min(255, int(v + k))) for v in base)
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    img = img.filter(ImageFilter.GaussianBlur(3))
    d = ImageDraw.Draw(img)
    px = N / cm
    margin = 1.5
    for i in range(cm + 1):
        p = i * px
        bold = i % 5 == 0
        col = (170, 225, 190) if bold else (110, 190, 140)
        w = 4 if bold else 2
        if margin <= i <= cm - margin:
            d.line([(p, margin * px), (p, (cm - margin) * px)], fill=col, width=w)
            d.line([(margin * px, p), ((cm - margin) * px, p)], fill=col, width=w)
    # ruler ticks (mm) along top and left edges
    f = ImageFont.truetype(FONT_B, 34)
    for mm in range(0, cm * 10 + 1):
        p = mm * px / 10
        L = 30 if mm % 10 == 0 else (20 if mm % 5 == 0 else 11)
        d.line([(p, 0), (p, L)], fill=(225, 245, 230), width=2)
        d.line([(0, p), (L, p)], fill=(225, 245, 230), width=2)
        if mm % 10 == 0 and 0 < mm < cm * 10:
            s = str(mm // 10)
            d.text((p + 4, 30), s, font=f, fill=(225, 245, 230))
    # faint healed cut lines
    for _ in range(25):
        x0, y0 = rnd.uniform(0, N), rnd.uniform(0, N)
        a = rnd.uniform(0, math.pi)
        L = rnd.uniform(80, 400)
        d.line([(x0, y0), (x0 + L * math.cos(a), y0 + L * math.sin(a))], fill=(30, 140, 84), width=1)
    img.save(os.path.join(OUT, "cutting_mat.png"))


if __name__ == "__main__":
    can_label()
    cutting_mat()
    print("textures ->", os.path.abspath(OUT))
