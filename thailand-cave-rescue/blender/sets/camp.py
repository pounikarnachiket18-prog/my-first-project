"""Rescue camp in front of Tham Luang: tents, floodlights, pump hoses out of the mouth, crowds, ambulances.
Built on the entrance set (cliff at y=0, the clearing for y<0). night/rain/day variants."""
import math, random
from lib import core, world as W, cave, materials as M
from sets import entrance as EN
import bpy
from mathutils import Vector

G = EN.ground_h
TENTS = [(-7, -14, 0.2), (-7.5, -19, 0.1), (-8, -24.5, -0.1), (7, -13.5, -0.2), (7.5, -18.5, 0.0), (8.2, -24, 0.15),
         (-3.5, -31, 0.0), (4, -31.5, 0.1), (-10, -30, 0.3), (10.5, -29.5, -0.3), (0.5, -38, 0.0), (-6, -38, 0.2), (6.5, -38.5, -0.1)]
TENT_COLS = [(0.85, 0.85, 0.82), (0.1, 0.25, 0.55), (0.75, 0.15, 0.1), (0.85, 0.85, 0.82), (0.12, 0.35, 0.18)]

def build(night=True, rain=True, crowd_n=140, dur=10.0, trees=220, ambulances=2, workers=True):
    EN.build(trees=trees, night=night, wet=rain)
    for k, (x, y, r) in enumerate(TENTS):
        W.canopy_tent((x, y, G(x, y) - 0.05), size=(3.2, 3.2), height=2.3, color=TENT_COLS[k % len(TENT_COLS)], rot_z=r, name=f"Tent{k}")
    # pump hoses: out of the mouth, down the clearing, to an outlet ditch on the right
    hoses = []
    for k, dx in enumerate((-0.6, -0.3, 0.0, 0.35)):
        pts = [(dx, 6.0, 1.0), (dx * 1.2, 0.5, 0.15), (dx + 1.2, -6, 0.1), (dx + 4.0, -12, 0.1), (dx + 8.0, -15.0 - k * 0.5, 0.1), (dx + 11.5, -17.5 - k * 0.6, 0.0)]
        pts = [(x, y, G(x, y) + 0.06 if y < 0 else z) for x, y, z in pts]
        hoses.append(W.hose(pts, radius=0.07 if k < 2 else 0.05, color=[(0.05, 0.05, 0.06), (0.1, 0.2, 0.5)][k % 2], name=f"Hose{k}"))
    # generators / pumps on the right
    for k in range(3):
        x, y = -12.5 - k * 1.6, -15.5 - k * 0.4
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, G(x, y) + 0.45)); g = bpy.context.object; g.name = f"Generator{k}"
        g.scale = (1.4, 0.8, 0.9); g.data.materials.append(M.plain((0.7, 0.5, 0.05) if k % 2 == 0 else (0.15, 0.3, 0.15), rough=0.5, name=f"GenPaint{k}"))
    lights = []
    if night:
        core.set_world_color((0.025, 0.03, 0.042), 1.0)
        moon = core.light('SUN', (0, 0, 50), 0.05, color=(0.6, 0.7, 1.0), size=5, name="Moon"); moon.rotation_euler = (math.radians(50), 0, math.radians(150))
        for k, (x, y, tx, ty, e) in enumerate(((-9, -8, 0, 1, 9000), (9, -9, 0, 1, 9000), (-12, -22, -6, -18, 5000), (12, -21, 6, -17, 5000), (0, -27, 0, -15, 6000))):
            lights.append(W.floodlight((x, y, G(x, y) + 5.5), (tx, ty, G(tx, ty) + 1.0 if ty < 0 else 2.0), energy=e, spot=75, name=f"Flood{k}"))
        W.string_lights([(-7, -11.5, 2.25), (-7.4, -16.5, 2.25), (-7.9, -22, 2.25), (-8.2, -27, 2.25)], count=24, energy=35, name="BulbL")
        W.string_lights([(7, -11, 2.25), (7.4, -16, 2.25), (8.1, -21.5, 2.25), (8.4, -26.5, 2.25)], count=24, energy=35, name="BulbR")
        core.light('AREA', (0, -12, 14), 2500, color=(0.85, 0.88, 1.0), size=30, target=(0, -15, 0), name="SkyGlow")
    else:
        EN.overcast(0.95)
    cr = []
    if crowd_n:
        cr = W.crowd((0, -24, 0), (11, 9), crowd_n, seed=31, helmets=True, hfn=G, name="CampCrowd")
        cr = [o for o in cr if not any(abs(o.location.x - x) < 1.7 and abs(o.location.y - y) < 1.7 for x, y, _ in TENTS[:0])]
        W.crowd_mill(cr, 0, dur, step=0.5, seed=3)
    amb = []
    for k in range(ambulances):
        x, y = (-3.2, 4.0, 0.4)[k % 3], (-35.5, -37.0, -38.5)[k % 3]
        amb.append(W.ambulance((x, y, G(x, y)), rot_z=math.radians(90 + (k - 1) * 8), name=f"Amb{k}"))
    if rain:
        for k, (x, y, w, r) in enumerate(((0, -20, 60, 0.0), (0, -6, 40, 0.0), (-16, -26, 40, 1.4), (16, -26, 40, -1.4))):
            W.rain_sheet((x, y, -2), size=(w, 25), rot_z=r, dur=dur, density=0.22 if night else 0.18, fine=14,
                         color=(0.7, 0.72, 0.78) if night else (0.6, 0.62, 0.66), glow=0.5 if night else 0.5, name=f"CampRain{k}")
    return dict(hoses=hoses, floods=lights, crowd=cr, ambulances=amb)

def near_rain(cam, dur, density=0.4, dist=6.0, size=(14, 9), fine=70, name="NearRain"):
    """A rain curtain locked a few metres in front of the camera."""
    r = W.rain_sheet((0, 0, 0), size=size, dur=dur, density=density, fine=fine, color=(0.8, 0.82, 0.86), glow=0.45, name=name)
    r.parent = cam; r.location = (0, -size[1] / 2, -dist); r.rotation_euler = (math.radians(90), 0, 0)
    return r

def finish(night=True):
    M.apply_haze(color=(0.05, 0.055, 0.07) if night else (0.55, 0.58, 0.6), start=25, end=300, max_amt=0.55, strength=0.25 if not night else 0.05,
                 skip=("Beam", "Rain", "Flood", "Bulb", "SkyGlow"))
