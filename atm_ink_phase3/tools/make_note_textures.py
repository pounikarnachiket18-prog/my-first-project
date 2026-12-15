"""Stylised Indian ₹500 / ₹200 note textures (front face) for the cash-box scene.

Not a copy of the real banknote artwork: colour family, denomination numerals
and a simple guilloche/emblem layout so the notes read as Indian currency.
"""
import math, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
W, H = 1500, 660           # 150 x 66 mm at 10 px/mm
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def guilloche(d, cx, cy, r0, r1, col, n=36, width=2):
    for k in range(n):
        pts = []
        ph = k * 2 * math.pi / n
        for i in range(361):
            a = math.radians(i)
            r = r0 + (r1 - r0) * (0.5 + 0.5 * math.sin(7 * a + ph))
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.92))
        d.line(pts, fill=col, width=width)

def waves(d, x0, x1, y0, y1, col, n=26, amp=10, freq=0.025, width=2, ph=0):
    for k in range(n):
        y = y0 + (y1 - y0) * k / (n - 1)
        pts = [(x, y + amp * math.sin(freq * x + k * 0.45 + ph)) for x in range(x0, x1, 6)]
        d.line(pts, fill=col, width=width)

def note(denom, base, dark, mid, accent, thread, seed):
    random.seed(seed)
    im = Image.new("RGB", (W, H), base)
    d = ImageDraw.Draw(im)
    # paper mottling
    for _ in range(5000):
        x, y = random.randrange(W), random.randrange(H)
        c = tuple(max(0, min(255, v + random.randint(-14, 14))) for v in base)
        d.ellipse([x, y, x + random.randint(2, 9), y + random.randint(2, 9)], fill=c)
    im = im.filter(ImageFilter.GaussianBlur(2.2))
    d = ImageDraw.Draw(im)
    waves(d, 0, W, 30, H - 30, mid, n=46, amp=9, freq=0.02, width=2)
    waves(d, 0, W, 40, H - 40, mid, n=20, amp=22, freq=0.008, width=1, ph=1.3)
    # border frame
    d.rectangle([18, 18, W - 18, H - 18], outline=dark, width=6)
    d.rectangle([34, 34, W - 34, H - 34], outline=mid, width=3)
    # watermark window (plain oval, lighter)
    wm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(wm).ellipse([160, 150, 420, 510], fill=255)
    wm = wm.filter(ImageFilter.GaussianBlur(14))
    light = Image.new("RGB", (W, H), tuple(min(255, v + 34) for v in base))
    im = Image.composite(light, im, wm)
    d = ImageDraw.Draw(im)
    # central rosette + emblem
    guilloche(d, 760, 330, 120, 205, mid, n=40, width=2)
    guilloche(d, 760, 330, 60, 115, dark, n=28, width=2)
    d.ellipse([700, 270, 820, 390], outline=dark, width=5)
    for i in range(24):  # 24-spoke wheel
        a = i * math.pi / 12
        d.line([(760, 330), (760 + 58 * math.cos(a), 330 + 58 * math.sin(a))], fill=dark, width=3)
    # security thread
    d.rectangle([1010, 0, 1030, H], fill=thread)
    for y in range(10, H, 46):
        d.rectangle([1012, y, 1028, y + 22], fill=tuple(min(255, v + 60) for v in thread))
    # denomination numerals
    big = ImageFont.truetype(BOLD, 150)
    d.text((1060, 405), str(denom), font=big, fill=dark)
    d.text((1180, 60), "₹" + str(denom), font=ImageFont.truetype(BOLD, 92), fill=accent)
    d.text((70, 60), str(denom), font=ImageFont.truetype(BOLD, 74), fill=dark)
    # Devanagari digits (no shaping needed)
    deva = {500: "५००", 200: "२००"}[denom]
    d.text((70, 520), deva, font=ImageFont.truetype(SERIF, 80), fill=dark)
    d.text((300, 52), "RESERVE BANK OF INDIA", font=ImageFont.truetype(SERIF, 54), fill=dark)
    d.text((360, 560), "GUARANTEED BY THE CENTRAL GOVERNMENT", font=ImageFont.truetype(SANS, 24), fill=dark)
    d.text((1080, 270), "₹", font=ImageFont.truetype(BOLD, 120), fill=mid)
    # serial-number style band (non-real format)
    d.text((470, 470), "JKI  %06d" % random.randint(0, 999999), font=ImageFont.truetype(BOLD, 34), fill=accent)
    d.text((1180, 590), "JKI %06d" % random.randint(0, 999999), font=ImageFont.truetype(BOLD, 30), fill=accent)
    return im.filter(ImageFilter.GaussianBlur(0.6))

# ₹500: stone grey; ₹200: bright yellow-orange
note(500, (178, 178, 164), (62, 66, 60), (138, 140, 126), (150, 40, 40), (40, 120, 90), 5).save(f"{OUT}/note_500.png")
note(200, (240, 186, 70), (110, 64, 20), (214, 150, 52), (150, 40, 30), (40, 110, 120), 2).save(f"{OUT}/note_200.png")
# edge texture for stacked bundles: thin paper lines
im = Image.new("RGB", (64, 512), (236, 232, 214)); d = ImageDraw.Draw(im)
for y in range(0, 512, 4):
    d.line([(0, y), (64, y)], fill=(200, 196, 178) if (y // 4) % 2 else (246, 242, 226))
im.save(f"{OUT}/note_edge.png")
print("ok")
