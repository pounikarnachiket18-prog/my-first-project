"""Reusable cast. White paper faces, ink outlines, stick limbs; +/-X is sideways, -Y is forward."""
from .core import *
INK = '#15101a'
def sloft(secs, m, p=2.6, n=40, parent=None):
    """Super-ellipse loft through (z, rx, ry) sections."""
    V = []; 
    for z, rx, ry in secs:
        for j in range(n):
            a = 2*math.pi*j/n; c = math.cos(a); s = math.sin(a)
            V.append((rx*math.copysign(abs(c)**(2/p), c), ry*math.copysign(abs(s)**(2/p), s), z))
    F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(secs)-1) for j in range(n)]
    F += [tuple(range(n))[::-1], tuple(range((len(secs)-1)*n, len(secs)*n))]
    return mesh('loft', V, F, m, smooth=True, parent=parent)
def dense(keys, k=26):
    """Rounded profile: keys are (z, rx, ry) control points, cosine-eased."""
    z = [a[0] for a in keys]; out = []
    for t in np.linspace(0, len(keys)-1, k):
        i = min(int(t), len(keys)-2); f = t-i
        P = [np.array(keys[max(0, min(len(keys)-1, i+d))]) for d in (-1, 0, 1, 2)]
        out.append(tuple(.5*((2*P[1])+(-P[0]+P[2])*f+(2*P[0]-5*P[1]+4*P[2]-P[3])*f*f+(-P[0]+3*P[1]-3*P[2]+P[3])*f**3)))
    return out
class Surf:
    """Front surface of a loft, so flat features can be wrapped on to it."""
    def __init__(s, secs, p): s.s = np.array(secs); s.p = p
    def y(s, x, z):
        rx = np.interp(z, s.s[:, 0], s.s[:, 1]); ry = np.interp(z, s.s[:, 0], s.s[:, 2])
        k = max(0., 1-min(1, abs(x)/rx)**s.p); return -ry*k**(1/s.p)
def patch(surf, pts, m, off=.006, parent=None, rings=5, centre=None):
    """Star-shaped outline -> filled patch hugging the surface."""
    P = np.array(pts, float); c = np.array(centre) if centre is not None else P.mean(0); V = [(c[0], surf.y(*c)-off, c[1])]; n = len(P); F = []
    for r in range(1, rings+1):
        for q in P:
            w = c+(q-c)*r/rings; V.append((w[0], surf.y(*w)-off, w[1]))
    for j in range(n):
        F.append((0, 1+j, 1+(j+1) % n))
        for r in range(rings-1): a = 1+r*n; F.append((a+j, a+n+j, a+n+(j+1) % n, a+(j+1) % n))
    return mesh('patch', V, F, m, smooth=True, parent=parent)
def shell(secs, p, zlo, zhi, m, sc=(1.045, 1.06), add=.004, a0=0, a1=360, n=72, k=14, parent=None, ext=0):
    """Smooth-edged cap over a loft: zlo/zhi give the edge height for every angle (deg, 270 = front)."""
    S = np.array(secs); V = []; F = []; A = np.linspace(a0, a1, n)
    for i in range(k):
        for u in A:
            lo, hi = zlo(u), zhi(u); z = lo+(hi-lo)*i/(k-1); a = R(u); c = math.cos(a); s = math.sin(a); zz = max(z, S[0, 0]+.02)
            sh = 1-max(0, S[0, 0]+.02-z)*ext
            rx = (np.interp(zz, S[:, 0], S[:, 1])*sc[0]+add)*sh; ry = (np.interp(zz, S[:, 0], S[:, 2])*sc[1]+add)*sh
            V.append((rx*math.copysign(abs(c)**(2/p), c), ry*math.copysign(abs(s)**(2/p), s), z))
    for i in range(k-1):
        for j in range(n-1): a = i*n+j; F.append((a, a+1, a+1+n, a+n))
    return mesh('shell', V, F, m, smooth=True, parent=parent)
def sstep(x, a, b): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
def ell(cx, cz, rx, rz, n=24, rot=0):
    return [(cx+rx*math.cos(a)*math.cos(rot)-rz*math.sin(a)*math.sin(rot), cz+rx*math.cos(a)*math.sin(rot)+rz*math.sin(a)*math.cos(rot)) for a in np.linspace(0, 2*math.pi, n, endpoint=False)]
