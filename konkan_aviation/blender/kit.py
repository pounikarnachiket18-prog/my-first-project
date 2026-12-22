"""Shared modelling helpers. Aircraft frame: +X nose, +Y left wing, +Z up. Metres."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = ROOT + "/assets/tex/"
GEN = ROOT + "/assets/gen/"

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c

def mesh(name, verts, faces, mat=None, col=None, smooth=True, uvs=None, sharp=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(int(i) for i in f) for f in faces])
    if uvs is not None:
        l = me.uv_layers.new(name="UV")
        idx = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", idx)
        l.data.foreach_set("uv", np.asarray(uvs, float)[idx].ravel())
    me.validate(); me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        if sharp:
            me.set_sharp_from_angle(angle=math.radians(sharp))
    for m in (mat if isinstance(mat, (list, tuple)) else [mat]):
        if m: me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(o)
    return o

class Batch:
    """Collects many primitives of one material into a single mesh."""
    def __init__(s, name, mat, col, smooth=True, sharp=40):
        s.v = []; s.f = []; s.a = (name, mat, col, smooth, sharp)
    def add(s, v, f):
        n = len(s.v); s.v += [tuple(p) for p in v]; s.f += [tuple(i + n for i in q) for q in f]; return s
    def tube(s, a, b, r, r2=None, n=8, cap=True):
        a = Vector(a); b = Vector(b); d = b - a
        if d.length < 1e-6: return s
        q = d.to_track_quat('Z', 'Y').to_matrix(); r2 = r if r2 is None else r2
        v = [a + q @ Vector((r * math.cos(t), r * math.sin(t), 0)) for t in [2 * math.pi * i / n for i in range(n)]]
        v += [b + q @ Vector((r2 * math.cos(t), r2 * math.sin(t), 0)) for t in [2 * math.pi * i / n for i in range(n)]]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        if cap: f += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        return s.add(v, f)
    def path(s, pts, r, n=8):
        for a, b in zip(pts, pts[1:]): s.tube(a, b, r, n=n)
        for p in pts[1:-1]: s.ball(p, r * 1.01, 8, 5)
        return s
    def ball(s, c, r, n=12, m=8, sc=(1, 1, 1)):
        v = []; f = []
        for j in range(m + 1):
            ph = math.pi * j / m
            for i in range(n):
                t = 2 * math.pi * i / n
                v.append((c[0] + r * sc[0] * math.sin(ph) * math.cos(t), c[1] + r * sc[1] * math.sin(ph) * math.sin(t), c[2] + r * sc[2] * math.cos(ph)))
        for j in range(m):
            for i in range(n): f.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
        return s.add(v, f)
    def box(s, c, d, rot=None):
        x, y, z = [q / 2 for q in d]
        v = [Vector(p) for p in [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]]
        if rot is not None: v = [rot @ p for p in v]
        return s.add([p + Vector(c) for p in v], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    def wheel(s, c, r, w, n=28):
        v = []; f = []
        prof = [(r * .55, -w * .42), (r * .8, -w * .5), (r * .95, -w * .36), (r, 0), (r * .95, w * .36), (r * .8, w * .5), (r * .55, w * .42)]
        for i in range(n):
            t = 2 * math.pi * i / n
            for (q, y) in prof: v.append((c[0] + q * math.cos(t), c[1] + y, c[2] + q * math.sin(t)))
        m = len(prof)
        for i in range(n):
            for j in range(m - 1): f.append((i * m + j, i * m + j + 1, ((i + 1) % n) * m + j + 1, ((i + 1) % n) * m + j))
        return s.add(v, f)
    def done(s):
        n, m, c, sm, sh = s.a
        o = mesh(n, s.v, s.f, m, c, sm, sharp=sh)
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
        if sm: o.data.set_sharp_from_angle(angle=math.radians(sh))
        return o

# ---------------------------------------------------------------- materials
HAZE = (0.47, 0.62, 0.86)
def img(path, data=False):
    i = bpy.data.images.load(path, check_existing=True)
    if data: i.colorspace_settings.name = 'Non-Color'
    return i

class M:
    """Tiny node-graph wrapper around a Principled BSDF."""
    def __init__(s, name, color=(.8, .8, .8), rough=.5, metal=0., **kw):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.nt = s.m.node_tree; s.n = s.nt.nodes; s.b = s.n.get("Principled BSDF"); s.out = s.n.get("Material Output")
        s.set("Base Color", (*color, 1) if len(color) == 3 else color); s.set("Roughness", rough); s.set("Metallic", metal)
        for k, v in kw.items(): s.set(k.replace("_", " "), v)
    def set(s, k, v): s.b.inputs[k].default_value = v; return s
    def link(s, a, b): s.nt.links.new(a, b)
    def node(s, t, _ins=None, **at):
        n = s.n.new("ShaderNode" + t)
        for k, v in at.items(): setattr(n, k, v)
        for k, v in (_ins or {}).items():
            if hasattr(v, "links") or isinstance(v, bpy.types.NodeSocket): s.link(v, n.inputs[k])
            else: n.inputs[k].default_value = v
        return n
    def tex(s, path, data=False, vec=None, proj=None, ext='REPEAT', interp=None):
        n = s.node("TexImage"); n.image = img(path, data); n.extension = ext
        if proj: n.projection = proj; n.projection_blend = .3
        if interp: n.interpolation = interp
        if vec: s.link(vec, n.inputs[0])
        return n
    def mix(s, f, a, b, mode='MIX'):
        n = s.n.new("ShaderNodeMix"); n.data_type = 'RGBA'; n.blend_type = mode; n.clamp_factor = True
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.link(v, n.inputs[i])
            else: n.inputs[i].default_value = v if i == 0 else ((*v, 1) if len(v) == 3 else v)
        return n.outputs[2]
    def math(s, op, a, b=0., c=None, clamp=False):
        n = s.n.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, bpy.types.NodeSocket): s.link(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[0]
    def ramp(s, f, stops):
        n = s.n.new("ShaderNodeValToRGB"); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1) if len(c) == 3 else c
        s.link(f, n.inputs[0]); return n.outputs[0]
    def noise(s, scale, detail=4, vec=None, rough=.5, dims='3D'):
        n = s.node("TexNoise", {"Scale": scale, "Detail": detail, "Roughness": rough})
        if vec: s.link(vec, n.inputs["Vector"])
        return n.outputs[0]
    def coord(s, k="Object"): return s.node("TexCoord").outputs[k]
    def pos(s): return s.node("NewGeometry").outputs["Position"]
    def scale(s, vec, sc):
        n = s.n.new("ShaderNodeVectorMath"); n.operation = 'MULTIPLY'; s.link(vec, n.inputs[0]); n.inputs[1].default_value = sc if hasattr(sc, '__len__') else (sc,) * 3
        return n.outputs[0]
    def bump(s, h, strength=.3, dist=.02, normal=None):
        n = s.node("Bump", {"Height": h, "Strength": strength, "Distance": dist})
        if normal: s.link(normal, n.inputs["Normal"])
        s.link(n.outputs[0], s.b.inputs["Normal"]); return n.outputs[0]
    def base(s, c): s.link(c, s.b.inputs["Base Color"]); return s
    def rough(s, c): s.link(c, s.b.inputs["Roughness"]); return s
    def haze(s, scale=9000., maxi=.97, col=HAZE):
        """Aerial perspective by camera distance; camera rays only."""
        d = s.node("CameraData").outputs["View Distance"]
        e = s.math('POWER', math.e, s.math('DIVIDE', d, -scale)); f = s.math('MULTIPLY', s.math('SUBTRACT', 1., e), maxi)
        f = s.math('MULTIPLY', f, s.node("LightPath").outputs["Is Camera Ray"])
        em = s.node("Emission", {"Color": (*col, 1), "Strength": 1.})
        mx = s.node("MixShader"); src = s.out.inputs[0].links[0].from_socket
        s.link(f, mx.inputs[0]); s.link(src, mx.inputs[1]); s.link(em.outputs[0], mx.inputs[2]); s.link(mx.outputs[0], s.out.inputs[0]); return s

def glass(name="glass", tint=(.93, .97, .98), gloss=.10):
    """Thin aircraft perspex: transparent plus a Fresnel-weighted reflection."""
    k = M(name); n = k.n
    t = k.node("BsdfTransparent", {"Color": (*tint, 1)}); g = k.node("BsdfGlossy", {"Color": (1, 1, 1, 1), "Roughness": .03})
    lw = k.node("LayerWeight", {"Blend": .25}); f = k.math('ADD', k.math('MULTIPLY', lw.outputs["Fresnel"], .6), gloss * .4, clamp=True)
    mx = k.node("MixShader"); k.link(f, mx.inputs[0]); k.link(t.outputs[0], mx.inputs[1]); k.link(g.outputs[0], mx.inputs[2]); k.link(mx.outputs[0], k.out.inputs[0])
    return k.m

def prop_disc(name, hub, axis_len, r, col, blades=2, tip=(.85, .35, .12), dark=(.09, .07, .06), dens=.42):
    """Motion-blurred propeller: alpha varies with angle (blade smear) and radius; spins slowly for shimmer."""
    n = 96; v = [hub]; uv = [(.5, .5)]
    for i in range(n):
        t = 2 * math.pi * i / n; v.append((hub[0], hub[1] + r * math.cos(t), hub[2] + r * math.sin(t)))
        uv.append((.5 + .5 * math.cos(t), .5 + .5 * math.sin(t)))
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    k = M(name, dark, .5)
    u = k.coord("UV"); s = k.node("SeparateXYZ", {0: u}); x = k.math('SUBTRACT', s.outputs[0], .5); y = k.math('SUBTRACT', s.outputs[1], .5)
    rad = k.math('MULTIPLY', k.math('SQRT', k.math('ADD', k.math('MULTIPLY', x, x), k.math('MULTIPLY', y, y))), 2.)
    ang = k.math('ARCTAN2', y, x)
    blade = k.math('POWER', k.math('ABSOLUTE', k.math('COSINE', k.math('MULTIPLY', ang, blades / 2.), 0.)), 5.)
    a = k.math('MULTIPLY', k.math('ADD', k.math('MULTIPLY', blade, .55), .12), dens / .42)
    edge = k.math('GREATER_THAN', rad, .93)
    fade = k.math('SUBTRACT', 1.15, k.math('MULTIPLY', rad, .55))
    a = k.math('ADD', k.math('MULTIPLY', a, fade), k.math('MULTIPLY', edge, .16), clamp=True)
    k.base(k.mix(edge, (*dark, 1), (*tip, 1))); k.link(a, k.b.inputs["Alpha"])
    o = mesh(name, v, f, k.m, col, uvs=uv); o.visible_shadow = False
    return o

def loft(sections, n=48, power=2.4):
    """sections: (x, half_width, z_bottom, z_top[, power]). Returns verts ring by ring (angle 0 = top, going to +Y)."""
    V = []
    for s in sections:
        x, w, zb, zt = s[:4]; p = s[4] if len(s) > 4 else power; zc = (zb + zt) / 2; h = (zt - zb) / 2
        for i in range(n):
            t = 2 * math.pi * i / n; c = math.cos(t); si = math.sin(t)
            V.append((x, w * math.copysign(abs(si) ** (2 / p), si), zc + h * math.copysign(abs(c) ** (2 / p), c)))
    return V
def interp_sections(keys, xs):
    from scipy.interpolate import PchipInterpolator as PI
    K = np.array([list(k) + ([2.4] if len(k) < 5 else []) for k in keys], float); K = K[np.argsort(K[:, 0])]
    fs = [PI(K[:, 0], K[:, j]) for j in range(1, 5)]
    return [(x, *[float(f(x)) for f in fs]) for x in xs]
def ring_faces(m, n, skip=None):
    return [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n) if not (skip and skip(j, i))]

def naca(t=.12, m=.04, p=.4, n=18):
    """Closed airfoil outline, upper TE -> LE -> lower TE. x: 0=LE..1=TE; returns (x, z, vcoord)."""
    x = (1 - np.cos(np.linspace(0, np.pi, n))) / 2
    yt = 5 * t * (.2969 * np.sqrt(x) - .126 * x - .3516 * x**2 + .2843 * x**3 - .1036 * x**4)
    yc = np.where(x < p, m / p**2 * (2 * p * x - x**2), m / (1 - p)**2 * ((1 - 2 * p) + 2 * p * x - x**2))
    up = [(a, c + b, .5 - .5 * a) for a, b, c in zip(x, yt, yc)][::-1]
    lo = [(a, c - b, .5 + .5 * a) for a, b, c in zip(x, yt, yc)][1:]
    return up + lo
def wing(name, stations, mat, col, side=1, foil=None, uvx=None):
    """stations: (span_y, x_le, chord, z, thickness_scale[, twist_deg]); u = span fraction, v = around the section (0-.5 top)."""
    F = foil or naca(); V = []; U = []; n = len(F); y0, y1 = stations[0][0], stations[-1][0]
    for s in stations:
        y, xl, c, z, ts = s[:5]; tw = math.radians(s[5]) if len(s) > 5 else 0
        for (a, b, vv) in F:
            px = -a * c + .3 * c; pz = b * c * ts; ct, st = math.cos(tw), math.sin(tw)
            V.append((xl - .3 * c + px * ct - pz * st, side * y, z + px * st + pz * ct)); U.append(((y - y0) / (y1 - y0), vv))
    fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(stations) - 1) for i in range(n - 1)]
    fs += [((len(stations) - 1) * n + i, (len(stations) - 1) * n + i + 1, (len(stations) - 1) * n + n - 2 - i, (len(stations) - 1) * n + n - 1 - i) for i in range(n // 2)]
    fs += [(j * n + n - 1, j * n, (j + 1) * n, (j + 1) * n + n - 1) for j in range(len(stations) - 1)]
    fs += [(i + 1, i, n - 1 - i, n - 2 - i) for i in range(n // 2)]
    if side < 0: fs = [f[::-1] for f in fs]
    return mesh(name, V, fs, mat, col, uvs=U, sharp=50)

def empty(name, col, parent=None):
    o = bpy.data.objects.new(name, None); col.objects.link(o); o.rotation_mode = 'QUATERNION'
    if parent: o.parent = parent
    return o
def parent_all(col, root):
    for o in col.all_objects:
        if o != root and o.parent is None: o.parent = root

def setup_render(w=720, h=1280, spp=32, exposure=.5, cpu=4):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.render.fps = 30
    c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.adaptive_min_samples = 8
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 24; c.transmission_bounces = 2
    c.sample_clamp_indirect = 4; c.caustics_reflective = False; c.caustics_refractive = False
    c.use_light_tree = False; s.render.use_persistent_data = True; s.render.threads_mode = 'FIXED'; s.render.threads = cpu
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Punchy'; s.view_settings.exposure = exposure
    s.render.image_settings.file_format = 'PNG'
    return s

def sky(rot=0., strength=1., sun_el=48., sun_az=0., sun=4.3, hdr="kloofendal_48d_partly_cloudy_puresky_8k.hdr"):
    s = bpy.context.scene; w = bpy.data.worlds.new("sky"); s.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes["Background"]; e = nt.nodes.new("ShaderNodeTexEnvironment"); e.image = img(ROOT + "/assets/hdri/" + hdr)
    mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value[2] = rot
    nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0])
    # soften the HDRI's burnt-in sun: clamp radiance so the sun lamp alone casts shadows
    cl = nt.nodes.new("ShaderNodeVectorMath"); cl.operation = 'MINIMUM'; cl.inputs[1].default_value = (6, 6, 6)
    gm = nt.nodes.new("ShaderNodeHueSaturation"); gm.inputs["Saturation"].default_value = 1.34; gm.inputs["Value"].default_value = .95
    nt.links.new(e.outputs[0], cl.inputs[0]); nt.links.new(cl.outputs[0], gm.inputs["Color"]); 
    # pale marine haze low on the horizon, matched to the aerial-perspective colour
    sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    def mt(op, a, b):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[0]
    f = mt('MULTIPLY', mt('POWER', math.e, mt('MULTIPLY', mt('MAXIMUM', sx.outputs[2], 0.), -20.)), .88)
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; nt.links.new(f, mx.inputs[0]); nt.links.new(gm.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*HAZE, 1); nt.links.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = strength
    l = bpy.data.lights.new("sun", 'SUN'); l.energy = sun; l.angle = math.radians(.8); l.color = (1, .94, .84)
    o = bpy.data.objects.new("sun", l); s.collection.objects.link(o)
    az = math.radians(sun_az); el = math.radians(sun_el)   # azimuth clockwise from +Y
    d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return e, mp, o

def look_cam(pos, target, fov=50., col=None):
    c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); bpy.context.scene.collection.objects.link(o)
    c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); c.clip_end = 80000; c.clip_start = .05
    o.location = pos; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y')
    bpy.context.scene.camera = o; return o
def still(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
