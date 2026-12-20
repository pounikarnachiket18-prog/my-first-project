"""S18 · That night, searchers find the boys' bicycles at the cave entrance. Torch-POV in the rain: the beam sweeps onto the bikes."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
from sets import camp as CP, entrance as EN
import bpy
from mathutils import Vector
DUR = 5.5
sc = core.reset(); core.set_range(DUR); F = core.secs
EN.build(trees=200, night=True, wet=True)
core.set_world_color((0.02, 0.024, 0.034), 1.0)
G = EN.ground_h
cols = [(0.6, 0.05, 0.04), (0.05, 0.15, 0.5), (0.1, 0.1, 0.1), (0.75, 0.7, 0.1), (0.2, 0.45, 0.2)]
for k in range(8):
    x = -4.6 + k * 0.42; y = -8.6 - k * 0.18
    W.bicycle((x, y, G(x, y)), rot_z=math.radians(78 + k * 5), color=cols[k % 5], name=f"Bike{k}", lying=(k in (2, 5)))
for k in range(4):
    W.rain_sheet((0, 0, 0), size=(30, 14), dur=DUR, density=0.2, fine=20, color=(0.7, 0.72, 0.78), glow=0.25, name=f"NRain{k}").location = (-3 + k * 2, -9 - k * 3, -1)
cam = core.camera((0, 0, 0), lens=35)
core.key_cam(cam, 0.0, loc=(1.6, -17.0, 1.65), look=(3.0, -5, 1.2))
core.key_cam(cam, 2.2, loc=(0.6, -15.2, 1.65), look=(-1.5, -6, 0.9))
core.key_cam(cam, DUR, loc=(-0.6, -13.4, 1.6), look=(-3.0, -8.9, 0.35))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.02, rot_amp=0.6, freq=0.9)
tl = core.light('SPOT', (0, 0, 0), 2600, color=(1.0, 0.92, 0.78), spot=22, blend=0.4, size=0.03, name="SearchTorch")
tl.parent = cam; tl.location = (0.18, -0.15, 0)
beam = human.make_beam(9.0, math.radians(11), (1.0, 0.93, 0.8), 0.05, name="SearchBeam"); beam.parent = cam; beam.location = (0.18, -0.15, 0)
core.light('AREA', (0, -6, 8), 120, color=(0.6, 0.7, 0.9), size=20, target=(0, -8, 0))
M.apply_haze(color=(0.03, 0.035, 0.045), start=8, end=60, max_amt=0.7, strength=0.05, skip=("Beam", "Rain"))
mode, pts = core.args()
core.render("S18", preview=(pts or [4.8]) if mode == "preview" else None)
