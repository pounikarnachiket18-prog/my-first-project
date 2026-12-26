"""Paper sets: the court order that lands on a desk, and the old temple register whose pages turn. No readable text: lines are pen-like strokes."""
import sys, os; D = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(D + p) for p in ('/../../kailasa/blender', '/../../village-dam/blender')]
from kit import *
import cv2, mesh as MS
from treasure import link, world, extra
MB = MS.MB
def strokes(I, x0, x1, y, h, r, ink, typed=True, a=.85):
    """one line of unreadable writing"""
    x = x0
    while x < x1:
        n = r.randint(2, 9); W = n * h * (.62 if typed else .75)
        if x + W > x1: break
        for i in range(n):
            cx = x + (i + .5) * h * (.62 if typed else .75); k = r.randint(5); p = (int(cx), int(y)); s = h * .30; c = tuple(float(v) for v in ink); th = max(1, int(h * .10))
            if typed: [lambda: cv2.ellipse(I, p, (int(s * .8), int(s)), 0, 20, 340, c, th, cv2.LINE_AA), lambda: cv2.line(I, (p[0], int(y - s * 1.5)), (p[0], int(y + s)), c, th, cv2.LINE_AA), lambda: cv2.ellipse(I, p, (int(s * .8), int(s)), 0, 180, 360, c, th, cv2.LINE_AA), lambda: cv2.ellipse(I, p, (int(s * .8), int(s * .9)), 90, 0, 250, c, th, cv2.LINE_AA), lambda: cv2.line(I, (int(p[0] - s * .6), int(y + s)), (int(p[0] + s * .6), int(y - s)), c, th, cv2.LINE_AA)][k]()
            else: q = np.array([[cx - s * 1.2, y + s * .5], [cx - s * .3, y - s * r.uniform(.4, 2.2)], [cx + s * .3, y + s * r.uniform(-.2, 1.6)], [cx + s * 1.2, y + s * .3]]); t = np.linspace(0, 1, 14)[:, None]; b = (1 - t)**3 * q[0] + 3 * t * (1 - t)**2 * q[1] + 3 * t * t * (1 - t) * q[2] + t**3 * q[3]; cv2.polylines(I, [np.round(b * 8).astype(np.int32)], False, c, max(1, int(h * .09)), cv2.LINE_AA, 3)
        x += W + h * r.uniform(.5, .8)
def order(p):
    r = np.random.RandomState(3); H_, W = 1980, 1400; I = np.full((H_, W, 3), (222., 236., 241.), np.float32); I += cv2.GaussianBlur(r.normal(size=(H_, W)).astype(np.float32), (0, 0), 2)[..., None] * 9; ink = (38, 32, 30); strokes(I, 420, 1000, 190, 52, r, ink); strokes(I, 520, 900, 270, 34, r, ink); cv2.line(I, (200, 330), (1200, 330), ink, 3)
    for i in range(24): (i % 7 != 6) and strokes(I, 200 if i % 7 else 280, 1210 if i % 7 != 5 else 700, 410 + i * 54, 27, r, ink)
    S_ = I.copy(); c = (150, 40, 70); [cv2.circle(S_, (980, 1690), q, c, w, cv2.LINE_AA) for q, w in ((128, 7), (96, 4), (30, 3))]; [cv2.line(S_, (int(980 + 106 * math.cos(a)), int(1690 + 106 * math.sin(a))), (int(980 + 118 * math.cos(a)), int(1690 + 118 * math.sin(a))), c, 6, cv2.LINE_AA) for a in np.arange(40) * math.pi / 20]; m = np.clip(cv2.GaussianBlur(r.rand(H_, W).astype(np.float32), (0, 0), 5) * 9 - 3.7, .25, 1)[..., None]; I = I + (S_ - I) * m; strokes(I, 260, 640, 1690, 90, r, (120, 40, 20), False); cv2.imwrite(p, np.clip(I, 0, 255))
