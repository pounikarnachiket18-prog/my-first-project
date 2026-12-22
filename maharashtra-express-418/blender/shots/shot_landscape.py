"""Sahyadri valley wides on the escarpment set (scene_sahyadri):
  1.2  blue hour aerial drift: ridges, low cloud, a waterfall down the valley wall, the line on the slope
  3.5b the same waterfall closer (match cut from rain pouring off the station roof)
  9.7  the valley at sunrise, locked off
  ov   debug overview
usage: python3 shot_landscape.py -- <shot> <out.png> [w h samples]"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from lib import core, sky  # noqa: E402
import scene_sahyadri as SY  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "ov"
out = args[1] if len(args) > 1 else "/tmp/land.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 32
core.reset(res=res, samples=samples)
t0 = time.time()
E = lambda k, d: [float(v) for v in os.environ.get(k, d).split(",")]   # noqa: E731

tod = {"1.2": "blue", "3.5b": "monsoon", "9.7": "gold", "ov": "gold"}[shot]
if shot == "9.7":   # sunrise up the valley, raking along the face
    os.environ.setdefault("SUN_AZ", "-8")
    os.environ.setdefault("SUN_ELEV", "4")
    os.environ.setdefault("LENS", "30")
CAM = Vector(E("CAM", {"1.2": "-330,-170,370", "3.5b": "140,60,170", "9.7": "-620,-60,210", "ov": "0,-700,520"}[shot]))
TGT = Vector(E("TGT", {"1.2": "160,190,150", "3.5b": "170,200,180", "9.7": "400,120,150", "ov": "0,150,100"}[shot]))
S = SY.build(time_of_day=tod, trees=os.environ.get("TREES", "1") == "1", clouds=(shot != "ov"))


def surface(x, y, top=400.0):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    o = Vector((x, y, top))
    for _ in range(16):
        hit, loc, nrm, idx, ob, _m = bpy.context.scene.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit:
            return None, None
        if ob.name != "terrain":
            o = loc + Vector((0, 0, -0.01))
            continue
        return loc, nrm
    return None, None


WF_PTS = []


def waterfall(x, y, width=6.0, name="waterfall"):
    """A fall of water down the steepest descent from (x, y): a ribbon a little proud of the rock, streaked and
    see-through at its edges, with spray at its foot. Returns (top, foot)."""
    pts = []
    p, n = surface(x, y)
    if p is None:
        return None, None
    d = Vector((0, -1, 0))               # down the face, toward the valley
    for _ in range(800):
        pts.append(p.copy())
        g = Vector((n.x, n.y, 0))
        if g.length > 0.3 and g.normalized().dot(d) > -0.2:
            d = (d * 0.6 + g.normalized() * 0.4).normalized()
        q, n2 = surface(p.x + d.x * 1.0, p.y + d.y * 1.0)
        if q is None or q.z < 12.0:      # reached the valley floor
            break
        p, n = q, n2
    if len(pts) < 5:
        print("WATERFALL_FAIL", (x, y), "pts", [tuple(round(v, 1) for v in q) for q in pts], "n", tuple(n) if n else None)
        return None, None
    V, F = [], []
    m = len(pts)
    for i, c in enumerate(pts):
        nxt = pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]
        d = Vector((nxt.x, nxt.y, 0)).normalized()
        side = Vector((-d.y, d.x, 0))
        w = width * (0.55 + 0.45 * i / m)                     # spreads as it falls
        _, nn = surface(c.x, c.y)
        off = (nn or Vector((0, 0, 1))) * 0.6
        for k in range(5):
            u = k / 4 - 0.5
            V.append(tuple(c + off + side * (u * w)))
    for i in range(m - 1):
        for k in range(4):
            a = i * 5 + k
            F.append((a, a + 1, a + 6, a + 5))
    ob = core.mesh_object(name, V, F, waterfall_mat(), None, smooth=True)
    uv = ob.data.uv_layers.new(name="UVMap")
    for poly in ob.data.polygons:
        for li in poly.loop_indices:
            vi = ob.data.loops[li].vertex_index
            uv.data[li].uv = ((vi % 5) / 4, (vi // 5) / (m - 1))
    foot = pts[-1]
    mist = core.prim("cube", name + "_spray", loc=(foot.x, foot.y, foot.z + 4), scale=(width * 1.5, width * 1.5, 5))
    mm = bpy.data.materials.new(name + "_spray")
    mm.use_nodes = True
    nt = mm.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = 0.05
    vol.inputs["Color"].default_value = (0.9, 0.92, 0.95, 1)
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.08
    nt.links.new(grad.outputs["Fac"], mul.inputs[0])
    nt.links.new(mul.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    mist.data.materials.append(mm)
    WF_PTS[:] = pts
    print("WATERFALL", name, "top", tuple(round(v, 1) for v in pts[0]), "foot", tuple(round(v, 1) for v in foot), "n", m)
    return pts[0], foot


def waterfall_mat():
    m = bpy.data.materials.new("falling_water")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.85, 0.88, 0.9, 1)
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Subsurface Weight"].default_value = 0.3
    uv = nt.nodes.new("ShaderNodeUVMap")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.0, 0.5, 1.0)           # soft streaks run down the fall
    fr = bpy.context.scene.frame_current
    mp.inputs["Location"].default_value = (0.0, fr * 0.04, 0.0)  # scroll per frame for an animated loop
    nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Roughness"].default_value = 0.7
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.25, 0.25, 0.25, 1)    # never fully clear: a veil of spray
    ramp.color_ramp.elements[1].position = 0.7
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    # fade the two long edges
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs[0])
    edge = nt.nodes.new("ShaderNodeMath")
    edge.operation = "PINGPONG"
    edge.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["X"], edge.inputs[0])
    es = nt.nodes.new("ShaderNodeMapRange")
    es.inputs["From Min"].default_value, es.inputs["From Max"].default_value = 0.0, 0.45
    nt.links.new(edge.outputs[0], es.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(ramp.outputs["Color"], mul.inputs[0])
    nt.links.new(es.outputs["Result"], mul.inputs[1])
    nt.links.new(mul.outputs[0], b.inputs["Alpha"])
    return m


WF = E("WF", "%f,%f" % (SY.WF_X, float(SY.edge_y(SY.WF_X)) + 25.0))
top, foot = waterfall(WF[0], WF[1], width=float(os.environ.get("WF_W", "13")))
if shot == "ov":
    for o in [o for o in bpy.data.objects if o.type == "VOLUME" or "fog" in o.name.lower()]:
        o.hide_render = True
    bpy.context.scene.view_settings.exposure = 0.0
if shot == "3.5b" and WF_PTS:
    # frame the tallest tier: the biggest drop over ~25 m of the traced path, camera level with it, in front
    zs = [q.z for q in WF_PTS]
    best = max(range(len(zs) - 25), key=lambda i: zs[i] - zs[i + 25])
    a, b = WF_PTS[best], WF_PTS[best + 25]
    mid = (a + b) / 2
    out_dir = Vector((b.x - a.x, b.y - a.y, 0)).normalized()
    CAM = mid + out_dir * float(os.environ.get("DIST", "330")) + Vector((-60, 0, -25))
    TGT = mid
    os.environ.setdefault("LENS", "50")
    print("TIER", tuple(round(v, 1) for v in a), tuple(round(v, 1) for v in b))
if shot != "ov":
    bpy.context.scene.view_settings.exposure = float(os.environ.get("EXPOSURE", "0.6"))
cam = core.camera(loc=tuple(CAM), target=tuple(TGT), lens=float(os.environ.get("LENS", "24")), fstop=11.0)
cam.data.dof.use_dof = False
cam.data.clip_end = 3000
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
