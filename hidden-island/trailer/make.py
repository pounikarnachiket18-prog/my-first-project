"""The trailer's picture. make.py <folder with the finished 1080p shots> <folder for frames> <first> <last> [step]   every frame is worked out on its own, so parts can run side by side; finished frames are skipped
Letters are cut from metal (bevel, brushed grain, a light that travels), lit from behind by a real radial blur, in smoke and sparks."""
import sys, os, math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import edl
cv2.setNumThreads(1); W, H = 1920, 804; HERE = os.path.dirname(os.path.abspath(__file__)); sm = lambda x: (lambda u: u*u*(3-2*u))(min(1, max(0, x))); out3 = lambda x: 1-(1-min(1, max(0, x)))**3
hexc = lambda s: np.array([int(s[i:i+2], 16)/255 for i in (4, 2, 0)], np.float32)      # bgr
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (1-.55*np.clip(((XX/W-.5)*1.15)**2*2+((YY/H-.5)*1.1)**2*2, 0, 1)**1.2)[..., None]
@functools.lru_cache(None)
def noise(seed, n=1024):      # tiling smoke
    r = np.random.RandomState(seed); f = np.fft.fftfreq(n)[:, None]**2+np.fft.fftfreq(n)[None]**2; f[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(r.randn(n, n))/f**.92).real; a = (a-a.mean())/a.std(); return np.clip(.5+a*.24, 0, 1).astype(np.float32)