def stroke(pts, w):
    """Tapered brush stroke outline through 2-D points; w is width or list."""
    P = np.array(pts, float); t = np.linspace(0, 1, 13); k = np.linspace(0, 1, len(P))
    c = np.stack([np.interp(t, k, P[:, 0]), np.interp(t, k, P[:, 1])], 1)
    if len(P) == 3: c = np.array([(1-a)**2*P[0]+2*a*(1-a)*P[1]+a*a*P[2] for a in t])
    ww = np.interp(t, np.linspace(0, 1, len(w)), w) if isinstance(w, (list, tuple)) else np.full(13, w)
    d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1)
    return c, ww, nn
def brush(surf, pts, w, m, off=.008, parent=None):
    c, ww, nn = stroke(pts, w); V = []; F = []
    for q, r, d in zip(c, ww, nn):
        for s in (-1, -.4, .4, 1): e = q+d*r*s*.5; V.append((e[0], surf.y(*e)-off, e[1]))
    for i in range(len(c)-1):
        for j in range(3): a = i*4+j; F.append((a, a+1, a+5, a+4))
    return mesh('brush', V, F, m, smooth=True, parent=parent)

HEADS = {  # (z, rx, ry) relative to neck
 'square': [(-.0, .17, .15), (.05, .25, .20), (.18, .305, .235), (.34, .30, .235), (.47, .285, .225), (.56, .20, .17)],
 'round':  [(-.0, .14, .13), (.06, .26, .21), (.20, .315, .245), (.34, .305, .24), (.46, .265, .215), (.55, .17, .15)],
 'long':   [(-.0, .12, .11), (.06, .205, .18), (.24, .25, .215), (.42, .26, .22), (.54, .245, .21), (.63, .17, .15)],
 'pear':   [(-.0, .18, .15), (.07, .305, .23), (.18, .325, .245), (.34, .275, .225), (.46, .245, .205), (.55, .17, .15)],
 'slim':   [(-.0, .10, .10), (.07, .20, .18), (.22, .27, .22), (.38, .285, .225), (.50, .265, .215), (.58, .18, .16)],
}
class Person:
    def __init__(s, name, **k):
        s.name = name; s.k = k; s.root = empty(name); s.scale = k.get('scale', 1)
        s.torso = empty(name+'_torso', (0, 0, .60), s.root); s.head = empty(name+'_head', (0, 0, .545), s.torso)
        s.face = []; s.limbs = {}; w = k.get('width', 1)
        s.tsec = dense([(-.02, .19*w, .135), (.03, .215*w, .15), (.2, .205*w, .145), (.42, .20*w, .14), (.52, .16*w, .12), (.56, .10*w, .08)])
        s.ts = Surf(s.tsec, 3.2); s.cloth(); s.build_head(); s.pose()
    # --- clothing
    def M(s, tag, col, **kw): return mat(f'cloth_{tag}_{col}', col, paint=.28, scale=5, rough=.75, **kw)
    def cloth(s):
        k = s.k; o = s.outfit = k.get('outfit', 'sailor'); T = s.torso; S = s.ts; w = k.get('width', 1)
        main = s.M('m', k.get('cloth', '#e9e4d6')); trim = s.M('t', k.get('trim', '#223a66')); gold = mat('gold', '#e6a92c', .2, .3, .55)
        dark = s.M('d', '#1a1522'); ink(sloft(s.tsec, main, 3.2, parent=T), .012)
        def belt(col, z0=.015, z1=.075, buckle=True):
            q = [(z, a*1.05, b*1.07) for z, a, b in [(zz, np.interp(zz, S.s[:, 0], S.s[:, 1]), np.interp(zz, S.s[:, 0], S.s[:, 2])) for zz in np.linspace(z0, z1, 5)]]
            ink(sloft(q, col, 3.2, parent=T), .008); 
            if buckle: ink(box((.07, .025, .05), (0, S.y(0, .045)*1.07-.006, .045), gold, .008, parent=T), .006)
        if o in ('captain', 'officer', 'jp_officer', 'jp_commander'):
            # long coat skirt, lapels, buttons, epaulettes
            sk = [(-.17 if o == 'captain' else -.09, .235*w, .175), (-.06, .225*w, .162), (.03, .212*w, .15)]
            ink(sloft(dense(sk, 8), main, 3.2, parent=T), .012); belt(dark if o != 'jp_commander' else s.M('b', '#6b2320'))
            if o in ('captain', 'officer'):
                lap = s.M('lap', k.get('lapel', '#33558c')); patch(S, [(-.05, .505), (.05, .505), (0, .30)], s.M('s', '#f4f1e8'), .007, T)
                patch(S, [(-.014, .50), (.014, .50), (.022, .36), (0, .325), (-.022, .36)], s.M('tie', k.get('tie', '#a3262b')), .013, T)
                for sx in (-1, 1): ink(patch(S, [(sx*.05, .515), (sx*.125, .47), (sx*.135, .40), (sx*.095, .385), (sx*.004, .255)], lap, .016, T), .005)
                xs = (-.07, .07); zs = (.13, .20, .27)
            else:
                hi = [(z, a, b) for z, a, b in [(.49, .135, .115), (.55, .125, .11), (.585, .13, .115)]]; ink(sloft(hi, trim, 2.4, parent=T), .008)
                brush(S, [(0, .48), (0, .3), (0, .09)], .012, dark, .009, T); xs = (.0,); zs = (.13, .21, .29, .37, .45)
                for sx in (-1, 1): ink(patch(S, [(sx*.055, .32), (sx*.14, .32), (sx*.14, .27), (sx*.097, .245), (sx*.055, .27)], main, .012, T), .005)
            for x in xs:
                for z in zs: b = sphere(.015, (x, S.y(x, z)-.008, z), gold, 12, (1, .6, 1), T); ink(b, .005)
            for sx in (-1, 1):
                ink(box((.13, .11, .028), (sx*.165*w, 0, .50), gold if o in ('captain', 'jp_commander') else trim, .012, (0, sx*R(20), 0), T), .008)
                if o in ('captain', 'jp_commander'):
                    for i in range(6): tube([(sx*.222*w, -.045+i*.018, .475), (sx*.232*w, -.045+i*.018, .432)], .008, gold, 6, T)
            for i, c in enumerate(k.get('ribbons', ['#b3282d', '#f0ead8', '#2f5fa8'])):
                x = .082+i*.027; ink(patch(S, [(x-.0125, .365), (x+.0125, .365), (x+.0125, .335), (x-.0125, .335)], s.M('rb', c), .013, T), .003)
            if o == 'jp_commander': brush(S, [(.17, .47), (.02, .30), (-.16, .10)], .04, gold, .013, T)
        elif o == 'sailor':
            belt(dark); neck = s.M('n', k.get('scarf', '#1c1a26')); strip = s.M('st', '#f6f2e8')
            patch(S, [(-.085, .51), (.085, .51), (0, .34)], strip, .007, T)
            for z in (.485, .455, .425): brush(S, [(-.085+(.51-z)*.5, z), (.085-(.51-z)*.5, z)], .012, trim, .010, T)
            for sx in (-1, 1): ink(patch(S, [(sx*.075, .525), (sx*.155, .49), (sx*.145, .42), (sx*.0, .285), (sx*.0, .335)], trim, .014, T, centre=(sx*.09, .435)), .006)
            back = sloft([(.40, .165*w, .148), (.50, .165*w, .135), (.525, .15*w, .115)], trim, 3.2, parent=T)
            bm = bmesh.new(); bm.from_mesh(back.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < .01], context='FACES'); bm.to_mesh(back.data); bm.free()
            ink(box((.055, .035, .05), (0, S.y(0, .31)-.018, .31), neck, .015, parent=T), .007)
            for sx in (-1, 1): ink(patch(S, [(sx*.004, .30), (sx*.05, .20), (sx*.018, .185)], neck, .02, T), .006)
            ink(patch(S, [(-.15, .27), (-.07, .27), (-.07, .20), (-.15, .20)], main, .01, T), .004)
        elif o == 'worker':   # deck crew: striped jersey + suspenders
            belt(s.M('b', '#6a4326'))
            for z in (.13, .19, .25, .31, .37, .43): 
                q = [(z+d, np.interp(z, S.s[:, 0], S.s[:, 1])*1.012, np.interp(z, S.s[:, 0], S.s[:, 2])*1.02) for d in (-.012, .012)]; sloft(q, trim, 3.2, parent=T)
            for sx in (-1, 1): brush(S, [(sx*.10, .52), (sx*.095, .07)], .035, s.M('b', '#6a4326'), .016, T)
    # --- head
    def build_head(s):
        k = s.k; H = s.head; s.hsec = dense(HEADS[k.get('shape', 'round')], 30); s.hs = Surf(s.hsec, 2.5)
        ink(sloft(s.hsec, mat('paper', '#f7f3ee', flat=True), 2.5, 48, H), .013); s.top = s.hsec[-1][0]
        hc = k.get('hair', '#4a2a1c')
        if hc:
            hm = mat('hair_'+hc, hc, .3, .7, scale=9); lo = k.get('hairlow', .20); side = k.get('side', .30)
            def edge(u):  # front fringe line -> sideburn -> nape
                f = abs(((u-270+180) % 360)-180); return s.top*.80+(side-s.top*.80)*sstep(f, 48, 66)+(lo-side)*sstep(f, 95, 130)
            ink(shell(s.hsec, 2.5, edge, lambda u: s.top, hm, parent=H), .009)
            for sx in (-1, 1) if k.get('tuft', True) else ():
                ink(patch(s.hs, [(sx*.27, .47), (sx*.13, .47), (sx*.16, .395), (sx*.235, .365), (sx*.275, .40)], hm, .012, H), .006)
        s.beard(); s.expr(k.get('expr', 'calm')); getattr(s, 'hat_'+k.get('hat', 'dixie'))()
    def beard(s):
        k = s.k; b = k.get('beard'); 
        if not b: return
        m = mat('beard_'+k.get('beardcol', '#cfd3da'), k.get('beardcol', '#cfd3da'), .22, .8, scale=11); H = s.head; S = s.hs
        if b == 'full':  # sculpted full beard wrapping the jaw
            def top(u):  # mouth level at the front, up to the ears at the sides
                f = abs(u-270); return .135+.03*sstep(f, 8, 30)+.13*sstep(f, 34, 74)
            def bot(u): f = abs(u-270); return -.085+.085*sstep(f, 5, 85)
            o = shell(s.hsec, 2.5, bot, top, m, (1.05, 1.09), .012, 180, 360, 60, 12, H, 3.2); ink(o, .011)
        if b in ('full', 'tash', 'handle'):
            r = {'full': .15, 'tash': .085, 'handle': .15}[b]; up = .035 if b == 'handle' else -.028
            o = [(0, .178), (r*.35, .196), (r*.75, .176), (r, .15+up), (r*.85, .138), (r*.45, .140), (0, .156), (-r*.45, .140), (-r*.85, .138), (-r, .15+up), (-r*.75, .176), (-r*.35, .196)]
            ink(patch(S, o, m, .034 if b == 'full' else .014, H, centre=(0, .165)), .007)
        if b == 'goatee': ink(patch(S, [(-.05, .055), (.05, .055), (.035, .01), (0, .0), (-.035, .01)], m, .014, H), .006)
    def expr(s, e, look=(0, 0), blink=False):
        for o in s.face: bpy.data.objects.remove(o)
        s.face = []; H = s.head; S = s.hs; inkm = mat('inkface', INK, flat=True); wh = mat('eyew', '#ffffff', flat=True); k = s.k
        dx = k.get('eyex', .105); ez = k.get('eyez', .285); my = k.get('mouthz', .095); add = s.face.append
        E = {'calm': (1, 0, 0, 'line'), 'stern': (1, -.022, -.004, 'flat'), 'happy': (1, .008, .012, 'smile'), 'talk': (1, .006, .01, 'open'),
             'worry': (1.12, .026, .012, 'wobble'), 'shock': (1.3, .02, .03, 'o'), 'smirk': (1, -.010, .004, 'smirk'), 'cheer': (1, .01, .022, 'big')}[e]
        size, tilt, lift, mo = E; rx = .025*size; rz = .037*size; lx, lz = look
        for sx in (-1, 1):
            if blink: add(brush(S, [(sx*dx-.035, ez), (sx*dx, ez-.018), (sx*dx+.035, ez)], .012, inkm, .010, H))
            else:
                if k.get('bigeye'): add(patch(S, ell(sx*dx, ez, .046*size, .056*size), wh, .008, H)); add(brush(S, ell(sx*dx, ez, .047*size, .057*size, 13)[:0] or [(sx*dx-.045, ez+.012), (sx*dx, ez+.082*size), (sx*dx+.045, ez+.012)], .009, inkm, .010, H))
                add(patch(S, ell(sx*dx+lx*.018, ez+lz*.015, rx, rz), inkm, .011, H)); add(patch(S, ell(sx*dx+lx*.018+.009, ez+lz*.015+.013, .0085, .0105, 12), wh, .016, H))
                if k.get('glasses'): 
                    c = [(x, S.y(x, z)-.028, z) for x, z in ell(sx*dx, ez, .066, .064, 28)]; add(tube(c+[c[0]], .0065, mat('wire', '#241a16', .1, .4), 6, H))
            bw = k.get('brow', 1); bz = ez+.075+lift; bc = mat('brow_'+k.get('browcol', INK), k.get('browcol', INK), flat=True)
            add(brush(S, [(sx*(dx-.045), bz+tilt), (sx*dx, bz+.022), (sx*(dx+.05), bz-tilt*.8)], [.018*bw, .026*bw, .010*bw], bc, .012, H))
        if k.get('glasses'): add(tube([(-dx+.066, S.y(.04, ez)-.03, ez), (0, S.y(0, ez)-.036, ez+.012), (dx-.066, S.y(.04, ez)-.03, ez)], .0065, mat('wire', '#241a16', .1, .4), 6, H))
        o = .042 if k.get('beard') == 'full' else .011
        if mo in ('line', 'flat', 'smile', 'smirk', 'wobble'):
            p = {'line': [(-.045, my), (0, my-.008), (.045, my)], 'flat': [(-.05, my-.004), (0, my+.006), (.05, my-.004)], 'smile': [(-.07, my+.02), (0, my-.045), (.07, my+.02)],
                 'smirk': [(-.05, my), (.01, my-.022), (.07, my+.025)], 'wobble': [(-.05, my-.018), (0, my+.022), (.05, my-.018)]}[mo]
            add(brush(S, p, .013, inkm, o, H))
        else:
            a, b = {'open': (.062, .044), 'o': (.032, .042), 'big': (.082, .058)}[mo]; pts = ell(0, my, a, b, 28)
            if mo != 'o': pts = [(x, my+.018+(z-my)*.25 if z > my else z) for x, z in pts]
            add(patch(S, pts, inkm, o, H, centre=(0, my-.004)))
            if mo != 'o':
                add(patch(S, ell(0, my-b*.62, a*.55, b*.30, 20), mat('tongue', '#e8607a', flat=True), o+.005, H)); add(patch(S, [(-a*.7, my+.010), (a*.7, my+.010), (a*.6, my-.004), (-a*.6, my-.004)], wh, o+.005, H))
        ck = mat('blush', '#f3bdb0', flat=True)
        for sx in (-1, 1):
            if k.get('freckles'):
                for a, b in ((-.02, .0), (.012, .012), (.03, -.012)): add(patch(S, ell(sx*(dx+.055)+a, ez-.085+b, .006, .006, 10), mat('freck', '#d98a63', flat=True), .009, H))
            elif k.get('blush', True): add(patch(S, ell(sx*(dx+.07), ez-.095, .036, .021), ck, .006, H))
        if k.get('scar'): add(brush(S, [(.165, .37), (.150, .29), (.175, .215)], .009, mat('scar', '#c98f84', flat=True), .013, H))
    # --- hats
    def hat_dixie(s):
        H = s.head; m = s.M('hat', s.k.get('hatcol', '#f3efe4')); z = s.top-.115; a = 1.0*np.interp(z, s.hs.s[:, 0], s.hs.s[:, 1])/.27; t = s.k.get('hattilt', 0)
        g = empty('hat', (0, 0, z), H); g.rotation_euler = (R(-6), R(t), 0)
        ink(lathe([(.235*a, .03), (.235*a, .10), (.20*a, .155), (.12*a, .18), (.02, .185)], m, 36, g, sc=(1, .86)), .010)
        ink(lathe([(.262*a, .0), (.285*a, .012), (.315*a, .095), (.309*a, .108), (.297*a, .10), (.262*a, .02)], m, 36, g, sc=(1, .86)), .012)
    def hat_cap(s, top='#f3efe4', band='#1d2c50', emblem='eagle', crown=1.0, braid=True):
        k = s.k; H = s.head; z = s.top-.125; a = np.interp(z, s.hs.s[:, 0], s.hs.s[:, 1])/.27; g = empty('hat', (0, 0, z), H); g.rotation_euler = (R(-5), R(k.get('hattilt', 0)), 0)
        gold = mat('gold', '#e6a92c', .2, .3, .55); T = s.M('hat', k.get('hatcol', top)); B = s.M('band', k.get('bandcol', band)); q = (1, .87); c = crown
        ink(lathe([(.277*a, .0), (.287*a, .085)], B, 40, g, sc=q), .010)
        o = lathe([(.285*a, .08), (.365*a*c, .15), (.372*a*c, .185), (.33*a*c, .222), (.15*a, .235), (.01, .236)], T, 40, g, sc=q); ink(o, .012)
        for v in o.data.vertices: v.co.z += .045*max(0, -v.co.y/.3)*(v.co.z-.08)/.12  # raised front
        V = []; n = 21                                                              # visor
        for i in range(n):
            u = R(200+140*i/(n-1)); x = math.cos(u); y = math.sin(u); d = math.sin(math.pi*i/(n-1))**.6
            V += [(.283*a*x, .283*a*y*.87, .015), (.283*a*x*(1+.10*d), (.283*.87*y-.13*d)*a, -.028*d+.012)]
        F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n-1)]; vz = mesh('visor', V, F, mat('visor', '#17121c', .15, .22), smooth=True, parent=g); sd = vz.modifiers.new('t', 'SOLIDIFY'); sd.thickness = .014
        if braid: tube([(.292*a*math.cos(R(u)), .292*a*math.sin(R(u))*.87-.004, .022) for u in np.linspace(195, 345, 24)], .010, gold, 8, g)
        e = empty('emb', (0, -(.285+.055*c)*a*.87-.028, .128), g); e.rotation_euler = (R(24), 0, 0); e.scale = (1.35, 1, 1.35)
        def pl(pts, m, y=0, d=.018):
            V = [(x, y, z) for x, z in pts]+[(x, y+d, z) for x, z in pts]; n = len(pts); return ink(mesh('pl', V, [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], m, parent=e), .005)
        if emblem == 'eagle':
            pl([(0, .028), (.05, .062), (.115, .070), (.098, .038), (.085, .012), (.05, -.004), (.03, -.02), (-.03, -.02), (-.05, -.004), (-.085, .012), (-.098, .038), (-.115, .070), (-.05, .062)], gold)
            pl([(-.034, .03), (.034, .03), (.034, -.02), (0, -.056), (-.034, -.02)], s.M('em', '#b3282d'), -.014); pl([(-.034, .034), (.034, .034), (.034, .006), (-.034, .006)], s.M('em', '#274b8e'), -.02)
            sphere(.021, (0, -.004, .058), mat('eagleh', '#f4f1e8'), 12, parent=e)
        elif emblem == 'sakura':
            P = []; 
            for i in range(5):
                for da, r in ((-26, .034), (-12, .056), (0, .046), (12, .056), (26, .034)): u = R(90+72*i+da); P.append((r*math.cos(u), .012+r*math.sin(u)))
            pl(P, gold); sphere(.013, (0, -.008, .012), s.M('em', '#7d2a24'), 10, parent=e)
        elif emblem == 'bar': pl([(-.05, .012), (.05, .012), (.05, -.012), (-.05, -.012)], gold)
    def hat_captain(s): s.hat_cap(crown=1.06)
    def hat_officer(s): s.hat_cap(top='#223a66', emblem='bar', braid=False)
    def hat_jp(s): s.hat_cap(top='#2b3a33', band='#141a1a', emblem='sakura', crown=.93, braid=False)
    def hat_jpc(s): s.hat_cap(top='#1b2434', band='#7d2a24', emblem='sakura', crown=1.0)
    def hat_jps(s):
        s.k['hatcol'] = '#e8e6dc'; H = s.head; z = s.top-.125; g = empty('hat', (0, 0, z), H); a = np.interp(z, s.hs.s[:, 0], s.hs.s[:, 1])/.27
        ink(lathe([(.277*a, 0), (.287*a, .075)], s.M('band', '#1b2434'), 36, g, sc=(1, .87)), .01); ink(lathe([(.288*a, .072), (.32*a, .10), (.30*a, .15), (.1, .165), (.01, .166)], s.M('hat', '#e8e6dc'), 36, g, sc=(1, .87)), .011)
    def hat_knit(s):
        H = s.head; z = s.top-.14; g = empty('hat', (0, 0, z), H); a = np.interp(z, s.hs.s[:, 0], s.hs.s[:, 1])/.27; m = s.M('hat', s.k.get('hatcol', '#b34a2c')); q = (1, .87)
        ink(lathe([(.285*a, .0), (.305*a, .02), (.305*a, .065), (.285*a, .08)], m, 36, g, sc=q), .01); ink(lathe([(.278*a, .07), (.27*a, .13), (.20*a, .20), (.09*a, .235), (.01, .24)], m, 36, g, sc=q), .01)
    def hat_none(s): pass
    # --- limbs: two-bone IK so hands and feet land exactly where placed
    def _limb(s, key, a, b, l1, l2, bend, r=.021):
        a = Vector(a); b = Vector(b); d = b-a; L = min(d.length, (l1+l2)*.999); d = d.normalized() if d.length else Vector((0, 0, -1)); b = a+d*L
        x = (l1*l1-l2*l2+L*L)/(2*L); h = math.sqrt(max(0, l1*l1-x*x)); bn = Vector(bend); bn = (bn-d*bn.dot(d)).normalized(); e = a+d*x+bn*h
        m = mat('limb', '#17121c', .15, .55); 
        if key not in s.limbs:
            s.limbs[key] = [mesh('seg', *_capsule(), m, smooth=True, parent=s.root) for _ in (0, 1)]
        for o, p, q in zip(s.limbs[key], (a, e), (e, b)):
            v = q-p; o.matrix_local = Matrix.LocRotScale(p, v.to_track_quat('Z', 'Y'), Vector((r, r, v.length)))
        return b, (b-e).normalized()
    def pose(s, hl=None, hr=None, fl=None, fr=None, bob=0, lean=(0, 0, 0), head=(0, 0, 0), grip=False):
        """Hands/feet in character space (metres). l = character's right side on screen left (-X)."""
        w = s.k.get('width', 1); s.torso.location = (0, 0, .60+bob); s.torso.rotation_euler = [R(x) for x in lean]; s.head.rotation_euler = [R(x) for x in head]
        T = Matrix.LocRotScale(s.torso.location, s.torso.rotation_euler, None); s.hands = {}
        for sx, h, f, n in ((-1, hl, fl, 'l'), (1, hr, fr, 'r')):
            sh = T@Vector((sx*.205*w, 0, .455)); h = h or (sx*.33*w, -.05, .60); e, d = s._limb('a'+n, sh, h, .25, .25, (sx*1, .35, -.25)); s.hands[n] = e
            k = 'hand'+n
            if k not in s.limbs:
                m = mat('limb', '#17121c', .15, .55); g = empty('hand', parent=s.root); sphere(.046, (0, 0, .025), m, 14, (1, .72, 1), g)
                for i in range(4): tube([(-.030+i*.02, 0, .045), (-.036+i*.024, -.006, .082)], .0125, m, 6, g)
                tube([(-.03, 0, .02), (-.068, -.012, .038)], .013, m, 6, g); s.limbs[k] = g
            q = d.to_track_quat('Z', 'Y'); s.limbs[k].matrix_local = Matrix.LocRotScale(e, q, Vector((sx, 1, 1)))
            hp = Vector((sx*.085, 0, .60+bob)); f = f or (sx*.10, 0, .055); fe, _ = s._limb('g'+n, hp, f, .30, .30, (sx*.15, -1, 0), .025)
            k = 'foot'+n
            if k not in s.limbs:
                g = empty('foot', parent=s.root); ink(sphere(.055, (0, -.035, -.012), mat('shoe', '#231a24', .2, .3), 16, (.85, 1.6, .72), g), .006); s.limbs[k] = g
            s.limbs[k].location = fe
        return s
    def place(s, loc, yaw=0): s.root.location = loc; s.root.rotation_euler = (0, 0, R(yaw)); s.root.scale = [s.scale]*3; return s
