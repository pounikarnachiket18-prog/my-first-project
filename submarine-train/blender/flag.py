"""The submarine's own battle flag: ships it met, a star, and in the end one train. usage: flag.py out.png"""
import sys
from PIL import Image, ImageDraw
W, H = 1600, 1040; im = Image.new('RGB', (W, H), '#1d3a66'); d = ImageDraw.Draw(im); w = '#f2ede0'; r = '#c23a30'; g = '#e6b23c'
d.rectangle([26, 26, W-26, H-26], outline=w, width=14)
def ship(x, y, k, c=w): p = lambda *a: [(x+u*k, y+v*k) for u, v in a]; d.polygon(p((-70, 0), (74, 0), (56, 26), (-58, 26)), fill=c); d.rectangle([x-30*k, y-24*k, x+18*k, y], fill=c); d.rectangle([x-12*k, y-50*k, x+4*k, y-22*k], fill=r); d.rectangle([x+40*k, y-34*k, x+45*k, y], fill=c)
for i in range(6): ship(190+i*244, 160, 1.15)
for i in range(6): ship(190+i*244, 300, 1.15)
import math
def star(x, y, s, c): d.polygon([(x+s*(1 if i % 2 == 0 else .42)*math.sin(i*math.pi/5), y-s*(1 if i % 2 == 0 else .42)*math.cos(i*math.pi/5)) for i in range(10)], fill=c)
star(170, 640, 84, g); star(1430, 640, 84, g)
# the train, bigger than everything else
x, y = 460, 830; k = 1.0
d.rectangle([x-80, y+34, x+760, y+44], fill=w)
for i in range(0, 840, 46): d.rectangle([x-80+i, y+48, x-58+i, y+64], fill=w)
d.rounded_rectangle([x+390, y-170, x+660, y-60], 40, fill=w); d.rectangle([x+290, y-250, x+400, y-40], fill=w); d.rectangle([x+312, y-228, x+378, y-160], fill=g); d.rectangle([x+276, y-268, x+414, y-246], fill=r); d.rectangle([x+286, y-62, x+690, y-34], fill=r)
d.polygon([(x+570, y-170), (x+560, y-262), (x+634, y-262), (x+624, y-170)], fill=w); d.rectangle([x+548, y-276, x+646, y-258], fill=r); d.ellipse([x+476, y-206, x+530, y-150], fill=w); d.polygon([(x+690, y-50), (x+750, y+30), (x+690, y+30)], fill=w); d.ellipse([x+650, y-150, x+686, y-114], fill=g)
for a in (330, 440, 550): d.ellipse([x+a-52, y-70, x+a+52, y+34], fill=w); d.ellipse([x+a-36, y-54, x+a+36, y+18], fill='#1d3a66'); d.ellipse([x+a-10, y-28, x+a+10, y-8], fill=w)
d.ellipse([x+620, y-26, x+680, y+34], fill=w); d.rectangle([x-70, y-150, x+260, y-34], fill=w); d.rectangle([x+30, y-150, x+36, y-34], fill='#1d3a66'); d.rectangle([x+150, y-150, x+156, y-34], fill='#1d3a66')
for a in (-20, 70, 150, 230): d.ellipse([x+a-34, y-34, x+a+34, y+34], fill=w); d.ellipse([x+a-18, y-18, x+a+18, y+18], fill='#1d3a66')
for a, b, c in ((560, -330, 40), (490, -372, 54), (395, -400, 66)): d.ellipse([x+a-c, y+b-c*.75, x+a+c, y+b+c*.75], fill=w)
im.save(sys.argv[1])
