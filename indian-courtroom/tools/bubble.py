"""Composite a soft cloud-edged thought bubble. bubble.py FRAME SRC OUT cx cy rx ry tailx taily (fractions of the frame)"""
import sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageOps
fr, src, out = sys.argv[1:4]; cx, cy, rx, ry, tx, ty = map(float, sys.argv[4:10]); a = Image.open(fr).convert("RGB"); W, H = a.size; K = 2
def cloud(gr):
    m = Image.new("L", (W*K, H*K), 0); d = ImageDraw.Draw(m); X, Y, RX, RY = cx*W*K, cy*H*K, rx*W*K, ry*H*K; g = gr*W*K; d.ellipse((X-RX-g, Y-RY-g, X+RX+g, Y+RY+g), fill=255)
    for i in range(14): t = 2*math.pi*i/14; r = RX*.27*(1+.14*math.sin(i*2.3))+g; x, y = X+RX*.93*math.cos(t), Y+RY*.93*math.sin(t); d.ellipse((x-r, y-r, x+r, y+r), fill=255)
    return m.resize((W, H), Image.LANCZOS)
o, i = cloud(.012), cloud(0); sh = Image.new("RGB", (W, H), (20, 12, 8)); a = Image.composite(sh, a, o.filter(ImageFilter.GaussianBlur(W*.02)).point(lambda v: int(v*.45))); white = Image.new("RGB", (W, H), (250, 247, 240)); a = Image.composite(white, a, o)
bx = (int((cx-rx*1.32)*W), int(cy*H-ry*1.36*H), int((cx+rx*1.32)*W), int(cy*H+ry*1.36*H)); im = ImageOps.fit(Image.open(src).convert("RGB"), (bx[2]-bx[0], bx[3]-bx[1]), centering=(.5, .4)); L = Image.new("RGB", (W, H)); L.paste(im, bx[:2]); a = Image.composite(L, a, i)
d = Image.new("L", (W*K, H*K), 0); q = ImageDraw.Draw(d); y0 = cy+ry*1.15
for t, r in ((.25, .028), (.60, .019), (.92, .012)): x, y, r = (cx+(tx-cx)*t)*W*K, (y0+(ty-y0)*t)*H*K, r*W*K; q.ellipse((x-r, y-r, x+r, y+r), fill=255)
a = Image.composite(white, a, d.resize((W, H), Image.LANCZOS)); a.save(out)
