"""Festive yard decoration: saffron bunting, bhagwa flags, marigold torans, string lights, rangoli."""
import math
import random

import bmesh
import bpy

from . import core as C

SAFF = "f08a12"
SAFF_DEEP = "e0640c"
MARIGOLD = "f5b21a"


def _mesh_obj(name, bm, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    C.link(ob)
    return ob


def bunting(name, runs, spacing=0.55, drop=0.32, width=0.34, sag=0.35, cols=(SAFF, MARIGOLD, SAFF_DEEP)):
    """Strings of triangular pennants. runs: [((x0, y0, z0), (x1, y1, z1)), ...] pillar-top to pillar-top.
    Built as ONE mesh (cheap to render) with a thin cord."""
    bm = bmesh.new()
    mats = [C.mat("pennant_" + c, c, rough=0.75, spec=0.2) for c in cols]
    cord_pts = []
    k = 0
    for (a, b) in runs:
        L = math.dist(a[:2], b[:2])
        n = max(2, int(L / spacing))
        dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for i in range(n):
            t0, t1 = i / n, (i + 0.62) / n
            p0 = [a[j] + (b[j] - a[j]) * t0 for j in range(3)]
            p1 = [a[j] + (b[j] - a[j]) * t1 for j in range(3)]
            p0[2] -= sag * 4 * t0 * (1 - t0)
            p1[2] -= sag * 4 * t1 * (1 - t1)
            mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2 - drop)
            # tiny sideways flutter so the row does not look stamped
            fl = 0.04 * math.sin(k * 1.9)
            mid = (mid[0] - dy * fl, mid[1] + dx * fl, mid[2])
            vs = [bm.verts.new(p) for p in (p0, p1, mid)]
            f = bm.faces.new(vs)
            f.material_index = k % len(cols)
            k += 1
        cord_pts.append((a, b))
    ob = _mesh_obj(name, bm, mats)
    # double-sided read: solidify a hair
    md = ob.modifiers.new("solid", "SOLIDIFY")
    md.thickness = 0.006
    cm = C.mat("cord", "3a2a1a", rough=0.8)
    for i, (a, b) in enumerate(cord_pts):
        L = math.dist(a, b)
        for s in range(6):  # sagging cord in 6 straight pieces
            t0, t1 = s / 6, (s + 1) / 6
            q0 = [a[j] + (b[j] - a[j]) * t0 for j in range(3)]
            q1 = [a[j] + (b[j] - a[j]) * t1 for j in range(3)]
            q0[2] -= sag * 4 * t0 * (1 - t0)
            q1[2] -= sag * 4 * t1 * (1 - t1)
            mid = [(q0[j] + q1[j]) / 2 for j in range(3)]
            seg = math.dist(q0, q1)
            ang = math.atan2(q1[1] - q0[1], q1[0] - q0[0])
            pitch = math.atan2(q1[2] - q0[2], math.dist(q0[:2], q1[:2]))
            C.box(f"{name}_cord{i}_{s}", (seg, 0.012, 0.012), mid, cm, rot=(0, -pitch, ang))
    return ob


