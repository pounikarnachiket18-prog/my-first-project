"""Scene 5: they have been here before. usage: hut.py <shot> <outdir> <f0> <f1> <step> [w h spp threads]"""
import sys, os; from types import SimpleNamespace; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from landing import *; from isl.company import LOOKS; from isl.skulls import skull; from lib.people import CAST as WHO, Person, patch, brush, ell
from lib.core import hx as _hx
def fade(c, k=.42, to='#7d7360'): a = [int(c[i:i+2], 16) for i in (1, 3, 5)]; b = [int(to[i:i+2], 16) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(int(x+(y-x)*k) for x, y in zip(a, b))
def bones(name, seed=0, gape=.09):
    """One of the crew, a long time afterwards: same clothes, same hat, nobody inside."""
    d = dict(WHO[name] if isinstance(name, str) else LOOKS[name]); d.update(hair=None, beard=None, blush=False, freckles=False, glasses=False, scar=False, tuft=False); wisp = (WHO[name] if isinstance(name, str) else LOOKS[name]).get('hair') or '#4a2a1c'
    for k in ('cloth', 'trim', 'scarf', 'hatcol', 'lapel', 'tie'):
        if k in d: d[k] = fade(d[k])
    p = Person('bones', **d); r = random.Random(seed); H, T = p.head, p.torso; Q, B = p.hs, p.ts; bn = mat('bone', '#d8cba6', .42, .8, scale=5, rnd=.12); bd = mat('boned', '#a8946a', .4, .85, scale=6); vd = mat('hollow', '#120d0c', .1, 1)
    for o in p.face: bpy.data.objects.remove(o)
    p.face = []
    for o in list(H.children):
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('paper'): o.hide_render = True
    skull(d.get('shape', 'round'), seed+1, gape, H); W_ = Q.s[len(Q.s)//2][1]; D_ = Q.s[len(Q.s)//2][2]; sphere(1, (0, .10*D_, .06), vd, 16, (.62*W_, .55*D_, .17), H); sphere(1, (0, -.36*D_, .015-gape*.60), vd, 20, (.63*W_, .50*D_, .07+gape*.5), H)
    hm = mat('wisp'+wisp, fade(wisp, .35), .3, .9, scale=9)      # what is left of the hair
    for i in range(26):
        a = r.uniform(-.55, math.pi+.55); x0, y0 = math.cos(a)*W_*1.0, math.sin(a)*D_*1.0; z0 = p.top-r.uniform(.13, .17); l = r.uniform(.10, .34); k = r.uniform(-.03, .03); tube([(x0*(1+.03*math.sin(3*u)+.05*u)+k*u*u, y0*(1+.05*u)+k*.5*math.sin(4*u), z0-l*u) for u in np.linspace(0, 1, 7)], [.0055, .005, .0045, .004, .003, .002, .001], hm, 4, H)
    u = r.choice((-1, 1)); X, Z = u*.075, .20      # the cloth has given way over the ribs
    patch(B, [(X+.082*math.cos(a)*(1+.22*math.sin(a*5+seed)), Z+.088*math.sin(a)*(1+.20*math.cos(a*4+seed))) for a in np.linspace(0, 6.28, 26, endpoint=False)], vd, .016, T)
    for k in range(3): brush(B, [(X-.072, Z+.048-.045*k), (X, Z+.060-.045*k), (X+.072, Z+.042-.045*k)], .017, bn, .024, T)
    p.bn = bn; return p
def bare(p):      # limbs are made when a pose is first asked for
    for k, v in p.limbs.items():
        if k in ('handl', 'handr'):      # finger bones, dug into the table
            for o in list(v.children_recursive): bpy.data.objects.remove(o)
            sphere(.030, (0, 0, .012), p.bn, 12, (1.1, .55, 1), v)
            for i in range(5): x = -.036+i*.018; l = (.06, .10, .115, .105, .085)[i]; P = [(x*.7, 0, .02), (x*1.2, -.012, .02+l*.45), (x*1.5, -.004, .02+l*.8), (x*1.55, .020, .02+l*1.12)]; tube(P, [.0085, .0072, .0068, .003], p.bn, 6, v); [sphere(.0105, q, p.bn, 8, parent=v) for q in P[1:3]]
            continue
        if k[:4] == 'foot': continue
        for o in v: o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(p.bn)
def eyemark(par, m, w=.030, extra=0):      # the island's sign: an eye inside a falling wave, and strokes for the times
    st = lambda P, r=w: tube([(x, 0, z) for x, z in P], r, m, 6, par); th = np.linspace(-.05, math.pi+.05, 22); st([(-.62*math.cos(a), .30*math.sin(a)) for a in th]); st([(-.62*math.cos(a), -.26*math.sin(a)) for a in th]); st([(.16*math.cos(a), .16*math.sin(a)) for a in np.linspace(0, 6.4, 24)]); sphere(.05, (0, 0, 0), m, 10, parent=par); st([(-.85, .48), (-.45, .60), (0, .45), (.45, .60), (.85, .48)]); [st([(x, -.42), (x+.03, -.70)]) for x in (-.24, 0, .24)]
    if extra: st([(.50, -.40), (.53, -.70)], w*.9)
def room(sunk=2.6):
    """Four walls of driftwood, open seams, a long table. x across, y away from the door, the door behind the camera at y=-3.6."""
    A = dawn(26, 9, sunk, key='#ffc98a', warm='#d8b283', cool='#5d7a86', top='#3d5e70', strength=.09, dist=70, glow=.6, low=1., hs=60); r = random.Random(12); W = mat('hutw', '#7a6148', .45, .9, scale=2.6, rnd=.4); D = mat('hutd', '#4c3a2b', .45, .92, scale=2.6, rnd=.35); th = mat('hutth', '#6f5f3b', .5, .95, scale=2.4, rnd=.3); K = []; g = SimpleNamespace(W=W, D=D)
    for i in range(20): K.append(box((.30, 8.2, .08), (-2.95+i*.312, .2, -.04+r.uniform(-.012, .012)), W, .012, (0, r.uniform(-.02, .02), r.uniform(-.006, .006))))
    for sd in (-1, 1):
        for i in range(25):
            if (sd, i) in ((-1, 9), (-1, 16), (1, 6), (1, 13), (1, 19)): continue
            K.append(box((.07, .295, 3.0+r.uniform(-.1, .2)), (sd*3.0, -3.7+i*.312, 1.45), r.choice((W, W, D)), .012, (0, r.uniform(-.015, .015), 0)))
    for i in range(20): K.append(box((.295, .07, 4.4), (-2.95+i*.312, 4.0, 2.1), r.choice((W, W, D)), .012, (0, r.uniform(-.012, .012), 0)))
    for i in range(20):      # door wall: a tall opening in the middle
        x = -2.95+i*.312
        K.append(box((.295, .07, 3.6), (x, -3.75, 1.7), W, .012)) if abs(x) > .85 else K.append(box((.295, .07, 1.2), (x, -3.75, 3.75), W, .012))
    for y in (-3.6, 1.5, 3.9): K += [tube([(-3.0, y, 2.75), (0, y, 2.86), (3.0, y, 2.75)], .10, D, 8), tube([(-3.0, y, 2.7), (0, y, 4.3)], .08, D, 7), tube([(3.0, y, 2.7), (0, y, 4.3)], .08, D, 7), tube([(-2.93, y, 0), (-2.93, y, 2.8)], .10, D, 8), tube([(2.93, y, 0), (2.93, y, 2.8)], .10, D, 8)]
    for sd in (-1, 1):
        n, m = 18, 9; V = [(sd*3.3*(j/(m-1)), -4.1+8.4*i/(n-1), 4.45-1.85*(j/(m-1))+r.uniform(-.05, .05)) for i in range(n) for j in range(m)]; F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(n-1) for j in range(m-1) if (sd, i, j) not in ((1, 9, 4), (1, 9, 5), (1, 4, 3), (-1, 12, 5), (1, 13, 6))]; o = mesh('roof', V, F, th); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .14; K.append(o)
    # table and benches
    for i in range(4): K.append(ink(box((.33, 4.3, .06), (-.50+i*.334, .75, .80), W, .014, (0, 0, r.uniform(-.004, .004))), .008))
    for y in (-1.1, 2.6): K += [ink(box((1.2, .10, .10), (0, y, .72), D, .01), .008)]+[ink(box((.12, .12, .72), (x, y, .36), D, .01), .008) for x in (-.5, .5)]
    for sd in (-1, 1): K += [ink(box((.36, 3.7, .06), (sd*1.12, .7, .44), D, .012), .008)]+[box((.3, .08, .42), (sd*1.12, y, .21), D, .01) for y in (-.9, 2.3)]
    return A, g
ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/art/'
def sheet(w, h, img, parent, curl=0., n=12, flip=False):      # a sheet lying in x/y, picture upwards
    V = [(w*(i/n-.5), h*(j/n-.5), curl*((abs(2*i/n-1))**3+.6*(abs(2*j/n-1))**4*(1 if i > j else .3))) for i in range(n+1) for j in range(n+1)]; F = [(i*(n+1)+j, (i+1)*(n+1)+j, (i+1)*(n+1)+j+1, i*(n+1)+j+1) for i in range(n) for j in range(n)]; return mesh('sheet', V, F, image_mat('im_'+img, ART+img+'.png', .8), uv=[(i/n, j/n) for i in range(n+1) for j in range(n+1)], smooth=True, parent=parent)
def supper(g):
    """The seven of them, where they sat down."""
    r = random.Random(3); L = []; seat = .47; pw = mat('pewter', '#6d6c66', .3, .45, .6, scale=6); wx = mat('wax', '#d9cda6', .2, .5); T = .83
    SE = [('sailor_joe', -1, -.55, (9, 0, -22), (6, -8, -48)), (0, -1, .75, (16, 6, -12), (12, 10, -40)), (4, -1, 2.0, (-4, -6, -10), (-16, -10, -30)), ('sailor_ben', 1, -.45, (8, 4, 24), (4, 12, 46)), (6, 1, .85, (20, 0, 14), (14, -6, 40)), ('senior', 1, 2.05, (0, 0, 12), (2, 10, 30))]
    for i, (nm, sd, y, lean, hd) in enumerate(SE):
        p = bones(nm, i, (.10, .07, .12, .13, .09, .11)[i]); seated(p, sd*1.10, y, seat, 90 if sd < 0 else -90, hl=(-.20, -.44, .98), hr=(.18, -.40, .98), lean=lean, head=hd); bare(p); L.append(p)
    c = bones('captain', 8, .115); K = [ink(box((.72, .10, 1.55), (0, 3.62, .95), g.D, .03), .010), ink(box((.72, .56, .07), (0, 3.34, .47), g.D, .012), .008)]; seated(c, 0, 3.28, .50, 0, hl=(-.17, -.46, .95), hr=(.20, -.50, .95), lean=(4, 0, 0), head=(-7, 7, 0)); bare(c); L.append(c)
    for i, (nm, sd, y, *_) in enumerate(SE):
        x = sd*.44; lathe([(.001, .008), (.10, .010), (.135, .030), (.14, .026), (.10, 0)], pw, 24, None, (x, y+.05, T)); z = lathe([(.001, .01), (.045, .01), (.05, .11), (.056, .112), (.052, 0), (.001, 0)], pw, 18, None, (x-sd*.10, y+.30, T))
        if i in (2, 5): z.hide_render = True
        if i in (1, 4): z.rotation_euler = (R(90), 0, R(40)); z.location.z = T+.055
    cn = []
    for x, y, h, on in ((-.05, .15, .16, 1), (.09, .30, .07, 0), (-.13, 1.5, .10, 0), (.06, 1.62, .20, 0), (.37, 2.46, .06, 0)):
        lathe([(.001, 0), (.075, 0), (.06, .012), (.036, .03), (.032, h*.6), (.030, h), (.012, h-.008), (.001, h-.01)], wx, 16, None, (x, y, T)); tube([(x, y, T+h-.01), (x+.004, y, T+h+.018)], .004, mat('wick', '#17110e', .1, 1), 5)
        for k in range(4): a = k*1.7+x*9; tube([(x+.031*math.cos(a), y+.031*math.sin(a), T+h-.005), (x+.036*math.cos(a), y+.036*math.sin(a), T+h*.55), (x+.037*math.cos(a), y+.037*math.sin(a), T+h*(.2+.1*k))], [.006, .008, .010], wx, 6)
        if on: cn.append((x, y, T+h+.01))
    fm, t = newmat('flame'); e = t.node('ShaderNodeEmission'); lw = t.node('ShaderNodeLayerWeight'); t.set(e.inputs[0], t.ramp(lw.outputs['Facing'], [(.0, hx('#fff3c4')), (.5, hx('#ffc35a')), (.9, hx('#ff7a1e'))])); e.inputs[1].default_value = 5.; o = t.node('ShaderNodeOutputMaterial'); t.l.new(e.outputs[0], o.inputs[0]); fl = []
    for x, y, z in cn: q = lathe([(.001, 0), (.012, .012), (.014, .026), (.008, .050), (.001, .072)], fm, 14, None, (x, y, z)); q.visible_shadow = False; l = link(bpy.data.objects.new('cl', bpy.data.lights.new('cl', 'POINT'))); l.location = (x, y, z+.06); l.data.color = hx('#ffab52')[:3]; l.data.shadow_soft_size = .03; l.data.energy = 16; fl.append((q, l))
    # the note pinned to the captain, and the diary shut in front of them
    nt = empty('note', (.004, -.180, .285), c.torso); nt.rotation_euler = (R(84), R(0), R(-5)); sheet(.215, .186, 'note', nt, .012); sphere(.0085, (0, .076, .006), mat('nailhead', '#3a2a22', .3, .5, .7), 12, parent=nt)
    lea = mat('leather', '#5b2f1c', .4, .6, scale=8); pe = mat('pagedge', '#cdb98a', .5, .9, scale=60); bk = empty('diary', (.0, 2.50, T+.003)); bk.rotation_euler = (0, 0, R(-3)); ink(box((.31, .41, .010), (0, 0, .005), lea, .004, parent=bk), .003); box((.288, .388, .040), (.002, 0, .031), pe, .004, parent=bk); q = sheet(.286, .386, 'page', bk, .0); q.location = (.002, 0, .0516); tube([(-.155, -.205, .028), (-.155, .205, .028)], .027, lea, 10, bk)
    cv = empty('cover', (-.155, 0, .056), bk); ink(box((.315, .41, .010), (.1575, 0, .005), lea, .004, parent=cv), .003); q = sheet(.311, .406, 'cover', cv, 0); q.location = (.1575, 0, .0105); q = sheet(.29, .39, 'blank', cv, 0); q.location = (.1575, 0, -.0006); q.rotation_euler = (0, R(180), 0); bk['cover'] = cv.name
    gm = mat('gouge', '#1a0f0a', .2, 1)
    for x, y, a in ((-.42, .02, .5), (.36, -.55, -.5), (-.30, 1.2, .3), (.30, 1.5, -.4), (.22, -1.0, -.2)):      # they held on to the table
        for k in range(4): tube([(x+(k-1.5)*.030+math.sin(a)*u*.38*(1+.12*k)+.004*math.sin(u*9+k), y-math.cos(a)*u*.38*(1+.12*k), T+.001) for u in np.linspace(0, 1, 7)], [.002, .006, .007, .006, .005, .004, .001], gm, 5)
    # what they left on the wall
    ey = empty('wallmark', (0, 3.93, 2.56)); ey.scale = [.78]*3; eyemark(ey, mat('scorch', '#17100d', .2, 1), .032)
    wb = mat('web', '#cfcdc0', .1, .9, trans=.0)
    for a, b, n in (((-2.9, 3.9, 2.7), (-1.9, 3.9, 1.7), 7), ((2.9, 3.9, 2.7), (1.8, 3.9, 1.8), 7), ((-.36, 3.55, 1.7), (-1.0, 2.2, 1.25), 5), ((.36, 3.55, 1.7), (1.0, 2.3, 1.3), 5)):
        a, b = V3(*a), V3(*b)
        for k in range(n): u = k/(n-1); p0 = a.lerp(V3(a.x, a.y, b.z), u); p1 = a.lerp(V3(b.x, b.y, a.z), u); m = (p0+p1)/2-V3(0, 0, .10+.05*u); tube([p0, p0.lerp(m, .6), m, p1.lerp(m, .6), p1], .0035, wb, 4)
    return L, fl, bk
def beams():      # light with dust in it
    m, t = newmat('shaft'); uv = t.node('ShaderNodeTexCoord').outputs['UV']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], uv); f = t.math('MULTIPLY', t.math('SINE', t.math('MULTIPLY', sp.outputs[0], math.pi)), t.math('SUBTRACT', 1, sp.outputs[1])); e = t.node('ShaderNodeEmission'); e.inputs[0].default_value = hx('#ffd39a'); e.inputs[1].default_value = .34; tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], t.math('MULTIPLY', t.math('POWER', f, 1.5), .20)); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2]); o = t.node('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o.inputs[0])
    for a, b, w in (((2.0, .2, 3.4), (-.9, 1.3, .85), .42), ((1.3, -2.2, 3.7), (-.5, -1.2, .1), .36), ((2.4, 2.0, 3.0), (.3, 2.9, .85), .34), ((-2.1, 1.6, 3.3), (-.6, 2.7, .5), .26)):
        a, b = V3(*a), V3(*b)
        for s_ in (V3(1, 0, 0), V3(0, 1, 0), V3(.7, -.7, 0)): o = mesh('shaft', [a-s_*w*.4, a+s_*w*.4, b+s_*w, b-s_*w], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.visible_shadow = False
    d = Droplets(260, '#ffe2b0', 1.2, 4); q = np.random.RandomState(6).rand(260, 5); return lambda t: d.set(np.stack([(q[:, 0]-.5)*4.4+.12*np.sin(t*.4+q[:, 3]*6), q[:, 1]*7-3.2, (q[:, 2]*3+t*.03*(q[:, 4]-.6)) % 3.1+.2], 1), .0012+.0022*q[:, 3]**3)
def fire(fl, t, k=1.):
    for i, (q, l) in enumerate(fl): w = .85+.12*math.sin(t*11+i*2)+.07*math.sin(t*17.3+i); l.data.energy = 24*w*k; q.scale = (max(.01, k), max(.01, k), max(.01, (.85+.25*w)*k)); q.rotation_euler = (R(4*math.sin(t*5+i)), R(5*math.sin(t*3.7+i*2)), 0)
def face():       # the captain, and what is pinned to them
    A, g = room(); L, fl, bk = supper(g); du = beams(); c = camera((0, 1, 1.5), (0, 3, 1.5), 45); area((-1.3, 2.2, 1.9), (0, 3.2, 1.4), .3, 5, '#86b0dc'); l = area((.10, 2.45, .92), (0, 3.2, 1.45), .10, 2.6, '#ffa04a'); n = area((-.30, 2.45, 1.35), (0, 3.1, .90), .12, 0, '#ffb870')
    def f(t):
        du(t); fire(fl, t); k = sm(t, 0, 2.6); d = sm(t, 2.1, 3.7); h = sm(t, 3.4, 6.4); fk = .4*math.sin(t*11)+.25*math.sin(t*17); l.data.energy = (2.6+fk)*(1-.45*d); n.data.energy = (2.3+.5*fk)*d
        a = Vector((.10, 1.75+.22*k, 1.36)); b = Vector((.03, 2.30+.12*h, 1.015)); q = Vector((0, 3.2, 1.50)).lerp(Vector((0, 3.10, .885)), d); fly(c, a.lerp(b, d)+Vector((.003*math.sin(t*2.1), 0, .003*math.sin(t*3.3))), q, 42+2*d); focus(c, Vector((0, 2.95, 1.45)).lerp(Vector((0, 3.09, .92)), d), 3.)
    return f
def hand():       # a living hand and arm, fingers along +z
    m = mat('limb', '#17121c', .15, .55); e = empty('hand'); k = 1.06; sphere(.046*k, (0, 0, .025), m, 16, (1, .72, 1), e); tube([(-.03, 0, .02), (-.050, .022, .055), (-.040, .040, .085)], .0135, m, 8, e); tube([(0, 0, .0), (0, 0, -1.4)], .022, m, 12, e)
    for i in range(4): x = -.030+i*.02; tube([(x, 0, .045), (x*1.15, -.006, .085), (x*1.2, .006, .112)], [.0130, .0125, .0105], m, 8, e)
    return e
def diary():      # the captain opens it
    A, g = room(); L, fl, bk = supper(g); du = beams(); cv = bpy.data.objects[bk['cover']]; h = hand(); c = camera((0, 2, 1.5), (0, 2.5, .85), 35); w1 = area((-.55, 2.0, 1.45), (0, 2.5, .85), .15, 5, '#ffad5c'); w2 = area((.8, 3.0, 1.9), (0, 2.5, .85), .4, 4, '#7fa8d8')
    def f(t):
        out = 1-sm(t, 5.35, 5.6); du(t); fire(fl, t, out); fk = .10*math.sin(t*11)+.06*math.sin(t*17.3); w1.data.energy = 7*(1+fk)*out; w2.data.energy = 6*(.12+.88*out)
        a = math.radians(4*sm(t, 1.25, 1.6)+168*sm(t, 1.65, 3.35)); cv.rotation_euler = (0, -a, 0); bpy.context.view_layer.update(); ah = min(a, math.radians(58)); e = bk.matrix_world@Vector((-.155+.322*math.cos(ah), -.05, .056+.322*math.sin(ah)))
        inn = sm(t, .15, 1.2); go = sm(t, 2.18, 3.0); d = Vector((-.52, .74, -.42+.30*sm(t, 1.6, 2.6))).normalized(); p = e-d*.095+Vector((.55, -.60, .22))*(1-inn)+Vector((.75, -.62, .06))*go+Vector((.002*math.sin(t*31), .002*math.sin(t*27), 0))*(inn-go); h.matrix_world = Matrix.LocRotScale(p, d.to_track_quat('Z', 'Y'), None)
        k = sm(t, 0, 3.2); z = sm(t, 3.0, 5.6); fly(c, (.03-.03*k, 1.98+.10*k+.10*z, 1.56-.06*k-.16*z), (.0, 2.475+.02*z, .85), 37+3*z); focus(c, (0, 2.5, .88), 4.)
    return f
def found():      # what Ben sees
    A, g = room(); L, fl, bk = supper(g); du = beams(); c = camera((0, -3, 1.6), (0, 1, 1.4), 26); d1 = area((.5, -2.2, 3.0), (0, 1.8, .9), .7, 34, '#8fb4d6'); f1 = area((-2.6, 1.2, 2.5), (.2, 1.4, 1.1), .8, 11, '#5f8fc0'); k1 = area((0, 2.6, .95), (0, 3.2, 1.5), .15, 2.2, '#ffa850')
    def f(t):
        du(t); o = sm(t, .3, 2.6); d1.data.energy = 34*o; f1.data.energy = 11*(.15+.85*o)      # the door swings open and the daylight finds them
        fire(fl, t)
        k = sm(t, .2, 6.5); fly(c, (.08-.08*k+.012*math.sin(t*1.9), -3.45+1.75*k, 1.84-.10*k+.012*math.sin(t*3.8)), (.0, 1.6+.6*k, 1.20+.10*k), 24+3*k); focus(c, (0, 2.6, 1.2), 4.)
    return f
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink()); film(shot, out, range(a, b, st), w, h, spp, th)
