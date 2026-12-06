"""Render bilingual signage textures with proper Devanagari shaping (PIL + raqm)."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda n, s: ImageFont.truetype(os.path.join(ROOT, "fonts", n), s, layout_engine=ImageFont.Layout.RAQM)
out = os.path.join(ROOT, "assets")

def centered(d, y, text, font, fill, W):
    b = d.textbbox((0, 0), text, font=font)
    d.text(((W - (b[2] - b[0])) // 2 - b[0], y - b[1]), text, font=font, fill=fill)

# Coach lettering: transparent, gold, Hindi | English
W, H = 4096, 256
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
gold = (236, 190, 105, 255)
hi, en = "राजधानी एक्सप्रेस", "RAJDHANI EXPRESS"
fh, fe = F("Hind-Bold.ttf", 190), F("Hind-Bold.ttf", 170)
bh, be = d.textbbox((0, 0), hi, font=fh), d.textbbox((0, 0), en, font=fe)
gap = 260
total = (bh[2] - bh[0]) + gap + (be[2] - be[0])
x = (W - total) // 2
d.text((x - bh[0], (H - (bh[3] - bh[1])) // 2 - bh[1]), hi, font=fh, fill=gold)
mx = x + (bh[2] - bh[0]) + gap // 2
d.ellipse((mx - 18, H // 2 - 18, mx + 18, H // 2 + 18), fill=gold)
d.text((mx + gap // 2 - be[0], (H - (be[3] - be[1])) // 2 - be[1]), en, font=fe, fill=gold)
im.save(os.path.join(out, "coach_rajdhani.png"))

# Station name board: classic yellow board, black border, Hindi over English
W, H = 2400, 900
im = Image.new("RGB", (W, H), (246, 196, 18))
d = ImageDraw.Draw(im)
d.rectangle((18, 18, W - 19, H - 19), outline=(15, 15, 15), width=26)
centered(d, 120, "दिल्ली कैंट", F("Hind-Bold.ttf", 300), (12, 12, 12), W)
centered(d, 520, "DELHI CANTT", F("Hind-Bold.ttf", 270), (12, 12, 12), W)
im.save(os.path.join(out, "station_delhi_cantt.png"))
print("ok")
