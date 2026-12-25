"""Premium ship set: individually laid planks, laid rope, brass, iron, lanterns, sea and moon; plus the hero anchor."""
from .folk import *
rnd = random.Random(7)
def wood(kind='deck'):
    return {'deck': lambda: pbr('w_deck', 'rough_wood', 1.1, '#b98a5c', wet=1, sat=.9, val=1.0, rough=.9), 'dark': lambda: pbr('w_dark', 'rough_wood', .9, '#7a4a2c', sat=1., val=.9, rough=.75), 'red': lambda: pbr('w_red', 'rough_wood', .8, '#8a2f22', sat=1., val=.95, rough=.7), 'spar': lambda: pbr('w_spar', 'rough_wood', .8, '#a8713f', rough=.7)}[kind]()
def plank(L, W, T, loc, m, rot=(0, 0, 0), parent=None, bev=.008):
    """Box of length L along X with rounded arrises, slight cup and its own patch of grain."""
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(L, W, T), verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=3, affect='EDGES', profile=.6); uv = bm.loops.layers.uv.new(); ox, oy = rnd.random()*9, rnd.random()*9
    for f in bm.faces:
        f.smooth = True; n = f.normal
        for l in f.loops: p = l.vert.co; l[uv].uv = (((p.y if abs(n.z) >= abs(n.y) else p.z)+oy), p.x+ox)
    me = bpy.data.meshes.new('plank'); bm.to_mesh(me); bm.free(); me.materials.append(m); o = link(bpy.data.objects.new('plank', me), parent); o.location = loc; o.rotation_euler = rot; return o
def spar(p, q, r0, r1, m, parent=None, n=28, k=24):
    P, Q = Vector(p), Vector(q); d = Q-P; o = tube([P+d*i/k for i in range(k+1)], [r0+(r1-r0)*i/k for i in range(k+1)], m, n, parent); uv = o.data.uv_layers.new(); ox = rnd.random()*7
    for l in o.data.loops: i, j = divmod(l.vertex_index, n); uv.data[l.index].uv = (ox+j/n*6.28*r0, d.length*i/k)
    return o
def rope(pts, r=.016, m=None, parent=None, lay=9, close=False):
    """Three-strand laid rope along a smooth path."""
    m = m or cloth('hemp', '#a88452', rough=.95, sheen=.25, vary=.35, twill=False); P = [Vector(p) for p in pts]; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1]+(b-a).length)
    n = max(8, int(L[-1]/(r*1.5))); X = [np.interp(np.linspace(0, L[-1], n), L, [p[i] for p in P]) for i in range(3)]; Q = np.stack(X, 1); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; up = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); out = []
    A = np.zeros_like(Q); 
    for i in range(n): u = up-T[i]*(up@T[i]); u /= np.linalg.norm(u); A[i] = u; up = u
    B = np.cross(T, A); s = np.linspace(0, L[-1], n)
    for k in range(3): ph = s/(r*lay)*2*math.pi/1.0+k*2.0944; C_ = Q+(A*np.cos(ph)[:, None]+B*np.sin(ph)[:, None])*r*.55; out.append(tube(C_.tolist(), r*.56, m, 7, parent))
    return out
def coil(loc, R0=.30, turns=4, r=.020, parent=None):
    pts = [(loc[0]+(R0-.0*t+.012*math.sin(t*3))*math.cos(t), loc[1]+(R0+.012*math.cos(t*2))*math.sin(t), loc[2]+r+t/6.283*r*1.75) for t in np.linspace(0, turns*6.283, turns*46)]; pts += [(pts[-1][0]+.10, pts[-1][1]+.12, loc[2]+r*5), (pts[-1][0]+.36, pts[-1][1]-.10, loc[2]+r)]; return rope(pts, r, parent=parent)
def barrel(loc, s=1., parent=None):
    g = empty('barrel', loc, parent); g.scale = (s,)*3; g.rotation_euler = (0, 0, rnd.random()*6); m = wood('dark'); H = .92; N = 18; V = []; F = []; UV = []
    for j in range(N):
        o = len(V); a0, a1 = j*6.2832/N+.012, (j+1)*6.2832/N-.012; ux = rnd.random()*5
        for i in range(17): z = H*i/16; r = .275+.085*math.sin(math.pi*i/16); [V.append((rr*math.cos(a), rr*math.sin(a), z)) or UV.append((ux+(a-a0)*.35, z+ux)) for a, rr in ((a0, r-.007), (a0+.03, r), ((a0+a1)/2, r+.002), (a1-.03, r), (a1, r-.007))]
        F += [(o+i*5+k, o+i*5+k+1, o+i*5+k+6, o+i*5+k+5) for i in range(16) for k in range(4)]
    mesh('staves', V, F, m, uv=UV, smooth=True, parent=g); mm = metal('iron', '#3b3836', .5, .6)
    for z in (.07, .24, H-.24, H-.07): r = .275+.085*math.sin(math.pi*z/H); lathe([(r-.005, z-.028), (r+.010, z-.026), (r+.012, z+.026), (r-.005, z+.028)], mm, 60, g)
    lathe([(.0, H-.035), (.272, H-.035)], m, 40, g); lathe([(.0, .02), (.27, .02)], m, 40, g); return g
