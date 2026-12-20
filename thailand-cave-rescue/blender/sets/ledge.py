"""The ledge ~4 km in: a muddy bank rising out of flood water to a narrow shelf under a low limestone roof.
Local frame: water for y < ~0.5 (z ~ -0.15); slope y 0.5..4; shelf z~1.6 for y 4..6.8; back wall beyond."""
import os
import math, random
from lib import core, cave, materials as M, world as W
import bpy
from mathutils import Vector, noise

SHELF_Z = 1.6

def slope_h(x, y):
    n = noise.fractal(Vector((x, y, 0)) * 0.6, 0.6, 2.0, 4) * 0.12
    if y < 0.5: base = -0.7 + (y + 3) * 0.12
    elif y < 4.2:
        u = (y - 0.5) / 3.7; base = -0.28 + (SHELF_Z + 0.28) * (u * u * (3 - 2 * u))
    elif y < 6.8: base = SHELF_Z + (y - 4.2) * 0.05
    else: base = SHELF_Z + 0.13 + (y - 6.8) ** 2 * 1.2
    return base + n - 0.0005 * x ** 4 * (1 if abs(x) > 5 else 0)

def build(water=True, ceiling=4.6, seed=61):
    if os.environ.get("CAVE_HAZE"): core.add_world_volume(0.008, color=(0.78, 0.7, 0.6), anis=0.45)   # dust/moisture haze: makes torch beams read
    bpy.context.scene.eevee.volumetric_end = 60; core.set_world_color((0.05, 0.045, 0.04), 0.35)
    W.terrain(slope_h, size=(26, 22), center=(0, 0.5), res=130, mat=M.mud((0.12, 0.085, 0.05), wet=0.55, name="LedgeMud"))
    ch = cave.chamber((0, 0.5, 1.2), size=(26, 21, ceiling * 2 - 1.0), seed=seed, stalactites=70, rough=0.9, floor=0.45,
                      mat=M.limestone((0.28, 0.25, 0.21), wet=0.7, scale=0.8, name="LedgeRock"))
    for i in range(12):
        r = random.Random(seed + i)
        x = r.uniform(-9, 9); y = r.uniform(5.5, 7.5) if i < 6 else r.uniform(1, 3.5)
        if abs(x) < 3.5 and i < 6: x += 4 * (1 if x > 0 else -1)
        cave.rock((x, y, slope_h(x, y) - 0.1), size=r.uniform(0.3, 0.9), seed=seed + 30 + i, squash=0.6, name=f"LRock{i}")
    w = None
    if water:
        w = cave.water_plane(-0.15, size=(26, 14), center=(0, -5.0), color=(0.07, 0.055, 0.035), speed=0.05, ripple=2.5, name="WaterLedge")
    return w

def spots(n=13, seed=3):
    """Seating spots on the shelf (x, y, z), front row lower on the slope edge."""
    r = random.Random(seed); out = []
    for k in range(n):
        row = 0 if k < 7 else 1
        x = -2.9 + (k if row == 0 else k - 7) * (0.95 if row == 0 else 1.05) + r.uniform(-0.15, 0.15) + (0.4 if row else 0)
        y = 4.9 + row * 0.85 + r.uniform(-0.12, 0.12)
        out.append((x, y, slope_h(x, y)))
    return out


def ground_torch(loc, target, energy=120, color=(1.0, 0.82, 0.58), spot=50, name="GTorch"):
    """A small torch lying on the mud, aimed at target, with a faint glow at the lens."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.022, depth=0.16, location=loc)
    t = bpy.context.object; t.name = name
    t.data.materials.append(M.plain((0.05, 0.05, 0.055), rough=0.4, name="TorchBody"))
    from lib import core as C
    C.aim(t, target); t.rotation_euler.rotate_axis('X', math.radians(0))
    sp = C.light('SPOT', loc, energy, color=color, spot=spot, blend=0.6, size=0.03, target=target, name=name + "L")
    pl = C.light('POINT', loc, energy * 0.15, color=color, size=0.2, name=name + "P")
    return sp, pl


def attach(ob, ch, bone, offset=(0, 0, 0), rot=(0, 0, 0)):
    ob.parent = ch.arm; ob.parent_type = 'BONE'; ob.parent_bone = bone
    ob.location = offset; ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


def bounce(target=(0, 5, 1.6), energy=120, color=(1.0, 0.8, 0.58), size=4.0, height=2.6, back=2.2):
    """Torch light bounced off the low ceiling: a soft warm area above and in front of the action."""
    tx, ty, tz = target
    return core.light('AREA', (tx, ty - back, tz + height), energy, color=color, size=size, target=target, name="Bounce")
