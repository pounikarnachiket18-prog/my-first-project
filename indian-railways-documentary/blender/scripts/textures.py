"""Generate Vande Bharat livery textures with PIL (run with plain python3).

coach_livery.png : u = position along the car body (0..1 over CAR_L), v = normalised section height.
nose_livery.png  : u = t along the nose (0 = joins car body, 1 = tip), v = normalised section height.
*_rough.png      : roughness masks (black = glossy glass).
"""
import os
import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures")
CAR_L = 23.0
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "remotion", "src", "assets")
FONT = os.path.join(ASSETS, "Hind-Bold.ttf")
LOGO = os.path.join(ASSETS, "jki_logo.png")
JKI_RED = (192, 1, 15)
W, H = 8192, 1024   # ~356 px per metre both ways

WHITE = (236, 238, 240)
NAVY = (14, 38, 112)
SKIRT = (120, 126, 132)
ROOF = (176, 180, 184)
GLASS = (18, 22, 28)
SEAL = (40, 42, 46)
DOORLINE = (150, 154, 160)

# band limits (fraction of section height measured from the bottom)
SK_TOP = 0.08
STRIPE = (0.320, 0.345)
WIN = (0.375, 0.705)
ROOF_START = 0.80


def vy(f):
    return int(H * (1 - f))