def lantern(loc, power=40, parent=None, on=True, hook=None, s=1., col='#ff9a3c'):
    g = empty('lantern', loc, parent); g.scale = (s,)*3; b = metal('brass', '#b9852f', .3, .6); gl = plain('flame', '#ffb04a', emit=26 if on else 0)
    lathe([(.0, 0), (.088, 0), (.095, .008), (.095, .020), (.075, .034), (.066, .050), (.0, .052)], b, 40, g); lathe([(.074, .232), (.092, .238), (.094, .250), (.070, .275), (.036, .300), (.034, .322), (.044, .328), (.040, .338), (.0, .345)], b, 40, g)
    for i in range(6): a = i*6.283/6; tube([(.076*math.cos(a), .076*math.sin(a), .035), (.090*math.cos(a), .090*math.sin(a), .13), (.076*math.cos(a), .076*math.sin(a), .240)], .0045, b, 8, g)
    lathe([(.080, .125), (.092, .127), (.092, .133), (.080, .135)], b, 40, g); tube([(.050*math.cos(a), 0, .335+.075*math.sin(a)) for a in np.linspace(0, math.pi, 20)], .005, b, 8, g); tube([(0, 0, .05), (0, 0, .10)], .012, b, 10, g); f = lathe([(.0, .095), (.012, .102), (.020, .122), (.015, .150), (.006, .178), (.0, .195)], gl, 20, g); f.visible_shadow = False
    if on: l = bpy.data.lights.new('lan', 'POINT'); l.energy = power; l.color = hx(col)[:3]; l.shadow_soft_size = .05; o = link(bpy.data.objects.new('lan', l), g); o.location = (0, 0, .14)
    if hook: rope([(loc[0], loc[1], loc[2]+.40*s), hook], .008)
    return g
def anchor(parent=None, scratch=1., s=1.):
    """The hero prop: solid gold under black paint. Height about 1.05 m, standing upright on its crown."""
    g = empty('anchor', parent=parent); g.scale = (s,)*3; c = Clay((-.46, -.14, -.02), (.46, .14, 1.24), .0072)
    c.d = c.f_cap((0, 0, .10), (0, 0, 1.02), .046, .034); arc = [(.40*math.sin(a), 0, .44-.40*math.cos(a)) for a in np.linspace(-1.22, 1.22, 25)]; c.path(arc, [.026+.026*math.cos(i/24*math.pi-math.pi/2) for i in range(25)], .035); c.ell((0, 0, .055), (.062, .056, .055), .03)
    for x in (-1, 1): rot = Matrix.Rotation(x*-.62, 3, 'Y'); c.add(c.f_box((x*.338, 0, .345), (.018, .088, .085), .014, rot), .022); c.cap((x*.375, 0, .30), (x*.415, 0, .455), .022, .006, .03)
    for z in (.93, .985): c.add(c.f_cap((0, 0, z-.008), (0, 0, z+.008), .058, .058), .008)
    m, t, b = _new_anchor(); o = c.bake(m, 'anchor', g, 3)
    st = c = Clay((-.46, -.08, .78), (.46, .08, .96), .006); c.d = c.f_cap((-.34, 0, .875), (.34, 0, .875), .024, .024); [c.ell((x*.352, 0, .875), (.038, .038, .038), .012) for x in (-1, 1)]; c.bake(m, 'stock', g, 3)
    tube([(.078*math.cos(a), .0, 1.105+.078*math.sin(a)) for a in np.linspace(0, 6.2832, 48)], .016, m, 14, g); return g
