"""The cast, upgraded: same big egg heads and small bodies, now sculpted, with real eyes, hair and cloth."""
from .base import *
def bend(pts, n=14):
    P = [np.array(p, float) for p in pts]; P = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; out = []
    for u in np.linspace(0, len(P)-3-1e-6, n):
        i = int(u); f = u-i; a, b, c, d = P[i:i+4]; out.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return out
class Head:
    """Neck at origin, face to -Y. k: shape numbers and colours."""
    EYE = .078
    def __init__(s, parent, **k):
        s.k = k; s.g = empty('head', parent=parent); w = k.get('w', 1.); h = k.get('h', 1.); jaw = k.get('jaw', 1.); ex = s.ex = k.get('ex', .100); ez = s.ez = .325*h; s.ey = -.158; n = k.get('nose', 1.); c = Clay((-.42, -.42, -.10), (.42, .34, .66), .0062); s.rng = np.random.default_rng(k.get('seed', 1))
        c.d = c.f_ell((0, 0, .345*h), (.262*w, .245, .275*h)); c.ell((0, -.02, .16), (.225*w*jaw, .205, .165), .10); c.cap((0, .02, -.08), (0, .01, .12), .115, k=.05)
        for x in (-1, 1):
            c.ell((x*.140*w, -.135, .205), (.082, .072, .070), .05); c.ell((x*.275*w, .005, .285), (.026, .058, .082), .022, Matrix.Rotation(x*.35, 3, 'Z')@Matrix.Rotation(-.15, 3, 'X')); c.cut(c.f_ell((x*.302*w, -.018, .287), (.018, .036, .054)), .014)
            c.cut(c.f_ell((x*ex, -.235, ez), (.088, .062, .080)), .035)
        c.path([(-.155, -.196, .418*h), (-.06, -.232, .425*h), (.06, -.232, .425*h), (.155, -.196, .418*h)], [.030, .036, .036, .030], .045)
        c.cap((0, -.215, .345*h), (0, -.268, .262), .026*n, .040*n, .045); c.ell((0, -.292, .243), (.056*n, .052*n, .046*n), .025)
        for x in (-1, 1): c.ell((x*.043*n, -.268, .233), (.028*n, .034*n, .026*n), .016); c.cut(c.f_ell((x*.022*n, -.292, .202), (.012, .017, .013)), .008)
        c.ell((0, -.196, .055), (.075, .055, .045), .05)     # chin
        s.mouth(c); s.V, s.F = c.verts(3); sk = skin('skin_'+k['skin'], k['skin'], k.get('flush', '#b8392a')); ob = s.ob = fastmesh('face', s.V, s.F, sk, s.g)
        fl = lambda V: .55*gauss((0, -.31, .24), (.07, .07, .06))(V)+.42*sum(gauss((x*.165*w, -.17, .205), (.065, .08, .05))(V) for x in (-1, 1))+.40*sum(gauss((x*.29*w, 0, .29), (.03, .07, .08))(V) for x in (-1, 1))+s.lipmask(V)*.6
        for nme, fn in (('flush', lambda V: fl(V)*k.get('blush', 1)), ('dark', s.darkmask)): ob.data.attributes.new(nme, 'FLOAT', 'POINT').data.foreach_set('value', np.clip(fn(s.V), 0, 1).astype(np.float32))
        s.eyes(sk); s.brows(); s.hair(); s.beard()
    # mouth: carved cavity with teeth and tongue; lips are a soft ring
    def mouth(s, c):
        k = s.k; s.mw, s.mo, s.sm = {'smile': (.082, .010, .030), 'grin': (.092, .030, .034), 'flat': (.060, .006, -.004), 'worry': (.055, .014, -.020), 'gasp': (.045, .048, 0), 'talk': (.068, .030, .006), 'shout': (.080, .060, -.004)}[k.get('mood', 'flat')]; z = s.mz = .118; y = -.232
        curve = lambda sg: bend([(u*s.mw, y+.055*u*u, z+s.sm*u*u+sg*s.mo*(1-u*u)) for u in (-1, -.55, 0, .55, 1)], 9); a, b = curve(1), curve(-1)
        c.path(a, [.012]+[.017]*7+[.012], .016); c.path(b, [.012]+[.021]*7+[.012], .016)
        d = None
        for p, q in zip(a, b): m = (p+q)/2; f = c.f_cap(m+(0, -.05, 0), m+(0, .07, 0), max(.004, (p-q)[2]*.5+.001)); d = f if d is None else np.minimum(d, f)
        c.cut(d, .010); s.cur = (a, b)
        if s.mo > .012:
            zt = z+s.mo; t = tube([(u*s.mw*.86, y+.040+.05*u*u, zt-.012+s.sm*u*u*.8) for u in np.linspace(-1, 1, 13)], .016, plain('teeth', '#f1e8d8', .22, .6, sss=.2), 10, s.g); t.data.shade_smooth(); sphere(.046, (0, y+.075, z-s.mo-.010), plain('tongue', '#b5453f', .35, .4, sss=.3), 20, (1, 1.1, .55), s.g)
    def lipmask(s, V):
        o = np.zeros(len(V))
        for cu in s.cur:
            for p in cu: o = np.maximum(o, np.exp(-((V-p)**2).sum(1)/.017**2))
        return o
    def darkmask(s, V):
        o = np.zeros(len(V))
        for p, q in zip(*s.cur): m = (p+q)/2; o = np.maximum(o, ((V[:, 1] > m[1]+.012) & (np.abs(V[:, 0]-m[0]) < .02) & (np.abs(V[:, 2]-m[2]) < (p-q)[2]*.5+.014) & (V[:, 1] < -.10))*1.)
        return o
    def eyes(s, sk):
        k = s.k; E = s.EYE; up, dn = k.get('lids', (28, -34)); tilt = k.get('lidtilt', 0); s.eye = []; s.lid = []; s.tilt = tilt
        for x in (-1, 1):
            o = sphere(1, (x*s.ex, s.ey, s.ez), eyemat('eye_'+k.get('iris', '#5b3a1c'), k.get('iris', '#5b3a1c')), 48, parent=s.g); o.scale = (E,)*3; o.rotation_euler = [R(q) for q in (k.get('look', (0, 0))[1], 0, k.get('look', (0, 0))[0])]; s.eye.append(o)
            for lo, hi, th in ((up, 125, .0075), (-125, dn, .0065)):  # lids: thick skin shells rolling over the ball
                V = []; F = []; n, q = 14, 36; edge = lo if lo > -100 else hi
                for lay, rr in enumerate((E*1.012, E*1.012+th)):
                    for i in range(n):
                        for j in range(q):
                            az = R(-100+200*j/(q-1)); e = lo+(hi-lo)*i/(n-1); fall = math.cos(az*.86)**.6 if abs(az*.86) < 1.57 else 0; el = R(e*(.12+.88*fall) if (lo > -100 and i == 0) or (hi < 100 and i == n-1) else e*(.12+.88*fall)+(1-fall)*(20 if lo > -100 else -20)*abs(e-edge)/90); r = rr+(.004 if (i == (0 if lo > -100 else n-1) and lay) else 0); V.append((r*math.sin(az)*math.cos(el), -r*math.cos(az)*math.cos(el), r*math.sin(el)))
                N = n*q
                for i in range(n-1):
                    for j in range(q-1): a = i*q+j; F.append((a, a+q, a+q+1, a+1)); F.append((N+a, N+a+1, N+a+q+1, N+a+q))
                i = 0 if lo > -100 else n-1
                for j in range(q-1): a = i*q+j; F.append((a, a+1, N+a+1, N+a) if i == 0 else (a, N+a, N+a+1, a+1))
                l = mesh('lid', V, F, sk, smooth=True, parent=s.g); l.location = (x*s.ex, s.ey, s.ez); l.rotation_euler = (0, R(x*tilt*(1 if lo > -100 else .3)), 0); l.modifiers.new('s', 'SUBSURF').render_levels = 1; s.lid.append(l)
                at = l.data.attributes.new('flush', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.full(len(V), .16, np.float32))
                if lo > -100:                                     # lashes line
                    tube([(E*1.075*math.sin(R(a))*math.cos(R(lo*(.12+.88*math.cos(R(a)*.86)**.6))), -E*1.075*math.cos(R(a))*math.cos(R(lo*(.12+.88*math.cos(R(a)*.86)**.6))), E*1.075*math.sin(R(lo*(.12+.88*math.cos(R(a)*.86)**.6)))-.002) for a in np.linspace(-78, 78, 22)], [.0012+.0026*math.sin(math.pi*i/21) for i in range(22)], plain('lash', '#1a1010', .6), 6, l)
    def grow(s, dens, flow, length, n, col, **kw):
        P, N = scatter(s.V, s.F, dens, n, s.rng); return strands('hair', P, N, flow, length, hairmat('hair_'+col, col), s.g, rng=s.rng, **kw)
    def brows(s):
        k = s.k; col = k.get('browcol', k['hair']); bz = s.ez+.098+k.get('browup', 0); t = k.get('browtilt', 0); th = k.get('brow', 1.)
        for x in (-1, 1):
            c = np.array([[x*(s.ex-.068), bz+t], [x*(s.ex), bz+.020+k.get('browarch', 0)], [x*(s.ex+.075), bz-.006-t*.9]])
            def dens(V, c=c):
                u = np.clip((V[:, 0]-c[0, 0])/(c[2, 0]-c[0, 0]), -.2, 1.2); z = (1-u)**2*c[0, 1]+2*u*(1-u)*(2*c[1, 1]-.5*(c[0, 1]+c[2, 1]))+u*u*c[2, 1]; return (np.exp(-((V[:, 2]-z)/(.0135*th*(1.15-.5*np.clip(u, 0, 1))))**2)*((u > 0) & (u < 1)) > .35)*(V[:, 1] < -.05)*1.
            s.grow(dens, lambda P, x=x: np.tile([x*1., -.1, .28-6*t], (len(P), 1)), lambda P: np.full(len(P), .036*th**.5), 2000, col, k=6, rad=.0019, clump=.4, clumps=36, lift=.75, frizz=.003)
    def hair(s):
        k = s.k; st = k.get('style', 'short')
        if st == 'none': return
        top = k.get('hairtop', .9)
        def dens(V):
            side = V[:, 2]-(.27+.10*np.clip((-V[:, 1]-.02)/.12, 0, 1)); front = (V[:, 1] > -.10-.0*V[:, 2]) | (V[:, 2] > .50); ear = np.exp(-(((V-np.array([.285, 0, .29]))/(.04, .06, .075))**2).sum(1))+np.exp(-(((V+np.array([.285, 0, -.29]))/(.04, .06, .075))**2).sum(1)); nape = (V[:, 1] > .08) & (V[:, 2] > .13); return (((side > 0) & front) | nape)*(ear < .25)*1.
        s.grow(dens, lambda P: np.stack([P[:, 0]*1.2, .35+P[:, 1]*1.5, -.9+0*P[:, 0]], 1), lambda P: np.full(len(P), k.get('hairlen', .05)), 8000, k['hair'], rad=.0017, clump=.6, clumps=260, lift=.45, curl=k.get('curl', .006))
    def beard(s):
        k = s.k; b = k.get('beard'); col = k.get('beardcol', k['hair']); mz = s.mz
        lipd = lambda V: s.lipmask(V) < .30
        if b == 'full':
            def dens(V): f = np.abs(np.arctan2(V[:, 0], -V[:, 1])); top = .135+.17*np.clip((f-.42)/.75, 0, 1)**1.2; return ((V[:, 2] < top) & (V[:, 2] > -.02) & (f < 1.62) & lipd(V))*1.
            s.grow(dens, lambda P: np.stack([P[:, 0]*.9, -.42-.2*np.exp(-(P[:, 0]/.12)**2), -1.+0*P[:, 0]], 1), lambda P: .026+.030*np.clip((.24-P[:, 2])/.10, 0, 1)+.120*np.exp(-(P[:, 0]/.13)**2)*np.clip((.19-P[:, 2])/.12, .15, 1), 15000, col, k=11, rad=.0018, clump=.62, clumps=300, lift=.42, curl=.011, frizz=.006)
        if b in ('full', 'tash', 'handle'):
            wd = {'full': .118, 'tash': .095, 'handle': .108}[b]
            q = Clay((-.18, -.36, .06), (.18, -.10, .24), .0045)
            for x in (-1, 1): q.path(bend([(x*.012, -.262, .180), (x*.050, -.262, .172), (x*wd*.85, -.232, .146), (x*wd*1.15, -.200, .122 if b != 'handle' else .140)], 12), [.016+.012*math.sin(math.pi*min(1, i/8)) if i < 8 else .016*(1-(i-8)/4)+.005 for i in range(12)], .010)
            TV, TF = q.verts(3); fastmesh('tashbase', TV, TF, plain('hb_'+col, col, .9), s.g)
            def dens(V): return np.ones(len(V))
            up = {'full': -.55, 'tash': -.45, 'handle': -.12}[b]; P, N = scatter(TV, TF, dens, 5200, s.rng); strands('tash', P, N, lambda P: np.stack([np.sign(P[:, 0])*1., -.12+0*P[:, 0], up-.5*np.exp(-(P[:, 0]/.030)**2)], 1), lambda P: np.full(len(P), k.get('tashlen', .055)), hairmat('hair_'+col, col), s.g, k=9, rad=.0019, clump=.5, clumps=60, lift=.22, curl=.003, rng=s.rng)
            if b == 'handle':                                                    # waxed curls
                for x in (-1, 1):
                    path = bend([(x*.045, -.292, .168), (x*.105, -.285, .140), (x*.165, -.245, .143), (x*.200, -.215, .180), (x*.180, -.215, .212), (x*.158, -.222, .196)], 26); P = np.array(path); n = 900; th = s.rng.random((n, 2)); L = np.zeros((n, 26, 3))
                    for i in range(26): r = .021*(1-(i/25)**1.6*.93); d = P[min(i+1, 25)]-P[max(i-1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, (0, 1, 0)); a /= np.linalg.norm(a); bb = np.cross(d, a); q = th[:, 0]*6.283+i*.10; rr = r*np.sqrt(th[:, 1]); L[:, i] = P[i]+np.outer(np.cos(q)*rr, a)+np.outer(np.sin(q)*rr, bb)
                    c = bpy.data.hair_curves.new('curl'); c.add_curves([26]*n); c.attributes['position'].data.foreach_set('vector', L.astype(np.float32).ravel()); (c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT')).data.foreach_set('value', np.full(n*26, .0015, np.float32)); c.materials.append(hairmat('hair_'+col, col)); link(bpy.data.objects.new('curl', c), s.g)
def folds(V, amp, seed=0, sc=(9, 9, 16)):
    """Soft cloth wrinkles: ridged sine folds warped by low-frequency noise."""
    q = V*np.array(sc)+seed; w = np.sin(q[:, 0]*.7+1.7*np.sin(q[:, 1]*.6))+np.sin(q[:, 1]*.9+1.3*np.sin(q[:, 2]*.4)); r = np.sin(q[:, 2]+1.6*w)+.5*np.sin(q[:, 2]*2.1+2.2*w+1); return amp*(1-np.abs(r)/1.5-.35)
def hand(parent, wrist, d, up, side, pose, sk, sc=1.):
    """Four-finger cartoon hand. d: pointing direction, up: back of the hand."""
    d = Vector(d).normalized(); up = Vector(up); up = (up-d*up.dot(d)).normalized(); sd = d.cross(up)*side; B = Matrix((sd, up, d)).transposed(); c = Clay((-.10, -.10, -.05), (.10, .08, .17), .0034)
    c.d = c.f_ell((0, 0, .042), (.040, .023, .044)); c.cap((0, 0, -.045), (0, 0, .02), .022, .024, .02); curl = {'relax': (22, 30), 'fist': (82, 95), 'point': (82, 95), 'open': (4, 6), 'grip': (62, 62)}[pose]
    for i, (x, l) in enumerate(((-.030, .042), (-.010, .048), (.011, .046), (.031, .037))):
        a, b = (4, 6) if pose == 'point' and i == 0 else curl; a += i*3; p = Vector((x, 0, .072)); an = 0; L = [p.copy()]
        for g, ll in ((a, l*.62), (b, l*.48), (b*.7, l*.36)): an += g; p = p+Vector((x*.10*ll/.02*.2, -math.sin(R(an))*ll, math.cos(R(an))*ll)); L.append(p.copy())
        c.path(L, [.0135, .0128, .0122, .0112], .006)
    T = {'open': [(-.030, 0, .020), (-.062, -.006, .046), (-.082, -.010, .072)], 'fist': [(-.030, -.008, .024), (-.046, -.036, .052), (-.016, -.052, .066)], 'point': [(-.030, -.008, .024), (-.046, -.036, .052), (-.016, -.052, .066)], 'grip': [(-.030, -.006, .022), (-.050, -.036, .044), (-.026, -.060, .060)]}.get(pose, [(-.030, -.004, .020), (-.054, -.018, .046), (-.058, -.028, .074)]); c.path(T, [.017, .0148, .0125], .010)
    o = c.bake(sk, 'hand', parent, 3, {'flush': lambda V: .30*np.clip((V[:, 2]-.06)/.05, 0, 1)}); o.matrix_local = Matrix.Translation(Vector(wrist))@B.to_4x4()@Matrix.Scale(sc, 4); return o
def ik(a, b, l1, l2, bnd):
    a = Vector(a); b = Vector(b); d = b-a; L = min(d.length, (l1+l2)*.998); d.normalize(); b = a+d*L; x = (l1*l1-l2*l2+L*L)/(2*L); h = math.sqrt(max(0, l1*l1-x*x)); n = Vector(bnd); n = (n-d*n.dot(d)).normalized(); return a, a+d*x+n*h, b
def boots(g, m, sole, feet, r=.050):
    for x, y, yaw in feet:
        c = Clay((-.12, -.22, -.01), (.12, .14, .30), .0052); c.d = c.f_cap((0, .02, .27), (0, .015, .07), r*1.18, r*1.0); c.ell((0, -.055, .045), (.056, .110, .050), .035); c.ell((0, -.110, .042), (.053, .055, .042), .03); c.path([(math.cos(a)*r*1.12, .02+math.sin(a)*r*1.12, .268) for a in np.linspace(0, 6.283, 13)], [.012]*13, .012); c.keep(c.P[..., 2]*-1+.012 if False else .010-c.P[..., 2], .006)
        o = c.bake(m, 'boot', g, 3, warp=lambda V: V+np.stack([0*V[:, 0], 0*V[:, 0], 0*V[:, 0]], 1)+folds(V, .0032, 3, (20, 20, 55))[:, None]*np.stack([V[:, 0], V[:, 1], 0*V[:, 0]], 1)*12*np.exp(-((V[:, 2:3]-.11)/.05)**2)); s = Clay((-.10, -.20, -.02), (.10, .10, .05), .005); s.d = s.f_box((0, -.055, .006), (.062, .122, .012), .010); s.d = np.maximum(s.d, s.f_ell((0, -.055, 0), (.066, .122, .2))); so = s.bake(sole, 'sole', g); 
        for q in (o, so): q.location = (x, y, 0); q.rotation_euler = (0, 0, R(yaw))
class Captain:
    def __init__(s, mood='flat', **k):
        g = s.g = empty('captain'); navy = cloth('navy', '#1b2c52'); lin = cloth('linen', '#e6ddc8', twill=False, sheen=.2); gold = metal('gold', '#e0a02c', .22, .35); lea = pbr('leather', 'brown_leather', .35, '#5a3a2a', uv=False, rough=.8); dk = cloth('trouser', '#23202a'); s.sk = '#eab08c'; sk = skin('skin_'+s.sk, s.sk, '#b8392a')
        hl = k.get('hl', (-.34, -.10, .56)); hr = k.get('hr', (.34, -.10, .56)); feet = ((-.105, 0, -12), (.105, 0, 12)); boots(g, lea, plain('sole', '#1d1512', .7), feet)
        c = Clay((-.26, -.2, .14), (.26, .22, .62), .0065); c.d = c.f_cap((-.075, .01, .56), (-.103, .02, .20), .078, .068); c.cap((.075, .01, .56), (.103, .02, .20), .078, .068, .01); c.bake(dk, 'trousers', g, 3, warp=lambda V: V+folds(V, .008, 5)[:, None]*np.stack([np.sign(V[:, 0])*.5, -np.ones(len(V)), 0*V[:, 0]], 1))
        # shirt + waistcoat under an open greatcoat
        c = Clay((-.30, -.27, .44), (.30, .26, 1.02), .0065); c.d = c.f_ell((0, 0, .70), (.195, .165, .245)); c.cap((0, .01, .86), (0, .01, .96), .115, .095, .04); body = c.d.copy(); c.bake(cloth('waist', '#7a1f22'), 'waistcoat', g, 3)
        for z in (.60, .675, .75, .825): lathe([(.0, .0), (.013, .001), (.016, .005), (.013, .010), (.004, .008)], gold, 18, g, (0, -.172*math.sqrt(max(.05, 1-((z-.70)/.255)**2))-.006, z)).rotation_euler = (R(90), 0, 0)
        c = Clay((-.62, -.42, .24), (.62, .36, 1.06), .0070); P = c.P; c.d = c.f_ell((0, .005, .72), (.232, .197, .275)); sk1 = c.f_cap((0, .02, .66), (0, .035, .30), .205, .285); sk1 = np.maximum(sk1, .285-P[..., 2]); c.add(sk1, .05); c.cap((-.150, .01, .885), (.150, .01, .885), .070, .070, .05)
        inner = np.minimum(c.f_ell((0, .005, .72), (.214, .180, .30)), c.f_cap((0, .02, .66), (0, .035, .26), .187, .268)); fr = c.front(); c.d = np.maximum(c.d, -inner); op = .050+.10*np.clip((.86-P[..., 2])/.6, 0, 1)**1.5+.05*np.clip((P[..., 2]-.80)/.12, 0, 1); c.d = np.maximum(c.d, -np.maximum(np.abs(P[..., 0])-op, P[..., 1]+.02)); c.d = np.maximum(c.d, -np.maximum(np.abs(P[..., 0])-.004, np.maximum(-P[..., 1], P[..., 2]-.50)))
        s.arms = []
        for x, h in ((-1, hl), (1, hr)):
            a, e, w = ik((x*.200, .01, .875), h, .215, .205, (x*.9, .55, -.35)); s.arms.append((a, e, w, x)); c.path([a, e, w], [.072, .062, .062], .030); d = (w-e).normalized(); c.add(c.f_cap(w-d*.062, w-d*.004, .073, .076), .006); hole = c.f_cap(w-d*.02, w+d*.08, .050, .054); c.d = np.maximum(c.d, -hole)
        def warp(V):
            am = np.clip((np.abs(V[:, 0])-.17)/.08, 0, 1); sk_ = np.clip((.60-V[:, 2])/.25, 0, 1); f = folds(V, .009, 2, (8, 8, 26))*am+folds(V, .005, 7, (10, 10, 12))*(1-am); N = np.stack([V[:, 0], V[:, 1], 0*V[:, 0]], 1); N /= np.linalg.norm(N, axis=1)[:, None]+1e-6; a = np.arctan2(V[:, 0], V[:, 1]); return V+N*(f+.013*np.sin(a*7+.6)*sk_)[:, None]
        c.bake(navy, 'coat', g, 3, warp=warp)
        for x in (-1, 1):                                                      # lapels, collar, gold edge, epaulettes, buttons
            lap = cloth('lapel', '#243c70'); z0 = .655; drape(fr, [(x*.060, z0), (x*.052, .74), (x*.060, .82), (x*.085, .90), (x*.095, .935)], [(x*.064, z0), (x*.112, .74), (x*.158, .815), (x*.128, .832), (x*.150, .895)], lap, .010, .011, g)
            drape(fr, [(x*.085, .895), (x*.090, .930), (x*.085, .965)], [(x*.150, .872), (x*.178, .915), (x*.150, .955)], lap, .016, .012, g, 20)
            tube([(x*(.050+.075*max(0, (.66-z)/.4)**1.2), float(fr(x*(.050+.075*max(0, (.66-z)/.4)**1.2), z)[0])-.004, z) for z in np.linspace(.32, .655, 26)], .0048, gold, 8, g)
            for i, z in enumerate((.42, .50, .58, .66)): lathe([(.0, .0), (.017, .001), (.021, .006), (.017, .012), (.006, .010)], gold, 20, g, (x*(.150-.018*i), -.262+.022*i+.012*(i == 3), z)).rotation_euler = (R(90), 0, R(x*20))
            q = Clay((-.13, -.12, -.05), (.13, .12, .07), .005); q.d = q.f_box((0, 0, 0), (.080, .052, .016), .014); q.add(q.f_ell((x*.062, 0, .002), (.050, .066, .022)), .008); e = q.bake(gold, 'epaulette', g, 3); e.location = (x*.198, .008, .955); e.rotation_euler = (0, R(x*22), 0)
            for i in range(23): a = R(-110+220*i/22); p = Vector((x*(.226+.046*math.cos(a)), .008+.062*math.sin(a), .936)); tube([p, p+Vector((x*.012*math.cos(a), .008*math.sin(a), -.030)), p+Vector((x*.012*math.cos(a), .008*math.sin(a), -.052))], .0040, gold, 6, g)
        for a, e, w, x in s.arms:                                              # cuff braid + hands
            d = (w-e).normalized(); u = d.orthogonal().normalized(); v = d.cross(u)
            for o_, r_ in ((-.018, .0785), (-.034, .0775)): tube([w+d*o_+(u*math.cos(t)+v*math.sin(t))*r_ for t in np.linspace(0, 6.2832, 33)], .0042, gold, 6, g)
            hand(g, w+d*.004, d+Vector((0, -.10, -.05)), k.get('up', (x*.8, -.5, .3)), x, k.get('pl' if x < 0 else 'pr', 'relax'), sk, 1.12)
        q = Clay((-.17, -.24, .84), (.17, .17, 1.06), .005); ring = [(math.cos(t)*.108, math.sin(t)*.100-.004, .945+.016*math.sin(t)) for t in np.linspace(0, 6.283, 25)]; q.path(ring, [.026]*25, .012); q.ell((0, -.128, .915), (.045, .028, .032), .02); q.path([(0, -.140, .90), (-.018, -.176, .845), (-.022, -.182, .79)], [.020, .030, .020], .015); q.bake(lin, 'cravat', g, 3, warp=lambda V: V+folds(V, .005, 4, (30, 30, 40))[:, None]*np.array([0, -1, 0]))
        H = s.H = Head(g, skin=s.sk, w=1.05, jaw=1.06, nose=1.08, hair='#a9a6a4', beard='full', beardcol='#b9b5b0', browcol='#77716c', brow=1.35, iris='#3f6f9a', mood=mood, seed=4, **{q: v for q, v in k.items() if q in ('look', 'lids', 'lidtilt', 'browtilt', 'browup', 'browarch')}); H.g.location = (0, -.005, .955); H.g.scale = (.98,)*3; H.g.rotation_euler = [R(q) for q in k.get('head', (0, 0, 0))]; s.cap(H, gold)
    def cap(s, H, gold):
        g = empty('cap', (0, .004, .485), H.g); g.rotation_euler = (R(-7), R(2), 0); w = 1.05; navy = cloth('capband', '#14203c'); wh = cloth('captop', '#ece5d6', twill=False, sheen=.3)
        def ringlathe(prof, m, front=0): o = lathe(prof, m, 96, g, sc=(w, .955)); [setattr(v.co, 'z', v.co.z+front*max(0, -v.co.y/.3)*max(0, (v.co.z-.05)/.12)) for v in o.data.vertices]; o.modifiers.new('s', 'SUBSURF').render_levels = 1; return o
        ringlathe([(.262, -.010), (.274, -.006), (.276, .0), (.277, .068), (.274, .074), (.262, .076)], navy); c = Clay((-.40, -.40, .04), (.40, .40, .30), .0068); c.d = c.f_ell((0, 0, .135), (.352, .325, .066)); c.ell((0, -.06, .165), (.24, .20, .050), .06); c.add(np.maximum(c.f_ell((0, 0, .07), (.285, .265, .12)), .062-c.P[..., 2]), .04); c.d = np.maximum(c.d, .058-c.P[..., 2]); c.bake(wh, 'crown', g, 3, warp=lambda V: V+np.stack([V[:, 0]*0, V[:, 1]*0, .045*np.clip(-V[:, 1]/.3, 0, 1)*np.clip((V[:, 2]-.07)/.08, 0, 1)+folds(V, .005, 9, (9, 9, 6))], 1)); tube([(math.cos(a)*.347*1.0, math.sin(a)*.320, .137+.030*max(0, -math.sin(a))) for a in np.linspace(0, 6.2832, 80)], .0055, navy, 8, g)
        V = []; F = []; n, q = 41, 9                                          # patent visor
        for j in range(q):
            for i in range(n): u = R(197+146*i/(n-1)); sn = math.sin(math.pi*i/(n-1))**.55; e = j/(q-1); V.append((.272*w*math.cos(u)*(1+.07*sn*e), .262*math.sin(u)-.125*sn*e, .004-.055*sn*e**1.4))
        F = [(j*n+i, j*n+i+1, j*n+n+i+1, j*n+n+i) for j in range(q-1) for i in range(n-1)]; v = mesh('visor', V, F, plain('patent', '#0c0a0d', .18, 1.), smooth=True, parent=g); m = v.modifiers.new('t', 'SOLIDIFY'); m.thickness = .011; m.offset = 0; b = v.modifiers.new('b', 'BEVEL'); b.width = .004; b.segments = 2; v.modifiers.new('s', 'SUBSURF').render_levels = 1
        for k in (0, 1):                                                       # twisted gold cord
            tube([((.282+.006*math.cos(i*.55+k*math.pi))*w*math.cos(R(u)), (.271+.006*math.cos(i*.55+k*math.pi))*math.sin(R(u)), .020+.0065*math.sin(i*.55+k*math.pi)) for i, u in enumerate(np.linspace(196, 344, 170))], .0062, gold, 6, g)
        e = empty('badge', (0, -.300, .098), g); e.rotation_euler = (R(16), 0, 0)   # anchor badge in a rope wreath
        tube([(0, 0, .040), (0, 0, -.036)], .0065, gold, 10, e); tube([(-.022, 0, .022), (.022, 0, .022)], .005, gold, 10, e); tube([(.012*math.cos(a), 0, .050+.012*math.sin(a)) for a in np.linspace(0, 6.2832, 20)], .0038, gold, 8, e); tube(bend([(-.036, 0, -.006), (-.026, 0, -.032), (0, 0, -.042), (.026, 0, -.032), (.036, 0, -.006)], 16), [.003]+[.0068]*14+[.003], gold, 8, e)
        for k in (0, 1): tube([((.060+.004*math.cos(i*.8+k*math.pi))*math.cos(a), .004*math.sin(i*.8+k*math.pi), .004+(.060+.004*math.cos(i*.8+k*math.pi))*math.sin(a)) for i, a in enumerate(np.linspace(0, 6.2832, 120))], .0042, gold, 6, e)

class Cook:
    """Round, rosy, guilty: striped shirt with rolled sleeves, stained apron, tall hat, waxed moustache."""
    def __init__(s, mood='worry', **k):
        g = s.g = empty('cook'); s.sk = '#f0b48e'; sk = skin('skin_'+s.sk, s.sk, '#c23a2c'); wh = cloth('cookwhite', '#ebe4d4', twill=False, sheen=.3); red = cloth('kerchief', '#a8201f'); apr = s.apron_mat(k.get('spot', True)); st = s.stripes(); lea = pbr('leather2', 'brown_leather', .35, '#6b4a34', uv=False, rough=.9)
        boots(g, lea, plain('sole', '#1d1512', .7), ((-.13, 0, -16), (.13, 0, 16)), .054)
        c = Clay((-.30, -.24, .14), (.30, .26, .56), .0065); c.d = c.f_cap((-.095, .01, .50), (-.128, .02, .20), .095, .078); c.cap((.095, .01, .50), (.128, .02, .20), .095, .078, .01); c.bake(cloth('cooktr', '#4a4038'), 'trousers', g, 3, warp=lambda V: V+folds(V, .009, 5)[:, None]*np.stack([np.sign(V[:, 0])*.5, -np.ones(len(V)), 0*V[:, 0]], 1))
        hl = k.get('hl', (-.36, -.18, .60)); hr = k.get('hr', (.36, -.18, .60)); c = Clay((-.66, -.44, .34), (.66, .36, 1.04), .0070); c.d = c.f_ell((0, -.02, .635), (.292, .268, .245)); c.ell((0, 0, .82), (.215, .180, .170), .08); c.cap((-.150, .01, .875), (.150, .01, .875), .070, .070, .05); fr0 = c.front(); s.arms = []
        for x, h in ((-1, hl), (1, hr)):
            a, e, w = ik((x*.205, .01, .865), h, .205, .205, (x*.9, .5, -.35)); s.arms.append((a, e, w, x)); d = (w-e).normalized(); c.path([a, e, e+d*.045], [.075, .068, .066], .035); c.add(c.f_cap(e+d*.030, e+d*.075, .073, .075), .010)
        fr = c.front(); c.bake(st, 'shirt', g, 3, warp=lambda V: V+(folds(V, .0065, 2, (8, 8, 20))*np.clip((np.abs(V[:, 0])-.15)/.08, .25, 1))[:, None]*np.stack([V[:, 0], V[:, 1], 0*V[:, 0]], 1)/(np.linalg.norm(V[:, :2], axis=1)[:, None]+1e-6))
        for a, e, w, x in s.arms:
            d = (w-e).normalized(); q = Clay(tuple(min(e[i], w[i])-.09 for i in range(3)), tuple(max(e[i], w[i])+.09 for i in range(3)), .005); q.d = q.f_cap(e+d*.03, w, .058, .040); q.bake(sk, 'forearm', g, 3); P, N = scatter(*q.verts(1), lambda V: np.ones(len(V)), 260, np.random.default_rng(3)); strands('armhair', P, N, lambda P: np.tile(tuple(d), (len(P), 1)), lambda P: np.full(len(P), .016), hairmat('hair_#4a2616', '#4a2616'), g, k=4, rad=.0007, clump=0, lift=.4)
            hand(g, w, d+Vector((0, -.05, 0)), k.get('up', (x*.6, -.5, .6)), x, k.get('pl' if x < 0 else 'pr', 'relax'), sk, 1.18)
        # apron: bib + skirt hung from the belly, strings, pocket
        q = Clay((-.40, -.44, .20), (.40, .36, 1.0), .0068); P = q.P; q.d = q.f_ell((0, -.02, .635), (.309, .286, .262)); q.cap((0, -.015, .56), (0, -.03, .27), .272, .292, .05); q.ell((0, 0, .80), (.232, .200, .16), .08); inner = np.minimum(np.minimum(q.f_ell((0, -.02, .635), (.298, .274, .251)), q.f_cap((0, -.015, .56), (0, -.03, .24), .261, .282)), q.f_ell((0, 0, .80), (.221, .189, .155))); fa = q.front(); q.d = np.maximum(q.d, -inner)
        wd = np.where(P[..., 2] > .70, .125+.30*np.clip((.74-P[..., 2])/.04, 0, 1), .425); q.d = np.maximum(np.maximum(q.d, np.maximum(np.abs(P[..., 0])-wd, P[..., 1]-np.where(P[..., 2] > .70, 0, .04))), np.maximum(P[..., 2]-.872, .265-P[..., 2]))
        q.bake(apr, 'apron', g, 3, warp=lambda V: V+(folds(V, .006, 8, (7, 7, 5))+.014*np.sin(np.arctan2(V[:, 0], -V[:, 1])*9)*np.clip((.56-V[:, 2])/.25, 0, 1))[:, None]*np.stack([V[:, 0], V[:, 1], 0*V[:, 0]], 1)/(np.linalg.norm(V[:, :2], axis=1)[:, None]+1e-6))
        tube([(.318*math.cos(t), -.016+.292*math.sin(t), .655+.004*math.sin(5*t)) for t in np.linspace(0, 6.2832, 70)], .010, apr, 10, g)
        for x in (-1, 1): tube([(x*.112, float(fa(x*.112, .862)[0])-.004, .862), (x*.128, -.155, .915), (x*.118, -.085, .955), (x*.07, .06, .965)], .011, apr, 10, g)
        drape(fa, [(-.10, .44), (.10, .44)], [(-.10, .555), (.10, .555)], apr, .010, .007, g, 24, puff=.012); drape(fa, [(-.104, .548), (.104, .548)], [(-.104, .570), (.104, .570)], apr, .016, .008, g, 24, 3, puff=.003)
        q = Clay((-.20, -.34, .76), (.20, .19, 1.04), .005); q.path([(math.cos(t)*.128, math.sin(t)*.118-.006, .925+.020*math.sin(t)) for t in np.linspace(0, 6.283, 25)], [.030]*25, .012); q.ell((0, -.182, .890), (.034, .032, .030), .012); q.path([(-.004, -.165, .885), (-.046, -.226, .846), (-.075, -.246, .806)], [.018, .030, .012], .010); q.path([(.004, -.165, .885), (.042, -.228, .846), (.058, -.250, .800)], [.018, .030, .012], .010); q.bake(red, 'kerchief', g, 3, warp=lambda V: V+folds(V, .006, 4, (26, 26, 40))[:, None]*np.array([0, -1, 0]))
        H = s.H = Head(g, skin=s.sk, w=1.13, jaw=1.20, h=.96, nose=1.28, hair='#4a2616', beard='handle', beardcol='#4a2616', browcol='#3c1f12', brow=1.25, iris='#4c3a18', mood=mood, seed=9, blush=1.35, hairlen=.045, curl=.012, **{'lids': (44, -40), **{q: v for q, v in k.items() if q in ('look', 'lids', 'lidtilt', 'browtilt', 'browup', 'browarch')}}); H.g.location = (0, -.012, .935); H.g.rotation_euler = [R(q) for q in k.get('head', (0, 0, 0))]; s.hat(H, wh)
    def hat(s, H, wh):
        g = empty('toque', (0, .012, .455), H.g); g.rotation_euler = (R(-8), R(7), 0); b = lathe([(.270, -.012), (.283, -.006), (.286, .0), (.290, .098), (.286, .104), (.272, .106)], wh, 96, g, sc=(1.10, .97)); b.modifiers.new('s', 'SUBSURF').render_levels = 1
        c = Clay((-.46, -.44, .06), (.46, .44, .46), .0070); c.d = np.maximum(c.f_ell((0, 0, .09), (.300, .268, .12)), .075-c.P[..., 2]); rng = np.random.default_rng(5); c.ell((.02, 0, .24), (.30, .27, .125), .06)
        for i in range(9): a = i*6.283/9+.2; c.ell((.02+math.cos(a)*.235, math.sin(a)*.205, .235+.03*rng.random()), (.115, .108, .105), .035)
        c.ell((.06, .02, .33), (.17, .16, .07), .05); c.bake(wh, 'puff', g, 3, warp=lambda V: V+(.011*np.sin(np.arctan2(V[:, 1], V[:, 0])*22+2*np.sin(V[:, 2]*20))*np.exp(-((V[:, 2]-.10)/.075)**2))[:, None]*np.stack([V[:, 0], V[:, 1], 0*V[:, 0]], 1)/(np.linalg.norm(V[:, :2], axis=1)[:, None]+1e-6)+folds(V, .007, 3, (9, 9, 9))[:, None]*np.array([0, 0, 1]))
    def stripes(s):
        m = cloth('stripes', '#e7dfcd', twill=False, sheen=.3)
        if m.get('st'): return m
        m['st'] = 1; t = NT(m.node_tree); b = m.node_tree.nodes['Principled BSDF'] if 'Principled BSDF' in m.node_tree.nodes else [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; old = b.inputs['Base Color'].links[0].from_socket; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], t.node('ShaderNodeTexCoord').outputs['Object']); w = t.math('SINE', t.math('MULTIPLY', sp.outputs[2], 118)); t.set(b.inputs['Base Color'], t.mix(t.ramp(t.math('ADD', t.math('MULTIPLY', w, .5), .5), [(.60, (0,)*3), (.66, (1,)*3)]), old, hx('#28406e'))); return m
    def apron_mat(s, spot):
        n = 'apron' + ('_spot' if spot else ''); m = cloth(n, '#e2d8c2', twill=False, sheen=.25)
        if m.get('st'): return m
        m['st'] = 1; t = NT(m.node_tree); b = [q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'][0]; old = b.inputs['Base Color'].links[0].from_socket; v = t.node('ShaderNodeTexCoord').outputs['Object']; c = t.mix(t.ramp(t.noise(v, 7, 5, .8), [(.52, (0,)*3), (.72, (.5,)*3)]), old, hx('#9a6a34')); sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], v); nz = t.noise(v, 30, 4, .5)
        if spot:
            for x, z, r in ((.115, .660, .034), (.150, .610, .014), (.088, .612, .009)): dx = t.math('SUBTRACT', sp.outputs[0], x); dz = t.math('SUBTRACT', sp.outputs[2], z); d = t.math('ADD', t.math('SQRT', t.math('ADD', t.math('MULTIPLY', dx, dx), t.math('MULTIPLY', dz, dz))), t.math('MULTIPLY', t.math('SUBTRACT', nz, .5), r*.9)); c = t.mix(t.math('LESS_THAN', d, r), c, hx('#0b0a0c'))
        t.set(b.inputs['Base Color'], c); return m

# ------------------------------------------------------------------ acting
def rotto(a, b): return Vector(a).rotation_difference(Vector(b)).to_matrix().to_4x4()
class Actor:
    """Makes a sculpted character move: two-bone arms with skinned sleeves, gaze, blinks, a second face."""
    def __init__(s, c, mood2=None, **hk):
        bpy.context.view_layer.update(); s.c = c; s.arms = c.arms; g = c.g; s.g = g; own = [o for o in g.children if o.type == 'MESH' and o.name.split('.')[0] in ('coat', 'shirt', 'forearm', 'tube')]; s.sk = []; s.hands = sorted([o for o in g.children if o.name.startswith('hand')], key=lambda o: o.matrix_local.translation.x); s.rest = [o.matrix_local.copy() for o in s.hands]
        for o in own:
            V = np.zeros(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); wt = []
            for a, e, w, x in s.arms:
                a, e, w = (np.array(q) for q in (a, e, w))
                def seg(p, q, ext=0): d = q-p; L = np.linalg.norm(d); d = d/L; k = (V-p)@d; return k/L, np.linalg.norm(V-p-np.clip(k, 0, L+ext)[:, None]*d, axis=1), k
                ku, du, _ = seg(a, e); kf, df, lf = seg(e, w, .06); st = lambda q: np.clip(q, 0, 1)**2*(3-2*np.clip(q, 0, 1)); near = st((.125-np.minimum(du, df))/.030); side = st((np.abs(V[:, 0])-.17)/.05)*(np.sign(V[:, 0]) == x) if o.name.split('.')[0] in ('coat', 'shirt') else (np.sign(V[:, 0]) == x)*1.
                W = near*side*np.maximum(st((ku-.02)/.45), st((lf+.02)/.05)); wt.append((W.astype(np.float32), st((lf+.03)/.06).astype(np.float32)))
            if max(q[0].max() for q in wt) > .05: s.sk.append((o, V, wt))
        s.H = c.H; s.A = [o for o in s.H.g.children if not o.name.startswith('cap') and not o.name.startswith('toque')]; s.H2 = None
        if mood2:
            k = dict(s.H.k); k.update(mood=mood2, **hk); s.H2 = Head(s.H.g, **k); s.B = list(s.H2.g.children); s.shock(False)
        s.last = None
    def shock(s, on):
        for o in s.A: o.hide_render = on
        for o in (s.B if s.H2 else ()):
            o.hide_render = not on
            for q in o.children: q.hide_render = not on
        for o in s.A:
            for q in o.children: q.hide_render = on
    def reach(s, hl=None, hr=None, wl=(0, 0, 0), wr=(0, 0, 0)):
        """Hand targets in character space; w* add wrist rotation in degrees."""
        if (hl, hr, wl, wr) == s.last: return
        s.last = (hl, hr, wl, wr); TT = []
        for i, ((a, e, w, x), h, wr_) in enumerate(zip(s.arms, (hl, hr), (wl, wr))):
            l1 = (e-a).length; l2 = (w-e).length; _, e2, w2 = ik(a, h or w, l1, l2, (x*.9, .55, -.35)); U = Matrix.Translation(a)@rotto(e-a, e2-a)@Matrix.Translation(-a); F = Matrix.Translation(e2)@rotto(w-e, w2-e2)@Matrix.Translation(-e); TT.append((np.array(U, np.float32), np.array(F, np.float32)))
            r = s.rest[i]; s.hands[i].matrix_local = F@Matrix.Translation(r.translation)@Matrix.Rotation(R(wr_[2]), 4, 'Z')@Matrix.Rotation(R(wr_[0]), 4, 'X')@Matrix.Rotation(R(wr_[1]), 4, 'Y')@Matrix.Translation(-r.translation)@r
        for o, V, wt in s.sk:
            P = V.copy()
            for (W, k), (U, F) in zip(wt, TT):
                A = V@U[:3, :3].T+U[:3, 3]; B = V@F[:3, :3].T+F[:3, 3]; P += W[:, None]*((A*(1-k[:, None])+B*k[:, None])-V)
            o.data.vertices.foreach_set('co', P.ravel()); o.data.update()
    def look(s, x, z, blink=0., wide=0.):
        for H in [q for q in (s.H, s.H2) if q]:
            for o in H.eye: o.rotation_euler = (R(z), 0, R(x))
            up, dn = H.k.get('lids', (28, -34))
            for i, l in enumerate(H.lid): u = i % 2 == 0; l.rotation_euler = (R((blink*(up+4)-wide*10+min(0, -z)*-.35) if u else -blink*(-dn-8)*.55), l.rotation_euler[1], 0)
def blinkat(t, times): return max([max(0, 1-abs(t-q)/.085) for q in times]+[0])**.7
def knife(parent):
    g = empty('knife', parent=parent); c = Clay((-.03, -.03, -.02), (.03, .03, .26), .0028); c.d = np.maximum(c.f_box((0, 0, .12), (.0035, .016, .11), .002), -(-(c.P[..., 1]*.9+(c.P[..., 2]-.236)*.5))); c.bake(metal('steel', '#c9ced6', .14, .25), 'blade', g, 2); lathe([(.0, -.085), (.012, -.083), (.015, -.05), (.0125, -.01), (.014, .012), (.0, .014)], wood_handle(), 20, g); lathe([(.0, .010), (.020, .010), (.020, .017), (.0, .017)], metal('brass', '#b9852f', .3, .6), 24, g, sc=(.7, 1.2)); return g
def wood_handle(): return pbr('w_handle', 'rough_wood', .3, '#6a3a22', uv=False, rough=.6)
