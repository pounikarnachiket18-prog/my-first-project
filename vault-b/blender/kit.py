"""Blender helpers: photo-scanned materials, relief surfaces, lathed brass, lamps"""
import bpy, os, math, numpy as np, relief as RL
from mathutils import Matrix, Vector
PH = os.environ['PH']; M = {}
class N:
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); M[name] = s.m
    def n(s, ty, inp=None, out=0, **kw):
        d = s.t.nodes.new('ShaderNode' + ty); [setattr(d, k, v) for k, v in kw.items()]
        for k, v in (inp or {}).items():
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, d.inputs[k])
            else: d.inputs[k].default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and d.inputs[k].type == 'RGBA' else v
        return d.outputs[out] if out is not None else d
    def ma(s, op, a, b=0.): return s.n('Math', {0: a, 1: b}, operation=op)
    def ramp(s, x, a, b): return s.n('MapRange', {0: x, 1: a, 2: b}, interpolation_type='SMOOTHSTEP')
    def mix(s, f, a, b, mode='MIX'): return s.n('Mix', {0: f, 6: a, 7: b}, 2, data_type='RGBA', blend_type=mode)
    def img(s, f, vec, col=True, box=.25): t = s.n('TexImage', {'Vector': vec}, None); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = 'sRGB' if col else 'Non-Color'; t.projection = 'BOX'; t.projection_blend = box; return t.outputs[0]
    def pos(s, k=1.): return s.n('VectorMath', {0: s.n('NewGeometry'), 1: (k, k, k) if not hasattr(k, '__len__') else tuple(k)}, operation='MULTIPLY')
    def noise(s, p, sc, de=5, ro=.6): return s.n('TexNoise', {'Vector': p, 'Scale': sc, 'Detail': de, 'Roughness': ro})
    def attr(s, a): return s.n('Attribute', out=2, attribute_name=a)
    def bump(s, h, st, d): return s.n('Bump', {'Height': h, 'Strength': st, 'Distance': d})
    def bsdf(s, c, r, me=0., nrm=None, **k): i = {'Base Color': c, 'Roughness': r, 'Metallic': me, **k}; i.update({'Normal': nrm} if nrm else {}); return s.n('BsdfPrincipled', i)
    def out(s, b): s.t.links.new(b, s.t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return s.m
def materials():
    def stone(name, tex, sc, tint, wet=0., grime=.8, light=(.40, .36, .30), bs=.5):
        s = N(name); p = s.pos(sc); f = f'{PH}/{tex}/'; t = s.img(f + 'Diffuse.jpg', p); c = s.mix(1., s.mix(.72, t, s.n('RGBToBW', {0: t})), tuple(v * 1.12 for v in tint), 'MULTIPLY'); w = s.attr('w'); q = s.pos(); c = s.mix(s.ma('MULTIPLY', s.ramp(s.noise(q, .9, 5, .65), .45, .72), .45), c, tuple(v * .45 for v in tint)); c = s.mix(s.ma('MULTIPLY', s.ramp(w, .0, -.7), grime), c, (.018, .013, .009)); c = s.mix(s.ma('MULTIPLY', s.ramp(w, .15, .9), .42), c, light)
        r = s.ma('SUBTRACT', s.n('MapRange', {0: s.img(f + 'Rough.jpg', p, False), 3: .55, 4: .95}), s.ma('MULTIPLY', s.ramp(s.noise(q, .7, 4), .42, .66), wet)); h = s.ma('ADD', s.img(f + 'Displacement.jpg', p, False), s.ma('MULTIPLY', s.noise(q, 60., 4, .7), .25)); s.out(s.bsdf(c, r, nrm=s.bump(h, bs, .012), **{'Specular IOR Level': .4}))
    stone('granite', 'granite_wall', .55, (.60, .57, .53)); stone('carved', 'worn_rock_natural_01', .9, (.56, .53, .48), light=(.50, .46, .40), bs=.35); stone('floor', 'granite_wall', .7, (.40, .37, .34), wet=.55, bs=.25)
    def metal(name, tex, sc, dark, edge, rust, ra=(.50, .26), rk=.55):
        s = N(name); p = s.pos(sc); q = s.pos(); f = f'{PH}/{tex}/'; w = s.attr('w'); t = s.img(f + 'Diffuse.jpg', p); n = s.noise(q, 3.2, 6, .68); k = s.ma('MULTIPLY', s.ramp(n, .44, .66), rust); c = s.mix(k, dark, s.mix(1., t, (.80, .62, .50), 'MULTIPLY')); c = s.mix(s.ma('MULTIPLY', s.ramp(w, .05, -.6), .85), c, (.012, .009, .007)); e = s.ma('MULTIPLY', s.ramp(w, .10, .75), s.ramp(s.noise(q, 22., 4), .30, .52)); c = s.mix(e, c, edge)
        me = s.ma('SUBTRACT', 1., s.ma('MULTIPLY', k, .75)); r = s.ma('ADD', s.n('MapRange', {0: e, 3: ra[0], 4: ra[1]}), s.ma('MULTIPLY', s.ma('SUBTRACT', s.noise(q, 35., 4), .5), .30)); h = s.ma('ADD', s.img(f + 'Displacement.jpg', p, False), s.ma('MULTIPLY', s.noise(q, 90., 3), .4)); s.out(s.bsdf(c, r, me, s.bump(h, rk, .0022)))
    metal('iron', 'rusty_metal_04', 1.6, (.085, .066, .050), (.62, .42, .22), .60); metal('strap', 'rusty_metal_02', 2.5, (.06, .052, .046), (.40, .31, .22), .75); metal('brass', 'rusty_metal_02', 3., (.62, .38, .12), (.95, .66, .28), .10, (.30, .16), .12)
    s = N('gold'); q = s.pos(); s.out(s.bsdf(s.mix(s.ramp(s.attr('w'), 0, -.6), (.95, .60, .18), (.25, .10, .02)), .22, 1., s.bump(s.noise(q, 60, 4), .15, .002)))
    s = N('flame'); z = s.n('SeparateXYZ', {0: s.n('TexCoord', out=0)}, 2); c = s.mix(s.ramp(z, .15, .85), (1., .62, .20), (1., .30, .04)); s.out(s.n('Emission', {0: c, 1: 34.})); s = N('wick'); s.out(s.bsdf((.02, .015, .01), .9)); s = N('oil'); s.out(s.bsdf((.35, .20, .03), .05)); s = N('dark'); s.out(s.bsdf((.004, .004, .004), 1.))
def grid(name, P, wv, mat, keep=None):
    """P (ny,nx,3) points"""
    ny, nx = P.shape[:2]; i = np.arange(ny * nx).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).astype(np.int32); F = F[keep.ravel()] if keep is not None else F; me = bpy.data.meshes.new(name); me.vertices.add(ny * nx); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); a = me.attributes.new('w', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(wv, np.float32).ravel()); me.update(calc_edges=True); me.materials.append(M[mat]); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def relief(name, R, mat, o, ux, uy, un, skirt=.0, cut=False):
    """place a relief: origin o = bottom middle, ux/uy the width/height directions, un its outward normal"""
    H = R.H.copy(); X, Y = R.X.copy(), R.Y.copy(); w = RL.wear(R.H, R.st)
    if skirt: X = np.pad(X, 1, 'edge'); Y = np.pad(Y, 1, 'edge'); H = np.pad(H, 1, constant_values=-skirt); w = np.pad(w, 1, 'edge')
    P = np.array(o, float) + X[..., None] * np.array(ux, float) + Y[..., None] * np.array(uy, float) + H[..., None] * np.array(un, float); P = P[:, ::-1] if np.dot(np.cross(ux, uy), un) < 0 else P; w = w[:, ::-1] if np.dot(np.cross(ux, uy), un) < 0 else w; return grid(name, P, w, mat, ((H[:-1, :-1] > 0) & (H[1:, 1:] > 0) & (H[1:, :-1] > 0) & (H[:-1, 1:] > 0))[:, ::(-1 if np.dot(np.cross(ux, uy), un) < 0 else 1)] if cut else None)
