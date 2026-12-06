"""Brand + typography pass for still frames: Hindi stat, logo top-left, vignette, grain."""
import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, dst, text = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(src).convert("RGB")
W, H = im.size
# vignette
vig = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(vig)
d.ellipse((-W * 0.35, -H * 0.2, W * 1.35, H * 1.2), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(W * 0.18))
dark = Image.new("RGB", (W, H), (8, 6, 10))
im = Image.composite(im, dark, vig.point(lambda v: int(90 + v * 165 / 255)))
# stat text
font = ImageFont.truetype(os.path.join(ROOT, "fonts/Hind-Bold.ttf"), int(W * 0.115), layout_engine=ImageFont.Layout.RAQM)
layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ld = ImageDraw.Draw(layer)
bbox = ld.textbbox((0, 0), text, font=font)
tx, ty = (W - (bbox[2] - bbox[0])) // 2, int(H * 0.17)
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(shadow).text((tx, ty + 8), text, font=font, fill=(0, 0, 0, 170))
shadow = shadow.filter(ImageFilter.GaussianBlur(14))
ld.text((tx, ty), text, font=font, fill=(255, 236, 205, 255))
# thin brand-red underline accent
uy = ty + (bbox[3] - bbox[1]) + int(H * 0.03)
ld.rounded_rectangle((W // 2 - 70, uy, W // 2 + 70, uy + 8), 4, fill=(192, 1, 15, 255))
im = Image.alpha_composite(im.convert("RGBA"), shadow)
im = Image.alpha_composite(im, layer)
# logo watermark top-left
logo = Image.open(os.path.join(ROOT, "assets/justknowit-white.png")).convert("RGBA")
lw = int(W * 0.2)
logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
a = logo.split()[3].point(lambda v: int(v * 0.85))
logo.putalpha(a)
im.alpha_composite(logo, (int(W * 0.05), int(H * 0.035)))
# film grain
rnd = random.Random(1)
noise = Image.effect_noise((W, H), 18).convert("RGB")
im = ImageChops.add(im.convert("RGB"), ImageChops.subtract(noise, Image.new("RGB", (W, H), (128, 128, 128))), 1.0, 0)
im = Image.blend(Image.open(src).convert("RGB").resize((W, H)), im, 1.0)
im.save(dst)
print("saved", dst)
