"""Film base: the modelling kit from the yellow-plane film plus paths, noise and an instancer. Metres; y runs along the river, z up."""
import os, sys, math, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); KON = os.path.join(os.path.dirname(HERE), "konkan_aviation"); sys.path.insert(1, KON + "/blender")
from kit import *
import kit
A = HERE + "/assets/"; TX = A + "tex/"; OUT = A + "gen/"; ST = HERE + "/textures/"; os.makedirs(OUT, exist_ok=True)
def ss(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); r = t * t * (3 - 2 * t); return float(r) if r.ndim == 0 else r
def lerp(a, b, u): return Vector(a).lerp(Vector(b), float(u))
def vnoise(x, y, seed=0):
    x = np.asarray(x, float); y = np.asarray(y, float); i = np.floor(x).astype(np.int64); j = np.floor(y).astype(np.int64); f = x - i; g = y - j; f = f * f * f * (f * (f * 6 - 15) + 10); g = g * g * g * (g * (g * 6 - 15) + 10)
    def h(a, b): n = (a * 374761393 + b * 668265263 + seed * 1442695041) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffff) / 0xffffff
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g
def fbm(x, y, sc=1., o=4, seed=0):
    r = 0; a = .5; t = 0
    for k in range(o): r = r + a * vnoise(np.asarray(x) * sc, np.asarray(y) * sc, seed + k * 17); t += a; a *= .5; sc *= 2.03
    return r / t                                  # 0..1
def wob(t, seed=0, amp=1.): return amp * (.6 * math.sin(1.31 * t + seed * 1.7) + .3 * math.sin(2.27 * t + seed * 2.9) + .1 * math.sin(4.9 * t + seed))
def mapr(k, v, a, b, c=0., d=1.): return k.node("MapRange", {"Value": v, "From Min": a, "From Max": b, "To Min": c, "To Max": d}).outputs[0]
FOG = dict(col=(.50, .68, .88), low=(.90, .93, .90), dist=9500., h=20., dens=.00085, maxi=.93)          # shared by every outdoor material
def fog(k):
    """Aerial perspective plus river mist that lies in the low ground; worked out along the ray, so it costs nothing to sample."""
    m = k.math; d = k.node("CameraData").outputs["View Distance"]; g = k.node("NewGeometry"); z = k.node("SeparateXYZ", {0: g.outputs["Position"]}).outputs[2]; iz = k.node("SeparateXYZ", {0: g.outputs["Incoming"]}).outputs[2]
    far = m('SUBTRACT', 1., m('POWER', math.e, m('DIVIDE', d, -FOG['dist']))); H = FOG['h']; dz = m('MAXIMUM', m('ABSOLUTE', m('MULTIPLY', iz, d)), .5); e0 = m('POWER', math.e, m('DIVIDE', m('MAXIMUM', z, 0.), -H)); zc = m('ADD', z, m('MULTIPLY', iz, d)); e1 = m('POWER', math.e, m('DIVIDE', m('MAXIMUM', zc, 0.), -H))
    col = m('MULTIPLY', m('DIVIDE', m('MULTIPLY', m('ABSOLUTE', m('SUBTRACT', e0, e1)), H), dz), d); n = k.noise(.0042, 3, g.outputs["Position"]); col = m('MULTIPLY', col, mapr(k, n, .42, .66, .06, 1.7)); low = m('SUBTRACT', 1., m('POWER', math.e, m('MULTIPLY', col, -FOG['dens'])))
    cam = k.node("LightPath").outputs["Is Camera Ray"]; src = k.out.inputs[0].links[0].from_socket
    for f, c in ((low, FOG['low']), (far, FOG['col'])): mx = k.node("MixShader"); em = k.node("Emission", {"Color": (*c, 1), "Strength": 1.}); k.link(m('MULTIPLY', m('MULTIPLY', f, FOG['maxi']), cam), mx.inputs[0]); k.link(src, mx.inputs[1]); k.link(em.outputs[0], mx.inputs[2]); src = mx.outputs[0]
    k.link(src, k.out.inputs[0]); k.m.cycles.emission_sampling = 'NONE'; return k