def ledger(p, seed, ticks=False):
    r = np.random.RandomState(seed); H_, W = 1500, 1080; n = lambda s: cv2.GaussianBlur(r.normal(size=(H_, W)).astype(np.float32), (0, 0), s) * s; I = np.full((H_, W, 3), (140., 190., 214.), np.float32); I += (n(60) * 11 + n(12) * 5 + n(2) * 5)[..., None] * (1, .8, .6); y, x = np.mgrid[0:H_, 0:W]; e = np.minimum(np.minimum(x, W - x), np.minimum(y, H_ - y)); I *= (1 - .42 * np.exp(-e / 70.))[..., None]; b = np.clip(n(38) - 1.1, 0, 1)[..., None]; I = I * (1 - .35 * b)
    for k in range(17): cv2.line(I, (70, 190 + k * 72), (W - 60, 190 + k * 72), (110, 140, 165), 2, cv2.LINE_AA)
    [cv2.line(I, (q, 120), (q, H_ - 80), (70, 70, 170), 2, cv2.LINE_AA) for q in (210, 790, 800)]; ink = (28, 40, 62); strokes(I, 330, 760, 90, 50, r, ink, False)
    for k in range(16):
        if r.rand() < .04: continue
        strokes(I, 95, 200, 232 + k * 72, 26, r, ink, False); strokes(I, 235, r.randint(690, 785), 232 + k * 72, 30, r, ink, False); strokes(I, 830, W - 80, 232 + k * 72, 26, r, ink, False)
    cv2.imwrite(p, np.clip(I, 0, 255))
def paper(name, f):
    s = N(name); uv = s.n('UVMap'); t = s.n('TexImage', {'Vector': uv}, None); t.image = bpy.data.images.load(f, check_existing=True); d = s.bsdf(t.outputs[0], .75, nrm=s.bump(s.noise(s.pos(), 90, 4), .15, .0006), **{'Specular IOR Level': .25}); tr = s.n('BsdfTranslucent', {'Color': t.outputs[0]}); return s.out(s.n('MixShader', {0: .12, 1: d, 2: tr}))
def sheet(name, nu, nv, mat, flip=False):
    o = grid(name, np.zeros((nv, nu, 3)) + np.stack(np.broadcast_arrays(np.linspace(0, 1, nu)[None], np.linspace(0, 1, nv)[:, None], 0.), -1), np.zeros((nv, nu)), mat); u = o.data.uv_layers.new(name='UVMap'); li = np.zeros(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', li); x = (li % nu) / (nu - 1); u.data.foreach_set('uv', np.stack([1 - x if flip else x, (li // nu) / (nv - 1)], 1).astype(np.float32).ravel()); return o
def setP(o, P): o.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); o.data.update()
def tabletop(tex='dark_wood', tint=(.62, .42, .30)):
    s = N('table'); p = s.pos((1.1, 1.1, 1.1)); f = f'{PH}/{tex}/'; c = s.mix(1., s.img(f + 'Diffuse.jpg', p), tint, 'MULTIPLY'); s.out(s.bsdf(c, s.ma('ADD', .28, s.ma('MULTIPLY', s.noise(s.pos(), 7, 5), .22)), nrm=s.bump(s.img(f + 'Displacement.jpg', p, False), .25, .002), **{'Coat Weight': .25, 'Coat Roughness': .2})); s = N('leather'); s.out(s.bsdf(s.mix(1., s.img(f'{PH}/brown_leather/Diffuse.jpg', s.pos(3.)), (.42, .30, .24), 'MULTIPLY'), .5, nrm=s.bump(s.img(f'{PH}/brown_leather/Displacement.jpg', s.pos(3.), False), .4, .001)))
def pageP(k, w=.27, h=.375, lift=.0, nu=60, nv=24, side=1, z0=.03, seed=0):
    """page of the open book turned by k (0 right, 1 left); it bends while it moves"""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); a = math.pi * k; bend = 1.25 * math.sin(a) * (1 - .25 * (v - .5)); an = a + bend * (.32 - u) * 1.5 * (1 if k < .5 else 1) * math.cos(a * .6); ds = w / (nu - 1); rest = .030 * np.exp(-u / .16) * 0; X = np.cumsum(np.cos(an) * ds, 1) - ds * np.cos(an[:, :1]); Z = np.cumsum(np.sin(an) * ds, 1); hump = .017 * np.sin(np.clip(u * 1.15, 0, 1) * math.pi)**.8 * abs(math.cos(a)); Z = np.maximum(Z, 0) + hump + z0 + .0006 * seed; return np.stack([X, (v - .5) * h, Z], -1)
