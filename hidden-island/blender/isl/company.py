"""The ship's company: well over a hundred sailors, each with a job, each moving on their own rhythm.
A look is modelled once by the same Person code as the main cast, baked to a few shared meshes, then posed with the same limbs. Positions are ship units (1 unit = BIG metres)."""
from .world import *
from lib.people import Person, _capsule
from lib.people import mat as _m
LOOKS = [
 dict(shape='round', hat='dixie', cloth='#f1ede2', trim='#274b8e', hair='#3a2418', hattilt=-9),
 dict(shape='long', hat='dixie', cloth='#f1ede2', trim='#22365f', scarf='#b3282d', hair='#8a4a22', beard='tash', beardcol='#6b3a1e', hattilt=7),
 dict(shape='square', hat='dixie', cloth='#2f5387', trim='#1b2d52', hair='#2a1a14', brow=1.3, width=1.08),
 dict(shape='slim', hat='dixie', cloth='#6f93bd', trim='#22365f', scarf='#e0b23c', hair='#d09a45', freckles=True),
 dict(shape='pear', hat='knit', hatcol='#a8352f', outfit='worker', cloth='#efe9da', trim='#22365f', hair='#4a2a1c', beard='full', beardcol='#4a2a1c', width=1.14, blush=False, brow=1.3),
 dict(shape='round', hat='knit', hatcol='#22365f', outfit='worker', cloth='#efe9da', trim='#a8352f', hair='#1f1716'),
 dict(shape='long', hat='knit', hatcol='#c98a2e', outfit='worker', cloth='#8fb0a4', trim='#2f4f4a', hair='#7a4524', beard='goatee', beardcol='#7a4524'),
 dict(shape='square', hat='knit', hatcol='#2f6b62', outfit='worker', cloth='#d9b04b', trim='#6a4326', hair='#1f1716', beard='handle', beardcol='#2a1c18', width=1.1),
 dict(shape='slim', hat='dixie', hatcol='#d9d3c2', cloth='#22365f', trim='#6f93bd', hair='#b5562a', glasses=True),
 dict(shape='pear', hat='dixie', cloth='#e6dcc4', trim='#a8352f', scarf='#22365f', hair='#5a3422', beard='tash', beardcol='#5a3422', width=1.1),
]
for _k in LOOKS: _k.setdefault('hairlow', .02)
_BAKED = {}; _LIMB = {}
def bake(obs, inv, name):
    """Merge objects into one mesh in the space of inv, plus one contour-shell mesh for the drawn outline."""
    out = []
    for shell_ in (0, 1):
        V = []; F = []; MI = []; ms = []; n = 0
        for o in obs:
            if o.type != 'MESH' or not len(o.data.polygons): continue
            md = [m for m in o.modifiers if m.type == 'SOLIDIFY' and m.name.startswith('ink')]
            if shell_ and not md: continue
            me = o.data; k = len(me.vertices); co = np.empty(k*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
            if shell_: nr = np.array([v.normal[:] for v in me.vertices]); co = co+nr*md[0].thickness
            M = np.array(inv@o.matrix_world); V.append(co@M[:3, :3].T+M[:3, 3]); flip = shell_ ^ (np.linalg.det(M[:3, :3]) < 0); mm = [ink_mat()] if shell_ else list(o.data.materials)
            for m in mm:
                if m not in ms: ms.append(m)
            for p in me.polygons: f = [v+n for v in p.vertices]; F.append(f[::-1] if flip else f); MI.append(ms.index(mm[0 if shell_ else min(p.material_index, len(mm)-1)]))
            n += k
        if not V: out.append(None); continue
        me = bpy.data.meshes.new(name+'_ink'*shell_); me.from_pydata(np.concatenate(V).tolist(), [], F)
        for m in ms: me.materials.append(m)
        me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(); out.append(me)
    return out
def _tree(o, stop=()):
    r = []
    for c in o.children:
        if c in stop: continue
        r += [c]+_tree(c, stop)
    return r
def look(i, expr):
    if (i, expr) in _BAKED: return _BAKED[i, expr]
    p = Person('tmpl', **LOOKS[i]); PERSONS.remove(p); (act(p, 0, [(0, expr)]) if expr in ('scream', 'terror') else p.expr(expr)); bpy.context.view_layer.update(); g = {}; my = p.k.get('mouthz', .095)
    if expr in ('scream', 'terror'):      # the open mouth is its own piece, so each sailor's cry swells and breaks
        mth = [o for o in p.face if abs(sum(v.co.x for v in o.data.vertices)/len(o.data.vertices)) < .012 and max(v.co.z for v in o.data.vertices) < my+.05]; mth = [o for o in mth if 'brow' not in o.data.materials[0].name and 'wire' not in o.data.materials[0].name]; g['mouth'] = bake(mth, Matrix.Translation((0, 0, -my))@p.head.matrix_world.inverted(), f'mouth{i}{expr}'); [bpy.data.objects.remove(o) for o in mth]; p.face = []
    g['torso'] = bake(_tree(p.torso, (p.head,)), p.torso.matrix_world.inverted(), f'torso{i}'); g['head'] = bake(_tree(p.head), p.head.matrix_world.inverted(), f'head{i}{expr}')
    if not _LIMB:
        for k in ('handl', 'footl'): _LIMB[k[:4]] = bake(_tree(p.limbs[k]), p.limbs[k].matrix_world.inverted(), k)
        q = mesh('seg', *_capsule(), _m('limb', '#17121c', .15, .55), smooth=True); _LIMB['seg'] = [q.data, None]; bpy.data.objects.remove(q)
    for o in [p.root]+_tree(p.root): bpy.data.objects.remove(o)
    _BAKED[i, expr] = g; return g
def put(ms, parent, rot='XYZ'):
    o = link(bpy.data.objects.new('mate', ms[0]), parent)
    if ms[1]:
        e = link(bpy.data.objects.new('inkshell', ms[1]), o); e.visible_shadow = e.visible_diffuse = e.visible_glossy = e.visible_transmission = e.visible_volume_scatter = False
    return o
class Mate(Person):
    """Same proportions, limbs and posing as the main cast, built from shared meshes."""
    def __init__(s, ship, i, expr='worry', size=1.):
        g = look(i, expr); s.k = LOOKS[i]; s.name = 'mate'; s.face = []; s.scale = size/BIG; s.root = empty('mate_root', parent=ship.root); s.root.scale = [s.scale]*3; s.torso = put(g['torso'], s.root); s.torso.location = (0, 0, .6); s.head = put(g['head'], s.torso); s.head.location = (0, 0, .545); s.limbs = {}; s.mouth = None
        if 'mouth' in g: s.mouth = put(g['mouth'], s.head); s.mouth.location = (0, 0, s.k.get('mouthz', .095))
        for k in ('al', 'ar', 'gl', 'gr'): s.limbs[k] = [put(_LIMB['seg'], s.root) for _ in (0, 1)]
        for k in ('hand', 'foot'):
            for n in 'lr': s.limbs[k+n] = put(_LIMB[k], s.root)
D = lambda x: S.deckz(x)
def hatch(x, y): return max(1-max(0, abs(x-3.9)-1.2)/.3, 1-max(0, abs(x+2.7)-.7)/.3, 0)*max(0, 1-max(0, abs(y)-.85)/.3)
G = lambda x, y: D(x)+.40*sm(min(1, hatch(x, y)), 0, 1)      # people cross the cargo hatches on top of the gratings, not through them
def osc(t, sd, r=1.): return math.sin(t*r*(1+.13*math.sin(sd*5))+sd*2.4)
# ---- jobs: each returns f(t, roll); hands and feet in body metres, placement in ship units
def haul(p, x, y, yaw, sd, beat=1.7):
    p.place((x, y, D(x)), yaw)
    def f(t, rl):
        u = (t/beat+.04*math.sin(sd*7)) % 1; k = sm(u, 0, .52)*(1-sm(u, .56, .44)); a = -.46+.20*k; h = .70-.03*k
        p.pose(hl=(-.05, a-.10, h), hr=(.06, a+.10, h-.01), bob=-.07-.07*k, lean=(12-30*k, -rl*.5, 3*osc(t, sd)), head=(-4+14*k, 0, 6*osc(t, sd, .9)), fl=(-.13, -.20, .055), fr=(.13, .20, .055))
    return f
def brace(p, x, y, yaw, sd):
    p.place((x, y, D(x)), yaw)
    def f(t, rl):
        b = osc(t, sd, 1.7); p.pose(hl=(-.27, -.33, .86), hr=(.27, -.33, .88), bob=-.05-.025*b, lean=(9+4*b, -rl*.7, 4*osc(t, sd, 1.1)), head=(-10+3*b, 0, 26*osc(t, sd+1, .8)), fl=(-.19, .10, .055), fr=(.19, -.05, .055))
    return f
def push(p, x, y, yaw, sd):
    p.place((x, y, D(x)), yaw)
    def f(t, rl):
        b = osc(t, sd, 2.3); p.pose(hl=(-.17, -.44-.03*b, .66), hr=(.17, -.44-.03*b, .66), bob=-.10-.02*b, lean=(24+5*b, -rl*.4, 0), head=(-18, 0, 12*osc(t, sd, .7)), fl=(-.12, -.12, .055), fr=(.12, .32, .055))
    return f
def signal(p, x, y, yaw, sd):
    p.place((x, y, D(x)), yaw)
    def f(t, rl):
        b = osc(t, sd, 2.0); c = osc(t, sd+2, 1.2); p.pose(hl=(-.40, -.12, .74+.05*b), hr=(.50+.05*b, -.24, 1.20+.10*c), bob=-.03-.015*b, lean=(5+3*b, -rl*.6, 10*c), head=(-5, 0, 16*c), fl=(-.16, -.05, .055), fr=(.16, .08, .055))
    return f
def stagger(p, x, y, yaw, sd):
    p.place((x, y, D(x)), yaw)
    def f(t, rl):
        b = osc(t, sd, 2.1); c = osc(t, sd+1, 1.5); p.pose(hl=(-.48, -.10+.08*c, .86+.12*b), hr=(.48, -.10-.08*c, .86-.12*b), bob=-.07-.02*c, lean=(5*c, -rl*.9+4*b, 5*c), head=(-3, 0, 18*c), fl=(-.22, .05, .055), fr=(.22, -.08, .055))
    return f
def watch(p, x, y, yaw, sd):
    p.place((x, y, D(x)), yaw)
    def f(t, rl):
        b = osc(t, sd, 1.4); c = osc(t, sd, .6); p.pose(hl=(-.27, -.06, .62), hr=(.27, -.05, .62), bob=-.012+.007*b, lean=(1.5*b, -rl*.5, 3*c), head=(-7+2*b, 0, 14*c))
    return f
def look_out(p, x, y, yaw, sd):   # one hand shading the eyes, the other pointing
    p.place((x, y, D(x)), yaw)
    def f(t, rl):
        b = osc(t, sd, 1.4); c = osc(t, sd, .8); p.pose(hl=(-.14, -.33, 1.44), hr=(.36, -.42, 1.02+.05*c), bob=-.015+.008*b, lean=(5+2*b, -rl*.5, 5*c), head=(-9, 0, 8*c), fl=(-.12, .06, .055), fr=(.12, -.06, .055))
    return f
def run_(p, x, y, yaw, sd, speed=2.1): return lambda t, rl: walk(p, t, (x, y), yaw, speed, .62, phase=sd*.37 % 1, ground=D)
def climb(p, mast, side, h0, sd, v=.42):
    """Up the ratlines on the outside of the shrouds; gripping hand and foot stay put while the body rises."""
    x, H = S.MASTS[mast]; B = Vector((x-.8, side*S.half(x-.8)*.98, S.rail(x-.8))); T = Vector((x-.1, side*.5, D(x)-.5+H*.54)); d = T-B; L = d.length; d /= L; tilt = math.degrees(math.atan2(math.hypot(d.x, d.y), d.z)); st = .40; off = Vector((0, side*.24, .02))
    p.scale_h = 0
    def f(t, rl):
        h = h0+v*t/BIG; P = B+d*min(h, L*.93)+off+Vector((.42*math.sin(sd*3.1), 0, 0)); p.root.location = P; p.root.rotation_euler = (R(tilt), 0, R(180 if side < 0 else 0)); u = (v*t/(2*st)+sd*.31) % 1; z = []
        for k in (0, .5): q = (u+k) % 1; z.append(st/2-st*q/.62 if q < .62 else -st/2+st*sm(q, .62, .38))
        p.pose(hl=(-.17, -.24, 1.06+z[0]), hr=(.17, -.24, 1.06+z[1]), fl=(-.11, -.20, .16+z[1]*.8), fr=(.11, -.20, .16+z[0]*.8), bob=-.02, lean=(2, 0, 3*osc(t, sd, 2)), head=(-14, 0, 14*osc(t, sd, .9)))
    return f
def yard(mast, k):
    x, H = S.MASTS[mast]; z0 = D(x)-.5; lev = [z0+3.5, z0+H*.50, z0+H*.76, z0+H*.95][k]; q = H/25.5; return x+.35, lev, [5.9, 5.0, 3.9, 2.7][k]*(.55+.45*q)
def reef(p, mast, k, y, sd):
    """Out on the yard, feet on the footrope, bent over the spar gathering canvas."""
    x, z, w = yard(mast, k); p.root.location = (x-.20, y, z+.1*(1-abs(y)/w)-.80*p.scale); p.root.rotation_euler = (0, 0, R(90))
    def f(t, rl):
        b = osc(t, sd, 1.9); c = osc(t, sd+1.3, 1.9); p.pose(hl=(-.20, -.47, .74+.07*b), hr=(.20, -.47, .74+.07*c), bob=.02, lean=(33+4*b, 0, 5*c), head=(-24, 0, 16*osc(t, sd, .7)), fl=(-.12, .10, .055), fr=(.12, .04, .055))
    return f
def aloft(p, mast, a, sd):   # lookout on the fighting top
    x, H = S.MASTS[mast]; p.root.location = (x-.1+.85*math.cos(R(a)), .85*math.sin(R(a)), D(x)-.5+H*.54+.24); p.root.rotation_euler = (0, 0, R(a+90))
    def f(t, rl):
        c = osc(t, sd, .9); p.pose(hl=(-.14, -.33, 1.44), hr=(.40, -.40, 1.05+.08*c), bob=-.02, lean=(6+2*c, -rl*.6, 6*c), head=(-6, 0, 10*c))
    return f
def scream(p, x, y, yaw, sd):   # hands clapped to the head, rocking, crying out
    p.place((x, y, D(x)), yaw)
    def f(t, rl):
        b = osc(t, sd, 5.2); c = osc(t, sd+1, 2.3); w = p.slip(t)*.35; p.root.location = (x, y+w, G(x, y+w)); p.pose(hl=(-.30, -.13, 1.40+.02*b), hr=(.30, -.13, 1.40-.02*b), bob=-.05-.03*abs(b), lean=(6+7*c, -rl*.8+3*b, 9*c), head=(-10+5*b, 4*c, 20*c), fl=(-.18, .04, .055+.05*max(0, b)), fr=(.18, -.04, .055+.05*max(0, -b)))
    return f
def flail(p, x, y, yaw, sd):   # both arms thrown up, waving at anyone who can help
    p.place((x, y, D(x)), yaw)
    def f(t, rl):
        b = osc(t, sd, 6.1); c = osc(t, sd+2, 1.9); w = p.slip(t)*.5; p.root.location = (x, y+w, G(x, y+w)); p.pose(hl=(-.36-.10*b, -.12, 1.42+.10*c), hr=(.36+.10*math.sin(t*6.1+sd), -.12, 1.42-.10*c), bob=-.05+.035*b, lean=(-4+5*c, -rl*.8+4*b, 14*c), head=(-12+4*b, 0, 24*c), fl=(-.17, -.06, .055+.06*max(0, b)), fr=(.17, .06, .055+.06*max(0, -b)))
    return f
def slide(p, x, y, yaw, sd):   # feet go from under them: carried across the deck by the heel, scrabbling for grip
    p.place((x, y, D(x)), yaw); lim = S.half(x)*.95-.75
    def f(t, rl):
        w = p.slip(t); v = (p.slip(t+.05)-p.slip(t-.05))*10; q = max(-lim, min(lim, y+w)); p.root.location = (x, q, G(x, q)); st = min(1, abs(v)*.55); a = t*8.5+sd; b = osc(t, sd, 4.6); p.pose(hl=(-.50, -.10+.10*b, .92+.30*math.sin(a*.7)*st+.06*b), hr=(.50, -.10-.10*b, .92-.30*math.sin(a*.7)*st-.06*b), bob=-.07-.06*st, lean=(-5-5*st, -rl*.55-9*v*.35, 6*b), head=(-6+4*b, 0, 14*b), fl=(-.21, .10*math.sin(a)*st, .055+.10*st*max(0, math.sin(a))), fr=(.21, -.10*math.sin(a)*st, .055+.10*st*max(0, -math.sin(a))))
    return f
def cower(p, x, y, yaw, sd):   # crouched low with the arms over the head
    p.place((x, y, D(x)), yaw)
    def f(t, rl):
        b = osc(t, sd, 7.5); c = osc(t, sd, 1.6); p.pose(hl=(-.17, -.20, 1.24+.01*b), hr=(.17, -.20, 1.25-.01*b), bob=-.27+.008*b, lean=(20+3*c, -rl*.6, 4*c), head=(-6+4*c, 0, 12*c+2*b), fl=(-.20, -.08, .055), fr=(.20, .08, .055))
    return f
def flee(p, x, y, yaw, sd, speed=2.7):   # running with the arms up, swerving with the roll
    g = walk
    def f(t, rl):
        a = t*9+sd; walk(p, t, (x, y), yaw, speed, .78, carry=((-.34, -.16+.08*math.sin(a), 1.30+.10*math.sin(a*.8)), (.34, -.16-.08*math.sin(a), 1.30-.10*math.sin(a*.8))), phase=sd*.37 % 1, ground=D); lim = S.half(p.root.location.x)*.95-.7 if p.root.location.x < 20 else .3; p.root.location.y = max(-lim, min(lim, p.root.location.y+.35*p.slip(t))); p.root.location.z = G(p.root.location.x, p.root.location.y)
    return f
class Company:
    """mood 'storm' (all hands fighting the ship), 'alert' (crowding rails to see the island) or 'calm' (working day)."""
    def __init__(s, ship, mood='storm', clear=(), seed=4, rig=True, keep=lambda x, y: True):
        s.ship = ship; s.J = []; s.M = []; s.r = random.Random(seed); s.clear = clear; s.keep = keep; s.n = 0; s.used = []; s.ropes = []; ex = dict(storm=('worry', 'shock', 'stern', 'worry', 'stern'), panic=('scream', 'terror', 'scream', 'terror', 'scream', 'shock'), alert=('shock', 'happy', 'cheer', 'worry'), calm=('calm', 'happy', 'smirk', 'calm'))[mood]; s.ex = ex; getattr(s, mood)()
        if rig: s.rig(mood)
    def add(s, job, *a, **k):
        if job not in (climb, reef, aloft):
            x, y = a[:2]
            if any(math.hypot(x-u, y-v) < w for u, v, w in s.clear) or not s.keep(x, y): return
            if hatch(x, y) > .1 and job not in (slide, flee, run_): return
            if job is not run_ and any(math.hypot(x-u, y-v) < .29 for u, v in s.used): return
            if job is not run_: s.used.append((x, y))
        i = s.n; p = s.mate = Mate(s.ship, (i*7+i//10*3) % len(LOOKS), s.ex[(i*3+i//7) % len(s.ex)], s.r.uniform(.94, 1.07)); lag = s.r.uniform(-.05, .22); amp = s.r.uniform(.6, 1.15)/BIG; p.slip = lambda t: s.ship.voy.slide(t-lag)*amp if getattr(s.ship, 'voy', None) else 0; s.M.append((p, i*1.37)); s.J.append(job(p, *a, i*1.37, **k)); s.n += 1
    TRIM = False      # True: the rope's tail ends at the last man who is really there
    def team(s, x0, x1, y, yaw, n, mast):
        k0 = s.n
        for i in range(n): x = x0+(x1-x0)*i/(n-1); s.add(haul, x, y+(.045 if i % 2 else -.045), yaw)
        if s.n-k0 < 2: return
        xs = [u[0] for u in s.used[-(s.n-k0):]] if s.TRIM else (x0, x1); a, b = min(xs)-(.35 if s.TRIM else .5), max(xs)+(.35 if s.TRIM else .5); h = .70*1/BIG; m = S.MASTS[mast][0]; fw = math.cos(R(yaw-90)); e = b if fw > 0 else a; g = a if fw > 0 else b
        tube([(g, y, D(g)+.06), (g+.25*fw, y, D(g)+h), (e, y, D(e)+h), (m, math.copysign(.5, y), D(m)+3.6)], .018, S.mats()['ropel'], 6, s.ship.root)
    def storm(s):
        for y, yaw, m, x0, x1 in ((1.45, 90, 2, 5.2, 8.6), (-1.45, 90, 2, 5.2, 8.6), (1.45, -90, 0, -7.0, -3.4), (-1.45, -90, 0, -7.0, -3.4), (2.05, 90, 1, -2.6, -.0+2.2), (-2.05, 90, 1, -2.6, 2.2)): s.team(x0, x1, y, yaw, 7, m)
        for x in (-5.6, 2.4, 6.2):
            for sy in (-1, 1): y = sy*(S.half(x)*.9-1.35-.85); [s.add(push, x+dx, y, 180 if sy > 0 else 0) for dx in (-.42, 0, .42)]
        for sy in (-1, 1):
            for x in np.arange(-7.4, 12.6, .82):
                if min(abs(x-g) for g in (-5.6, 2.4, 6.2)) > .75: s.add(brace, x, sy*(S.half(x)*.98-.62), 180 if sy > 0 else 0)
        for x, y, w in ((-2.0, 1.0, 90), (9.0, -1.05, -90), (1.4, 1.05, 90), (11.5, .4, -90), (3.5, -1.15, 90), (-4.4, .45, 90)): s.add(run_, x, y, w)
        for x, y, w in ((.9, .55, 60), (.7, -.7, 120), (6.2, .2, 70), (7.4, -.5, 110), (9.4, .5, 80), (-4.6, -.45, 90), (11.6, -.9, 100), (11.2, 1.7, 60), (-3.9, .6, 45), (8.8, 2.6, 90), (6.0, -.6, 95), (1.9, .1, 90)): s.add((signal, stagger)[int(x*10) % 2], x, y, w)
        for x in np.arange(-20, -9.2, 1.05): [s.add(brace, x, sy*(S.half(x)*.98-.62), 180 if sy > 0 else 0) for sy in (-1, 1)]
        for x, y, w in ((-11.7, .55, 90), (-11.7, -.55, 90), (-9.3, 1.6, 90), (-9.3, -1.6, 90), (-15.2, -1.2, 80), (-16.5, .7, 100), (-14.2, 2.0, 60)): s.add(signal, x, y, w)
        for x in np.arange(14.2, 18.6, .85): [s.add(brace, x, sy*(S.half(x)*.96-.55), 180-25*sy if sy > 0 else 25) for sy in (-1, 1)]
        for x, y, w in ((14.6, .9, 90), (14.8, -.8, 90), (16.4, .3, 90), (17.4, -.4, 90)): s.add(stagger, x, y, w)
    def panic(s):
        r = s.r; P = dict(scream=scream, flail=flail, slide=slide, cower=cower)
        for y, yaw, m, x0, x1 in ((1.45, 90, 2, 5.6, 8.4), (-1.45, 90, 1, -6.6, -3.6)): s.team(x0, x1, y, yaw, 6, m)      # discipline holds in places
        for sy in (-1, 1):
            for x in np.concatenate([np.arange(-20, -9.2, 1.25), np.arange(-7.4, 12.6, 1.05), np.arange(14.2, 18.6, 1.)]):
                if min(abs(x-g) for g in (-5.6, 2.4, 6.2)) > .75: s.add(brace, x, sy*(S.half(x)*.98-.72), (180 if sy > 0 else 0)+r.uniform(-20, 20))
        for x, y, w in ((-2.4, 1.0, 90), (10.5, -1.05, -90), (.4, 1.1, 90), (12.2, .5, -90), (3.2, -1.1, 90), (-5.2, .5, 90), (6.8, .9, -90), (-.6, -1.9, 90), (8.2, 2.1, -90), (11.4, -2.1, -90), (-9.6, 2.2, -90), (-18.4, -1.6, 90)): s.add(flee, x, y, w+r.uniform(-7, 7))
        for x0, x1, n in ((-7.6, 13., 230), (-20.2, -12.1, 60), (14.1, 18.2, 16)):
            for _ in range(n): x = r.uniform(x0, x1); k = r.choice(('scream', 'flail', 'flail', 'slide', 'slide', 'scream', 'cower')); s.add(P[k], x, r.uniform(-1, 1)*max(.2, S.half(x)*.9-1.2), 90+r.uniform(-75, 75) if r.random() < .7 else r.uniform(0, 360))
    def alert(s):
        for sy in (-1, 1):
            for x in np.arange(-20, 18.8, .74):
                g = min(abs(x-g) for g in (-5.6, 2.4, 6.2)) < .7 or 13.0 < x < 13.9 or -8.9 < x < -6.2
                if not g: s.add((look_out, brace, watch)[int(abs(x)*10+sy) % 3], x, sy*(S.half(x)*.98-.62), (180-60 if sy > 0 else 60))
        r = s.r
        for _ in range(60): x = r.uniform(-7, 18.4); s.add((look_out, signal, watch)[r.randrange(3)], x, r.uniform(-1, 1)*max(.2, S.half(x)*.9-1.5), 90+r.uniform(-25, 25))
        for _ in range(16): s.add((look_out, watch)[r.randrange(2)], r.uniform(-19, -9.6), r.uniform(-2.6, 2.6), 90+r.uniform(-25, 25))
    def calm(s):
        import isl.chores as C_; haul_ = watch
        for y, yaw, m, x0, x1 in ((1.45, 90, 2, 5.2, 8.6), (-1.45, -90, 0, -7.0, -3.4), (2.05, 90, 1, -2.6, 2.2)): s.team(x0, x1, y, yaw, 7, m)
        for x in (-5.6, 2.4, 6.2):
            for sy in (-1, 1): y = sy*(S.half(x)*.9-1.35-.85); [s.add(push, x+dx, y, 180 if sy > 0 else 0) for dx in (-.42, 0, .42)]
        for x, y, w in ((-2.0, 1.0, 90), (9.0, -1.05, -90), (3.5, -1.15, 90), (11.5, .4, -90)): s.add(run_, x, y, w, speed=1.15)
        r = s.r
        for _ in range(46): x = r.uniform(-19, 18); s.add((watch, signal, watch, look_out)[r.randrange(4)], x, r.uniform(-1, 1)*max(.2, S.half(x)*.9-.7), r.uniform(0, 360))
        for sy in (-1, 1):      # a full ship: the rails are lined, and there is a crowd on every deck
            for x in np.arange(-20, 18.8, .80):
                if min(abs(x-g) for g in (-5.6, 2.4, 6.2)) > .7 and not (13.0 < x < 13.9 or -8.9 < x < -7.0): s.add((watch, C_.scope, brace, C_.polish, look_out)[int(abs(x)*10+sy) % 5], x, sy*(S.half(x)*.98-.92), (180 if sy > 0 else 0)+r.uniform(-28, 28))
        for x0, x1, n in ((-7.4, 12.8, 190), (-20, -12.0, 60), (14.2, 18.4, 26)):
            for _ in range(n): x = r.uniform(x0, x1); s.add((watch, C_.mop, signal, C_.mop, watch, haul_)[r.randrange(6)], x, r.uniform(-1, 1)*max(.2, S.half(x)*.9-1.1), 90+r.uniform(-95, 95))
        for x, y, w in ((-6.6, 1.9, 90), (1.2, -1.9, -90), (7.4, 1.5, 90), (-3.4, -.3, -90)): s.add(C_.carry, x, y, w)
    NOMAST = ()      # masts that have nobody on them, or are not there any more
    def rig(s, mood):
        hs = (1.2, 4.6, 8.2) if mood in ('storm', 'panic') else (1.8, 4.8, 8.)
        for m in [m for m in range(3) if m not in s.NOMAST]:
            for sy in (-1, 1): [s.add(climb, m, sy, h+.7*m*(sy > 0), v=.42 if mood != 'calm' else .3) for h in hs if h < (8 if m == 0 else 12)]
            for a in (20, 160): s.add(aloft, m, a)
        for m, k, n in ((1, 1, 8), (2, 1, 8), (0, 1, 6), (1, 2, 6), (2, 2, 6)) if mood != 'calm' else ((1, 1, 8), (2, 1, 7), (0, 1, 5), (1, 2, 5)):
            if m in s.NOMAST: continue
            w = yard(m, k)[2]
            for i in range(n): y = w*.92*(2*(i+.5)/n-1); s.add(reef, m, k, y)
    def at(s, t):
        rl = s.ship.att[0]
        for f in s.J: f(t, rl)
        for p, sd in s.M:
            if p.mouth: k = max(0, math.sin(t*(2.6+.5*math.sin(sd*3))+sd*5))**.5; p.mouth.scale = (.80+.22*k, 1, .42+.62*k+.05*math.sin(t*31+sd))
class Loose:
    """Casks that have broken their lashings and roll from side to side with the ship."""
    def __init__(s, ship, spots=((-1.9, .3), (9.6, -.6), (1.2, 1.9), (11.8, .9), (-6.2, -.4))):
        M = S.mats(); s.sh = ship; s.L = []
        for i, (x, y) in enumerate(spots):
            g = empty('cask', (x, y, D(x)+.24), ship.root); g.scale = [.66]*3; b = lathe([(.02, -.42), (.27, -.42), (.34, -.2), (.36, 0), (.34, .2), (.27, .42), (.02, .42)], M['spar'], 18, g); b.rotation_euler = (0, R(90), 0); ink(b, .015)
            for z in (-.22, .22): q = lathe([(.352, z-.035), (.366, z), (.352, z+.035)], M['iron'], 18, g); q.rotation_euler = (0, R(90), 0)
            s.L.append((g, x, y, i))
    def at(s, t):
        for g, x, y, i in s.L: lim = S.half(x)*.93-.5; q = y+1.5*s.sh.voy.slide(t-.03*i); f = lim-.0; q = q if abs(q) < f else math.copysign(f-(abs(q)-f)*.25, q); g.location = (x, q, D(x)+.24); g.rotation_euler = (-q/.24, 0, .12*math.sin(q*1.3+i))
