"""Open train-register spread for shot 3.3: printed ruling and headings, handwritten entries in several hands/inks.
Fictional halt and names; no railway logo.  out: assets/decals/register_spread.png"""
import os
import random

from PIL import Image, ImageDraw, ImageFont

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(R, "assets", "fonts")
OUT = os.path.join(R, "assets", "decals", "register_spread.png")
W, H = 3000, 2000
rnd = random.Random(418)


def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size, layout_engine=ImageFont.Layout.RAQM)


img = Image.new("RGB", (W, H), (226, 214, 182))
d = ImageDraw.Draw(img)
# paper tone variation and a darker gutter
for y in range(0, H, 4):
    for x in range(0, W, 40):
        v = rnd.randint(-2, 2)
        d.rectangle([x, y, x + 40, y + 4], fill=(226 + v, 214 + v, 182 + v))
for k in range(60):
    g = int(60 * (1 - k / 60))
    d.line([(W // 2 - k, 0), (W // 2 - k, H)], fill=(226 - g, 214 - g, 182 - g))
    d.line([(W // 2 + k, 0), (W // 2 + k, H)], fill=(226 - g, 214 - g, 182 - g))

hdr = font("Mukta-Medium.ttf", 44)
small = font("Mukta-Medium.ttf", 34)
hand = font("Kalam-Regular.ttf", 42)
TOP, ROW = 260, 92
COLS = [(0.0, "दिनांक"), (0.24, "गाड़ी"), (0.34, "लोको पायलट"), (0.6, "टिप्पणी")]
entries = [
    ("14-08-2019", "418", "एस. के. पवार", "किमी 418 — तीन लंबे हॉर्न"),
    ("02-01-2020", "418", "निलेश शिंदे", "किमी 418 — तीन हॉर्न"),
    ("19-06-2020", "418", "आर. डी. कदम", "किमी 418 — तीन लंबे हॉर्न"),
    ("27-11-2020", "418", "प्रकाश वाघ", "किमी 418 — ३ हॉर्न"),
    ("08-04-2021", "418", "एम. एस. गायकवाड", "किमी 418 — तीन हॉर्न"),
    ("30-09-2021", "418", "समीर भोसले", "किमी 418 — तीन लंबे हॉर्न"),
    ("15-02-2022", "418", "व्ही. एन. साळुंखे", "किमी 418 — तीन हॉर्न"),
    ("21-07-2022", "418", "ए. बी. मोरे", "किमी 418 — ३ लंबे हॉर्न"),
    ("11-12-2023", "418", "निलेश शिंदे", "किमी 418 — तीन हॉर्न"),
    ("04-05-2024", "418", "जी. पी. चव्हाण", "किमी 418 — तीन लंबे हॉर्न"),
    ("23-10-2024", "418", "प्रकाश वाघ", "किमी 418 — तीन हॉर्न"),
    ("09-03-2025", "418", "के. आर. देसाई", "किमी 418 — तीन हॉर्न"),
    ("17-08-2025", "418", "समीर भोसले", "किमी 418 — तीन लंबे हॉर्न"),
    ("28-01-2026", "418", "डी. एस. जगताप", "किमी 418 — तीन हॉर्न"),
    ("06-06-2026", "418", "निलेश शिंदे", "किमी 418 — तीन लंबे हॉर्न"),
    ("19-12-2026", "418", "एस. पी. शेलार", "किमी 418 — तीन हॉर्न"),
]
INKS = [(22, 34, 92), (18, 18, 24), (30, 52, 120), (40, 28, 70), (14, 40, 60)]
per_page = (H - TOP - 120) // ROW
for page in range(2):
    x0 = 150 + page * (W // 2)
    pw = W // 2 - 260
    d.text((x0, 90), "केशववाडी हॉल्ट — गाड़ी आवागमन रजिस्टर", font=hdr, fill=(70, 40, 30))
    d.line([(x0 - 40, TOP - 20), (x0 + pw, TOP - 20)], fill=(150, 60, 60), width=4)
    for fx, name in COLS:
        d.text((x0 + fx * pw, TOP - 80), name, font=small, fill=(90, 60, 50))
        if fx > 0:
            d.line([(x0 + fx * pw - 18, TOP - 90), (x0 + fx * pw - 18, H - 80)], fill=(170, 80, 80), width=3)
    for r in range(per_page + 1):
        y = TOP + r * ROW
        d.line([(x0 - 40, y), (x0 + pw, y)], fill=(120, 140, 175), width=2)
    split = 14
    rows = entries[:split] if page == 0 else entries[split:]
    for r in range(per_page):
        i = r if page == 0 else split + r
        if r >= len(rows):
            break
        ink = INKS[(i * 3 + page) % len(INKS)]
        y = TOP + r * ROW + 10
        layer = Image.new("RGBA", (pw + 80, ROW + 40), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        for (fx, _), txt in zip(COLS, entries[i]):
            ld.text((fx * pw + 8 + rnd.randint(-4, 4), rnd.randint(-3, 5)), txt, font=hand, fill=ink + (235,))
        layer = layer.rotate(rnd.uniform(-0.8, 0.8), resample=Image.BICUBIC, center=(0, ROW // 2))
        img.paste(layer, (x0, y), layer)
img.save(OUT)
print(OUT, img.size)
