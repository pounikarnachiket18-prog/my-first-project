"""Chamber 3 dive base: a muddy rock hall where the dry passage meets the flooded sump. Floodlights on stands,
lines of tanks, cables, and a black pool at y > 4 where the dives start. Floor ~z=0 for y < 3, slopes into water z=-0.3."""
import os
import math, random
from lib import core, cave, materials as M, world as W
import bpy
from mathutils import Vector, noise

WATER_Z = -0.3

def floor_h(x, y):
    n = noise.fractal(Vector((x, y, 0)) * 0.5, 0.6, 2.0, 4) * 0.08
    base = 0.0 if y < 2.5 else -(y - 2.5) * 0.55
    return max(base, -1.6) + n

def build(seed=81, tanks=14, floods=True, people_lights=True):
    if os.environ.get("CAVE_HAZE"): core.add_world_volume(0.008, color=(0.8, 0.78, 0.72), anis=0.45)   # dust/moisture haze: makes torch beams read
    bpy.context.scene.eevee.volumetric_end = 60; core.set_world_color((0.05, 0.045, 0.04), 0.35)
    W.terrain(floor_h, size=(22, 20), center=(0, 2), res=120, mat=M.mud((0.12, 0.085, 0.05), wet=0.7, name="BaseMud"))
    cave.chamber((0, 2, 2.0), size=(22, 19, 8.0), seed=seed, stalactites=40, rough=0.9, floor=0.95,
                 mat=M.limestone((0.3, 0.27, 0.23), wet=0.7, scale=0.7, name="BaseRock"))
    w = cave.water_plane(WATER_Z, size=(22, 14), center=(0, 8.0), color=(0.025, 0.03, 0.02), murk=0.8, speed=0.08, ripple=3.0, name="Sump")
    # tanks lined against the left wall, some lying
    for k in range(tanks):
        r = random.Random(seed + k)
        x = -4.6 + (k % 7) * 0.32; y = -1.5 + (k // 7) * 0.5
        if k % 5 == 3: W.scuba_tank((x, y, floor_h(x, y) + 0.09), rot=(math.radians(90), 0, math.radians(r.uniform(-30, 30))), color=(0.62, 0.62, 0.6), name=f"BTank{k}")
        else: W.scuba_tank((x, y, floor_h(x, y)), rot=(0, 0, 0), color=[(0.62, 0.62, 0.6), (0.85, 0.78, 0.1), (0.75, 0.75, 0.72)][k % 3], name=f"BTank{k}")
    # guideline from a stake into the water
    cave.guideline([(1.2, 2.0, 0.25), (1.3, 4.0, WATER_Z + 0.02), (1.4, 6.5, WATER_Z - 0.6), (1.6, 10.0, WATER_Z - 1.4)], radius=0.005)
    W.hose([(-6, -4, 0.02), (-3, -2.5, 0.02), (0, -3.5, 0.03), (3.5, -2, 0.03), (5.5, 0.5, 0.02)], radius=0.015, color=(0.03, 0.03, 0.03), name="Cable")
    fl = []
    if floods:
        for k, (x, y, tx, ty, e) in enumerate(((-3.5, -3.0, 0.5, 4.5, 1500), (4.0, -2.5, -0.5, 5.0, 1300), (5.0, 3.0, -1.0, 1.0, 600))):
            fl.append(W.floodlight((x, y, floor_h(x, y) + 2.4), (tx, ty, floor_h(tx, ty) + 0.3 if ty < 3 else WATER_Z), energy=e, spot=80, name=f"BFlood{k}"))
    W.string_lights([(-6, -2, 2.6), (-2, 0.5, 2.9), (2, 0.5, 2.9), (6, -1.5, 2.6)], count=18, energy=25, name="BBulb")
    core.light("AREA", (0, 1.0, 4.5), 420, color=(1.0, 0.86, 0.68), size=8, target=(0, 2, 0), name="BaseBounce")
    return w, fl
