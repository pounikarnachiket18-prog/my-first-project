"""Terrain, atmosphere, light, garden + architecture kit."""
import bpy, math, numpy as np, os, random
from mathutils import Vector, Matrix, noise as mnoise
from . import materials as M, vegetation as V
A = os.path.join(os.path.dirname(__file__), "..", "..", "assets")
def link(o): bpy.context.scene.collection.objects.link(o); return o
def obj(name, me, loc=(0, 0, 0), rot=0, sc=1): o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler[2] = rot; o.scale = (sc,)*3 if np.ndim(sc) == 0 else sc; return o
# ---- heart plan (metres). Tip points +Y, toward the hill.
def heart(n=400, s=2.6):
    t = np.linspace(0, 2*np.pi, n, endpoint=False); return np.stack([16*np.sin(t)**3, -(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))], 1)*s
def inside(P, poly):
    x, y = P[:,0], P[:,1]; c = np.zeros(len(P), bool); j = len(poly)-1
    for i in range(len(poly)):
        a, b = poly[i], poly[j]; m = ((a[1] > y) != (b[1] > y)); c ^= m & (x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1]+1e-12)+a[0]); j = i
    return c
def dist_poly(P, poly):
    Q = np.roll(poly, -1, 0); d = np.full(len(P), 1e9)
    for a, b in zip(poly, Q): ab = b-a; t = np.clip(((P-a)@ab)/(ab@ab+1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(P-(a+t[:,None]*ab), axis=1))
    return d
HILL = (0, 620)
def height(x, y):
    """rolling country; flat near origin so sets sit level. Wren Hill at +Y."""
    x = np.asarray(x, float); y = np.asarray(y, float); r = np.hypot(x, y); f = np.clip((r-150)/260, 0, 1); f = f*f*(3-2*f)
    h = f*(9*np.sin(x*.0062+1)*np.cos(y*.0051)+6*np.sin(x*.013+y*.009)+3*np.sin(y*.021-x*.008))
    d2 = ((x-HILL[0]-10)/330)**2+((y-HILL[1])/210)**2; h += 118*np.exp(-d2*1.55)+34*np.exp(-(((x-330)/260)**2+((y-760)/200)**2)*1.4)+44*np.exp(-(((x+420)/300)**2+((y-820)/240)**2)*1.4)
    far = np.clip((r-900)/900, 0, 1); return h+far*70*(.6+.4*np.sin(np.arctan2(x, y)*7+1))
def terrain(near="lawn", size=2600, n=260):
    u = np.linspace(-1, 1, n); u = np.sign(u)*np.abs(u)**2.2*size; X, Y = np.meshgrid(u, u); Z = height(X, Y); P = np.stack([X, Y, Z], 2).reshape(-1, 3); i = np.arange(n*n).reshape(n, n); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], 2).reshape(-1, 4)
    m, nt, b = M.new("ground"); L = nt.links; g = M.N(nt, 'ShaderNodeNewGeometry'); pos = g.outputs[0]
    # near turf
    t1 = M.image(nt, "leafy_grass_col.jpg", M.scaled(nt, pos, .45)); n1 = M.noise(nt, .35, 4, pos); near_c = M.mix(nt, M.mix(nt, M.srgb("#587a2b"), M.srgb("#86a03f"), n1.outputs[0]), t1, .30)
    # field patchwork
    vo = M.N(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = .0095; warp = M.noise(nt, .004, 2, pos); av = M.N(nt, 'ShaderNodeVectorMath', operation='MULTIPLY_ADD'); L.new(warp.outputs[1], av.inputs[0]); av.inputs[1].default_value = (70, 70, 0); L.new(pos, av.inputs[2]); L.new(av.outputs[0], vo.inputs['Vector'])
    s = M.N(nt, 'ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], s.inputs[0]); fc = M.ramp(nt, s.outputs[0], [(0, M.srgb("#6f8f35")), (.25, M.srgb("#8ea848")), (.45, M.srgb("#5e8433")), (.62, M.srgb("#a9b45a")), (.80, M.srgb("#7b9a3d")), (.93, M.srgb("#d8c23a"))]); s2 = M.noise(nt, .05, 5, pos); fc = M.mix(nt, fc, M.srgb("#55762d"), M.ramp(nt, s2.outputs[0], [(.45, (0,)*3), (.75, (.5,)*3)]))
    ln = M.N(nt, 'ShaderNodeVectorMath', operation='LENGTH'); L.new(pos, ln.inputs[0]); mr = M.N(nt, 'ShaderNodeMapRange'); L.new(ln.outputs['Value'], mr.inputs[0]); mr.inputs[1].default_value = 130; mr.inputs[2].default_value = 200
    c = M.mix(nt, near_c, fc, mr.outputs[0]); L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .15
    me = bpy.data.meshes.new("terrain"); me.from_pydata(P.tolist(), [], F.tolist()); me.materials.append(m); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); return obj("Terrain", me)
def country(seed=5, view=None):
    """hedgerows, copses and far villages beyond the farm"""
    rng = np.random.default_rng(seed); P = []
    for k in range(150):   # hedgerow lines
        a = rng.uniform(-1, 1, 2)*[900, 1]; a = np.array([rng.uniform(-900, 900), rng.uniform(170, 1200)]); th = rng.choice([.2, 1.75])+rng.normal()*.15; L = rng.uniform(60, 190); q = a+np.outer(np.arange(0, L, 7.5)+rng.normal(size=len(np.arange(0, L, 7.5)))*1.5, [math.cos(th), math.sin(th)]); P.append(q)
    for k in range(34): a = np.array([rng.uniform(-900, 900), rng.uniform(260, 1300)]); P.append(a+rng.normal(size=(rng.integers(12, 60), 2))*rng.uniform(12, 30))
    P = np.vstack(P); hd = np.hypot((P[:,0]-10)/1.4, P[:,1]-HILL[1]); keep = (hd > 90) | (rng.random(len(P)) < .30); P = P[keep & (np.hypot(P[:,0], P[:,1]) > 260)]
    if view is not None: a = np.degrees(np.arctan2(P[:,0]-view[0], P[:,1]-view[1])); P = P[np.abs((a-view[2]+180) % 360-180) < view[3]]
    Z = height(P[:,0], P[:,1]); V.scatter("Country", [V.tree("oak", 50+i, 1500, lsize=3.4) for i in range(4)], np.column_stack([P, Z-.3]), (.7, 1.6), seed, amp=0, tilt=.03)
def sky(preset):
    H = dict(golden=("kloppenheim_06_puresky", .85, (1, .66, .36), 8.5, 24, .9), morning=("kloofendal_48d_partly_cloudy_puresky", .85, (1, .90, .74), 4.2, 38, 1.0), mist=("kloofendal_misty_morning_puresky", .8, (1, .84, .62), 3.6, 24, 1.0))[preset]
    s = bpy.context.scene; w = bpy.data.worlds.new("Sky"); s.world = w; nt = w.node_tree; bg = nt.nodes["Background"]; e = M.N(nt, 'ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.abspath(f"{A}/hdri/{H[0]}.hdr")); mp = M.N(nt, 'ShaderNodeMapping'); tc = M.N(nt, 'ShaderNodeTexCoord'); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = H[1]
    l = bpy.data.lights.new("Sun", 'SUN'); l.energy = H[3]; l.color = H[2]; l.angle = math.radians(H[5]); o = link(bpy.data.objects.new("Sun", l)); return dict(world=mp, bg=bg, sun=o, elev=H[4])
def aim_sun(sk, az, elev=None, hdri_rot=None):
    """az: compass direction the light comes FROM, degrees, 0=+Y, 90=+X"""
    e = math.radians(elev if elev is not None else sk["elev"]); a = math.radians(az); d = Vector((math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), math.sin(e))); sk["sun"].rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sk["world"].inputs['Rotation'].default_value[2] = math.radians(az-119 if hdri_rot is None else hdri_rot)
def haze(D=1500, col=(.62, .74, .86), strength=.75, warm=None, start=25):
    """aerial perspective baked into every material by view distance: noise free, no volumes"""
    for m in bpy.data.materials:
        if not m.node_tree or m.get("hz"): continue
        nt = m.node_tree; o = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not o or not o.inputs[0].links: continue
        m.cycles.emission_sampling = 'NONE'     # haze is not a light: stops Cycles building a light tree over every leaf, every frame
        src = o.inputs[0].links[0].from_socket; cd = M.N(nt, 'ShaderNodeCameraData'); a = M.N(nt, 'ShaderNodeMath', operation='SUBTRACT'); nt.links.new(cd.outputs['View Distance'], a.inputs[0]); a.inputs[1].default_value = start; mx = M.N(nt, 'ShaderNodeMath', operation='MAXIMUM'); nt.links.new(a.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = 0
        d = M.N(nt, 'ShaderNodeMath', operation='DIVIDE'); nt.links.new(mx.outputs[0], d.inputs[0]); d.inputs[1].default_value = -D; e = M.N(nt, 'ShaderNodeMath', operation='EXPONENT'); nt.links.new(d.outputs[0], e.inputs[0]); f = M.N(nt, 'ShaderNodeMath', operation='SUBTRACT'); f.inputs[0].default_value = 1; nt.links.new(e.outputs[0], f.inputs[1])
        lp = M.N(nt, 'ShaderNodeLightPath'); k = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(f.outputs[0], k.inputs[0]); nt.links.new(lp.outputs[0], k.inputs[1])
        em = M.N(nt, 'ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = strength; ms = M.N(nt, 'ShaderNodeMixShader'); nt.links.new(k.outputs[0], ms.inputs[0]); nt.links.new(src, ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], o.inputs[0]); m["hz"] = 1
def camera(loc, tgt, lens, fstop=None, focus=None, name="Cam"):
    c = bpy.data.cameras.new(name); o = link(bpy.data.objects.new(name, c)); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.clip_end = 6000; c.clip_start = .02; o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = o
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (Vector(tgt)-Vector(loc)).length
    return o
def keycam(o, f, loc, tgt, focus=None, lens=None):
    o.rotation_mode = 'QUATERNION'; o.location = loc; q = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y')
    if o.rotation_quaternion.dot(q) < 0: q.negate()
    o.rotation_quaternion = q; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
    if focus: o.data.dof.focus_distance = focus; o.data.dof.keyframe_insert("focus_distance", frame=f)
    if lens: o.data.lens = lens; o.data.keyframe_insert("lens", frame=f)
def render(rx, ry, spp, out=None, look='AgX - Medium High Contrast', exposure=0, threads=0):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transmission_bounces = 3; c.transparent_max_bounces = 6; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_light_tree = False
    r.resolution_x, r.resolution_y = rx, ry; r.use_persistent_data = True; r.fps = 24; s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure; r.image_settings.file_format = 'PNG'
    if threads: r.threads_mode = 'FIXED'; r.threads = threads
    if out: r.filepath = os.path.abspath(out)
# ---- props
def box(V_, F_, c, s, rot=None):
    o = len(V_); p = [(x*s[0]/2, y*s[1]/2, z*s[2]/2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    if rot: p = [tuple(rot@Vector(q)) for q in p]
    V_ += [(q[0]+c[0], q[1]+c[1], q[2]+c[2]) for q in p]; F_ += [tuple(o+i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
def tex(name, file, scale, tint=(1, 1, 1), rough=.9, bumpd=.02, moss=0, var=.0):
    m, nt, b = M.new(name)
    if not nt: return m
    L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); p = M.scaled(nt, tc.outputs['Object'], scale); im = M.image(nt, file+"_col.jpg", p); c = M.mix(nt, im, tint, 1., 'MULTIPLY'); g = M.N(nt, 'ShaderNodeRGBToBW'); L.new(im, g.inputs[0]); n = M.noise(nt, .7, 5, tc.outputs['Object'])
    if var: c = M.mix(nt, c, M.srgb("#c9a86a"), M.ramp(nt, n.outputs[0], [(.35, (0,)*3), (.7, (var,)*3)]))
    if moss: c = M.mix(nt, c, M.srgb("#6d7a34"), M.ramp(nt, n.outputs[0], [(.5, (0,)*3), (.72, (moss,)*3)]))
    L.new(c, b.inputs['Base Color']); L.new(M.bump(nt, g.outputs[0], .8, bumpd), b.inputs['Normal']); b.inputs['Roughness'].default_value = rough; return m
def brand_plaque(parent, loc, w=.27, rot=(math.radians(102), 0, math.pi)):
    """Just KnowIt logo engraved on an aged brass plate (in-world branding, never an overlay)"""
    h = w*.50; V_, F_ = [], []; box(V_, F_, (0, 0, 0), (w, h, .006)); me = bpy.data.meshes.new("plaque"); me.from_pydata(V_, [], F_); m, nt, b = M.new("brass_logo")
    if nt:
        L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); mp = M.N(nt, 'ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0]); lw = w*.86; lh = lw*342/791; mp.inputs['Scale'].default_value = (1/lw, 1/lh, 1); mp.inputs['Location'].default_value = (.5, .5, 0)
        i = M.N(nt, 'ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.abspath(A+"/brand/justknowit-white.png"), check_existing=True); i.extension = 'CLIP'; L.new(mp.outputs[0], i.inputs[0]); n = M.noise(nt, 30, 4, tc.outputs['Object'])
        sz = M.N(nt, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sz.inputs[0]); up = M.N(nt, 'ShaderNodeMath', operation='GREATER_THAN'); L.new(sz.outputs[2], up.inputs[0]); up.inputs[1].default_value = 0; al = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(up.outputs[0], al.inputs[0]); L.new(i.outputs['Alpha'], al.inputs[1]); br = M.mix(nt, M.srgb("#a87a2c"), M.srgb("#d9ae55"), n.outputs[0]); L.new(M.mix(nt, br, (.022, .014, .008), al.outputs[0]), b.inputs['Base Color']); b.inputs['Metallic'].default_value = .75; b.inputs['Roughness'].default_value = .38; L.new(M.bump(nt, al.outputs[0], -.6, .002), b.inputs['Normal'])
    me.materials.append(m); o = link(bpy.data.objects.new("Plaque", me)); o.parent = parent; o.location = loc; o.rotation_euler = rot; bv = o.modifiers.new("b", 'BEVEL'); bv.width = .002; bv.segments = 2; return o
def bench(loc=(0, 0, 0), rot=0):
    """Arthur's bench: arched back rail, two-seat, curved oak arms. Sitter faces -Y in local space."""
    W = 1.42; V_, F_ = [], []; X = Matrix.Rotation(math.radians(-12), 3, 'X')
    for i in range(4): box(V_, F_, (0, -.20+i*.115, .440+.004*(i-1.5)**2), (W, .104, .030))
    for sx in (-1, 1):
        box(V_, F_, (sx*(W/2-.05), -.23, .215), (.065, .065, .43)); box(V_, F_, (sx*(W/2-.05), .185, .215), (.065, .065, .43)); box(V_, F_, (sx*(W/2-.05), .245, .60), (.065, .055, .42), X); box(V_, F_, (sx*(W/2-.05), -.02, .395), (.05, .48, .06)); box(V_, F_, (sx*(W/2-.05), -.255, .535), (.05, .05, .20))
        for k in range(7): t = k/6; box(V_, F_, (sx*(W/2-.05), -.29+.52*t, .645+.030*math.sin(t*math.pi)), (.085, .10, .030), Matrix.Rotation(math.cos(t*math.pi)*.17, 3, 'X'))
    for k in range(13):   # slats + arched top rail
        t = k/12*2-1; x = t*(W/2-.09); h = .30+.135*(1-t*t); 
        if 0 < k < 12: box(V_, F_, (x, .245+h*.10, .47+h/2), (.036, .018, h), X)
    for k in range(24):
        t = (k+.5)/24*2-1; x = t*(W/2-.03); z = .80+.135*(1-t*t); sl = -.27*t/(W/2); box(V_, F_, (x, .262+(z-.6)*.18, z), (.075, .046, .085), Matrix.Rotation(-math.atan(sl), 3, 'Y')@X)
    box(V_, F_, (0, .222, .49), (W-.10, .03, .055), X)
    me = bpy.data.meshes.new("bench"); me.from_pydata(V_, [], F_); m, nt, b = M.new("oakwood")
    if nt:
        L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); mp = M.N(nt, 'ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (2.2, 26, 26); n = M.noise(nt, 1.6, 6, mp.outputs[0]); c = M.ramp(nt, n.outputs[0], [(.28, M.srgb("#5b4631")), (.5, M.srgb("#957652")), (.72, M.srgb("#b59a72"))]); n2 = M.noise(nt, 6, 4, tc.outputs['Object']); c = M.mix(nt, c, M.srgb("#8d9072"), M.ramp(nt, n2.outputs[0], [(.52, (0,)*3), (.75, (.55,)*3)])); L.new(c, b.inputs['Base Color']); L.new(M.bump(nt, n.outputs[0], .45, .004), b.inputs['Normal']); b.inputs['Roughness'].default_value = .72
    me.materials.append(m); o = obj("Bench", me, loc, rot); bv = o.modifiers.new("bv", 'BEVEL'); bv.width = .005; bv.segments = 2; brand_plaque(o, (0, .362, .845), .25); return o
def tower(loc, sc=1):
    """Wren Hill's round stone dovecote + cottage: Clara's childhood landmark"""
    V_, F_ = [], []; n = 28
    def lathe(pr, cx=0, cy=0):
        o = len(V_)
        for r, z in pr: V_.extend([(cx+r*math.cos(6.283*i/n), cy+r*math.sin(6.283*i/n), z) for i in range(n)])
        F_.extend([(o+a*n+i, o+a*n+(i+1) % n, o+(a+1)*n+(i+1) % n, o+(a+1)*n+i) for a in range(len(pr)-1) for i in range(n)])
    lathe([(3.4, -2), (3.3, 3), (3.1, 8.2), (3.35, 8.3), (3.35, 8.6)]); k = len(F_); lathe([(3.9, 8.4), (2.2, 10.6), (.75, 12.6), (.75, 13.6), (1.0, 13.7), (.02, 15.2)])
    me = bpy.data.meshes.new("dovecote"); me.from_pydata(V_, [], F_); me.materials.append(tex("limestone", "white_sandstone_bricks_03", .45, (1.0, .84, .58), var=.35)); me.materials.append(tex("stoneslate", "grey_roof_tiles_02", .5, (.95, .82, .66), moss=.4)); me.polygons.foreach_set("material_index", [0]*k+[1]*(len(F_)-k)); me.polygons.foreach_set("use_smooth", np.ones(len(F_), bool)); return obj("Dovecote", me, loc, 0, sc)
def cottage(loc, rot=0, w=8.5, d=5.4, h=4.6, pitch=52, gables=1, seed=0, door="#7f9a8c", chim=(1, -1), porch=True):
    """Parametric Cotswold house: coursed limestone, steep stone-slate roof, gabled dormers, mullions, dressed quoins."""
    r = random.Random(seed); col = bpy.data.collections.new(f"Cottage{seed}"); G = {k: ([], []) for k in ("wall", "roof", "trim", "glass", "frame", "door")}
    def B(k, c, s, R=None): box(*G[k], c, s, R)
    def poly(k, pts): V_, F_ = G[k]; o = len(V_); V_.extend(pts); F_.append(tuple(range(o, o+len(pts))))
    rise = math.tan(math.radians(pitch))*d/2; H = h
    B("wall", (0, 0, H/2-.3), (w, d, H+.6))
    for s in (-1, 1): poly("wall", [(s*w/2, -d/2, H), (s*w/2, d/2, H), (s*w/2, 0, H+rise)][::s])
    def roof(cx, cy, W, D, base, ax, ov=.28):
        ri = math.tan(math.radians(pitch))*D/2; L = math.hypot(D/2, ri); n = max(8, int(L/.22))
        for s in (-1, 1):     # stepped courses of slate
            for i in range(n):
                t = (i+.5)/n; off = s*(D/2+ov*.6)*(1-t); z = base+ri*t-ov*.6*math.tan(math.radians(pitch))*(1-t)+.05; an = math.atan2(ri, D/2); cs = max(5, int(W/.34)); jx = r.random()*.3
                for q in range(cs):
                    x = -W/2-ov*.5+(W+ov)*(q+.5)/cs; wd = (W+ov)/cs*.96; c = (cx+x, cy+off, z+r.gauss(0, .008)) if ax == 'x' else (cx+off, cy+x, z+r.gauss(0, .008)); R = Matrix.Rotation(-s*an*-1 if ax == 'x' else 0, 3, 'X') if ax == 'x' else Matrix.Rotation(s*an, 3, 'Y'); R = R@Matrix.Rotation(r.gauss(0, .015), 3, 'Z'); B("roof", c, (wd, L/n*1.55, .035) if ax == 'x' else (L/n*1.55, wd, .035), R)
        B("roof", (cx, cy, base+ri+.09), (W+ov, .22, .10) if ax == 'x' else (.22, W+ov, .10))
    roof(0, 0, w, d, H, 'x')
    def window(x, y, z, ww, hh, nm=2):
        B("trim", (x, y-.03, z+hh/2+.09), (ww+.34, .16, .16)); B("trim", (x, y-.06, z-hh/2-.06), (ww+.30, .20, .11)); B("glass", (x, y+.0, z), (ww, .03, hh))
        for s in (-1, 1): B("trim", (x+s*(ww/2+.07), y-.03, z), (.15, .14, hh+.02))
        for i in range(1, nm): B("trim", (x-ww/2+ww*i/nm, y-.04, z), (.075, .12, hh))
        for i in range(nm):
            for k in (.33, .66): B("frame", (x-ww/2+ww*(i+.5)/nm, y-.022, z-hh/2+hh*k), (ww/nm-.07, .02, .022))
            B("frame", (x-ww/2+ww*(i+.5)/nm, y-.022, z), (.022, .02, hh))
    f = -d/2; xs = [w*(i+.5)/(gables+1)-w/2+ (w/(gables+1))*.0 for i in range(gables+1)]; dx = xs[r.randrange(len(xs))]*.0+(w*.05)
    for i, x in enumerate([-w*.32, w*.32]+([0] if w > 11 else [])): window(x, f, 1.45, 1.35, 1.15, 3); window(x, f, 3.65, 1.05, .95, 2)
    for i in range(gables):   # front wall gable
        gx = -w*.32 if gables == 1 else (-w*.32, w*.32)[i % 2]; gw = 2.9; ri = math.tan(math.radians(pitch))*gw/2
        B("wall", (gx, f+.35, H+.2), (gw, .8, .5)); poly("wall", [(gx-gw/2, f-.05, H+.4), (gx+gw/2, f-.05, H+.4), (gx, f-.05, H+.4+ri)]); B("wall", (gx, f+.15, H/2), (gw, .4, H+.8)); roof(gx, f+1.0, 2.2, gw, H+.4, 'y', .22); window(gx, f-.05, H+.85, .75, .8, 2); window(gx, f-.05, 1.45, 1.35, 1.15, 3); window(gx, f-.05, 3.45, 1.15, 1.0, 2)
    B("trim", (dx, f-.05, 1.12), (1.32, .22, 2.4)); B("door", (dx, f-.13, 1.05), (.98, .12, 2.1)); 
    for k in range(5): B("door", (dx-.39+.195*k, f-.20, 1.05), (.17, .03, 2.05))
    B("frame", (dx+.33, f-.23, 1.02), (.05, .04, .05)); B("trim", (dx, f-.45, .06), (1.6, .8, .14))
    if porch:
        for s in (-1, 1): B("trim", (dx+s*.78, f-.42, 2.38), (.10, .7, .12), Matrix.Rotation(-.0, 3, 'X'))
        for s in (-1, 1):
            for q in range(5): B("roof", (dx+s*(.98-.22*q)*1.0, f-.42, 2.45+.17*q), (.30, .92, .04), Matrix.Rotation(s*.65, 3, 'Y'))
    for s in (-1, 1):
        for k in range(int(H/.36)): B("trim", (s*(w/2-.13), f-.015, .18+k*.36), (.34 if k % 2 else .22, .07, .32))
    for s in chim: B("wall", (s*(w/2-.45), 0, H+rise+.35), (.8, .95, 2.2)); B("trim", (s*(w/2-.45), 0, H+rise+1.4), (.96, 1.1, .16)); [B("door", (s*(w/2-.45), y, H+rise+1.7), (.24, .24, .5)) for y in (-.25, .25)]
    mt = dict(wall=tex("cotswold_wall", "rustic_stone_wall_02", .38, (1.95, 1.62, 1.12), var=.45, bumpd=.05), roof=tex("stoneslate_c", "grey_roof_tiles_02", .5, (1.9, 1.62, 1.25), moss=.45, var=.2), trim=tex("dressed_stone", "sandstone_brick_wall_01", .05, (2.1, 1.85, 1.45), var=.25, bumpd=.005), glass=M.simple("winglass", (.03, .045, .05), .04), frame=M.simple("winframe", (.75, .73, .66), .5), door=M.simple("door"+door, M.srgb(door), .45)); out = []
    R = Matrix.Translation(loc)@Matrix.Rotation(rot, 4, 'Z')
    for k, (V_, F_) in G.items():
        if not V_: continue
        me = bpy.data.meshes.new(k); me.from_pydata(V_, [], F_); me.materials.append(mt[k]); o = link(bpy.data.objects.new(f"cot{seed}_{k}", me)); o.matrix_world = R; out.append(o)
        if k in ("trim", "roof", "door"): b = o.modifiers.new("b", 'BEVEL'); b.width = .012; b.segments = 1
    return out
def drywall(p0, p1, h=.95, seed=0):
    r = random.Random(seed); p0, p1 = Vector(p0), Vector(p1); L = (p1-p0).length; d = (p1-p0)/L; an = math.atan2(d.y, d.x); V_, F_ = [], []; z = 0
    while z < h:
        hh = r.uniform(.08, .14); x = 0
        while x < L: w = r.uniform(.18, .46); c = p0+d*(x+w/2); box(V_, F_, (c.x+r.gauss(0, .012), c.y+r.gauss(0, .012), c.z+z+hh/2), (w*.97, .36-.10*z/h, hh*.96), Matrix.Rotation(an+r.gauss(0, .03), 3, 'Z')@Matrix.Rotation(r.gauss(0, .03), 3, 'Y')); x += w
        z += hh
    x = 0
    while x < L: w = r.uniform(.07, .13); c = p0+d*(x+w/2); box(V_, F_, (c.x, c.y, c.z+z+.10), (w*.9, .34, r.uniform(.2, .28)), Matrix.Rotation(an+r.gauss(0, .05), 3, 'Z')@Matrix.Rotation(r.gauss(0, .1), 3, 'Y')); x += w
    me = bpy.data.meshes.new("drywall"); me.from_pydata(V_, [], F_); me.materials.append(tex("drystone", "white_sandstone_bricks_03", .07, (1.05, .86, .60), var=.3, moss=.45, bumpd=.012)); o = obj("DryWall", me); b = o.modifiers.new("b", 'BEVEL'); b.width = .014; b.segments = 1; return o
# ---- the Heart Garden
def heart_garden(cam_xy=(0, 0), detail=1.0, seed=3, forest=6000, near_r=16, flower_far=True, carpet=False, view=None, bare=None, even=False):
    """even: planting evened out for a climb above the near flowers (no gaps, no ring where near meets far); bare=(x,y,r): worked soil, nothing grows; view=(x,y,heading_deg,halfangle): dense detail only inside the camera wedge"""
    if view is not None and __import__("os").environ.get("WIDE"): view = (*view[:3], view[3]+14)      # the 16:9 cut sees further to the sides
    if os.environ.get("LITE"): terrain(); return
    rng = np.random.default_rng(seed); H = heart(); terrain(); c = np.array(cam_xy, float)
    def ok(P, m=.0):   # path + bench clearing kept mown
        a = (np.abs(P[:,0]) < .75+m+.12*np.sin(P[:,1]*1.3)) & (P[:,1] < 1.2) & (P[:,1] > -40); b = np.hypot(P[:,0], (P[:,1])*1.0) < 1.75+m; return ~(a | b)
    def wedge(P): return wedge0(P) & (np.hypot(P[:,0]-bare[0], P[:,1]-bare[1]) > bare[2]*rng.uniform(.8, 1.15, len(P)) if bare else True)
    def wedge0(P):
        if view is None: return np.ones(len(P), bool)
        d = P-np.array(view[:2]); a = np.degrees(np.arctan2(d[:,0], d[:,1])); q = (a-view[2]+180) % 360-180; return (np.abs(q) < view[3]) | (np.hypot(*d.T) < 1.2)
    def pts(n, r0, r1, p=1.0): r = r0+(r1-r0)*rng.random(n)**p; a = rng.uniform(0, 6.283, n); return c+np.stack([r*np.cos(a), r*np.sin(a)], 1)
    def ins(P): return P[inside(P, H*.985) & wedge(P)]
    def depth(P): return dist_poly(P, H)/27.        # 0 at the hedge, about 1 in the heart of it
    drift = lambda P: np.array([mnoise.noise(Vector((x*.16, y*.16, 3.1))) for x, y in P])
    # daffodils: hi-res near, lo-res to the hedge
    P = ins(pts(int(17000*detail), .3, near_r, .62)); P = P[ok(P) & (drift(P) > -.42)]
    if even: rE = np.random.default_rng(140); D = 150000*detail/np.prod(np.ptp(H, axis=0)); near_d = lambda r: int(17000*detail)/.62/6.283*r**(1/.62-2)/near_r**(1/.62); r = np.hypot(*(P-c).T); w = np.clip((r-near_r*.45)/(near_r*.45), 0, 1); P = P[rE.random(len(P)) < 1-w*(1-np.minimum(1, D/near_d(r)))]; print("density", D, near_d(near_r))
    V.scatter("DaffNear", [V.daffodil(i) for i in range(9)], np.column_stack([P, np.zeros(len(P))]), (.82, 1.18), 1, amp=.13, yaw=None)
    Q = rng.uniform(H.min(0), H.max(0), (int(150000*detail), 2)); Q = ins(Q); Q = Q[(np.hypot(*(Q-c).T) > near_r*(1 if even else .93)) & ok(Q)]
    if carpet:      # planted in bands: violet along the hedge, white narcissi, then lemon deepening to gold
        dq = depth(Q)+.035*rng.normal(size=len(Q)); vi, wh = Q[dq < .10], Q[(dq >= .10) & (dq < .25)]; Q = Q[dq >= .25]; V.scatter("Violets", [V.bluebell(i) for i in range(5)], np.column_stack([vi, np.zeros(len(vi))]), (1.1, 1.6), 22, amp=.08); V.scatter("Narcissi", [V.daffodil(i, False) for i in (2, 5, 8)], np.column_stack([wh, np.zeros(len(wh))]), (.95, 1.35), 23, amp=.10)
    V.scatter("DaffFar", [V.daffodil(i, False) for i in range(9)], np.column_stack([Q, np.zeros(len(Q))]), (.95, 1.35), 2, amp=.10)
    P = pts(int(52000*detail), .2, near_r*1.25, .75); P = P[wedge(P)]; o = ok(P, .15); V.scatter("GrassTall", [V.grass(i, .19) for i in range(6)], np.column_stack([P[o], np.zeros(o.sum())]), (.7, 1.2), 3, amp=.18); 
    P = pts(int(60000*detail), .2, near_r*1.2, .75); P = P[wedge(P)]; o = ~ok(P, .35); V.scatter("GrassMown", [V.grass(20+i, .055, 34, .07) for i in range(5)], np.column_stack([P[o], np.zeros(o.sum())]), (.8, 1.2), 4, amp=.06)
    P = pts(int(900*detail), .4, near_r, .7); P = P[wedge(P)]; o = ~ok(P, .2); V.scatter("Daisies", [V.daisy(i, H=.07) for i in range(4)], np.column_stack([P[o], np.zeros(o.sum())]), (.7, 1.1), 5, amp=.06)
    if carpet:     # colour seen between blooms from height
        m, nt, b = M.new("carpet")
        if nt:
            g = M.N(nt, 'ShaderNodeNewGeometry'); n1 = M.noise(nt, 9, 2, g.outputs[0]); n2 = M.noise(nt, .22, 4, g.outputs[0]); c2 = M.mix(nt, M.srgb("#7c8f22"), (1.0, .60, .0), M.ramp(nt, n1.outputs[0], [(.40, (.25,)*3), (.52, (1,)*3)])); c2 = M.mix(nt, c2, (1.0, .74, .10), M.ramp(nt, n2.outputs[0], [(.52, (0,)*3), (.72, (.35,)*3)])); n3 = M.noise(nt, .85, 5, g.outputs[0]); c2 = M.mix(nt, c2, M.srgb("#8f8a1c"), M.ramp(nt, n3.outputs[0], [(.46, (0,)*3), (.64, (.7,)*3)])); at_ = M.N(nt, 'ShaderNodeAttribute'); at_.attribute_name = "band"; c3 = M.ramp(nt, at_.outputs['Fac'], [(.0, M.srgb("#7d5fae")), (.09, M.srgb("#a588cc")), (.13, M.srgb("#f3e9dc")), (.22, M.srgb("#fbf3dc")), (.30, M.srgb("#ffe27a")), (.50, M.srgb("#ffc020")), (.85, M.srgb("#f58a12"))]); c2 = M.mix(nt, c3, M.srgb("#5f7a2a"), M.ramp(nt, n1.outputs[0], [(.36, (.55,)*3), (.50, (0,)*3)])); c2 = M.mix(nt, c2, M.srgb("#6f7f2a"), M.ramp(nt, n3.outputs[0], [(.52, (0,)*3), (.72, (.35,)*3)])); nt.links.new(c2, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9
        hh = H*.975; me = bpy.data.meshes.new("carpet"); st = .5 if carpet is True else carpet; h_ = st/2; zc = .25 if carpet is True else .14; q = np.arange(-50, 50, st); XX, YY = np.meshgrid(q, q); CP = np.stack([XX.ravel(), YY.ravel()], 1); CP = CP[inside(CP, hh) & ok(CP)]
        me.from_pydata([(x+a, y+b_, zc) for x, y in CP for a, b_ in ((-h_, -h_), (h_, -h_), (h_, h_), (-h_, h_))], [], [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(len(CP))]); bd = depth(CP)+.03*rng.normal(size=len(CP)); at = me.attributes.new("band", 'FLOAT', 'POINT'); at.data.foreach_set("value", np.repeat(np.clip(bd, 0, 1), 4)); me.materials.append(m); obj("Carpet", me)
    if even:      # own generator, so everything already planted stays where it is
        r2 = np.random.default_rng(141); E = r2.uniform(-near_r, near_r, (int(D*4*near_r**2), 2))+c; r = np.hypot(*(E-c).T); E = E[(r < near_r) & (r > 1.7)]; E = E[inside(E, H*.985)]; E = E[ok(E, .05)]; r = np.hypot(*(E-c).T)
        have = near_d(r)*(drift(E) > -.42); E = E[r2.random(len(E)) < 1-have/D]; de = depth(E)+.035*r2.normal(size=len(E)); wh = E[(de >= .08) & (de < .25)]; E = E[de >= .25]; print("evened", len(E), len(wh))
        V.scatter("DaffEven", [V.daffodil(i) for i in range(9)], np.column_stack([E, np.zeros(len(E))]), (.9, 1.25), 31, amp=.12); V.scatter("NarcEven", [V.daffodil(i) for i in (2, 5, 8)], np.column_stack([wh, np.zeros(len(wh))]), (.9, 1.25), 32, amp=.12)
        R0, R1 = near_r*1.25, near_r*2.1; G = r2.uniform(-R1, R1, (int(48*4*R1**2), 2))+c; r = np.hypot(*(G-c).T); G = G[(r > R0) & (r2.random(len(G)) < (R1-r)/(R1-R0))]; G = G[inside(G, H*.985)]; G = G[ok(G, .15)]; V.scatter("GrassFade", [V.grass(i, .19) for i in range(6)], np.column_stack([G, np.zeros(len(G))]), (.7, 1.2), 33, amp=.12)
    # hedge
    k = np.linspace(0, len(H), 460, endpoint=False).astype(int); E = np.vstack([H[k % len(H)]*1.0+rng.normal(size=(460, 2))*.12, H[k % len(H)]*1.018+rng.normal(size=(460, 2))*.12]); E = E[~((np.abs(E[:,0]) < 1.0) & (E[:,1] < 0))]; V.scatter("Hedge", [V.shrub(i, "hedge", .8, 1500) for i in range(5)], np.column_stack([E, np.zeros(len(E))]), (1.0, 1.25), 6, amp=.02, tilt=.05)
    # 6,000 oaks on a hand-planted jittered grid
    R = 2.9*math.sqrt(forest)*1.13; g = np.arange(-R, R, 6.0); X, Y = np.meshgrid(g, g); T = np.stack([X.ravel(), Y.ravel()], 1)+rng.normal(size=(X.size, 2))*.55; T[:,1] += 10
    T = T[~inside(T, H*1.075)]; T = T[np.argsort(np.hypot(T[:,0], T[:,1]*.95+rng.normal(size=len(T))*4))][:forest]
    if carpet:      # a ring of blossom stands between the oaks and the hedge
        dT = dist_poly(T, H); T = T[dT > 11.5]; L_ = np.cumsum(np.r_[0, np.hypot(*np.diff(np.vstack([H, H[:1]]), axis=0).T)]); q = np.arange(0, L_[-1], 3.1); nx = np.roll(H, -1, 0)-np.roll(H, 1, 0); nx = np.stack([nx[:,1], -nx[:,0]], 1)/np.hypot(*nx.T)[:,None]; sg = 1 if not inside(H[:1]+nx[:1]*2, H)[0] else -1; O = H+sg*nx*6.0; C_ = np.stack([np.interp(q, L_, np.r_[O[:,j], O[0, j]]) for j in (0, 1)], 1)+rng.normal(size=(len(q), 2))*.9; C_ = C_[(dist_poly(C_, H) > 4.2) & ~inside(C_, H)]; V.SPEC["blossom"] = {**V.SPEC["cherry"], "col": ("#f3a9c0", "#fff0f3")}; V.scatter("Blossom", [V.tree("blossom", 5+i, 9000, lsize=1.05) for i in range(4)], np.column_stack([C_, np.zeros(len(C_))]), (1.0, 1.55), 27, amp=0, tilt=.03)
    if view is not None:   # ground shots: only oaks that can be seen or can throw shade in frame
        dd = np.array([dist_poly(T, H)]).ravel(); w0 = wedge(T); T = T[(dd < 16) | (w0 & (dd < 34))]
    nr = np.hypot(*(T-c).T); hi = nr < (0 if V.STATIC else 75)
    ts = 1.0; Z = height(T[:,0], T[:,1]); hi.any() and V.scatter("OaksNear", [V.tree("oak", 10+i, 22000) for i in range(5)], np.column_stack([T, Z])[hi], (.85*ts, 1.15*ts), 7, amp=.006, tilt=.03); V.scatter("OaksFar", [V.tree("oak", 20+i, 2600, lsize=2.5) for i in range(5)], np.column_stack([T, Z])[~hi], (.85*ts, 1.15*ts), 8, amp=0, tilt=.03)
    return dict(heart=H, trees=len(T))
def gate(loc=(0, 0, 0), rot=0, w=3.1, h=1.16):
    """five-bar field gate in weathered oak, with posts"""
    V_, F_ = [], []; zs = [.16, .36, .58, .82, h-.045]
    for i, z in enumerate(zs): box(V_, F_, (0, 0, z), (w, .034 if i < 4 else .062, .085 if i < 4 else .09))
    for x in (-w/2+.045, w/2-.045, 0): box(V_, F_, (x, -.028, (h+.12)/2), (.09, .034, h-.06))
    L = math.hypot(w/2, h-.3); an = math.atan2(h-.3, w/2)
    for s in (-1, 1): box(V_, F_, (s*w/4, .028, .60), (L, .026, .075), Matrix.Rotation(-s*an if s < 0 else -an, 3, 'Y') if False else Matrix.Rotation(s*an, 3, 'Y'))
    for s in (-1, 1): box(V_, F_, (s*(w/2+.14), 0, .62), (.17, .17, 1.52)); box(V_, F_, (s*(w/2+.14), 0, 1.40), (.13, .13, .06))
    m = bpy.data.materials.get("oakwood")
    if not m: tmp = bench((0, 0, -50)); m = tmp.data.materials[0]; [bpy.data.objects.remove(c) for c in list(tmp.children)]; bpy.data.objects.remove(tmp)
    me = bpy.data.meshes.new("gate"); me.from_pydata(V_, [], F_); me.materials.append(m); o = obj("Gate", me, loc, rot); b = o.modifiers.new("b", 'BEVEL'); b.width = .007; b.segments = 2; return o
