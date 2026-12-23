"""Preview of the one JUST KNOW IT logo moment on a still (the film itself uses Remotion): the channel's own logo as a red lockup, top-left inside the Reels/Shorts safe area. brand.py in.png out.png"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'branding')


def lockup(h=104, red=(192, 1, 15)):
    s = 2; H = h * s; b = Image.open(f'{D}/brain-white.png').convert('RGBA'); w = Image.open(f'{D}/wordmark-white.png').convert('RGBA'); bh = int(H * .66); b = b.resize((int(b.width * bh / b.height), bh), 3); wh = int(H * .30); w = w.resize((int(w.width * wh / w.height), wh), 3)
    p = int(H * .22); W = p + b.width + int(p * .8) + w.width + int(p * 1.2); c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(c).rounded_rectangle((0, 0, W - 1, H - 1), int(H * .16), (*red, 255)); c.alpha_composite(b, (p, (H - bh) // 2)); c.alpha_composite(w, (p + b.width + int(p * .8), (H - wh) // 2)); return c.resize((W // s, h), 3)


def stamp(im):
    k = im.width / 1080; im = im.convert('RGBA'); L = lockup(max(16, round(104 * k))); x, y = round(52 * k), round(150 * k); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 120), (x, y + round(5 * k), x + L.width, y + round(5 * k) + L.height)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * k))); im.alpha_composite(L, (x, y)); return im.convert('RGB')


if __name__ == '__main__': stamp(Image.open(sys.argv[1])).save(sys.argv[2])
