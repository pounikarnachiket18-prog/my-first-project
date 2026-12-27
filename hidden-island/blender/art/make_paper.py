"""The note on the captain and the first page of the diary. usage: make_paper.py <folder with the woff fonts>. Fonts: Rock Salt, Homemade Apple (Apache 2.0)."""
import sys, glob, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); ft = lambda n, s: ImageFont.truetype(glob.glob(f'{sys.argv[1]}/**/{n}-latin-400-normal.woff', recursive=True)[0], s); rng = np.random.RandomState(4)
def paper(w, h, c, dark=.55):
    a = np.zeros((h, w)); 
    for k, m in ((6, 1.), (14, .6), (40, .35), (160, .2)): a += m*np.array(Image.fromarray(rng.rand(k*h//w+2, k).astype(np.float32)).resize((w, h), 3))
    a = (a-a.min())/np.ptp(a); y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w-x), np.minimum(y, h-y))/(.13*min(w, h)); k = 1-.28*a-dark*np.clip(1-e-.5*a, 0, 1)**1.4; return Image.fromarray((np.clip(k[..., None]*np.array(c), 0, 255)).astype(np.uint8))
def ink(im, fn, col, blur=.8):      # ink that has soaked in and faded unevenly
    m = Image.new('L', im.size, 0); fn(ImageDraw.Draw(m)); m = m.filter(ImageFilter.GaussianBlur(blur)); a = np.array(m, float)/255; n = np.array(Image.fromarray(rng.rand(60, 60).astype(np.float32)).resize(im.size, 3)); return Image.composite(Image.new('RGB', im.size, col), im, Image.fromarray((a*(.72+.28*n)*255).astype(np.uint8)))
def mark(d, x, y, s, w, n=3):
    P = lambda f, a, b: [(x+s*f(t)[0], y+s*f(t)[1]) for t in np.linspace(a, b, 60)]; L = lambda p: d.line(p, fill=255, width=w, joint='curve')
    L(P(lambda t: (-.62*math.cos(t), -.30*math.sin(t)), -.05, math.pi+.05)); L(P(lambda t: (-.62*math.cos(t), .26*math.sin(t)), -.05, math.pi+.05)); L(P(lambda t: (.16*math.cos(t), .16*math.sin(t)), 0, 6.4)); d.ellipse([x-.05*s, y-.05*s, x+.05*s, y+.05*s], fill=255); [L([(x+s*k, y+s*.42), (x+s*(k+.03), y+s*.70)]) for k in np.linspace(-.12*(n-1), .12*(n-1), n)]
def mid(d, y, t, f, w): b = d.textbbox((0, 0), t, font=f); d.text(((w-b[2]-b[0])/2, y), t, font=f, fill=255)
n = paper(900, 780, (232, 206, 140), .5); n = ink(n, lambda d: (mid(d, 60, 'READ', ft('rock-salt', 150), 900), mid(d, 300, 'THE DIARY', ft('rock-salt', 96), 900), mark(d, 450, 590, 150, 12)), (52, 14, 10), 1.2); n.save(D+'/note.png')
c = paper(900, 1200, (112, 62, 38), .75); c = ink(c, lambda d: mark(d, 450, 540, 430, 26), (22, 9, 6), 1.5); c.save(D+'/cover.png')
def crew(d):
    x0, y0 = 450, 640; d.line([(170, y0+120), (730, y0+120)], fill=255, width=7); d.line([(230, y0+120), (215, y0+250)], fill=255, width=6); d.line([(670, y0+120), (685, y0+250)], fill=255, width=6)
    for i in range(7):
        x = 450+(i-3)*88; y = y0-(58 if i == 3 else 12)+rng.randint(-6, 6); r = 34; d.ellipse([x-r, y-r, x+r, y+r], outline=255, width=6); [d.ellipse([x+q*13-7, y-9, x+q*13+7, y+7], fill=255) for q in (-1, 1)]; d.line([(x-13, y+18), (x+13, y+18)], fill=255, width=4); d.line([(x, y+r), (x, y0+116)], fill=255, width=6); d.line([(x-26, y0+108), (x, y+r+26), (x+26, y0+108)], fill=255, width=5); d.line([(x-r-8, y-r+8), (x+r+8, y-r+6)], fill=255, width=9); d.arc([x-r+6, y-r-20, x+r-6, y-r+30], 180, 360, fill=255, width=6)
p = paper(900, 1200, (233, 214, 165), .5); p = ink(p, lambda d: (mid(d, 90, 'Welcome back,', ft('homemade-apple', 76), 900), mid(d, 250, 'Captain.', ft('homemade-apple', 92), 900), crew(d), mark(d, 450, 1010, 110, 9, 4)), (38, 22, 26)); p.save(D+'/page.png')
paper(900, 1200, (214, 192, 142), .6).save(D+'/blank.png')
LOG = ['Day 1.  We are alive.', 'We need wood.', 'The ship has a great hole.', 'Day 2.  Back to the ship.', 'Day 3.  We are not alone.', 'Day 6.  The ship is gone.', 'Day 7.  Follow the lights.', 'Day 8.  We found the hut.']      # the same lines the captain writes on screen
l = paper(900, 1200, (226, 206, 156), .55); l = ink(l, lambda d: [d.text((70, 90+128*i), t, font=ft('homemade-apple', 50), fill=255) for i, t in enumerate(LOG)], (38, 22, 26)); l.save(D+'/log.png')
