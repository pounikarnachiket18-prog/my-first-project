"""Shot helpers: camera paths, per-frame rendering, card-anchor export, simple FX."""
import json
import math
import os
import time
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from .lighting import look

FPS = 30


def f_of(t):
    return int(round(t * FPS))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_in(t):
    t = max(0.0, min(1.0, t))
    return t * t * t


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def lerp(a, b, t):
    if isinstance(a, (tuple, list, Vector)):
        return Vector(a).lerp(Vector(b), t)
    return a + (b - a) * t


class CamPath:
    """Camera keyed by (frame, eye, target, lens). Positions are evaluated with
    Catmull-Rom through the keys and an easing per segment, then baked per frame
    so motion blur and continuity are exact."""

    def __init__(self, keys, ease=None):
        self.keys = sorted(keys, key=lambda k: k[0])
        self.ease = ease or {}

    def _seg(self, f):
        ks = self.keys
        if f <= ks[0][0]:
            return 0, 0.0
        for i in range(len(ks) - 1):
            if ks[i][0] <= f <= ks[i + 1][0]:
                u = (f - ks[i][0]) / max(1e-6, ks[i + 1][0] - ks[i][0])
                e = self.ease.get(i, "smooth")
                u = {"smooth": smooth, "in": ease_in, "out": ease_out, "linear": lambda x: x}[e](u)
                return i, u
        return len(ks) - 2, 1.0

    @staticmethod
    def _cr(p0, p1, p2, p3, u):
        p0, p1, p2, p3 = map(Vector, (p0, p1, p2, p3))
        return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)

    def at(self, f):
        ks = self.keys
        if len(ks) == 1:
            return Vector(ks[0][1]), Vector(ks[0][2]), ks[0][3]
        i, u = self._seg(f)
        g = lambda j: ks[max(0, min(len(ks) - 1, j))]
        eye = self._cr(g(i - 1)[1], g(i)[1], g(i + 1)[1], g(i + 2)[1], u)
        tgt = self._cr(g(i - 1)[2], g(i)[2], g(i + 1)[2], g(i + 2)[2], u)
        lens = lerp(g(i)[3], g(i + 1)[3], u)
        return eye, tgt, lens

    def bake(self, cam, f0, f1):
        prev = None
        for f in range(f0 - 1, f1 + 2):
            eye, tgt, lens = self.at(f)
            look(cam, eye, tgt)
            if prev is not None:
                cam.rotation_euler.make_compatible(prev)
            prev = cam.rotation_euler.copy()
            cam.data.lens = lens
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
            cam.data.keyframe_insert("lens", frame=f)


def export_anchors(scene, cam, anchors, f0, f1, path):
    """anchors: name -> callable(frame) -> world Vector. Writes normalised (x,y) per frame
    (origin top-left) for the Remotion callout leader lines."""
    data = {}
    for f in range(f0, f1 + 1):
        scene.frame_set(f)
        for name, fn in anchors.items():
            p = world_to_camera_view(scene, cam, Vector(fn(f)))
            data.setdefault(name, {})[f] = [round(p.x, 4), round(1 - p.y, 4), round(p.z, 2)]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    old = {}
    if os.path.exists(path):
        old = json.load(open(path))
    for k, v in data.items():
        old.setdefault(k, {}).update({str(f): xy for f, xy in v.items()})
    json.dump(old, open(path, "w"))


def render_range(scene, f0, f1, outdir, per_frame=None, step=1, only=None):
    os.makedirs(outdir, exist_ok=True)
    frames = list(range(f0, f1 + 1, step))
    if only:
        frames = only
    for f in frames:
        out = os.path.join(outdir, f"f{f:04d}.png")
        if os.path.exists(out):
            continue
        scene.frame_set(f)
        if per_frame:
            per_frame(f)
        scene.render.filepath = out
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {f} {time.time() - t:.1f}s", flush=True)


# ------------------------------------------------------------------ FX
def volume_material(name, color=(0.8, 0.75, 0.65), density=0.05):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.name = "Vol"
    pv.inputs["Color"].default_value = (*color, 1)
    pv.inputs["Density"].default_value = density
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.5
    nz.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(nz.outputs["Fac"], mul.inputs[0])
    nt.links.new(grad.outputs["Fac"], mul.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    mul2.name = "DensityScale"
    mul2.inputs[1].default_value = density * 4
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    nt.links.new(mul2.outputs[0], pv.inputs["Density"])
    nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    return m


class Dust:
    """Expanding, fading dust puffs (local volumes, which render fine here)."""

    def __init__(self, coll, puffs, color=(0.75, 0.68, 0.58), density=0.12, glow=0.0):
        """puffs: list of (start_frame, duration_frames, position, max_radius)."""
        import bmesh
        from . import geo
        self.items = []
        for i, (fs, dur, pos, r) in enumerate(puffs):
            bm = bmesh.new()
            geo.add_ico(bm, (0, 0, 0), 1.0, 2)
            mat = volume_material(f"DustVol_{i}", color, density)
            if glow > 0:            # night: the dust catches the worklights (self-lit so it reads)
                vol = mat.node_tree.nodes["Vol"]
                vol.inputs["Emission Strength"].default_value = glow
                vol.inputs["Emission Color"].default_value = (*color, 1)
            ob = geo.obj_from_bm(f"Dust_{i}", bm, [mat], coll, loc=pos)
            ob.hide_render = True
            self.items.append((ob, mat, fs, dur, Vector(pos), r))

    def update(self, f):
        for ob, mat, fs, dur, pos, r in self.items:
            u = (f - fs) / dur
            if u < 0 or u > 1:
                ob.hide_render = True
                continue
            ob.hide_render = False
            s = r * (0.25 + 0.75 * ease_out(u))
            ob.scale = (s, s, s * 0.65)
            ob.location = pos + Vector((0, 0, s * 0.35 + u * 2.0))
            mat.node_tree.nodes["DensityScale"].inputs[1].default_value = 0.5 * (1 - u) ** 1.5 * (1 if u > 0.05 else u / 0.05)