def flag(im, x0, y0, fw):
    """Indian national flag (3:2) with a 24-spoke Ashoka Chakra, top-left at (x0, y0)."""
    fh = int(fw * 2 / 3)
    d = ImageDraw.Draw(im)
    d.rectangle([x0 - 3, y0 - 3, x0 + fw + 3, y0 + fh + 3], fill=(200, 202, 205))
    d.rectangle([x0, y0, x0 + fw, y0 + fh // 3], fill=(255, 103, 31))
    d.rectangle([x0, y0 + fh // 3, x0 + fw, y0 + 2 * fh // 3], fill=(255, 255, 255))
    d.rectangle([x0, y0 + 2 * fh // 3, x0 + fw, y0 + fh], fill=(4, 106, 56))
    cx, cy, rr = x0 + fw / 2, y0 + fh / 2, fh / 6 * 0.92
    navy = (6, 3, 141)
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=navy, width=max(2, int(rr * 0.12)))
    for k in range(24):
        a = 2 * math.pi * k / 24
        d.line([(cx, cy), (cx + rr * math.cos(a), cy + rr * math.sin(a))], fill=navy, width=max(1, int(rr * 0.05)))
    d.ellipse([cx - rr * 0.18, cy - rr * 0.18, cx + rr * 0.18, cy + rr * 0.18], fill=navy)


def jki_badge(im, x0, y0, bh):
    """JUST KNOW IT logo (white) on a brand-red rounded badge."""
    logo = Image.open(LOGO).convert("RGBA")
    lh = int(bh * 0.62)
    lw = int(logo.width * lh / logo.height)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    bw = lw + int(bh * 0.5)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=int(bh * 0.22), fill=JKI_RED)
    im.paste(logo, (x0 + (bw - lw) // 2, y0 + (bh - lh) // 2), logo)
    return bw


def vb_text(im, x0, yc, size, color=NAVY):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    fl = ImageFont.truetype(FONT, int(size * 0.62))
    t1 = "वन्दे भारत"
    b = d.textbbox((0, 0), t1, font=f)
    d.text((x0, yc - (b[3] + b[1]) / 2), t1, font=f, fill=color)
    x = x0 + (b[2] - b[0]) + size * 0.45
    d.line([(x, yc - size * 0.35), (x, yc + size * 0.35)], fill=color, width=max(3, size // 18))
    x += size * 0.4
    t2 = "VANDE BHARAT"
    b2 = d.textbbox((0, 0), t2, font=fl)
    d.text((x, yc - (b2[3] + b2[1]) / 2), t2, font=fl, fill=color)
    return x + b2[2] - x0


def branding(im, px, x_start, x_logo):
    """Flag + bilingual Vande Bharat lettering + JKI badge in the white band under the stripe."""
    band_top, band_bot = vy(0.300), vy(0.105)
    bh = band_bot - band_top
    fw = int(bh * 0.95 * 1.5)
    flag(im, int(x_start * px), band_top + int(bh * 0.025), fw)
    vb_text(im, int(x_start * px + fw + bh * 0.35), band_top + bh / 2, int(bh * 0.62))
    jki_badge(im, int(x_logo * px), band_top + int(bh * 0.12), int(bh * 0.76))


def coach(doors=(True, True), name="coach"):
    im = Image.new("RGB", (W, H), WHITE)
    rm = Image.new("L", (W, H), 150)
    d, r = ImageDraw.Draw(im), ImageDraw.Draw(rm)
    px = W / CAR_L
    d.rectangle([0, vy(SK_TOP), W, H], fill=SKIRT)
    d.rectangle([0, 0, W, vy(ROOF_START)], fill=ROOF)
    d.rectangle([0, vy(STRIPE[1]), W, vy(STRIPE[0])], fill=NAVY)
    d.rectangle([0, vy(0.715), W, vy(0.70)], fill=NAVY)
    # doors: 1.1 m wide, 0.8 m from each end
    door_zones = []
    if doors[0]:
        door_zones.append((0.8, 1.9))
    if doors[1]:
        door_zones.append((CAR_L - 1.9, CAR_L - 0.8))
    # windows: 1.62 m pitch, 0.11 m pillars, skipping door zones
    x = 2.4
    while x + 1.5 < CAR_L - 2.3:
        x0, x1 = x + 0.06, x + 1.51
        d.rounded_rectangle([x0 * px, vy(WIN[1]), x1 * px, vy(WIN[0])], radius=18, fill=SEAL)
        d.rounded_rectangle([x0 * px + 6, vy(WIN[1]) + 6, x1 * px - 6, vy(WIN[0]) - 6], radius=14, fill=GLASS)
        r.rounded_rectangle([x0 * px, vy(WIN[1]), x1 * px, vy(WIN[0])], radius=18, fill=8)
        x += 1.62
    for a, b in door_zones:
        d.rounded_rectangle([a * px, vy(0.73), b * px, vy(0.03)], radius=10, outline=DOORLINE, width=5)
        d.line([((a + b) / 2 * px, vy(0.73)), ((a + b) / 2 * px, vy(0.03))], fill=DOORLINE, width=4)
        for c0, c1 in ((a + 0.12, (a + b) / 2 - 0.1), ((a + b) / 2 + 0.1, b - 0.12)):
            d.rounded_rectangle([c0 * px, vy(0.66), c1 * px, vy(0.45)], radius=10, fill=GLASS)
            r.rounded_rectangle([c0 * px, vy(0.66), c1 * px, vy(0.45)], radius=10, fill=8)
    branding(im, px, 3.0, 15.2)
    # end seams
    for xe in (0.03, CAR_L - 0.03):
        d.line([(xe * px, 0), (xe * px, H)], fill=SEAL, width=6)
    im.filter(ImageFilter.GaussianBlur(0.6)).save(os.path.join(OUT, f"{name}_livery.png"))
    rm.save(os.path.join(OUT, f"{name}_rough.png"))


def nose():
    """Nose in (t, v) space. t=0 matches the coach bands."""
    w, h = 2048, 1024
    im = Image.new("RGB", (w, h), WHITE)
    rm = Image.new("L", (w, h), 150)
    d, r = ImageDraw.Draw(im), ImageDraw.Draw(rm)

    def P(t, v):
        return (t * w, h * (1 - v))

    d.rectangle([0, vy(SK_TOP) * h // H, w, h], fill=SKIRT)
    d.polygon([P(0, ROOF_START), P(0.25, ROOF_START + 0.04), P(0.25, 1.0), P(0, 1.0)], fill=ROOF)
    d.rectangle([0, h * (1 - STRIPE[1]), int(0.12 * w), h * (1 - STRIPE[0])], fill=NAVY)
    # cab-side window (behind the windscreen)
    d.rounded_rectangle([*P(0.04, 0.70), *P(0.13, 0.42)], radius=14, fill=GLASS)
    r.rounded_rectangle([*P(0.04, 0.70), *P(0.13, 0.42)], radius=14, fill=8)
    # broad navy swoosh: from the lower nose sweeping up and back to the roof line
    sw = [P(0.17, 1.0), P(0.27, 1.0), P(0.42, 0.55), P(0.62, 0.22), P(0.80, 0.10), P(0.66, 0.08),
          P(0.48, 0.22), P(0.30, 0.55)]
    d.polygon(sw, fill=NAVY)
    # wrap-around windscreen
    ws = [P(0.33, 0.97), P(0.86, 0.90), P(0.93, 0.70), P(0.90, 0.55), P(0.52, 0.52), P(0.40, 0.70)]
    d.polygon(ws, fill=SEAL)
    ws2 = [(x + (8 if i in (0, 5, 4) else -8), y + (8 if i in (0, 1) else -8)) for i, (x, y) in enumerate(ws)]
    d.polygon(ws2, fill=GLASS)
    r.polygon(ws, fill=6)
    # headlamp clusters near the tip
    d.rounded_rectangle([*P(0.86, 0.40), *P(0.95, 0.31)], radius=10, fill=(20, 20, 24))
    d.ellipse([*P(0.875, 0.385), *P(0.905, 0.33)], fill=(250, 250, 245))
    d.ellipse([*P(0.91, 0.385), *P(0.94, 0.33)], fill=(250, 250, 245))
    r.rounded_rectangle([*P(0.86, 0.40), *P(0.95, 0.31)], radius=10, fill=10)
    # lower front: dark coupler cover / obstacle deflector
    d.polygon([P(0.80, 0.0), P(1.0, 0.0), P(1.0, 0.16), P(0.86, 0.14)], fill=(52, 55, 60))
    im.filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(OUT, "nose_livery.png"))
    rm.save(os.path.join(OUT, "nose_rough.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    coach((True, True), "coach")
    coach((True, False), "dcar")   # driving car: door only at the rear end
    nose()
    print("textures written to", os.path.abspath(OUT))
