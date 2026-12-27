"""The captain's own chart: a coast behind them, open sea ahead, a course ruled due north. usage: make_chart.py <fonts folder>"""
import sys, os, glob, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); W, H = 1500, 1050; r = random.Random(4); im = Image.new('RGB', (W, H), '#e2cb94'); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(glob.glob(sys.argv[1]+'/**/homemade-apple-latin-400-normal.woff', recursive=True)[0], s)
for _ in range(700): x, y, q = r.random()*W, r.random()*H, r.random()*70; d.ellipse([x-q, y-q, x+q, y+q], fill=r.choice(['#e2cb94', '#dcc389', '#e8d3a0', '#d8bd82']))
im = im.filter(ImageFilter.GaussianBlur(16)); d = ImageDraw.Draw(im); K = '#4a3520'
for a in range(0, 180, 15): c = (1130, 330); v = (math.cos(math.radians(a))*2000, math.sin(math.radians(a))*2000); d.line([c[0]-v[0], c[1]-v[1], c[0]+v[0], c[1]+v[1]], fill='#c9ae74', width=2)
def coast(P, fill):
    q = []
    for a, b in zip(P, P[1:]+P[:1]): q += [(a[0]+(b[0]-a[0])*k/9+r.uniform(-9, 9), a[1]+(b[1]-a[1])*k/9+r.uniform(-9, 9)) for k in range(9)]
    d.polygon(q, fill=fill); d.line(q+q[:1], fill=K, width=6, joint='curve')
coast([(-40, 760), (180, 700), (360, 780), (520, 760), (640, 850), (820, 860), (960, 960), (960, 1100), (-40, 1100)], '#9aa663'); coast([(150, 180), (260, 130), (330, 200), (280, 280), (180, 270)], '#a4ab6b'); coast([(1330, 700), (1420, 660), (1470, 740), (1400, 800)], '#a4ab6b')
for i in range(17): y = 770-i*40; d.line([660, y, 660, y-22], fill='#a8262a', width=11)
d.line([636, 60, 660, 20, 684, 60], fill='#a8262a', width=11); d.ellipse([640, 780, 680, 820], fill='#a8262a')
c = (1130, 330)
for k, (rad, col) in enumerate(((150, K), (110, '#a8262a'))):
    for i in range(4): a = math.radians(90*i+45*k); p = [(c[0]+rad*math.cos(a), c[1]+rad*math.sin(a))]+[(c[0]+26*math.cos(a+s), c[1]+26*math.sin(a+s)) for s in (.8, -.8)]; d.polygon([p[1], p[0], p[2]], fill=col)
d.ellipse([c[0]-170, c[1]-170, c[0]+170, c[1]+170], outline=K, width=5); d.text((1106, 88), 'N', font=F(60), fill=K); d.text((720, 560), 'The Open Sea', font=F(58), fill=K); d.text((90, 880), 'Home', font=F(64), fill=K); d.rectangle([20, 20, W-20, H-20], outline=K, width=7); im.save(D+'/chart.png')

# the same chart, and what an older hand left on it, far to the west where nobody sails
ox, oy = 285, 425; N = '#5a1a14'; pts = [(ox+(118+16*math.sin(3*a)+9*math.sin(7*a+1))*math.cos(a), oy+(92+12*math.sin(4*a+2))*math.sin(a)) for a in [math.radians(v) for v in range(125, 416, 9)]]
inn = [(ox+52*math.cos(math.radians(v)), oy+44*math.sin(math.radians(v))) for v in range(415, 124, -10)]; d.polygon(pts+inn, fill='#8f8a55'); d.line(pts+inn+pts[:1], fill=K, width=6, joint='curve')
for k in range(3): d.line([(ox-150-k*20+r.uniform(-4, 4), oy-70+i*28+r.uniform(-4, 4)) for i in range(7)], fill='#8a7448', width=3)
for i in range(9): a = math.radians(150+i*30); x, y = ox+86*math.cos(a), oy+68*math.sin(a); d.line([x-13, y+9, x, y-13, x+13, y+9], fill=K, width=4)
ex, ey = ox, oy-4; d.arc([ex-40, ey-26, ex+40, ey+34], 200, 340, fill=N, width=7); d.arc([ex-40, ey-34, ex+40, ey+26], 20, 160, fill=N, width=7); d.ellipse([ex-11, ey-11, ex+11, ey+11], fill=N); [d.line([ex-24+q*24, ey+42, ex-24+q*24, ey+66], fill=N, width=8) for q in range(3)]
for s_, y in (('Abandoned', 518), ('Island', 588)):
    f = F(56); w = d.textlength(s_, font=f); [d.text((ox-w/2+dx, y), s_, font=f, fill=N) for dx in (0, 1.5, 3)]
d.line([660, 430, 600, 452, 560, 446, 505, 470, 455, 468], fill='#a8262a', width=0) if 0 else None; im.save(D+'/chart2.png')
