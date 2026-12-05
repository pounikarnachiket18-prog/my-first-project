"""Blue airflow visualisation — the reference's signature: many thin streams leaving
the AC outlet, fanning out and falling over the ATM and the customer.

Each stream is a tube mesh with U running 0→1 along its length. The shader draws
dashes that travel along U, a growing 'reveal' front (the air switching on) and soft
fade at both ends. Time comes from a driver on `frame`, so no keyframes are needed."""
import math
import random
import bpy
from mathutils import Vector
from .common import collection, link


def _tube(name, pts, radius_fn, sides=6):
    verts, faces, uvs = [], [], []
    n = len(pts)
    # parallel-transport frame
    tang = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((0, 0, 1)) if abs(tang[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = tang[0].cross(ref).normalized()
    frames = []
    for i in range(n):
        if i:
            nrm = (nrm - tang[i] * nrm.dot(tang[i])).normalized()
        frames.append((nrm.copy(), tang[i].cross(nrm).normalized()))
    for i, p in enumerate(pts):
        r = radius_fn(i / (n - 1))
        a, b = frames[i]
        for s in range(sides):
            ang = 2 * math.pi * s / sides
            verts.append(p + (a * math.cos(ang) + b * math.sin(ang)) * r)
    for i in range(n - 1):
        for s in range(sides):
            s2 = (s + 1) % sides
            faces.append((i * sides + s, i * sides + s2, (i + 1) * sides + s2, (i + 1) * sides + s))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    uv = me.uv_layers.new(name="UVMap")
    for f in me.polygons:
        for li, vi in zip(f.loop_indices, f.vertices):
            ring, s = divmod(vi, sides)
            uv.data[li].uv = (ring / (n - 1), s / sides)
        f.use_smooth = True
    return me


def material(on_frame=40, reveal_frames=45, speed=0.9, name="Airflow", power=None, pulse=(1.5, 1.0)):
    """power: list of (on_s, off_s) seconds when the AC blows (None = on from on_frame forever).
    pulse: (blow_s, pause_s) — air comes in bursts, not a continuous stream. Gating is done on the
    *emission time* te = t - u * travel, so each burst visibly travels down the stream and the
    pause opens up behind it."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "UVMap"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uvn.outputs["UV"], sep.inputs[0])
    u = sep.outputs[0]
    oi = nt.nodes.new("ShaderNodeObjectInfo")

    def M(op, a=None, b=None, clamp=False):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    t = nt.nodes.new("ShaderNodeValue")
    fc = t.outputs[0].driver_add("default_value")
    fc.driver.expression = "frame/30.0"
    time = t.outputs[0]
    # dashes: f = fract(u*K - time*speed + rand)
    phase = M("ADD", M("SUBTRACT", M("MULTIPLY", u, 8.0), M("MULTIPLY", time, speed * 8.0)),
              M("MULTIPLY", oi.outputs["Random"], 7.0))
    f = M("FRACT", phase)
    rise = M("DIVIDE", f, 0.82, clamp=True)
    fall = M("DIVIDE", M("SUBTRACT", 1.0, f), 0.10, clamp=True)
    dash = M("POWER", M("MINIMUM", rise, fall), 2.2)
    dash = M("ADD", M("MULTIPLY", dash, 0.96), 0.04)  # faint continuous core
    # end fades
    fade = M("MULTIPLY", M("DIVIDE", u, 0.06, clamp=True), M("DIVIDE", M("SUBTRACT", 1.0, u), 0.35, clamp=True))
    # emission time of the air now at u: te = t - u * travel
    travel = reveal_frames / 30.0
    te = M("SUBTRACT", time, M("MULTIPLY", u, travel))
    if power is None:
        power = [(on_frame / 30.0, 1e4)]
    soft = 0.12
    gate = None
    for a, b in power:
        w = M("MULTIPLY", M("DIVIDE", M("SUBTRACT", te, a), soft, clamp=True),
              M("DIVIDE", M("SUBTRACT", b, te), soft, clamp=True))
        gate = w if gate is None else M("ADD", gate, w)
    if pulse:
        blow, pause = pulse
        P = blow + pause
        c = M("MULTIPLY", M("FRACT", M("DIVIDE", M("SUBTRACT", te, power[0][0]), P)), P)
        g = M("MULTIPLY", M("DIVIDE", c, soft, clamp=True),
              M("DIVIDE", M("SUBTRACT", blow, c), 0.25, clamp=True))
        gate = M("MULTIPLY", gate, g)
    alpha = M("MULTIPLY", M("MULTIPLY", dash, fade), gate)
    alpha = M("MULTIPLY", alpha, 0.75, clamp=True)
    # colour: deep blue -> icy cyan along dash
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.02, 0.18, 0.9, 1)
    ramp.color_ramp.elements[1].color = (0.45, 0.85, 1.0, 1)
    nt.links.new(dash, ramp.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[1].default_value = 3.0
    nt.links.new(ramp.outputs[0], em.inputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(alpha, mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def build(outlet_obj, n_streams=24, length_y=1.25, drop=2.0, spread=1.1, on_frame=40, reveal_frames=45,
          seed=7, coll_name="Airflow", power=None, pulse=None):
    """Streams start along the AC outlet (width ~0.9 m) and fall forward/down."""
    random.seed(seed)
    c = collection(coll_name)
    mat = material(on_frame, reveal_frames, power=power, pulse=pulse)
    o = outlet_obj.matrix_world.translation
    objs = []
    for i in range(n_streams):
        s = -1 + 2 * i / (n_streams - 1)            # across the outlet
        x0 = o.x + s * 0.44
        jy = random.uniform(-0.15, 0.2)
        jz = random.uniform(-0.25, 0.25)
        ph = random.uniform(0, 6.28)
        freq = random.uniform(9, 14)
        pts = []
        N = 90
        for k in range(N):
            t = k / (N - 1)
            x = x0 + s * spread * (t ** 1.2) + 0.018 * math.sin(t * freq + ph) * t
            y = o.y - (length_y + jy) * (1 - (1 - t) ** 1.6)
            z = o.z - (drop + jz) * (t ** 1.55) + 0.012 * math.cos(t * freq * 1.3 + ph) * t
            pts.append(Vector((x, y, z)))
        me = _tube(f"AirStream{i}", pts, lambda t: 0.0032 + 0.0035 * t, sides=6)
        me.materials.append(mat)
        ob = bpy.data.objects.new(f"AirStream{i}", me)
        ob.visible_shadow = False
        link(ob, c)
        objs.append(ob)
        # twin helper strand for the 'twisted ribbon' look of the reference
        pts2 = [p + Vector((0.01 * math.sin(k * 0.5 + ph), 0, 0.01 * math.cos(k * 0.5 + ph))) * (k / N)
                for k, p in enumerate(pts)]
        me2 = _tube(f"AirStreamB{i}", pts2, lambda t: 0.002 + 0.0018 * t, sides=5)
        me2.materials.append(mat)
        ob2 = bpy.data.objects.new(f"AirStreamB{i}", me2)
        ob2.visible_shadow = False
        link(ob2, c)
        objs.append(ob2)
    return c
