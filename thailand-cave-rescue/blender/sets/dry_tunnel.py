"""A dry, muddy passage deep in the cave (S15, S16, S49, S53). Path runs +Y from y=-6 to y=40; floor ~z=0."""
import os
import math, random
from lib import core, cave, materials as M, world as W
import bpy
from mathutils import Vector

PATH = [(0, -8, 1.2), (0.6, 0, 1.0), (-0.5, 8, 1.1), (0.7, 16, 0.9), (-0.4, 24, 1.0), (0.3, 32, 1.2), (0, 42, 1.0)]

def build(radius=2.0, narrow=0.0, seed=41, stal=50, wet=0.6):
    if os.environ.get("CAVE_HAZE"): core.add_world_volume(0.008, color=(0.78, 0.7, 0.6), anis=0.45)   # dust/moisture haze: makes torch beams read
    bpy.context.scene.eevee.volumetric_end = 60; core.set_world_color((0.05, 0.045, 0.04), 0.35)
    tun = cave.tunnel(PATH, radius=radius, width=1.25, height=0.95, radius_fn=lambda s: 1.0 - narrow * s, floor=0.62, seed=seed,
                      rough=1.25, stalactites=stal, wall_mat=M.limestone((0.3, 0.27, 0.23), wet=wet), floor_mat=M.mud((0.13, 0.09, 0.055), wet=wet),
                      name="DryTunnel")
    for i in range(10):
        r = random.Random(seed + i)
        y = r.uniform(-4, 36); x = r.choice([-1, 1]) * r.uniform(0.9, 1.5)
        cave.rock((x, y, 0.1), size=r.uniform(0.25, 0.6), seed=seed + 50 + i, squash=0.6)
    return tun

def gz(x, y):
    return core.ground(x, y, z_from=1.5, ignore=())

def footprints(pts, name="Prints"):
    mat = M.plain((0.075, 0.05, 0.03), rough=0.25, name="PrintMat", alpha=0.7)
    for k, p in enumerate(pts):
        bpy.ops.mesh.primitive_circle_add(vertices=14, radius=1, fill_type='NGON', location=p)
        o = bpy.context.object; o.name = f"{name}{k}"; o.scale = (0.045, 0.11, 1); o.rotation_euler.z = random.Random(k).uniform(-0.2, 0.2)
        for v in o.data.vertices:
            if v.co.y > 0.3: v.co.x *= 1.15          # wider at the toes
        o.data.materials.append(mat)
