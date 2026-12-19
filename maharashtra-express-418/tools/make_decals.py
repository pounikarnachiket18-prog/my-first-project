"""Render Devanagari/Latin decals to PNG (Blender text can't shape Devanagari)."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, "assets", "fonts")
OUT = os.path.join(ROOT, "assets", "decals")
os.makedirs(OUT, exist_ok=True)
MAROON = (88, 18, 20); CREAM = (232, 214, 170); BLACK = (18, 18, 18); YELLOW = (240, 196, 40)

def font(name, size): return ImageFont.truetype(os.path.join(F, name), size, layout_engine=ImageFont.Layout.RAQM)

def centered(d, box, text, f, fill):
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    x = box[0] + (box[2] - box[0] - (r - l)) / 2 - l
    y = box[1] + (box[3] - box[1] - (b - t)) / 2 - t
    d.text((x, y), text, font=f, fill=fill)

# loco number plate: cream digits on maroon (transparent bg so it sits on the livery)
im = Image.new("RGBA", (1100, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
centered(d, (0, 0, 1100, 260), "30418", font("Mukta-ExtraBold.ttf", 210), CREAM + (255,))
im.save(os.path.join(OUT, "loco_number.png"))

# coach nameboard: maroon text on cream board
im = Image.new("RGBA", (3400, 300), CREAM + (255,)); d = ImageDraw.Draw(im)
d.rectangle((6, 6, 3393, 293), outline=MAROON + (255,), width=10)
centered(d, (0, 0, 1500, 300), "महाराष्ट्र एक्सप्रेस", font("Martel-Bold.ttf", 150), MAROON)
centered(d, (1500, 0, 1900, 300), "418", font("Mukta-ExtraBold.ttf", 190), MAROON)
centered(d, (1900, 0, 3400, 300), "MAHARASHTRA EXPRESS", font("Mukta-Bold.ttf", 150), MAROON)
im.save(os.path.join(OUT, "coach_nameboard.png"))

# milestone 418 face (black digits on white, red-laterite cap is geometry)
im = Image.new("RGBA", (600, 700), (236, 232, 222, 255)); d = ImageDraw.Draw(im)
centered(d, (0, 120, 600, 520), "418", font("Mukta-ExtraBold.ttf", 300), BLACK)
im.save(os.path.join(OUT, "milestone_418.png"))

# station board: black text on yellow, bilingual
im = Image.new("RGBA", (2400, 800), YELLOW + (255,)); d = ImageDraw.Draw(im)
d.rectangle((10, 10, 2389, 789), outline=BLACK, width=16)
centered(d, (0, 40, 2400, 400), "केशववाडी", font("Martel-Bold.ttf", 300), BLACK)
centered(d, (0, 430, 2400, 760), "KESHAVWADI", font("Mukta-ExtraBold.ttf", 290), BLACK)
im.save(os.path.join(OUT, "station_board.png"))

# memorial plaque (brass-on-black granite)
im = Image.new("RGBA", (1600, 1000), (20, 20, 22, 255)); d = ImageDraw.Draw(im)
d.rectangle((30, 30, 1569, 969), outline=(190, 150, 70), width=8)
gold = (214, 176, 96)
centered(d, (0, 90, 1600, 330), "लोको पायलट", font("Martel-Bold.ttf", 120), gold)
centered(d, (0, 300, 1600, 560), "माधव जाधव", font("Martel-Bold.ttf", 160), gold)
centered(d, (0, 600, 1600, 800), "कर्तव्य पथ पर वीरगति प्राप्त", font("Martel-Regular.ttf", 100), gold)
im.save(os.path.join(OUT, "memorial_plaque.png"))
print("ok", os.listdir(OUT))

# ---------------------------------------------------------------- foliage textures (RGBA leaf sprays)
import math, random
def leaf_spray(path, seed, n_leaves=9, base=(46, 92, 22), var=34, size=512, long=False):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = size / 2, size * 0.92
    tip = (size / 2 + rnd.uniform(-60, 60), size * 0.12)
    d.line([(cx, cy), tip], fill=(60, 45, 25, 255), width=6)
    for k in range(n_leaves):
        t = 0.2 + 0.8 * k / n_leaves
        px = cx + (tip[0] - cx) * t; py = cy + (tip[1] - cy) * t
        ang = (-1) ** k * rnd.uniform(35, 70) + rnd.uniform(-10, 10)
        L = size * (0.30 if not long else 0.42) * rnd.uniform(0.7, 1.0); W = L * (0.38 if not long else 0.16)
        g = [max(0, min(255, c + rnd.randint(-var, var))) for c in base]
        leaf = Image.new("RGBA", (int(L) + 4, int(W) + 4), (0, 0, 0, 0)); ld = ImageDraw.Draw(leaf)
        ld.ellipse((2, 2, L + 2, W + 2), fill=tuple(g) + (255,))
        ld.line([(2, W / 2 + 2), (L + 2, W / 2 + 2)], fill=tuple(int(c * 0.7) for c in g) + (255,), width=2)
        leaf = leaf.rotate(90 - ang if (-1) ** k > 0 else 90 + ang + 180, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(leaf, (int(px - leaf.width / 2 + math.cos(math.radians(ang)) * L * 0.4 * (-1) ** k), int(py - leaf.height / 2)))
    im.save(path)

for i in range(3):
    leaf_spray(os.path.join(OUT, f"leaf_spray_{i}.png"), 100 + i, base=[(46, 92, 22), (38, 78, 20), (70, 104, 30)][i])
leaf_spray(os.path.join(OUT, "leaf_spray_long.png"), 7, n_leaves=12, base=(62, 100, 28), long=True)
print("foliage ok")

# station clock face: aged ivory dial, Arabic numerals, minute ticks (hands are geometry)
import math as _m
S = 1600
im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.ellipse((0, 0, S - 1, S - 1), fill=(226, 218, 196, 255))
c = S / 2
for k in range(60):
    a = _m.radians(k * 6 - 90)
    r0 = c * (0.86 if k % 5 else 0.80)
    w = 10 if k % 5 else 22
    d.line((c + r0 * _m.cos(a), c + r0 * _m.sin(a), c + c * 0.93 * _m.cos(a), c + c * 0.93 * _m.sin(a)), fill=(25, 22, 20, 255), width=w)
fn = font("Mukta-Bold.ttf", 150)
for k in range(1, 13):
    a = _m.radians(k * 30 - 90)
    x, y = c + c * 0.66 * _m.cos(a), c + c * 0.66 * _m.sin(a)
    centered(d, (x - 120, y - 110, x + 120, y + 110), str(k), fn, (25, 22, 20, 255))
centered(d, (c - 400, c + 180, c + 400, c + 300), "KESHAVWADI", font("Mukta-Medium.ttf", 62), (60, 50, 40, 255))
im.save(os.path.join(OUT, "clock_face.png"))

# age the clock dial: yellowed paper, edge grime, faint water stains
import numpy as _np
from PIL import ImageFilter as _IF
im = Image.open(os.path.join(OUT, "clock_face.png")).convert("RGBA")
a = _np.asarray(im).astype(_np.float32)
rng = _np.random.default_rng(418)
H_ = a.shape[0]
yy, xx = _np.mgrid[0:H_, 0:H_]
r = _np.hypot(xx - H_ / 2, yy - H_ / 2) / (H_ / 2)
low = Image.fromarray((rng.random((40, 40)) * 255).astype(_np.uint8)).resize((H_, H_), Image.BICUBIC).filter(_IF.GaussianBlur(30))
n = _np.asarray(low).astype(_np.float32) / 255.0
tint = _np.stack([_np.full_like(n, 0.93), 0.86 + 0.0 * n, 0.70 + 0.0 * n], -1)
shade = (1.0 - 0.22 * _np.clip((r - 0.55) / 0.45, 0, 1) ** 1.5 - 0.12 * (n - 0.5))[..., None]
a[..., :3] = a[..., :3] * tint * shade
stain = Image.fromarray(((rng.random((12, 12)) > 0.86) * 255).astype(_np.uint8)).resize((H_, H_), Image.BICUBIC).filter(_IF.GaussianBlur(18))
st = _np.asarray(stain).astype(_np.float32)[..., None] / 255.0
a[..., :3] = a[..., :3] * (1 - 0.18 * st) + _np.array([120, 90, 50]) * 0.18 * st
Image.fromarray(_np.clip(a, 0, 255).astype(_np.uint8)).save(os.path.join(OUT, "clock_face.png"))

# ---- cab gauges (generic, unlabelled-brand dials): speedometer 0-140, pressure 0-10
import math as _m


def gauge(path, vmax, step, sub, label, red_from=None, size=768):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, r = size / 2, size / 2 - 8
    d.ellipse((c - r, c - r, c + r, c + r), fill=(236, 233, 222, 255))
    a0, a1 = _m.radians(225), _m.radians(-45)
    fn = font("DejaVuSans-Bold.ttf", int(size * 0.075))
    if red_from is not None:
        for k in range(200):
            v = red_from + (vmax - red_from) * k / 199
            a = a0 + (a1 - a0) * v / vmax
            x, y = c + _m.cos(a) * r * 0.86, c - _m.sin(a) * r * 0.86
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(190, 30, 25, 255))
    v = 0.0
    while v <= vmax + 1e-6:
        a = a0 + (a1 - a0) * v / vmax
        major = abs((v / step) - round(v / step)) < 1e-6
        r1 = r * (0.74 if major else 0.8)
        d.line((c + _m.cos(a) * r1, c - _m.sin(a) * r1, c + _m.cos(a) * r * 0.92, c - _m.sin(a) * r * 0.92),
               fill=(20, 20, 20, 255), width=7 if major else 3)
        if major:
            tx, ty = c + _m.cos(a) * r * 0.58, c - _m.sin(a) * r * 0.58
            centered(d, (tx - 60, ty - 30, tx + 60, ty + 30), f"{int(v)}", fn, (20, 20, 20, 255))
        v += sub
    centered(d, (c - 150, c + r * 0.3, c + 150, c + r * 0.5), label, font("DejaVuSans.ttf", int(size * 0.05)), (60, 60, 60, 255))
    d.ellipse((c - r, c - r, c + r, c + r), outline=(30, 30, 30, 255), width=14)
    im.save(path)


gauge(os.path.join(OUT, "gauge_speed.png"), 140, 20, 5, "km/h", red_from=110)
gauge(os.path.join(OUT, "gauge_pressure.png"), 10, 2, 0.5, "kg/cm²", red_from=8.5)
gauge(os.path.join(OUT, "gauge_volts.png"), 30, 5, 1, "kV")