def book(tmp):
    tabletop(); o = relief('top', RL.Relief(3, 3, .05), 'table', (0, -1.5, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)); [ledger(f'{tmp}/led{i}.png', 20 + i) for i in range(4)]; [paper(f'pg{i}', f'{tmp}/led{i}.png') for i in range(4)]; mb = MB(); mb.box((0, 0, .004), (.60, .40, .008), M['leather']); mb.obj('cover', bevel=.003); s = N('pages'); q = s.n('TexWave', {'Vector': s.pos(), 'Scale': 420.}, 1, bands_direction='Z'); s.out(s.bsdf(s.mix(q, (.50, .38, .22), (.70, .56, .36)), .9))
    for sg in (-1, 1): u = np.linspace(0, 1, 60); Zt = .017 * np.sin(np.clip(u * 1.15, 0, 1) * math.pi)**.8 + .0285; t = [(sg * a * .27, .0, b) for a, b in zip(u, Zt)]; mb = MB(); n = 60; V = [(a, y, b) for y in (-.186, .186) for a, _, b in t] + [(a, y, .008) for y in (-.186, .186) for a, _, b in t]; F = [(i, i + 1, 2 * n + i + 1, 2 * n + i) for i in range(n - 1)] + [(n + i, 3 * n + i, 3 * n + i + 1, n + i + 1) for i in range(n - 1)] + [(n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1)]; mb.add(V, F, M['pages']); mb.obj('block')
    a = sheet('right', 60, 24, 'pg0'); setP(a, pageP(0., z0=.0288)); b = sheet('left', 60, 24, 'pg1', True); setP(b, pageP(1., z0=.0288)); fl = []
    for i in range(7): f = sheet(f'f{i}', 60, 24, f'pg{(i + 1) % 4}'); g = sheet(f'g{i}', 60, 24, f'pg{(i + 2) % 4}', True); fl.append((f, g))
    vilakku((-.52, .34, 0), .52, 9.); model('brass_pot_01', (.52, .36, 0), h=.16); light((-.2, -.7, .95), 30., .16, (1., .78, .52)); light((.9, .5, .8), 13., .25, (.55, .66, 1.)); world((.012, .013, .018)); return fl, (a, b)
def turn(fl, K):
    """K: progress of each of the seven pages"""
    for i, ((f, g), k) in enumerate(zip(fl, K)): P = pageP(min(max(k, 0), 1), seed=0, z0=.0290 + .0002 * (i if k > .5 else 7 - i)); setP(f, P); Q = P.copy(); d = np.gradient(P, axis=1); nn = np.stack([-d[..., 2], 0 * d[..., 0], d[..., 0]], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-9; setP(g, Q + nn * .00025)
def court(tmp):
    tabletop(); relief('top', RL.Relief(4, 4, .05), 'table', (0, -2, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)); order(f'{tmp}/order.png'); paper('order', f'{tmp}/order.png'); s = N('blank'); s.out(s.bsdf((.74, .70, .60), .8)); r = np.random.RandomState(2); mb = MB()
    for k in range(26): mb.box((-.36 + r.normal() * .003, .30 + r.normal() * .003, .0022 + .0044 * k), (.22, .31, .0040), M['blank'] if k % 6 else M['leather'], .12 + r.normal() * .015)
    mb.obj('files', bevel=.0006); model('book_encyclopedia_set_01', (.46, .46, 0), rz=.4, h=.26); model('vintage_oil_lamp', (-.30, .72, 0), h=.34)
    lathe('pen', [(0, 0), (.0008, .002), (.0045, .03), (.0055, .035), (.0062, .07), (.0062, .13), (.0045, .138), (0, .14)], 'dark', (0, 0, 0), 24, 3).matrix_world = Matrix.Translation((.24, .02, .0065)) @ Matrix.Rotation(.5, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'); lathe('clip', [(.0066, 0), (.0068, .004), (.0066, .008)], 'gold2', (0, 0, 0), 24, 3).matrix_world = Matrix.Translation((.24, .02, .0065)) @ Matrix.Rotation(.5, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, .066))
    p = sheet('order', 40, 56, 'order'); light((-.30, .72, .27), 3.0, .02); light((-.9, .3, 1.3), 34., .35, (1., .82, .60)); light((1.2, -.4, 1.2), 14., .5, (.60, .72, 1.)); world((.02, .021, .025)); return p
def land(p, t):
    """the sheet glides down and settles; t in seconds, contact at t = 1"""
    k = min(max(t, 0), 1); e = (1 - k); u, v = np.meshgrid(np.linspace(-.5, .5, 40), np.linspace(-.5, .5, 56)); X, Y = u * .21, v * .297; curl = .18 * e**.8; Z = curl * (.6 * v**2 + .35 * u * v + .12 * np.sin(3 * v + 6 * k)) + .0008 + .003 * (u + .5)**6 * (.3 + .7 * (v + .5)) ; Z -= Z.min(); c, s = math.cos(-.10 - .5 * e**1.3), math.sin(-.10 - .5 * e**1.3); ti = .55 * e**1.2; Y2 = Y * math.cos(ti); Z = Z + (Y + .1485) * math.sin(ti) + .30 * e**1.35 + .0012; setP(p, np.stack([.01 + c * X - s * Y2 + .16 * e**1.2, -.02 + s * X + c * Y2 - .22 * e**1.2, Z], -1))