def _new_anchor():
    from .base import _new, _obj, _bump
    if 'anchor' in M: return M['anchor'], None, None
    m, t, b = _new('anchor'); v = _obj(t); sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], v); n = t.noise(v, 26, 6, .5, .65); lo = t.noise(v, 5, 4)
    # scratch: a few long tapered cuts on the front of the shank, ragged at the edge
    k = None
    for x0, z0, sl, w, ln in ((.002, .56, .14, .024, .17), (-.022, .46, .20, .009, .11), (.028, .70, .10, .008, .09)):
        dz = t.math('SUBTRACT', sp.outputs[2], z0); dx = t.math('ABSOLUTE', t.math('SUBTRACT', t.math('SUBTRACT', sp.outputs[0], x0), t.math('MULTIPLY', dz, sl))); u = t.math('DIVIDE', dz, ln); wd = t.math('MULTIPLY', w, t.math('SUBTRACT', 1, t.math('MULTIPLY', u, u))); q = t.math('LESS_THAN', t.math('ADD', dx, t.math('MULTIPLY', t.math('SUBTRACT', n, .5), .016)), wd); k = q if k is None else t.math('MAXIMUM', k, q)
    k = t.math('MULTIPLY', k, t.math('LESS_THAN', sp.outputs[1], 0)); amt = t.node('ShaderNodeValue'); amt.name = 'scratch'; amt.outputs[0].default_value = -9; k = t.math('MULTIPLY', k, t.math('GREATER_THAN', t.math('ADD', sp.outputs[2], t.math('MULTIPLY', t.math('SUBTRACT', n, .5), .05)), amt.outputs[0]))      # paint gone above this height
    pt = t.node('ShaderNodeValue'); pt.name = 'paint'; pt.outputs[0].default_value = 99; k = t.math('MAXIMUM', k, t.math('GREATER_THAN', t.math('ADD', sp.outputs[2], t.math('MULTIPLY', t.math('SUBTRACT', n, .5), .22)), pt.outputs[0]))      # bare gold above this height, for the painting shot
    t.set(b.inputs['Base Color'], t.mix(k, t.ramp(lo, [(.35, (.007, .007, .009)), (.65, (.020, .020, .024))]), hx('#ffa60c'))); t.set(b.inputs['Metallic'], t.math('MULTIPLY', k, .85)); b.inputs['Emission Color'].default_value = hx('#ffc800'); t.set(b.inputs['Emission Strength'], t.math('MULTIPLY', k, t.math('MULTIPLY', t.math('POWER', n, 2.), .7))); t.set(b.inputs['Roughness'], t.math('ADD', t.math('MULTIPLY', k, -.16), t.ramp(n, [(.3, (.26,)*3), (.7, (.46,)*3)]))); _bump(t, b, t.math('SUBTRACT', n, t.math('MULTIPLY', k, 1.2)), .003, .6); return m, t, b
def deck(x=(-3.2, 3.2), y=(-3.2, 4.2), rail_y=2.15):
    """Fore-and-aft planking runs across the frame; bulwark, rail, mast, shrouds behind."""
    W = .175; n = int((rail_y+.3-y[0])/W)
    for i in range(n):
        yy = y[0]+i*W; X = x[0]-rnd.random()*2
        while X < x[1]: L = rnd.uniform(2.2, 3.6); plank(L-.006, W-.007, .05, (X+L/2, yy, -.025+rnd.uniform(-.0022, .0022)), wood('deck'), (rnd.uniform(-.006, .006), 0, 0)); [lathe([(0, .0), (.011, .0), (.010, .002), (0, .0025)], metal('iron', '#3b3836', .5, .6), 10, None, (X+e, yy+s, .0005)) for e in (.06, L-.06) for s in (-.045, .045)]; X += L
    box((9, 9, .02), (0, 0, -.07), plain('tar', '#0b0806', .6)); m = wood('dark')
    for k in range(4): plank(x[1]-x[0]+2, .215, .06, (0, rail_y+.10, .13+.222*k), wood('red') if k in (1, 2) else m, (R(90), 0, 0))
    for i in range(9): plank(.96, .11, .13, (x[0]+.2+i*.76, rail_y, .46), m, (0, R(90), 0), bev=.014)
    plank(x[1]-x[0]+2, .27, .075, (0, rail_y+.03, .965), wood('spar'), bev=.022)
def pin_rail(y, x0, x1):
    plank(x1-x0, .12, .05, ((x0+x1)/2, y, .72), wood('spar'), bev=.012)
    for i in range(int((x1-x0)/.24)): x = x0+.12+i*.24; lathe([(.0, -.20), (.013, -.19), (.015, .0), (.022, .02), (.026, .08), (.018, .13), (.0, .14)], wood('spar'), 16, None, (x, y, .745)); [rope([(x-.05, y-.045-j*.004, .84-j*.018), (x+.05, y-.045-j*.004, .70-j*.012), (x-.05, y-.05-j*.004, .64-j*.012), (x+.045, y-.045, .80-j*.012)], .009) for j in range(2)]
