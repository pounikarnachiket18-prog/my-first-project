"""The face of the ship's compass. usage: make_compass.py <font.ttf>"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
N = 2048; C = N/2; im = Image.new('RGB', (N, N), (238, 224, 184)); d = ImageDraw.Draw(im); K = (30, 26, 30); RED = (190, 36, 28); BL = (34, 58, 104)
P = lambda r, a: (C+r*math.sin(math.radians(a)), C-r*math.cos(math.radians(a)))
d.ellipse([8, 8, N-8, N-8], outline=K, width=26); d.ellipse([110, 110, N-110, N-110], outline=K, width=9)
for a in range(0, 360, 5): d.line([P(C-112, a), P(C-(200 if a % 45 == 0 else 165 if a % 15 == 0 else 142), a)], fill=K, width=12 if a % 15 == 0 else 6)
for a in (45, 135, 225, 315): d.polygon([P(500, a), P(120, a+45), P(0, 0), P(120, a-45)], fill=BL)
for a in (0, 90, 180, 270):
    c = RED if a == 0 else K; d.polygon([P(640 if a else 690, a), P(150, a+45), P(0, 0)], fill=c); d.polygon([P(640 if a else 690, a), P(150, a-45), P(0, 0)], fill=tuple(min(255, int(v*1.0+70)) for v in c))
d.ellipse([C-70, C-70, C+70, C+70], fill=(206, 150, 48), outline=K, width=10); f = ImageFont.truetype(sys.argv[1], 330)
for a, L in ((0, 'N'), (90, 'E'), (180, 'S'), (270, 'W')):
    t = Image.new('L', (460, 460), 0); q = ImageDraw.Draw(t); b = q.textbbox((0, 0), L, font=f); q.text((230-(b[0]+b[2])/2, 230-(b[1]+b[3])/2), L, font=f, fill=255); t = t.rotate(-a, resample=3); x, y = P(735, a); im.paste(RED if L == 'N' else K, (int(x-230), int(y-230)), t)
im.resize((1024, 1024), 3).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'compass.png'))
