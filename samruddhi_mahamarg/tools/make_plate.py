"""JUST KNOW IT number-plate texture: red plate, white rim, the user's logo (white, transparent cut-out)."""
from PIL import Image, ImageDraw, ImageFont
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1440, 400
RED = (192, 1, 15)
img = Image.new("RGB", (W, H), RED)
d = ImageDraw.Draw(img)
# white border like a plate rim
d.rounded_rectangle([10, 10, W - 10, H - 10], radius=36, outline=(255, 255, 255), width=10)
logo = os.environ.get("JKI_LOGO") or os.path.join(ROOT, "assets/brand/jki_logo_white_horizontal.png")
if logo and os.path.exists(logo):
    lg = Image.open(logo).convert("RGBA")
    s = min((W - 120) / lg.width, (H - 80) / lg.height)
    lg = lg.resize((int(lg.width * s), int(lg.height * s)), Image.LANCZOS)
    img.paste(lg, ((W - lg.width) // 2, (H - lg.height) // 2), lg)
else:
    f = ImageFont.truetype(os.path.join(ROOT, "assets/fonts/Poppins-ExtraBold.ttf"), 190)
    # simple round "icon" stand-in
    cx, cy, r = 190, H // 2, 105
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255), width=16)
    d.line([cx, cy - r + 20, cx, cy + r - 20], fill=(255, 255, 255), width=12)
    for k in (-1, 1):
        d.arc([cx - 70 + k * 10, cy - 60, cx + 70 + k * 10, cy + 60], 200 if k < 0 else -20, 340 if k < 0 else 160, fill=(255, 255, 255), width=10)
    txt = "Just KnowIt"
    bb = d.textbbox((0, 0), txt, font=f)
    x = 330 + ((W - 330 - 60) - (bb[2] - bb[0])) // 2
    d.text((x, (H - (bb[3] - bb[1])) // 2 - bb[1]), txt, font=f, fill=(255, 255, 255))
out = os.path.join(ROOT, "assets/textures/plate_jki.png")
img.save(out)
print(out)