def mast(x, y, r=.24, H=6):
    spar((x, y, -.05), (x, y, H), r, r*.9, wood('spar'), n=48); mm = metal('iron', '#3b3836', .5, .6)
    for z in (.62, 1.72): lathe([(r-.01, z-.035), (r+.012, z-.032), (r+.014, z+.032), (r-.01, z+.035)], mm, 64, None, (x, y, 0))
    lathe([(r+.11, 0), (r+.10, .05), (r+.02, .10), (r-.01, .10)], wood('dark'), 48, None, (x, y, 0)); [rope([(x+(r+.014)*math.cos(t), y+(r+.014)*math.sin(t), z0+t/6.283*.030) for t in np.linspace(0, 6.283*7, 7*40)], .0145) for z0 in (1.02, 2.15)]
def shrouds(x0, x1, y, top, n=5):
    A = [(x0+(x1-x0)*i/(n-1), y, 1.0) for i in range(n)]; T = Vector(top); [rope([a, tuple(Vector(a).lerp(T, 1))], .017) for a in A]
    for k in range(1, 12): u = k*.075; P = [Vector(a).lerp(T, u) for a in A]; rope([tuple(p+Vector((0, -.012, -.012*(i % 2)))) for i, p in enumerate(P)], .0085)
def sea(night=True):
    n = 260; X = np.linspace(-1, 1, n); G = np.sign(X)*np.abs(X)**2.2*160; Y = 3.5+np.linspace(0, 1, n)**2.6*420; x, y = np.meshgrid(G, Y); z = -2.4+sum(a*np.sin(x*math.cos(d)*f+y*math.sin(d)*f+p) for a, f, d, p in ((.30, .22, 1.2, 0), (.16, .45, .7, 1), (.08, .95, 1.9, 2), (.04, 1.9, 1.0, 4))); V = np.stack([x, y, z], -1).reshape(-1, 3); i = np.arange(n-1)[:, None]*n+np.arange(n-1); F = np.stack([i, i+1, i+n+1, i+n], -1).reshape(-1, 4)
    from .base import _new, _obj, _bump
    m, t, b = _new('sea'); b.inputs['Base Color'].default_value = hx('#04141f' if night else '#0c4a63'); b.inputs['Roughness'].default_value = .09; v = _obj(t); _bump(t, b, t.math('ADD', t.noise(v, .9, 6, .4, .6), t.math('MULTIPLY', t.noise(v, .25, 3), 1.4)), .55, .8); return fastmesh('sea', V, F, m)
def night_sky(moon=(-.32, .93, .30), strength=1.):
    w = bpy.data.worlds.new('n'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); t = NT(w.node_tree); d = t.node('ShaderNodeTexCoord').outputs['Generated']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], d); mv = Vector(moon).normalized(); dt = t.node('ShaderNodeVectorMath', operation='DOT_PRODUCT'); t.set(dt.inputs[0], d); dt.inputs[1].default_value = mv; a = dt.outputs['Value']
    base = t.ramp(sp.outputs[2], [(0, hx('#2b5678')), (.16, hx('#143352')), (.6, hx('#060f22'))]); z = t.math('ADD', t.math('MAXIMUM', sp.outputs[2], 0), .14); cv = t.node('ShaderNodeCombineXYZ'); t.set(cv.inputs[0], t.math('DIVIDE', sp.outputs[0], z)); t.set(cv.inputs[1], t.math('DIVIDE', sp.outputs[1], z)); cl = t.noise(cv.outputs[0], 1.1, 8, .5, .6); gl = t.math('POWER', t.math('MAXIMUM', a, 0), 60.)
    c = t.mix(t.math('MULTIPLY', t.ramp(cl, [(.46, (0,)*3), (.66, (1,)*3)]), .75), base, t.mix(gl, hx('#1b3d5c'), hx('#a9c9de'))); st = t.node('ShaderNodeTexVoronoi'); t.set(st.inputs['Vector'], d); st.inputs['Scale'].default_value = 130; c = t.mix(t.math('MULTIPLY', t.math('LESS_THAN', st.outputs['Distance'], .035), t.ramp(cl, [(.40, (1,)*3), (.5, (0,)*3)])), c, (1.2, 1.3, 1.5, 1)); c = t.mix(t.math('MULTIPLY', gl, .55), c, hx('#9fc6e6')); nn = t.noise(d, 22, 4); disc = t.ramp(a, [(.99935, (0,)*3), (.99945, (1,)*3)]); c = t.mix(disc, c, t.ramp(nn, [(.4, (1.7, 1.65, 1.5)), (.6, (2.6, 2.5, 2.3))])); b = t.node('ShaderNodeBackground'); t.set(b.inputs[0], c); b.inputs[1].default_value = strength; o = t.node('ShaderNodeOutputWorld'); t.l.new(b.outputs[0], o.inputs[0])