def fmesh(name, V, F, mats, C, attrs=None, smooth=True, uv=None):
    """numpy mesh: V (n,3); F (m,3|4)."""
    V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); k = F.shape[1]; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.full(len(F), smooth))
    for q, a in (attrs or {}).items(): a = np.asarray(a, np.float32); me.attributes.new(q, 'FLOAT' if a.ndim == 1 else 'FLOAT_VECTOR', 'POINT').data.foreach_set("value" if a.ndim == 1 else "vector", a.ravel())
    if uv is not None: me.uv_layers.new(name="UV").data.foreach_set("uv", np.asarray(uv, np.float32)[F.ravel()].ravel())
    me.update(calc_edges=True); [me.materials.append(m) for m in (mats if isinstance(mats, (list, tuple)) else [mats])]; o = bpy.data.objects.new(name, me); C.objects.link(o); return o
def grid(xs, ys): n, m = len(xs), len(ys); i = np.arange(n * m).reshape(n, m); return np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
def scatter(name, P, idx, rot, sc, protos, C, tint=None, tilt=None):
    """Instances protos[idx] at P. rot about z, sc uniform or (n,3). tint reaches materials as the instancer attribute 'tint'."""
    n = len(P); me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel()); sc = np.asarray(sc, np.float32); sc = np.repeat(sc[:, None], 3, 1) if sc.ndim == 1 else sc; R = np.zeros((n, 3), np.float32); R[:, 2] = rot
    if tilt is not None: R[:, :2] = tilt
    me.attributes.new("idx", 'INT', 'POINT').data.foreach_set("value", np.asarray(idx, np.int32)); me.attributes.new("rot", 'FLOAT_VECTOR', 'POINT').data.foreach_set("vector", R.ravel()); me.attributes.new("scl", 'FLOAT_VECTOR', 'POINT').data.foreach_set("vector", sc.ravel()); me.attributes.new("tint", 'FLOAT', 'POINT').data.foreach_set("value", np.asarray(tint if tint is not None else np.random.default_rng(1).random(n), np.float32))
    o = bpy.data.objects.new(name, me); C.objects.link(o); pc = bpy.data.collections.new(name + "_protos")
    for i, q in enumerate(protos):
        w = bpy.data.objects.new(f"{name}_{i:03d}", q.data) if isinstance(q, bpy.types.Object) else None; pc.objects.link(w); w.matrix_world = Matrix.Identity(4)
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket("G", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("G", in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes.new; L = g.links.new; gi, go = N('NodeGroupInput'), N('NodeGroupOutput'); ci = N('GeometryNodeCollectionInfo'); ci.inputs[0].default_value = pc; ci.inputs[1].default_value = True; ci.inputs[2].default_value = True
    ip = N('GeometryNodeInstanceOnPoints'); at = {}
    for q, ty in (("idx", 'INT'), ("rot", 'FLOAT_VECTOR'), ("scl", 'FLOAT_VECTOR')): a = N('GeometryNodeInputNamedAttribute'); a.data_type = ty; a.inputs[0].default_value = q; at[q] = a.outputs[0]
    er = N('FunctionNodeEulerToRotation'); L(at["rot"], er.inputs[0]); L(gi.outputs[0], ip.inputs[0]); L(ci.outputs[0], ip.inputs[2]); ip.inputs[3].default_value = True; L(at["idx"], ip.inputs[4]); L(er.outputs[0], ip.inputs[5]); L(at["scl"], ip.inputs[6]); L(ip.outputs[0], go.inputs[0]); m = o.modifiers.new("i", 'NODES'); m.node_group = g; return o
def tint_of(k): return k.node("Attribute", attribute_type='INSTANCER', attribute_name="tint").outputs[2]
