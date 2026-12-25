"""Props, rooms and crew for The Golden Anchor."""
from .vessel import *
from .base import _new, _obj, _bump
IRON = lambda: metal('iron', '#3b3836', .5, .6)
BRASS = lambda: metal('brass', '#b9852f', .3, .6)
def GOLD():
    n = 'goldbar' in M; m = metal('goldbar', '#ffb21e', .20, .18)
    if not n: b = [q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'][0]; b.inputs['Emission Color'].default_value = hx('#ffa010'); b.inputs['Emission Strength'].default_value = .22
    return m
def dark(): return pbr('w_darkb2', 'rough_wood', .9, '#6b4129', uv=False, rough=.75)
def oak(): return pbr('w_oakb2', 'rough_wood', .9, '#a87048', uv=False)
def put(o, loc, yaw=0, s=1., rot=None): o.location = loc; o.rotation_euler = rot or (0, 0, R(yaw)); o.scale = (s,)*3; return o
def rbox(size, loc, m, bev=.01, rot=(0, 0, 0), parent=None): return box(size, loc, m, bev, rot, parent)
# ------------------------------------------------------------------ chest and gold
def bar(loc, rot=0, parent=None, tilt=0):
    V = [(sx*(.085-.014*(z > 0)), sy*(.036-.012*(z > 0)), z*.040) for z in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = mesh('bar', V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], GOLD(), parent=parent); b = o.modifiers.new('b', 'BEVEL'); b.width = .005; b.segments = 3; o.location = loc; o.rotation_euler = (R(tilt), 0, R(rot)); return o
def coin(loc, rot=(0, 0, 0), parent=None): o = lathe([(.0, -.0022), (.021, -.0022), (.023, 0), (.021, .0022), (.018, .0014), (.0, .0014)], GOLD(), 28, parent, loc); o.rotation_euler = rot; return o
class Chest:
    """Front faces -Y. lid(angle): 0 shut, 105 open. Origin on the floor."""
    def __init__(s, gold=True, coins=0):
        g = s.g = empty('chest'); m = wood('dark'); I = IRON(); W, D, H = .86, .54, .40
        for i in range(3): z = .075+i*.127; [plank(W, .124, .028, (0, sy*(D/2-.014), z), m, (R(90), 0, 0), g) for sy in (-1, 1)]; [plank(D-.05, .124, .028, (sx*(W/2-.014), 0, z), m, (R(90), 0, R(90)), g) for sx in (-1, 1)]
        for i in range(4): plank(W-.05, .125, .024, (0, -.19+.127*i, .030), m, parent=g)
        for x in (-.33, .33): rbox((.050, .010, H-.01), (x, -D/2-.004, .205), I, .003, parent=g); [sphere(.009, (x, -D/2-.010, z), I, 12, parent=g) for z in (.06, .16, .26, .36)]
        for sx in (-1, 1):
            for sy in (-1, 1): rbox((.05, .05, H+.004), (sx*(W/2-.020), sy*(D/2-.020), .205), I, .004, parent=g)
            tube([(sx*(W/2+.012), .07*math.cos(a), .24-.055*math.sin(a)) for a in np.linspace(0, math.pi, 14)], .010, I, 10, g)
        rbox((.13, .012, .13), (0, -D/2-.006, .315), BRASS(), .004, parent=g)
        L = s.L = empty('lid', (0, D/2-.01, H+.012), g); n = 7
        for i in range(n): a = R(12+156*(i+.5)/n); r = D/2-.012; plank(W, .118, .026, (0, -D/2+.01+r*math.cos(a), .150*math.sin(a)), m, (math.atan2(.150*math.cos(a), -r*math.sin(a)*1.0)+math.pi, 0, 0), L)
        for sx in (-1, 1): mesh('lidend', [(sx*(W/2-.012), .01-D/2, .0)]+[(sx*(W/2-.012), -D/2+.01+(D/2-.03)*math.cos(a), .140*math.sin(a)) for a in np.linspace(0, math.pi, 20)], [(0, i, i+1) for i in range(1, 20)], m, parent=L).modifiers.new('t', 'SOLIDIFY').thickness = .022
        for x in (-.33, 0, .33): tube([(x, -D/2+.01+(D/2+.004)*math.cos(a), .166*math.sin(a)) for a in np.linspace(.02, math.pi-.02, 24)], .009, I, 6, L)
        rbox((.055, .014, .15), (0, -D+.004, -.020), BRASS(), .004, parent=L); s.gold = empty('gold', parent=g); s.lock = empty('lock', (0, -D/2-.040, .285), g); s.padlock()
        if gold:
            r = random.Random(3)
            for z in range(5): [bar((-.28+.185*i+(z % 2)*.03, -.17+.085*j, .046+z*.043), r.uniform(-5, 5), s.gold) for i in range(4) for j in range(5)]
            for k in range(26): bar((r.uniform(-.27, .27), r.uniform(-.13, .13), .275+.075*r.random()*(1-(k % 3)*.2)), r.uniform(0, 180), s.gold, r.uniform(-22, 22))
            for k in range(70): x, y = r.uniform(-.33, .33), r.uniform(-.19, .19); coin((x, y, .335+.055*(1-(x/.36)**2)*(1-(y/.22)**2)+r.random()*.012), (r.uniform(-.6, .6), r.uniform(-.6, .6), 0), s.gold)
        for k in range(coins): coin((-.12+.17*k, -.03+.06*(k % 2), .046), (.05*k, 0, 0), g)
    def padlock(s):
        q = Clay((-.06, -.03, -.08), (.06, .03, .03), .0022); q.d = q.f_box((0, 0, -.025), (.042, .016, .036), .010); q.cut(q.f_cap((0, -.03, -.022), (0, -.004, -.022), .007), .002); q.cut(q.f_box((0, -.02, -.036), (.0030, .018, .012), .001), .002); q.bake(BRASS(), 'plock', s.lock, 2); s.shk = tube([(-.026, 0, .004)]+[(.026*-math.cos(a), 0, .030+.026*math.sin(a)) for a in np.linspace(0, math.pi, 16)]+[(.026, 0, .004)], .0062, metal('steel', '#c9ced6', .14, .25), 12, s.lock)
    def lid(s, a): s.L.rotation_euler = (R(-a), 0, 0)
def key(parent=None, s=1.):
    g = empty('key', parent=parent); g.scale = (s,)*3; b = metal('oldgold', '#c08a2c', .28, .7); tube([(0, 0, 0), (0, .12, 0)], .0055, b, 12, g); tube([(.024*math.cos(a), -.024+.024*math.sin(a), 0) for a in np.linspace(0, 6.2832, 30)], .0058, b, 10, g); [rbox((.022, w, .005), (.012, y, 0), b, .001, parent=g) for y, w in ((.112, .010), (.094, .014))]; [lathe([(.0, -.004), (.009, -.004), (.009, .004), (.0, .004)], b, 16, g, (0, y, 0)).__setattr__('rotation_euler', (R(90), 0, 0)) for y in (.012, .03)]; return g
# ------------------------------------------------------------------ cloth, kitchen
def bag(parent=None, col='#8a7550'):
    g = empty('bag', parent=parent); c = Clay((-.26, -.24, -.02), (.26, .24, .62), .0075); c.d = c.f_ell((0, 0, .19), (.19, .165, .19)); c.cap((0, 0, .30), (0, 0, .44), .10, .045, .08); c.cap((0, 0, .45), (.01, 0, .54), .040, .085, .03); c.d = np.maximum(c.d, .0-c.P[..., 2]); c.bake(cloth('sack'+col, col, 300, twill=False), 'sack', g, 3, warp=lambda V: V+folds(V, .012, 4, (9, 9, 7))[:, None]*np.stack([V[:, 0], V[:, 1], 0*V[:, 0]], 1)*6); rope([(.050*math.cos(a), .050*math.sin(a), .447+.004*a) for a in np.linspace(0, 18.8, 80)], .008, parent=g); return g
def bowl(loc=(0, 0, 0), soup=False, parent=None, s=1.):
    g = empty('bowl', loc, parent); g.scale = (s,)*3; w = pbr('w_bowl', 'rough_wood', .4, '#b9804c', uv=False, rough=.6); lathe([(.0, .0), (.045, .0), (.050, .010), (.085, .040), (.100, .075), (.096, .078), (.080, .046), (.045, .016), (.0, .014)], w, 48, g)
    if soup: lathe([(.0, .062), (.090, .062)], plain('soup', '#c9591a', .12, 1., sss=.3), 48, g); [sphere(.011, (.05*math.cos(i*2.1), .045*math.sin(i*2.1), .062), plain('veg%d' % (i % 2), ('#d98a1e', '#5f8a2a')[i % 2], .4), 12, (1, 1, .5), g) for i in range(7)]
    return g
def spoon(parent=None, gold=False, s=1.):
    g = empty('spoon', parent=parent); g.scale = (s,)*3; m = GOLD() if gold else pbr('w_bowl', 'rough_wood', .4, '#b9804c', uv=False, rough=.6); c = Clay((-.04, -.05, -.03), (.04, .22, .03), .0022); c.d = c.f_ell((0, 0, 0), (.026, .036, .013)); c.cut(c.f_ell((0, 0, .010), (.021, .031, .011)), .002); c.cap((0, .034, .002), (0, .20, .016), .0050, .0072, .010); c.bake(m, 'spoon', g, 2); return g
def pot(loc, r=.17, h=.20, parent=None, m=None):
    g = empty('pot', loc, parent); m = m or metal('copper', '#b5622f', .3, .6); lathe([(.0, 0), (r*.92, 0), (r, .02), (r, h), (r+.012, h+.004), (r+.012, h+.012), (r-.010, h+.010), (r-.012, .02), (.0, .015)], m, 64, g); [tube([(sx*(r+.002), -.05, h*.75), (sx*(r+.05), -.045, h*.78), (sx*(r+.05), .045, h*.78), (sx*(r+.002), .05, h*.75)], .009, IRON(), 10, g) for sx in (-1, 1)]; return g
def molten():
    """Liquid gold: bright veins under a darker skin that drifts with the Value node 'flow'."""
    if 'molten' in M: return M['molten']
    m, t, b = _new('molten'); v = _obj(t); fl = t.node('ShaderNodeValue'); fl.name = 'flow'; cv = t.node('ShaderNodeCombineXYZ'); t.set(cv.inputs[0], fl.outputs[0]); t.set(cv.inputs[2], t.math('MULTIPLY', fl.outputs[0], .7)); ad = t.node('ShaderNodeVectorMath', operation='ADD'); t.set(ad.inputs[0], v); t.set(ad.inputs[1], cv.outputs[0]); n = t.noise(ad.outputs[0], 9, 5, 1.3, .55)
    c = t.ramp(n, [(.34, hx('#b85a00')), (.50, hx('#ffa600')), (.70, hx('#ffe000'))]); t.set(b.inputs['Base Color'], c); t.set(b.inputs['Emission Color'], c); t.set(b.inputs['Emission Strength'], t.math('ADD', .25, t.math('MULTIPLY', t.math('POWER', n, 2.), 2.4))); b.inputs['Roughness'].default_value = .2; _bump(t, b, n, .01, .5); return m
def embers():
    if 'embers' in M: return M['embers']
    m, t, b = _new('embers'); v = _obj(t); fl = t.node('ShaderNodeValue'); fl.name = 'flow'; n = t.noise(v, 22, 5, .6); sl = t.noise(v, 5, 3); k = t.math('MULTIPLY', t.ramp(n, [(.42, (0,)*3), (.60, (1,)*3)]), t.math('ADD', .75, t.math('MULTIPLY', .25, t.math('SINE', t.math('ADD', t.math('MULTIPLY', sl, 22.), fl.outputs[0]))))); c = t.mix(k, hx('#1a0803'), hx('#ff7200')); t.set(b.inputs['Base Color'], hx('#120a08')); t.set(b.inputs['Emission Color'], c); t.set(b.inputs['Emission Strength'], t.math('ADD', .3, t.math('MULTIPLY', k, 3.))); _bump(t, b, n, .02, .8); return m
def stove(parent=None):
    """Iron galley range: fire door with embers, hot plate, pipe, hood. 1.3 m wide, front -Y."""
    g = empty('stove', parent=parent); I = metal('castiron', '#2c2a2b', .55, .5); B = BRASS(); rbox((1.3, .62, .66), (0, .31, .41), I, .02, parent=g); rbox((1.38, .70, .045), (0, .31, .765), I, .012, parent=g); [rbox((.09, .09, .10), (sx*.56, y, .05), I, .02, parent=g) for sx in (-1, 1) for y in (.08, .54)]
    fire = rbox((.46, .06, .28), (-.28, .005, .42), plain('hole', '#050302', .9), .02, parent=g); r = random.Random(2)
    for i in range(70): sphere(.030*r.uniform(.6, 1.3), (-.28+r.uniform(-.19, .19), -.032+r.uniform(-.004, .02), .31+r.random()**2*.13), embers(), 10, (1, .6, .8), g)
    for i in range(6): tube([(-.46+.072*i, -.050, .285), (-.46+.072*i, -.050, .56)], .0075, I, 8, g)
    for a, b, c, d in ((-.28, .57, .52, .05), (-.28, .275, .52, .05)): rbox((c, .03, d), (a, -.02, b), I, .01, parent=g)
    [rbox((.05, .03, .32), (x, -.02, .42), I, .01, parent=g) for x in (-.53, -.03)]; rbox((.44, .025, .32), (.33, -.008, .42), I, .012, parent=g); tube([(.17, -.045, .42), (.17, -.055, .52)], .010, B, 10, g); tube([(-.62, -.075, .72), (.62, -.075, .72)], .012, B, 12, g)
    tube([(.35, .42, .78), (.35, .42, 2.6)], .085, I, 32, g); [lathe([(.084, -.02), (.096, -.02), (.096, .02), (.084, .02)], I, 40, g, (.35, .42, z)) for z in (.95, 1.55, 2.1)]; return g
# ------------------------------------------------------------------ rooms
def room(W=2.3, Y=1.9, Z=2.25, port=None, tint='#6b4129'):
    """Timber interior: floor boards, plank walls, ribs, deck beams, optional stern window at x=port."""
    r = random.Random(5); m = wood('dark'); f = wood('deck'); y = -3.6
    while y < Y+.1:
        x = -W-r.random()*2
        while x < W: L = r.uniform(1.6, 2.8); plank(L-.006, .163, .04, (x+L/2, y, -.02+r.uniform(-.002, .002)), f); x += L
        y += .17
    z = .08
    while z < Z+.1:
        x = -W-r.random()*1.5
        while x < W:
            L = r.uniform(1.3, 2.4)
            if port is None or not (abs(z-1.42) < .40): plank(L-.005, .152, .04, (x+L/2, Y, z), m, (R(90), 0, 0))
            else:
                a, b = x, x+L; 
                for u, v in ((a, min(b, port-.50)), (max(a, port+.50), b)):
                    if v-u > .05: plank(v-u-.005, .152, .04, ((u+v)/2, Y, z), m, (R(90), 0, 0))
            x += L
        for sx in (-1, 1): plank(5.6, .152, .04, (sx*W, -.9, z), m, (R(90), 0, R(90)))
        z += .158
    for x in np.arange(-W+.35, W, .92): plank(6, .15, .17, (x, -.9, Z), wood('spar'), (0, 0, R(90)), bev=.02)
    box((2*W+.5, 7, .04), (0, -.9, Z+.12), dark()); [plank(Z, .12, .13, (x, Y-.06, Z/2), wood('spar'), (0, R(90), 0), bev=.018) for x in (-W+.08, W-.08)]; box((12, 12, .02), (0, 0, -.07), plain('tar', '#0b0806', .6))
    if port is not None:
        [plank(1.12, .09, .10, (port, Y-.03, zz), wood('spar'), (R(90), 0, 0), bev=.014) for zz in (1.03, 1.81)]; [plank(.86, .09, .10, (port+sx*.52, Y-.03, 1.42), wood('spar'), (0, R(90), 0), bev=.014) for sx in (-1, 1)]; [tube([(port+dx, Y, 1.03), (port+dx, Y, 1.81)], .013, IRON(), 6) for dx in (-.25, 0, .25)]; [tube([(port-.5, Y, zz), (port+.5, Y, zz)], .013, IRON(), 6) for zz in (1.29, 1.55)]
def bunk(loc, yaw=0):
    g = put(empty('bunk'), loc, yaw); m = wood('spar'); [plank(1.75, .20, .05, (0, y, .34), m, (R(90), 0, 0), g) for y in (-.40, .40)]; [plank(.80, .34, .05, (x, 0, .46 if x < 0 else .38), m, (0, R(90), R(0)) if False else (R(90), 0, R(90)), g) for x in (-.88, .88)]; [plank(.7, .09, .09, (sx*.88, sy*.40, .30), m, (0, R(90), 0), g) for sx in (-1, 1) for sy in (-1, 1)]
    h = empty('mat', (0, .36, .36), g); c = Clay((-.86, -.42, -.12), (.86, .42, .14), .012); c.d = c.f_box((0, 0, 0), (.83, .37, .075), .06); o = c.bake(cloth('ticking', '#cfc3a6', 260, twill=False), 'mattress', h, 3, warp=lambda V: V+np.stack([0*V[:, 0], 0*V[:, 0], .010*np.sin(V[:, 0]*14)*np.sin(V[:, 1]*13)+folds(V, .012, 2, (6, 6, 4))], 1)); o.location = (0, -.36, .07); p = Clay((-.22, -.30, -.10), (.22, .30, .12), .010); p.d = p.f_ell((0, 0, 0), (.17, .26, .07)); q = p.bake(cloth('pillow', '#efe6d2', 260, twill=False), 'pillow', h, 3, warp=lambda V: V+folds(V, .014, 7, (9, 9, 5))[:, None]*np.array([[0, 0, 1.]])); q.location = (-.60, -.36, .17); return g, h, q
def table(loc, L=1.2, W=.62, H=.62, yaw=0):
    g = put(empty('table'), loc, yaw); [plank(L, W/4-.004, .04, (0, -W/2+W/8+W/4*i, H-.02), wood('spar'), parent=g) for i in range(4)]; [plank(H-.04, .07, .07, (sx*(L/2-.08), sy*(W/2-.07), (H-.04)/2), wood('dark'), (0, R(90), 0), g) for sx in (-1, 1) for sy in (-1, 1)]; return g
def shelf(loc, L=1.1, seed=1):
    g = empty('shelf', loc); r = random.Random(seed); plank(L, .20, .03, (0, 0, 0), wood('spar'), parent=g); x = -L/2+.1; cols = ('#6b8a5a', '#8a5a34', '#c9b98a', '#3f5f74')
    while x < L/2-.06:
        q = r.choice((0, 1, 2)); rr = r.uniform(.035, .055); h = r.uniform(.12, .22); c = r.choice(cols)
        if q: lathe([(.0, .016), (rr, .016), (rr*1.05, h*.5), (rr, h*.72), (rr*.45, h*.86), (rr*.45, h), (.0, h)], plain('jar'+c, c, .16, .8), 32, g, (x, 0, 0))
        else: rbox((.04, .14, h), (x, 0, .016+h/2), cloth('book'+c, c), .004, (0, 0, 0), g)
        x += rr*2+r.uniform(.02, .06)
    return g
# ------------------------------------------------------------------ crew
class Sailor:
    """kind 'sleepy': ginger, red bandana, striped shirt. kind 'guard': dark beard, knitted cap, green waistcoat."""
    def __init__(s, kind='sleepy', mood='flat', **k):
        sl = kind == 'sleepy'; g = s.g = empty('sailor'); s.sk = '#f0b896' if sl else '#8a5334'; sk = skin('skin_'+s.sk, s.sk, '#c4442f' if sl else '#7a2a1c'); den = cloth('sdenim' if sl else 'scanvas', '#3d5674' if sl else '#5c4a34'); boots(g, pbr('leather2', 'brown_leather', .35, '#6b4a34', uv=False, rough=.9), plain('sole', '#1d1512', .7), ((-.10, 0, -12), (.10, 0, 12)), .050)
        c = Clay((-.26, -.2, .14), (.26, .22, .64), .0068); c.d = c.f_cap((-.075, .01, .56), (-.10, .02, .20), .092, .072); c.cap((.075, .01, .56), (.10, .02, .20), .092, .072, .01); c.bake(den, 'trousers', g, 3, warp=lambda V: V+folds(V, .008, 5)[:, None]*np.stack([np.sign(V[:, 0])*.5, -np.ones(len(V)), 0*V[:, 0]], 1))
        hl = k.get('hl', (-.36, -.14, .58)); hr = k.get('hr', (.36, -.14, .58)); c = Clay((-.62, -.40, .42), (.62, .34, 1.04), .0070); c.d = c.f_ell((0, 0, .70), (.212 if sl else .235, .182, .245)); c.cap((-.150, .01, .88), (.150, .01, .88), .068, .068, .05); fr = c.front(); s.arms = []
        for x, h in ((-1, hl), (1, hr)): a, e, w = ik((x*.200, .01, .870), h, .215, .205, (x*.9, .55, -.35)); s.arms.append((a, e, w, x)); c.path([a, e, w], [.068, .058, .050], .030)
        c.bake(Cook.stripes(s) if sl else cloth('linen', '#e6ddc8', twill=False, sheen=.2), 'shirt', g, 3, warp=lambda V: V+(folds(V, .0065, 2, (8, 8, 20))*np.clip((np.abs(V[:, 0])-.15)/.08, .25, 1))[:, None]*np.stack([V[:, 0], V[:, 1], 0*V[:, 0]], 1)/(np.linalg.norm(V[:, :2], axis=1)[:, None]+1e-6))
        if not sl:
            c = Clay((-.32, -.28, .44), (.32, .28, .98), .0068); P = c.P; c.d = c.f_ell((0, 0, .70), (.252, .200, .262)); c.d = np.maximum(c.d, -c.f_ell((0, 0, .70), (.238, .186, .27))); c.d = np.maximum(np.maximum(c.d, P[..., 2]-.905), np.maximum(.49-P[..., 2], -np.maximum(np.abs(P[..., 0])-.065, P[..., 1]))); c.bake(cloth('gvest', '#2f5a3c'), 'gilet', g, 3)
        tube([((.178 if sl else .196)*math.cos(t), (.146 if sl else .156)*math.sin(t), .522) for t in np.linspace(0, 6.2832, 60)], .021, pbr('belt', 'brown_leather', .3, '#4a2e1e', uv=False), 12, g); rbox((.066, .02, .056), (0, -.158 if sl else -.168, .522), BRASS(), .006, parent=g)
        for a, e, w, x in s.arms: d = (w-e).normalized(); hand(g, w+d*.004, d+Vector((0, -.08, -.03)), k.get('up', (x*.8, -.5, .3)), x, k.get('pl' if x < 0 else 'pr', 'relax'), sk, 1.12)
        q = Clay((-.18, -.26, .82), (.18, .17, 1.04), .005); q.path([(math.cos(t)*.112, math.sin(t)*.104-.004, .930+.018*math.sin(t)) for t in np.linspace(0, 6.283, 25)], [.026]*25, .012); q.ell((0, -.140, .895), (.032, .028, .028), .012); q.bake(cloth('nk'+kind, '#a8201f' if sl else '#c9a13a'), 'kerchief', g, 3)
        base = dict(w=.98, h=1.05, jaw=.95, nose=1.18, hair='#a8501e', iris='#4f7f4a', seed=12, lids=(30, -34), blush=1.3, hairlen=.075, curl=.012) if sl else dict(w=1.08, h=1., jaw=1.12, nose=1.05, hair='#17110e', beard='full', beardcol='#1c1512', browcol='#120d0b', brow=1.4, iris='#4a2c14', seed=21, lids=(44, -38), blush=.7)
        base.update({q: v for q, v in k.items() if q in ('look', 'lids', 'lidtilt', 'browtilt', 'browup', 'browarch')}); H = s.H = Head(g, skin=s.sk, mood=mood, **base); H.g.location = (0, -.008, .945); H.g.rotation_euler = [R(q) for q in k.get('head', (0, 0, 0))]
        w, h = base['w'], base['h']; e = empty('cap', parent=H.g); m = cloth('bandana', '#b3231f', twill=False) if sl else cloth('knit', '#2b4a6e', 160, .95, .7); c = Clay((-.36, -.34, .30), (.36, .34, .76), .0066); P = c.P; top = c.f_ell((0, .01, .345*h+.012), (.282*w, .268, .290*h)) if sl else c.f_ell((0, .02, .36*h), (.290*w, .272, .335*h)); cutz = .455*h-.20*P[..., 1]*(1 if sl else .6); c.d = np.maximum(top, cutz-P[..., 2])
        ring = [(math.cos(t)*.272*w*(.97 if sl else 1.), math.sin(t)*.257, .455*h-.20*(1 if sl else .6)*math.sin(t)*.257+.012) for t in np.linspace(0, 6.2832, 41)]; c.path(ring, [.020 if sl else .034]*41, .014)
        if sl: c.ell((.215, .175, .43), (.034, .030, .030), .01); c.path([(.22, .18, .43), (.29, .22, .37), (.31, .24, .31)], [.018, .026, .010], .01)
        else: c.ell((0, .03, .705), (.052, .052, .050), .015)
        c.bake(m, 'cloth', e, 3, warp=lambda V: V+(folds(V, .008, 6, (9, 9, 14)) if sl else .0045*np.sin(np.arctan2(V[:, 0], V[:, 1])*52))[:, None]*np.stack([V[:, 0], V[:, 1], 0*V[:, 0]], 1)*3.2)
class Legs:
    """Swings baked trouser legs and boots: step(phase, amp) walks, amp in degrees."""
    def __init__(s, c):
        s.b = sorted([o for o in c.g.children if o.name.split('.')[0] in ('boot', 'sole', 'box', 'clay') and o.location.z < .02 and abs(o.location.x) > .05], key=lambda o: o.location.x); s.r = [(o, o.matrix_local.copy()) for o in s.b]; s.t = [o for o in c.g.children if o.name.startswith('trousers')]; s.V = []
        for o in s.t: V = np.zeros(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', V); s.V.append(V.reshape(-1, 3))
    def step(s, ph, amp=30.):
        T = {}
        for x, p in ((-1, 0), (1, math.pi)): a = R(amp)*math.sin(ph+p); lift = .10*max(0, math.cos(ph+p))*amp/30; T[x] = Matrix.Translation((0, 0, .50+lift))@Matrix.Rotation(a, 4, 'X')@Matrix.Translation((0, 0, -.50))
        for o, r in s.r: o.matrix_local = T[1 if r.translation.x > 0 else -1]@r
        for o, V in zip(s.t, s.V):
            P = V.copy(); k = np.clip((.56-V[:, 2])/.22, 0, 1); k = k*k*(3-2*k)
            for x in (-1, 1): m = np.array(T[x], np.float32); q = V[:, 0]*x > 0; P[q] = V[q]*(1-k[q, None])+(V[q]@m[:3, :3].T+m[:3, 3])*k[q, None]
            o.data.vertices.foreach_set('co', P.ravel()); o.data.update()
def seat(c, drop=.16):
    """Rebuild the captain's legs bent, for sitting; the root goes down by drop."""
    for o in list(c.g.children):
        if o.name.split('.')[0] in ('trousers', 'boot') or (o.type == 'MESH' and o.location.z < .01 and abs(o.location.x) > .05 and not o.name.startswith('hand')): bpy.data.objects.remove(o)
    n0 = set(c.g.children); boots(c.g, pbr('leather', 'brown_leather', .35, '#5a3a2a', uv=False, rough=.8), plain('sole', '#1d1512', .7), ((-.16, -.34, -14), (.16, -.34, 14)))
    for o in set(c.g.children)-n0: o.location.z += drop
    q = Clay((-.30, -.50, .20), (.30, .16, .66), .0066)
    for x in (-1, 1): q.path([(x*.085, .0, .55), (x*.150, -.330, .545), (x*.158, -.325, drop+.20)], [.085, .076, .064], .02)
    q.bake(cloth('trouser', '#23202a'), 'trousers', c.g, 3, warp=lambda V: V+folds(V, .006, 5)[:, None]*np.stack([np.sign(V[:, 0])*.5, 0*V[:, 0], np.ones(len(V))], 1)); c.g.location.z -= drop