def bhagwa(name, loc, h=3.6, size=1.0, f0=0, f1=1, seed=0, heading=0.0):
    """Swallow-tailed saffron (bhagwa) flag on a bamboo pole, gently waving."""
    root = C.empty(name, loc, (0, 0, math.radians(heading)))
    C.cyl(name + "_pole", 0.035, 0.03, h, (0, 0, h / 2), C.mat("bamboo", "b89a5a", rough=0.7), parent=root, segs=8)
    C.sphere(name + "_knob", 0.06, (0, 0, h + 0.04), C.mat("brass", "caa349", rough=0.3, metal=0.9), parent=root,
             segs=8, rings=5)
    hinge = C.empty(name + "_hinge", (0, 0, h - 0.05), parent=root)
    bm = bmesh.new()
    W, H = 1.15 * size, 0.78 * size
    # two stacked triangles (Maratha swallow-tail)
    pts = [(0, 0, 0), (W, 0, -H * 0.28), (W * 0.42, 0, -H * 0.5), (W, 0, -H * 0.74), (0, 0, -H)]
    vs = [bm.verts.new(p) for p in pts]
    bm.faces.new(vs)
    fl = _mesh_obj(name + "_cloth", bm, [C.mat("bhagwa", "f07a10", rough=0.7, emit="f07a10", strength=0.08)])
    fl.modifiers.new("solid", "SOLIDIFY").thickness = 0.008
    fl.parent = hinge
    rnd = random.Random(seed)
    ph = rnd.uniform(0, 6.3)
    sp = rnd.uniform(0.11, 0.16)
    for f in range(f0, f1 + 1, 4):
        hinge.rotation_euler = (0, 0, math.radians(18 * math.sin(f * sp + ph) + 6 * math.sin(f * sp * 2.3 + ph)))
        hinge.keyframe_insert("rotation_euler", frame=f)
    return root


def toran(name, a, b, sag=0.45, n=None, leaves=True):
    """Marigold garland strung from a to b (single joined mesh)."""
    L = math.dist(a, b)
    n = n or max(6, int(L / 0.16))
    bm = bmesh.new()
    for i in range(n + 1):
        t = i / n
        p = [a[j] + (b[j] - a[j]) * t for j in range(3)]
        p[2] -= sag * 4 * t * (1 - t)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.075,
                                   matrix=__import__("mathutils").Matrix.Translation(p))
    ob = _mesh_obj(name, bm, [C.mat("marigold", "f29a12", rough=0.8)])
    if leaves:  # mango-leaf drops every metre
        lm = C.mat("mango_leaf", "2f6a2a", rough=0.7)
        m = max(2, int(L / 0.9))
        for i in range(1, m):
            t = i / m
            p = [a[j] + (b[j] - a[j]) * t for j in range(3)]
            p[2] -= sag * 4 * t * (1 - t) + 0.22
            C.sphere(f"{name}_leaf{i}", 0.1, p, lm, scale=(0.45, 0.12, 1.0), segs=6, rings=4)
    return ob


def string_lights(name, a, b, spacing=0.7, sag=0.2, on=True, cols=("ffb84a", "ff5a3a", "5ad2ff", "7aff6a")):
    """Festive bulbs (a few colours) along a sagging line: one mesh per colour."""
    L = math.dist(a, b)
    n = max(2, int(L / spacing))
    obs = []
    for c, col in enumerate(cols):
        bm = bmesh.new()
        for i in range(c, n + 1, len(cols)):
            t = i / n
            p = [a[j] + (b[j] - a[j]) * t for j in range(3)]
            p[2] -= sag * 4 * t * (1 - t)
            bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=0.045,
                                      matrix=__import__("mathutils").Matrix.Translation(p))
        m = C.mat("fbulb_" + col + str(int(on)), col, emit=col, strength=10.0 if on else 0.0)
        obs.append(_mesh_obj(f"{name}_{c}", bm, [m]))
    return obs


def pot_plant(name, loc, h=0.9):
    root = C.empty(name, loc)
    C.cyl(name + "_pot", 0.26, 0.2, 0.45, (0, 0, 0.225), C.mat("terracotta", "b3532a", rough=0.85), parent=root,
          segs=12)
    C.cyl(name + "_rim", 0.29, 0.29, 0.06, (0, 0, 0.45), C.mat("terracotta", "b3532a"), parent=root, segs=12)
    lm = C.mat("shrub", "3d6e2e", rough=0.85)
    for i in range(5):
        a = i * 1.3
        C.sphere(name + f"_l{i}", 0.2, (0.1 * math.cos(a), 0.1 * math.sin(a), 0.55 + 0.1 * i), lm, parent=root,
                 segs=8, rings=5, scale=(1, 1, 1.3))
    return root