def _capsule():
    n = 12; V = []; F = []; prof = [(.0, -.0), (1, 0), (1, 1), (0, 1)]
    prof = [(.6, -.03), (1, .0), (1, 1), (.6, 1.03)]
    for r, z in prof: V += [(r*math.cos(2*math.pi*j/n), r*math.sin(2*math.pi*j/n), z) for j in range(n)]
    for i in range(3): F += [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for j in range(n)]
    return V, F+[tuple(range(n))[::-1], tuple(range(3*n, 4*n))]

# ------------------------------------------------------------- the cast
CAST = {
 'captain': dict(shape='square', outfit='captain', hat='captain', cloth='#22365f', trim='#e6a92c', lapel='#38598f', hair='#aeb4bf', beard='full', beardcol='#b4bdcc', browcol='#7d8492', brow=1.45, blush=False, width=1.12, mouthz=.105, scale=1.06),
 'senior': dict(shape='long', outfit='officer', hat='captain', cloth='#e9e2cf', lapel='#d3c8ab', trim='#22365f', tie='#1d2c50', hair='#2a1c18', beard='tash', beardcol='#2a1c18', brow=1.2, scar=True, scale=1.04),
 'navigator': dict(shape='slim', outfit='officer', hat='officer', cloth='#3a5a86', lapel='#29436b', trim='#e6a92c', tie='#e0b23c', hair='#8a3f1f', glasses=True, scale=.99, eyex=.108),
 'sailor_ben': dict(shape='round', hat='dixie', cloth='#f1ede2', trim='#274b8e', hair='#c4682c', freckles=True, hattilt=10, bigeye=True, scale=.96),
 'sailor_mack': dict(shape='pear', hat='dixie', cloth='#2f5387', trim='#1b2d52', scarf='#b3282d', hair='#1f1716', beard='handle', beardcol='#3a221a', hattilt=-8, brow=1.5, width=1.18, scale=1.03),
 'sailor_joe': dict(shape='long', hat='knit', outfit='worker', cloth='#efe9da', trim='#a8352f', hair='#d9a441', hatcol='#2f6b62', beard='goatee', beardcol='#b57f2a', scale=1.05),
 'sailor_eli': dict(shape='slim', hat='dixie', cloth='#6f93bd', trim='#22365f', hair='#15110f', hattilt=6, glasses=True, scale=.97),
 'sailor_sam': dict(shape='square', hat='knit', outfit='worker', cloth='#d9b04b', trim='#22365f', hair='#5a3422', hatcol='#a8352f', beard='tash', beardcol='#5a3422', width=1.1),
 'sailor_gus': dict(shape='round', hat='knit', hatcol='#22365f', outfit='worker', cloth='#efe9da', trim='#2f6b62', hair='#6b3a1e', beard='full', beardcol='#7a4524', brow=1.4, width=1.14, blush=False),
 'jp_commander': dict(shape='long', outfit='jp_commander', hat='jpc', cloth='#1f2a3d', trim='#7d2a24', hair='#18141a', beard='tash', beardcol='#2a262c', brow=1.35, blush=False, tuft=False, scale=1.05, ribbons=['#7d2a24', '#e6a92c', '#e8e6dc']),
 'jp_officer': dict(shape='slim', outfit='jp_officer', hat='jp', cloth='#4b5a44', trim='#2b3a33', hair='#18141a', glasses=True, tuft=False, blush=False, ribbons=['#7d2a24', '#e8e6dc']),
 'jp_scout': dict(shape='square', outfit='jp_officer', hat='jp', cloth='#6b6a4a', trim='#4a4a34', hair='#18141a', tuft=False, brow=1.3, blush=False, ribbons=['#e6a92c']),
 'jp_sailor': dict(shape='round', hat='jps', cloth='#e8e6dc', trim='#1b2434', scarf='#7d2a24', hair='#18141a', tuft=False, scale=.96),
}
def cast(name, expr=None):
    p = Person(name, **CAST[name]); 
    if expr: p.expr(expr)
    return p
