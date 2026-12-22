"""Generic money-order form for shot 6.5 (no postal logo or emblem): printed labels, handwritten payee and senders.
out: assets/decals/money_order.png"""
import os
import random

from PIL import Image, ImageDraw, ImageFont

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(R, "assets", "fonts")
OUT = os.path.join(R, "assets", "decals", "money_order.png")
W, H = 2100, 1400
rnd = random.Random(65)


def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size, layout_engine=ImageFont.Layout.RAQM)


PAPER, INKP, HAND = (236, 214, 206), (150, 50, 60), (25, 35, 95)
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
for y in range(0, H, 3):
    v = rnd.randint(-3, 3)
    d.line([(0, y), (W, y)], fill=(PAPER[0] + v, PAPER[1] + v, PAPER[2] + v))
big, lab, small = font("Mukta-Bold.ttf", 84), font("Mukta-Medium.ttf", 44), font("Mukta-Medium.ttf", 32)
hand = font("Kalam-Regular.ttf", 62)
d.rectangle([40, 40, W - 40, H - 40], outline=INKP, width=5)
d.text((90, 70), "मनीऑर्डर", font=big, fill=INKP)
d.text((90, 175), "धनादेश प्रपत्र", font=lab, fill=INKP)
d.rectangle([W - 560, 80, W - 90, 220], outline=INKP, width=3)
d.text((W - 540, 95), "राशि (रु.)", font=small, fill=INKP)
d.line([(70, 260), (W - 70, 260)], fill=INKP, width=3)


def field(y, label, value, x_val=520):
    d.text((90, y), label, font=lab, fill=INKP)
    for x in range(x_val - 20, W - 90, 18):                     # dotted writing line
        d.line([(x, y + 70), (x + 8, y + 70)], fill=INKP, width=2)
    if value:
        layer = Image.new("RGBA", (W - x_val, 110), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((rnd.randint(0, 12), rnd.randint(0, 8)), value, font=hand, fill=HAND + (235,))
        layer = layer.rotate(rnd.uniform(-0.7, 0.7), resample=Image.BICUBIC, center=(0, 55))
        img.paste(layer, (x_val, y - 22), layer)


field(300, "पाने वाले का नाम", "श्री. गणपतराव व सौ. वत्सलाबाई जाधव")
field(420, "पता", "मु. पो. केशववाडी, जि. रत्नागिरी")
d.line([(70, 560), (W - 70, 560)], fill=INKP, width=2)
d.text((90, 580), "भेजने वालों के नाम", font=lab, fill=INKP)
for k, nm in enumerate(("निलेश शिंदे", "प्रकाश वाघ", "समीर भोसले")):
    field(660 + k * 115, f"{k + 1}.", nm, x_val=200)
d.line([(70, 1030), (W - 70, 1030)], fill=INKP, width=2)
d.text((90, 1050), "संदेश के लिए स्थान", font=small, fill=INKP)
d.rectangle([90, 1100, W - 90, H - 90], outline=INKP, width=2)
img.save(OUT)
print(OUT, img.size)
