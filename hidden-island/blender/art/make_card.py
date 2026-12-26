"""PART 2 card: the eye mark and four strokes burn in, then the words. usage: make_card.py <folder with fonts> <out folder> [frames]"""
import sys, os; sys.argv = [sys.argv[0]]+sys.argv[1:]
import glob, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = glob.glob(sys.argv[1]+'/**/rock-salt-latin-400-normal.woff', recursive=True)[0]; O = sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 90; os.makedirs(O, exist_ok=True); W, H = 1080, 1920
def layer(fn): m = Image.new('L', (W, H), 0); fn(ImageDraw.Draw(m)); return np.array(m.filter(ImageFilter.GaussianBlur(1.1)), np.float32)/255
def mark(k):
    def f(d):
        x, y, s = 540, 800, 300; P = lambda g, a, b: [(x+s*g(t)[0], y+s*g(t)[1]) for t in np.linspace(a, b, 90)]; L = lambda p: d.line(p, fill=255, width=17, joint='curve')
        if k == 0: L(P(lambda t: (-.62*math.cos(t), -.30*math.sin(t)), -.05, math.pi+.05)); L(P(lambda t: (-.62*math.cos(t), .26*math.sin(t)), -.05, math.pi+.05)); L(P(lambda t: (.16*math.cos(t), .16*math.sin(t)), 0, 6.4)); d.ellipse([x-15, y-15, x+15, y+15], fill=255)
        else: q = -.36+.24*(k-1); L([(x+s*q, y+s*.42), (x+s*(q+.03), y+s*.70)])
    return f
def words(d): f = ImageFont.truetype(F, 150); b = d.textbbox((0, 0), 'PART 2', font=f); d.text(((W-b[0]-b[2])/2, 1130), 'PART 2', font=f, fill=255)
Y = [layer(mark(k)) for k in range(5)]+[layer(words)]; G = [np.array(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26)), np.float32)/255 for a in Y]
AT = [.35, .8, 1.0, 1.2, 1.55, 1.95]; cold = np.array([226, 208, 170.]); hot = np.array([255, 120, 30.])
for i in range(N):
    t = i/30; im = np.zeros((H, W, 3))
    for a, g, t0 in zip(Y, G, AT):
        u = min(1, max(0, (t-t0)/.22)); h = math.exp(-max(0, t-t0)*2.2)*u; im += a[..., None]*u*(cold*(1-h)+hot*h*1.1)+g[..., None]*u*(.25+1.5*h)*hot*.55
    fl = .94+.06*math.sin(t*13)*math.sin(t*7.7); o = min(1, max(0, (N/30-t)/.5)); Image.fromarray(np.clip(im*fl*o, 0, 255).astype(np.uint8)).save(f'{O}/{i:04d}.png', compress_level=1)