def smoke(t, z=1.):
    o = np.zeros((H//4, W//4), np.float32); y, x = np.mgrid[0:H//4, 0:W//4].astype(np.float32)
    for s, k, vx, vy in ((1, 1.6, 16, -5), (2, 2.6, -11, -9)): o += cv2.remap(noise(s), (x*k/z+vx*t*3) % 1024, (y*k/z+vy*t*3) % 1024, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    return cv2.resize(np.clip(o-.72, 0, 1)**1.35, (W, H), interpolation=cv2.INTER_CUBIC)
@functools.lru_cache(None)
def dust(seed, n): r = np.random.RandomState(seed); return r.rand(n, 6)
def sparks(t, col, n=130, seed=5, rise=60, gain=1.):
    im = np.zeros((H, W), np.float32)
    for x, y, z, v, p, s in dust(seed, n):
        d = .35+z*1.6; X = (x*W*1.2+(v-.4)*70*t*d+28*math.sin(t*(.7+p)+p*9)) % (W*1.2)-W*.1; Y = (y*H*1.2-rise*t*d*(.5+v)) % (H*1.2)-H*.1; b = (.35+.65*(.5+.5*math.sin(t*(3+5*p)+s*20)))*(.25+.75*(1-abs(z-.5)*1.4)); R = .8+2.6*z*z*(1+3*(z > .88)); cv2.circle(im, (int(X*8), int(Y*8)), int(R*8), float(b/(1+2*(z > .88))), -1, cv2.LINE_AA, 3)
    im = cv2.GaussianBlur(im, (0, 0), .9)+.7*up(cv2.GaussianBlur(down(im), (0, 0), 3)); return im[..., None]*col*gain
down = lambda a: cv2.resize(a, (W//4, H//4), interpolation=cv2.INTER_AREA); up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
def rays(a, cx, cy, reach=.55, steps=6):      # radial blur by doubling; a quarter size
    a = down(a); h, w = a.shape[:2]; x, y = cx/4, cy/4; k = reach
    for i in range(steps): s = 1+k*.5**(i+1); a = .5*(a+cv2.warpAffine(a, np.float32([[s, 0, x*(1-s)], [0, s, y*(1-s)]]), (w, h), flags=cv2.INTER_LINEAR))
    return up(a)
@functools.lru_cache(None)
def font(name, size, wt=None):
    f = ImageFont.truetype(f'{HERE}/{name}', size); wt and f.set_variation_by_axes([wt]); return f
@functools.lru_cache(None)
def glyph(ch, size, fnt, wt):      # one letter: alpha, height (bevel), at its own size with a margin
    f = font(fnt, size, wt); l, t, r, b = f.getbbox(ch); m = 24; w = r-l+2*m; h = int(size*1.35)+2*m; im = Image.new('L', (w, h)); ImageDraw.Draw(im).text((m-l, m), ch, font=f, fill=255); a = np.asarray(im, np.float32)/255
    d = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5); e = max(3., size*.045); hgt = np.clip(d/e, 0, 1); hgt = cv2.GaussianBlur(hgt, (0, 0), max(1., size*.006)); gx, gy = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3)*e*.12, cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3)*e*.12
    return a, gx, gy, f.getlength(ch), m, l
def place(text, size, track, fnt='Cinzel.ttf', wt=800):      # [(letter, x)] about the middle, width
    x = 0; o = []
    for ch in text:
        adv = font(fnt, size, wt).getlength(ch)
        if ch != ' ': o.append((ch, x))
        x += adv+track
    w = x-track; return [(c, p-w/2) for c, p in o], w
def letters(lines, M, fnt='Cinzel.ttf', wt=800):      # lines: (text, size, tracking, y of the capital's middle); M: (scale, dx, dy) about the middle of the picture. -> alpha, gx, gy
    A = np.zeros((H, W), np.float32); X = np.zeros((H, W), np.float32); Y = np.zeros((H, W), np.float32); s, dx, dy = M
    for text, size, tr, cy in lines:
        asc = font(fnt, size, wt).getbbox('H'); mid = (asc[1]+asc[3])/2
        for ch, px in place(text, size, tr, fnt, wt)[0]:
            a, gx, gy, _, m, l = glyph(ch, size, fnt, wt); x0 = W/2+dx+s*(px+l-m); y0 = H/2+dy+s*(cy-mid-m)
            if x0 > W or y0 > H or x0+a.shape[1]*s < 0 or y0+a.shape[0]*s < 0: continue
            T = np.float32([[s, 0, x0], [0, s, y0]]); fl = cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR; b = cv2.warpAffine(a, T, (W, H), flags=fl); A = np.maximum(A, b); X += cv2.warpAffine(gx, T, (W, H), flags=fl); Y += cv2.warpAffine(gy, T, (W, H), flags=fl)
    return A, X, Y
PAL = dict(gold=('#ffe2a8', '#8a5a22', '#ffb24a', '#1a1009'), steel=('#e8f3ff', '#4a5e74', '#7fc4ff', '#07111c'), jade=('#e9ffe6', '#4b6a4a', '#8dffb8', '#06140d'), blood=('#ffe4dc', '#7a2a1e', '#ff4a2a', '#180505'))
def metal(A, X, Y, t, pal, sweep, cy0=None, hh=220):      # lit letters on nothing
    hi, lo, _, _ = (hexc(c[1:]) for c in PAL[pal]); g = np.clip((YY-(cy0 or H/2)+hh/2)/hh, 0, 1)[..., None]; base = hi*(1-g)+lo*g; band = np.exp(-((g-.52)/.05)**2)*.35; br = noise(7)[np.ix_(np.arange(H)*3 % 1024, (np.arange(W)//5) % 1024)][..., None]
    lit = np.clip(.62-1.5*Y-.75*X, 0, 2.2)[..., None]; sw = np.exp(-((XX+.45*(YY-H/2)-sweep)/95)**2)[..., None]; return A[..., None]*(base*(.55+.55*br)*lit*1.05+band*lo+sw*(hi*.95+.25)*(.45+.8*lit))
def flare(cx, cy, k, col):      # the long thin streak of a wide lens
    if k <= .003: return 0
    s = np.exp(-((YY-cy)/2.6)**2)*np.exp(-np.abs(XX-cx)/(520))+.35*np.exp(-((YY-cy)/14)**2)*np.exp(-np.abs(XX-cx)/330)+.9*np.exp(-(((XX-cx)**2+(YY-cy)**2)/90.**2)**.5*1.4); return s[..., None]*(col*.75+.25)*k
def stage(t, pal, cx, cy, power, z=1.):
    _, _, li, bg = (hexc(c[1:]) for c in PAL[pal]); s = smoke(t, z)[..., None]; r = np.sqrt(((XX-cx)/1.7)**2+(YY-cy)**2)[..., None]; return bg*(.5+1.6*s)+li*s*np.exp(-r/210)*.95*power+li*np.exp(-r/120)*.22*power
def card(text, t, d, o):
    L = text.split('|'); fast = o.get('fast'); pal = {'ONE SHIP': 'gold', 'ONE STORM': 'steel', 'ONE ISLAND': 'jade', 'RUN': 'blood', 'SOME PLACES': 'jade', 'ARE ON NO MAP': 'steel', "DON'T SLEEP": 'steel', "DON'T STOP": 'gold', "DON'T LOOK BACK": 'blood', 'NO WAY BACK': 'blood'}.get(text, 'gold'); size = 420 if fast else 212 if len(L) == 1 and len(text) < 11 else 176 if len(L) == 1 else 150
    while max(place(l, size, size*.13)[1] for l in L) > W*.86: size -= 4
    p = out3(t/(.10 if fast else .22)); s = (1.55-.55*p)+.035*t+(0 if fast else .55*max(0, t-(d-.22))**1.5*6); k = math.exp(-t*9); dx, dy = 26*k*math.sin(t*83), 20*k*math.sin(t*97+1); tr = size*(.06+.055*sm(t/d)+.02*t); ys = [(i-(len(L)-1)/2)*size*1.22 for i in range(len(L))]
    A, X, Y = letters([(l, size, tr, y) for l, y in zip(L, ys)], (s, dx, dy)); cx = W*(.22+.56*sm(t/d*.9+.05)); cy = H/2-30; hot = 1+2.2*math.exp(-t*7); li = hexc(PAL[pal][2][1:]); bgd = stage(t+hash(text) % 7*0+len(text), pal, cx, cy, .55*hot)
    src = np.exp(-(((XX-cx)/1.5)**2+(YY-cy)**2)**.5/230)*(1-A); beam = rays(src*1.2, cx, cy, .9)-.0; glow = rays(A*np.exp(-np.abs(XX-cx)/420), cx, cy, .5); im = bgd*(1-A[..., None]*.97)+(np.clip(beam, 0, 1)[..., None]*.30+glow[..., None]*.55)*li*(.75+.5*(hot-1))
    edge = np.clip(cv2.GaussianBlur(A, (0, 0), 2)*(1-A)*3, 0, 1)[..., None]*np.exp(-np.abs(XX-cx)/360)[..., None]; im = im*(1-A[..., None])+metal(A, X, Y, t, pal, W*(-.1+1.25*t/d), H/2, size*1.15*len(L)*s)+edge*li*.9+sparks(t+3*len(text), li*.6+.4, 150, len(text), 70)+flare(cx, cy, .75*math.exp(-t*3.2)+.16, li)
    im *= 1-sm((t-(d-.2))/.2)*(0 if fast else 1); return im+max(0, 1-t/.09)*(.9 if not fast else .6)*(li*.5+.5)
@functools.lru_cache(None)
def logo():
    a = cv2.imread(f'{HERE}/../textures/logo_crop.png').astype(np.float32)/255; m = np.clip((np.minimum(a[..., 0], a[..., 1])-.25)/.55, 0, 1); ys, xs = np.where(m > .5); return m[ys.min()-12:ys.max()+12, xs.min()-12:xs.max()+12]
def logocard(t, d):
    m = logo(); s = .98*(.94+.05*t/d+.35*math.exp(-t*7)); T = np.float32([[s, 0, W/2-m.shape[1]*s/2], [0, s, H/2-m.shape[0]*s/2-26]]); A = cv2.warpAffine(m, T, (W, H), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_LINEAR); red = hexc('c0010f'); a = 1-sm((t-d+.45)/.4); cx = W*(.15+.75*t/d); r = np.sqrt(((XX-W/2)/1.8)**2+(YY-H/2+20)**2)[..., None]
    im = red*(np.exp(-r/260)*.85+smoke(t+2)[..., None]*.8*np.exp(-r/520))+rays(A*np.exp(-np.abs(XX-cx)/300), cx, H/2-60, .8)[..., None]*hexc('ff5a48')*.8; sw = np.exp(-((XX+.4*(YY-H/2)-cx)/120)**2)[..., None]; im = im*(1-A[..., None])+A[..., None]*(.86+.6*sw); P = letters([('PRESENTS', 34, 30+6*t, 268)], (1, 0, 0), wt=500)[0]*sm((t-.9)/.6); im += P[..., None]*.85+sparks(t, hexc('ff9a7a'), 90, 3, 40)+flare(cx, H/2-60, .5*math.exp(-t*2.5)+.12, hexc('ff7060')); return im*a+max(0, 1-t/.1)*.5
class Clips:
    def __init__(s, d): s.d = d; s.v = {}
    def __call__(s, n, i):
        c, at = s.v.get(n, (None, -1))
        if c is None: s.v.clear(); c = cv2.VideoCapture(f'{s.d}/{n}.mp4'); at = 0
        if i < at or i > at+40: c.set(cv2.CAP_PROP_POS_FRAMES, i); at = i
        while at <= i: ok, im = c.read(); at += 1
        assert ok, (n, i); s.v[n] = (c, at); return im
def grade(im, warm=1.):      # film: soft shoulder, cool shadows, warm lights, bloom
    x = im.astype(np.float32)/255; l = x.mean(2, keepdims=True); x = l+(x-l)*1.10; x = np.clip((x-.5)*1.16+.485, 0, 1.2); x *= np.array([1.05, 1., .955], np.float32)*(1-l)+np.array([.95, 1., 1.055], np.float32)*l; b = cv2.GaussianBlur(cv2.resize(np.clip(x-.72, 0, 1), (W//8, H//8), interpolation=cv2.INTER_AREA), (0, 0), 7); return x+cv2.resize(b, (W, H))*np.array([.85, .8, 1.1], np.float32)*.9
def shot(C, n, st, t, d, o):
    f = C(n, int(round((st+t)*30+1e-6))); z = o.get('zoom', (1.0, 1.035)); z = z[0]+(z[1]-z[0])*t/d; k = o.get('shake', 0)*(.35+1.2*math.exp(-t*5)); s = z+.012*min(1, k); dx, dy = k*(math.sin(t*61)+.6*math.sin(t*97+2)), k*(math.sin(t*71+1)+.6*math.sin(t*113)); T = np.float32([[s, 0, W/2-s*W/2+dx], [0, s, H/2-s*540+dy+o.get('up', 0)]]); x = grade(cv2.warpAffine(f, T, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))
    if o.get('shake', 0) > 5: c = 5*math.exp(-t*6); x[..., 0] = np.roll(x[..., 0], int(c), 1); x[..., 2] = np.roll(x[..., 2], -int(c), 1)
    if 'fi' in o: x *= sm(t/o['fi'])
    if 'fo' in o: x *= 1-sm((t-d+o['fo'])/o['fo'])
    if o.get('flash'): x += max(0, 1-t/.13)*.9
    if 'over' in o:
        a = sm((t-.35)/.7)*(1-sm((t-d+.35)/.35)); A, X, Y = letters([(o['over'], 104, 16+7*t, 268)], (1, 0, 0), wt=800); cx = W*(.1+.85*t/d); hot = np.exp(-np.abs(XX-cx)/260); sh = np.clip(cv2.GaussianBlur(A, (0, 0), 16)*1.6, 0, 1)[..., None]; x = x*(1-a*(.80*sh+(1-sh)*.45*np.exp(-((YY-H/2-268)/120)**2)[..., None])); x = x*(1-A[..., None]*a)+a*(A[..., None]*np.array([.86, .95, 1.], np.float32)*(.9+.3*hot[..., None])+rays(A*hot, cx, H/2+268, .5)[..., None]*hexc('ffc27a')*.55)
    return x
TL = [('THE ISLAND', 214, 20, -96), ('NOBODY WAS SUPPOSED TO FIND', 66, 13, 88)]
def title(C, t, d):      # inside a letter, over the island; out of it; it turns to gold
    u = sm(t/1.9)**.75; s = math.exp(math.log(26)*(1-u))*(1+.022*max(0, t-1.9)); P = dict(place(*TL[0][:3])[0][:0]); xs = [x for c, x in place(TL[0][0], TL[0][1], TL[0][2])[0] if c == 'L'][0]; ax, ay = xs+55, TL[0][3]; q = 1-1/s if s > 1 else 0; k = min(1, q*1.04); M = (s, -ax*s+ax*(1-k)*1., -ay*s+ay*(1-k)) if t < 1.9 else (s, 0, 0)
    if t < 1.9: M = (s, (-ax*s)+ax*(s-1)/(26-1)*0+ax*(1-(s-1)/25)**6, (-ay*s)+ay*(1-(s-1)/25)**6)
    L = [TL[0]]+([] if t < 1.2 else []); A, X, Y = letters(L, M); cx = W*(.12+.8*sm((t-1.4)/(d-1.4))); cy = H/2-110; g = sm((t-1.5)/.8); im = stage(t+9, 'gold', cx, cy, .6+2*math.exp(-max(0, t-1.9)*4)*(t > 1.7))*sm((t-.2)/1.2); li = hexc('ffb24a')
    foot = grade(cv2.resize(C('wholeisle', min(209, int(95+t*30))), (1920, 1080))[138:942])*1.05 if g < 1 else 0
    B, X2, Y2 = letters([(TL[1][0], TL[1][1], TL[1][2]*(1+.05*(t-2)), TL[1][3])], (1+.022*max(0, t-1.9), 0, 0), wt=700) if t > 2. else (A*0, X, Y); bi = np.clip((t-2.1)*2.2-XX/W+.1, 0, 1); B = B*bi; pa = sm((t-3.4)/.7); R = np.clip(1-np.abs(YY-(H/2+168))/1.3, 0, 1)*(np.abs(XX-W/2) < 520*out3((t-2.8)/1.)); PO = letters([('PART ONE', 58, 34+5*(t-3.4), 232)], (1, 0, 0), wt=600)[0]*pa if pa > 0 else A*0
    al = np.maximum(A, B); glow = rays((A+B*.8+PO*.5)*np.exp(-np.abs(XX-cx)/420), cx, cy, .6); im = im*(1-al[..., None])+glow[..., None]*li*.62*g+A[..., None]*foot*(1-g)+metal(A, X, Y, t, 'gold', cx+140, H/2-96, 270)*g+metal(B, X2, Y2, t, 'gold', cx+140, H/2+92, 100)*1.1+(R*.8+PO*.95)[..., None]*hexc('ffdca0')+sparks(t+20, li*.6+.4, 170, 11, 60)*g+flare(cx, cy, 1.1*math.exp(-abs(t-1.9)*4)+.15*g, li); return im*(1-sm((t-d+.5)/.5))
def endcard(t, d):
    cx = W*(.15+.75*t/d); A, X, Y = letters([('COMING SOON', 158, 14+3*t, -52)], (1+.02*t+.3*math.exp(-t*8), 0, 0)); im = stage(t+30, 'blood', cx, H/2-60, .5); li = hexc('ff6a3a'); im = im*(1-A[..., None])+rays(A*np.exp(-np.abs(XX-cx)/400), cx, H/2-60, .6)[..., None]*li*.6+metal(A, X, Y, t, 'gold', cx+60, H/2-52, 200)
    m = logo(); s = .30; a = sm((t-.8)/.6); im += (cv2.warpAffine(cv2.GaussianBlur(m, (0, 0), 1.2), np.float32([[s, 0, W/2-m.shape[1]*s/2], [0, s, H/2+128]]), (W, H), flags=cv2.INTER_AREA)*a)[..., None]*.95+sparks(t+40, li*.5+.5, 140, 21, 55)+flare(cx, H/2-60, .5*math.exp(-t*3)+.12, li); return (im+max(0, 1-t/.1)*.5)*(1-sm((t-d+.9)/.8))
def frame(C, n):
    t = n/30+1e-6; i, k, w, st, _, o = next(c for c in reversed(edl.CUT) if edl.AT[c[0]] <= t); u = t-edl.AT[i]; d = edl.LEN[i]
    im = dict(logo=lambda: logocard(u, d), card=lambda: card(w, u, d, o), black=lambda: np.zeros((H, W, 3), np.float32), clip=lambda: shot(C, w, st, u, d, o), title=lambda: title(C, u, d), end=lambda: endcard(u, d))[k](); im = im*VIG; r = np.random.RandomState(n); g = cv2.resize(r.randn(H//2, W//2).astype(np.float32), (W, H))[..., None]; l = np.clip(im, 0, 1).mean(2, keepdims=True); im = im+g*.020*(.25+l*(1-l)*3)*(k != 'black'); im = np.where(im > .8, .8+.2*np.tanh((im-.8)/.2), im); f = np.zeros((1080, W, 3), np.uint8); f[138:942] = (im.clip(0, 1)*255+r.rand(H, W, 1)*.99).astype(np.uint8) if k != 'black' else 0; return f
if __name__ == '__main__':
    src, out, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); q = int(sys.argv[5]) if len(sys.argv) > 5 else 1; os.makedirs(out, exist_ok=True); C = Clips(src)
    for n in range(a, min(b, round(edl.END*30)), q):
        p = f'{out}/{n:05d}.jpg'
        if not os.path.exists(p): cv2.imwrite(p+'.tmp.jpg', frame(C, n), [cv2.IMWRITE_JPEG_QUALITY, 96]); os.replace(p+'.tmp.jpg', p)
