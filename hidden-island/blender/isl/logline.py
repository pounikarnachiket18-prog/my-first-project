"""The captain's log written over the picture, stroke after stroke: the same words that wait on the left page of the diary (art/make_paper.py).
usage: logline.py <folder of finished frames> <font.ttf> <first second> <last second> <text>"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
d, font, a, b, text = sys.argv[1:6]; a, b = float(a), float(b); F = sorted(x for x in os.listdir(d) if x.endswith('.png')); W, H = Image.open(f'{d}/{F[0]}').size
f = ImageFont.truetype(font, int(H*.056)); L, T, R_, B = f.getbbox(text); w, h = R_-L+80, B-T+80; m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((40-L, 40-T), text, font=f, fill=255); ink = np.asarray(m, float)/255; sh = np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(H*.012)), float)/255*2.6, 0, 1); tight = (np.asarray(m.filter(ImageFilter.GaussianBlur(3)), float)/255*.8)
x0, y0 = int(W*.055)-40, int(H*.90)-h+40; X = np.arange(w); wr = min(1.3, .05*len(text))
for i, n in enumerate(F):
    t = i/30
    if not a <= t < b: continue
    r = np.clip(((t-a)/wr*(w+60)-X)/40, 0, 1)[None]*min(1, (b-t)/.45); im = np.asarray(Image.open(f'{d}/{n}').convert('RGB'), float).copy(); q = im[y0:y0+h, x0:x0+w]; dark = .62+.26*np.clip((np.median(q)-90)/70, 0, 1); q *= (1-np.maximum(sh*dark, tight)*r)[..., None];   # a deeper shadow on pale sand
    q += (np.array([250, 240, 214])-q)*(ink*r)[..., None]; Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(f'{d}/{n}', compress_level=1)