def lathe(name, prof, mat, at=(0, 0, 0), n=72, sub=6, fine=None):
    """prof [(r, z)]; smooth between points; fine(r,z) -> extra radius from fluting (theta, z)"""
    p = np.array(prof, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = np.unique(np.r_[L, np.linspace(0, L[-1], len(p) * sub)]); r = np.interp(u, L, p[:, 0]); z = np.interp(u, L, p[:, 1]); t = np.linspace(0, 2 * np.pi, n + 1); w = np.clip((r - np.convolve(np.pad(r, 6, 'edge'), np.ones(13) / 13, 'valid')) / .004, -1, 1); R = np.tile(r[:, None], (1, n + 1)); W = np.tile(w[:, None], (1, n + 1))
    if fine: g = fine(t[None], z[:, None]); R = R + g; W = W + np.clip(g / .003, -1, 1) * .5
    return grid(name, np.stack([at[0] + R * np.cos(t), at[1] + R * np.sin(t), np.tile(z[:, None], (1, n + 1)) + at[2]], -1), W, mat)
def flame(at, s=1.):
    z = np.linspace(0, 1, 22); r = .0085 * s * np.sin(np.pi * np.clip(z, 0, 1)**.62)**.9 * (1 - .35 * z) + .0002; o = lathe('flame', list(zip(r, z * .052 * s)), 'flame', (0, 0, 0), 14, 2); o.location = at; o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = True; return o
def light(at, e, r=.035, col=(1., .63, .33), kind='POINT', **k): l = bpy.data.lights.new('l', kind); l.energy = e; l.color = col; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new('l', l); o.location = at; bpy.context.scene.collection.objects.link(o); (kind == 'POINT') and setattr(l, 'shadow_soft_size', r); return o
FL = []
def vilakku(at, h=1.12, e=9.):
    """tall Kerala brass lamp (nilavilakku) with five wicks"""
    k = h / 1.12; P = [(0, 0), (.150, 0), (.152, .012), (.140, .022), (.128, .040), (.132, .050), (.110, .066), (.062, .092), (.034, .125), (.026, .150), (.040, .166), (.044, .176), (.036, .188), (.022, .204), (.019, .30), (.024, .312), (.036, .324), (.038, .334), (.026, .346), (.019, .362), (.017, .50), (.030, .516), (.044, .534), (.044, .546), (.028, .562), (.017, .580), (.016, .72), (.024, .732), (.034, .744), (.024, .758), (.017, .775), (.022, .80), (.046, .822), (.094, .838), (.120, .856), (.124, .868), (.119, .872), (.108, .860), (.060, .852), (.020, .852), (.018, .880), (.028, .895), (.030, .907), (.018, .922), (.014, .950), (.024, .962), (.020, .985), (.030, 1.0), (.034, 1.022), (.022, 1.05), (.008, 1.09), (.001, 1.12)]
    lathe('vilakku', [(a * k, b * k) for a, b in P], 'brass', at, 72, 5); lathe('oil', [(0, .863 * k), (.112 * k, .863 * k)], 'oil', at, 40)
    for i in range(5): a = 2 * math.pi * i / 5 + math.pi / 2; q = (at[0] + .103 * k * math.cos(a), at[1] + .103 * k * math.sin(a), at[2] + .872 * k); FL.append((flame(q, 1.), light((q[0], q[1], q[2] + .035), e / 5, .012)))
def model(name, at, s=1., rz=0., h=None):
    """Poly Haven model, joined under one empty; h: wanted height"""
    f = f'{PH}/{name}/{name}.blend'
    with bpy.data.libraries.load(f, link=False) as (a, b): b.objects = a.objects
    O = [o for o in b.objects if o]; [bpy.context.scene.collection.objects.link(o) for o in O]; bpy.context.view_layer.update(); B = np.array([o.matrix_world @ Vector(c) for o in O if o.type == 'MESH' for c in o.bound_box]); lo, hi = B.min(0), B.max(0); s = h / (hi[2] - lo[2]) if h else s; e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    for o in O:
        if o.parent is None: o.parent = e; o.matrix_parent_inverse = Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    e.location = at; e.scale = (s,) * 3; e.rotation_euler = (0, 0, rz); return e
def render(p, w, spp, thr=0, look='AgX - Medium High Contrast', ex=0.):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = w, w * 16 // 9; y = sc.cycles; y.samples = spp; y.use_adaptive_sampling = True; y.adaptive_threshold = .03; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.max_bounces = 5; y.diffuse_bounces = 3; y.glossy_bounces = 3; y.sample_clamp_indirect = 4; y.caustics_reflective = y.caustics_refractive = False; r.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = look; sc.view_settings.exposure = ex; r.filepath = p; r.image_settings.color_mode = 'RGB'
    if thr: r.threads_mode = 'FIXED'; r.threads = thr
    bpy.ops.render.render(write_still=True)
def camera(P, T, fov, foc=None, f=2.8):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; o.location = P; o.rotation_euler = (Vector(T) - Vector(P)).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); c.clip_start = .03; c.dof.use_dof = foc is not None; c.dof.focus_distance = foc or 1; c.dof.aperture_fstop = f; return o
