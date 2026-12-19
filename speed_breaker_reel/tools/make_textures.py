"""Small procedural textures: party banner, population chart, night skyline, shop sign."""
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets")
FB = os.path.join(A, "fonts/Poppins-ExtraBold.ttf")
FS = os.path.join(A, "fonts/Poppins-SemiBold.ttf")


def banner():
    W, H = 2400, 400
    im = Image.new("RGB", (W, H), (150, 20, 40))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 60):
        d.polygon([(x, 0), (x + 60, 0), (x + 30, 40)], fill=[(250, 200, 40), (40, 160, 90), (240, 240, 240)][(x // 60) % 3])
        d.polygon([(x, H), (x + 60, H), (x + 30, H - 40)], fill=[(250, 200, 40), (40, 160, 90), (240, 240, 240)][(x // 60 + 1) % 3])
    f = ImageFont.truetype(FB, 190)
    t = "BUDGET PASS!"
    tw = d.textlength(t, font=f)
    d.text(((W - tw) / 2 + 6, 70 + 6), t, font=f, fill=(60, 0, 10))
    d.text(((W - tw) / 2, 70), t, font=f, fill=(255, 220, 80))
    im.save(os.path.join(A, "banner.png"))


def chart():
    W, H = 1000, 800
    im = Image.new("RGB", (W, H), (236, 232, 222))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=(60, 50, 40), width=18)
    f = ImageFont.truetype(FB, 64)
    d.text((70, 50), "POPULATION", font=f, fill=(40, 40, 50))
    d.line([(110, 700), (900, 700)], fill=(40, 40, 50), width=8)
    d.line([(110, 700), (110, 170)], fill=(40, 40, 50), width=8)
    pts = [(110 + i * 8, 690 - int(0.0009 * (i ** 2.6))) for i in range(100)]
    d.line(pts, fill=(200, 30, 30), width=12)
    d.polygon([(905, pts[-1][1] - 40), (870, pts[-1][1] + 10), (930, pts[-1][1] + 5)], fill=(200, 30, 30))
    im.save(os.path.join(A, "chart.png"))


def skyline():
    random.seed(4)
    W, H = 2000, 900
    im = Image.new("RGB", (W, H), (4, 7, 18))
    d = ImageDraw.Draw(im)
    for y in range(H):
        c = int(4 + 18 * (y / H) ** 2)
        d.line([(0, y), (W, y)], fill=(c // 2, c // 2 + 2, c + 10))
    x = 0
    while x < W:
        w = random.randint(60, 180)
        h = random.randint(150, 600)
        d.rectangle([x, H - h, x + w, H], fill=(8, 9, 14))
        for wy in range(H - h + 15, H - 10, 26):
            for wx in range(x + 8, x + w - 10, 22):
                if random.random() < 0.35:
                    col = random.choice([(255, 200, 120), (255, 230, 170), (200, 220, 255)])
                    d.rectangle([wx, wy, wx + 10, wy + 12], fill=col)
        x += w + random.randint(0, 20)
    im = im.filter(ImageFilter.GaussianBlur(1.5))
    im.save(os.path.join(A, "skyline.png"))


def shop_sign():
    W, H = 1200, 260
    im = Image.new("RGB", (W, H), (180, 20, 25))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FB, 150)
    t = "TEA STALL"
    tw = d.textlength(t, font=f)
    d.text(((W - tw) / 2, 20), t, font=f, fill=(255, 245, 230))
    im.save(os.path.join(A, "shop_sign.png"))
    im = Image.new("RGB", (W, H), (20, 70, 150))
    d = ImageDraw.Draw(im)
    t = "MEDICAL"
    tw = d.textlength(t, font=f)
    d.text(((W - tw) / 2, 20), t, font=f, fill=(255, 255, 255))
    im.save(os.path.join(A, "shop_sign2.png"))


if __name__ == "__main__":
    banner(); chart(); skyline(); shop_sign()
    print("ok")
