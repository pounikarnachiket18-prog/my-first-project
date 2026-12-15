"""Procedural textures for the camp-stove reel (PIL only).

Outputs into ../assets/textures:
  can_label.png      colour of the printed can wrap (original "ALPINE VOLT" design)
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

TEAL = (8, 118, 122)
TEAL_D = (4, 70, 78)
ORANGE = (255, 122, 26)
WHITE = (246, 248, 248)


def can_label(W=2400, H=1110):
    """Wrap covers z = 0.012 .. 0.108 m on the can (v = 0 at the bottom).
    The bottom ~22 % is a plain teal band with an orange stripe: that is the
    part that ends up on the stove, so it must read well on its own."""
    img = Image.new("RGB", (W, H), TEAL)
    ink = Image.new("L", (W, H), 0)  # teal = tinted metal
    d = ImageDraw.Draw(img)
    di = ImageDraw.Draw(ink)

    # vertical shading of the teal (slightly darker toward bottom/top)
    for y in range(H):
        t = y / H
        k = 1.0 - 0.25 * abs(t - 0.45) ** 1.5
        c = tuple(int(v * k) for v in TEAL)
        d.line([(0, y), (W, y)], fill=c)

    # stripes near the bottom (bottom of image = bottom of can)
    def band(y0, y1, col, inkv):
        d.rectangle([0, H - y1, W, H - y0], fill=col)
        di.rectangle([0, H - y1, W, H - y0], fill=inkv)

    band(int(H * 0.10), int(H * 0.135), ORANGE, 255)
    band(int(H * 0.15), int(H * 0.16), WHITE, 255)
    band(int(H * 0.93), int(H * 0.95), ORANGE, 255)

    fX = ImageFont.truetype(FONT_X, 190)
    fX2 = ImageFont.truetype(FONT_X, 230)
    fB = ImageFont.truetype(FONT_B, 56)
    fS = ImageFont.truetype(FONT_S, 40)

    def logo(cx):
        # mountain peak with snow cap and a lightning bolt through it
        base = int(H * 0.60)
        pk = [(cx - 300, base), (cx - 60, int(H * 0.25)), (cx + 40, int(H * 0.36)),
              (cx + 120, int(H * 0.29)), (cx + 300, base)]
        d.polygon(pk, fill=WHITE)
        di.polygon(pk, fill=255)
        inner = [(cx - 230, base), (cx - 60, int(H * 0.36)), (cx + 20, int(H * 0.44)),
                 (cx + 120, int(H * 0.38)), (cx + 230, base)]
        d.polygon(inner, fill=TEAL_D)
        di.polygon(inner, fill=0)
        bolt = [(cx + 10, int(H * 0.20)), (cx - 70, int(H * 0.44)), (cx - 5, int(H * 0.44)),
                (cx - 50, int(H * 0.66)), (cx + 90, int(H * 0.38)), (cx + 20, int(H * 0.38)),
                (cx + 75, int(H * 0.20))]
        d.polygon(bolt, fill=ORANGE)
        di.polygon(bolt, fill=255)
        # wordmark
        t1, t2 = "ALPINE", "VOLT"
        w1 = d.textlength(t1, font=fX)
        w2 = d.textlength(t2, font=fX2)
        y1 = int(H * 0.615)
        d.text((cx - w1 / 2, y1), t1, font=fX, fill=WHITE)
        di.text((cx - w1 / 2, y1), t1, font=fX, fill=255)
        # VOLT sits on the top edge above the peak
        y2 = int(H * 0.005)
        d.text((cx - w2 / 2, y2), t2, font=fX2, fill=ORANGE)
        di.text((cx - w2 / 2, y2), t2, font=fX2, fill=255)
        s = "MOUNTAIN ENERGY DRINK"
        ws = d.textlength(s, font=fB)
        d.text((cx - ws / 2, int(H * 0.795)), s, font=fB, fill=WHITE)
        di.text((cx - ws / 2, int(H * 0.795)), s, font=fB, fill=255)

    # two logos so the brand reads from any side
    logo(W * 0.25)
    logo(W * 0.75)
    # small side copy between the logos
    for cx in (W * 0.0, W * 0.5, W * 1.0):
        for i, s in enumerate(["355 ml", "CAFFEINATED", "GLACIER WATER"]):
            ws = d.textlength(s, font=fS)
            y = int(H * 0.45) + i * 52
            d.text((cx - ws / 2, y), s, font=fS, fill=WHITE)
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
