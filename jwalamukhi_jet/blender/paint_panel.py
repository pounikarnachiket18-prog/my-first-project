"""Night-lit flight-deck instruments and the weather-radar tube, as emission sheets. usage: paint_panel.py"""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/assets/gen/"; F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s); rng = np.random.default_rng(3)
W, H = 4096, 896; im = Image.new("RGB", (W, H), (9, 10, 12)); d = ImageDraw.Draw(im); AM = (255, 176, 84); WH = (235, 226, 205); GR = (90, 235, 130); RD = (255, 60, 34)
def dial(x, y, r, n=10, a=None, lab="", col=WH, num=True):
    d.ellipse((x - r - 9, y - r - 9, x + r + 9, y + r + 9), fill=(26, 27, 30)); d.ellipse((x - r, y - r, x + r, y + r), fill=(4, 4, 5), outline=(70, 66, 58), width=3)
    for i in range(n * 5 + 1):
        t = math.radians(-225 + 270 * i / (n * 5)); q = r * (.80 if i % 5 == 0 else .88); d.line((x + q * math.cos(t), y + q * math.sin(t), x + r * .95 * math.cos(t), y + r * .95 * math.sin(t)), fill=col, width=4 if i % 5 == 0 else 2)
        if num and i % 5 == 0 and r > 60: d.text((x + r * .64 * math.cos(t), y + r * .64 * math.sin(t)), str(i // 5), font=F(int(r * .17)), fill=col, anchor="mm")
    t = math.radians(-225 + 270 * (rng.random() if a is None else a)); d.line((x - r * .2 * math.cos(t), y - r * .2 * math.sin(t), x + r * .78 * math.cos(t), y + r * .78 * math.sin(t)), fill=AM, width=max(4, int(r * .06))); d.ellipse((x - r * .09, y - r * .09, x + r * .09, y + r * .09), fill=(90, 90, 92))
    if lab: d.text((x, y + r * .42), lab, font=F(max(10, int(r * .15))), fill=col, anchor="mm")
def horizon(x, y, r, tilt):
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).ellipse((x - r, y - r, x + r, y + r), fill=255); s = Image.new("RGB", (W, H), (36, 110, 190)); e = ImageDraw.Draw(s); t = math.radians(tilt); c, q = math.cos(t) * 900, math.sin(t) * 900; e.polygon([(x - c, y - q + 12), (x + c, y + q + 12), (x + c - q * 2, y + q + 1800), (x - c - q * 2, y - q + 1800)], fill=(120, 66, 24)); e.line((x - c, y - q + 12, x + c, y + q + 12), fill=WH, width=6)
    for k in (-60, -30, 42, 72): e.line((x - 34, y + k + 12, x + 34, y + k + 12), fill=WH, width=3)
    im.paste(s, (0, 0), m); d.ellipse((x - r - 6, y - r - 6, x + r + 6, y + r + 6), outline=(80, 78, 70), width=9); d.line((x - 74, y, x - 24, y), fill=AM, width=9); d.line((x + 24, y, x + 74, y), fill=AM, width=9)
for s in (0, 1):
    X = 230 if s == 0 else W - 1110; [d.rounded_rectangle((X - 175, 40, X + 1055, H - 40), 30, outline=(44, 45, 50), width=5)]
    dial(X, 250, 140, 8, .55, "KNOTS"); horizon(X + 330, 250, 150, -9); dial(X + 660, 250, 140, 10, .3, "ALT"); dial(X + 925, 190, 84, 6, .2, "V/S"); dial(X, 610, 120, 6, .5, "RMI"); dial(X + 330, 630, 150, 12, .7, "HDG"); dial(X + 660, 610, 120, 8, .4, "DME"); dial(X + 925, 430, 84, 6, .8); dial(X + 925, 660, 84, 6, .4)
x0 = 1480
for r_, l in enumerate(("EPR", "N1", "EGT", "FUEL")):
    for c in range(4): dial(x0 + c * 185, 130 + r_ * 205, 82, 8, .08 if l != "EGT" else .9, l, RD if l == "EGT" else WH)
for i in range(10): x = 2300 + (i % 5) * 116; y = 110 + (i // 5) * 74; on = i in (1, 2, 5, 7, 8); d.rounded_rectangle((x, y, x + 102, y + 58), 7, fill=(210, 60, 20) if on and i % 2 else (230, 150, 30) if on else (30, 24, 20)); d.text((x + 51, y + 29), ("ENG 1", "ENG 2", "ENG 3", "PRESS", "GEN 1", "GEN 2", "BLEED", "FIRE", "ENG 4", "OIL")[i], font=F(20), fill=(20, 8, 4) if on else (70, 60, 50), anchor="mm")
d.ellipse((2390, 330, 2790, 730), fill=(3, 16, 8), outline=(74, 74, 76), width=12); [d.arc((2590 - r, 640 - r, 2590 + r, 640 + r), 205, 335, fill=(30, 140, 60), width=4) for r in (90, 170, 250)]
im.save(G + "panel.png")
# overhead: rows of lit switches
im = Image.new("RGB", (1024, 1024), (14, 15, 17)); d = ImageDraw.Draw(im)
for j in range(12):
    for i in range(12):
        x, y = 46 + i * 82, 46 + j * 82; q = rng.random()
        if q < .42: d.ellipse((x - 17, y - 17, x + 17, y + 17), fill=(46, 47, 50)); d.line((x, y, x + rng.integers(-9, 10), y - 15), fill=WH, width=5)
        elif q < .72: d.rounded_rectangle((x - 26, y - 15, x + 26, y + 15), 4, fill=[(200, 120, 30), (28, 26, 22), (40, 150, 70), (28, 26, 22), (190, 190, 170)][rng.integers(5)])
        else: d.ellipse((x - 24, y - 24, x + 24, y + 24), outline=(150, 140, 120), width=3); d.line((x, y, x + 14, y - 11), fill=AM, width=4)
        d.line((x - 24, y + 31, x + 20, y + 31), fill=(130, 122, 104), width=2)
im.save(G + "overhead.png")
# altimeter face without hands: numbers round the rim
im = Image.new("RGB", (1024, 1024), (5, 5, 6)); d = ImageDraw.Draw(im); d.ellipse((12, 12, 1012, 1012), outline=(80, 78, 72), width=10)
for i in range(50): t = math.radians(-90 + i * 7.2); q = 420 if i % 5 == 0 else 455; d.line((512 + q * math.cos(t), 512 + q * math.sin(t), 512 + 490 * math.cos(t), 512 + 490 * math.sin(t)), fill=WH, width=12 if i % 5 == 0 else 5)
for i in range(10): t = math.radians(-90 + i * 36); d.text((512 + 355 * math.cos(t), 512 + 355 * math.sin(t)), str(i), font=F(92), fill=WH, anchor="mm")
d.text((512, 330), "ALT", font=F(44), fill=WH, anchor="mm"); d.text((512, 690), "FEET", font=F(40), fill=WH, anchor="mm"); im.save(G + "alt.png")
im = Image.new("RGB", (2560, 256), (4, 4, 5)); d = ImageDraw.Draw(im); [d.text((128 + 256 * i, 128), str(i), font=F(210), fill=WH, anchor="mm") for i in range(10)]; im.save(G + "digits.png")
# seat cloth
g = rng.normal(size=(512, 512)); Y, X = np.mgrid[:512, :512]; s = .5 + .5 * np.sin(X / 512 * 2 * np.pi * 16); a = np.array([.075, .018, .022]); b = np.array([.34, .035, .03]); c = np.where((s > .86)[..., None], np.array([.70, .46, .14]), a + (b - a) * (s[..., None] ** 2)); c = np.clip(c * (1 + .10 * g[..., None]), 0, 1); Image.fromarray((c ** (1 / 2.2) * 255).astype(np.uint8)).save(G + "seat.png"); print("panels painted")
