"""S03 · Underwater tracking through a narrowing flooded tunnel; a diver's torch recedes into darkness."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, cave, human, anim, materials as M
import bpy
from mathutils import Vector

DUR = 5.0
sc = core.reset(); core.set_range(DUR)
F = core.secs
core.set_world_color((0.0, 0.01, 0.01), 1.0)

path = [(0, -4, -1.0), (0.3, 4, -1.1), (-0.4, 10, -1.3), (0.5, 16, -1.2), (-0.2, 22, -1.5), (0.3, 30, -1.6)]
tun = cave.tunnel(path, radius=1.6, width=1.15, height=0.85, radius_fn=lambda s: 1.35 - 0.75 * s, floor=0.7, seed=31,
                  rough=1.25, stalactites=40, wall_mat=M.limestone((0.33, 0.30, 0.26), wet=0.9), name="FloodTunnel")
# rock formations along the passage
for i, (x, y, z, s) in enumerate([(1.1, 3, -1.9, 0.6), (-1.0, 6.5, -0.4, 0.5), (0.9, 9.5, -0.5, 0.45), (-0.8, 12, -2.0, 0.55), (0.6, 15, -2.1, 0.5)]):
    cave.rock((x, y, z), size=s, seed=40 + i, squash=0.8)
vol = cave.water_volume(1.5, size=(8, 40, 8), center=(0, 12), kind="clear")
vol.data.materials[0].node_tree.nodes['Volume Absorption'].inputs['Density'].default_value = 0.14
cave.particles((0, 6, -1.1), (2.2, 14, 1.6), count=1300, seed=8, radius=(0.0015, 0.005), color=(0.55, 0.7, 0.65), drift=(0, -0.03, 0.004), glow=0.05)

# diver far ahead swimming away, torch forward
d = human.cast(["DIVER"])["DIVER"]
anim.swim(d, 0.0, DUR, [(0.1, 6.5, -1.05), (0.4, 14.5, -1.25)], kick_period=1.3,
          arms_pose={"upperarm.L": (-5, 0, -12), "upperarm.R": (-5, 0, 12), "forearm.L": (30, 0, 0), "forearm.R": (30, 0, 0)})
lamps = d.add_lamp_lights(energy=4000, spot=30, beam_len=7.0, beam_strength=0.10, color=(0.85, 1.0, 0.95))
for lo in lamps:
    lo.data.keyframe_insert("energy", frame=F(3.4))
    lo.data.energy = 0; lo.data.keyframe_insert("energy", frame=F(4.9))
for m in bpy.data.materials:
    if m.name.startswith("Beam_"):
        n = m.node_tree.nodes["BEAM_STRENGTH"].inputs[1]
        n.keyframe_insert("default_value", frame=F(3.4)); n.default_value = 0; n.keyframe_insert("default_value", frame=F(4.9))
# faint teal ambience that follows the camera, fading with the torch
amb = core.light('POINT', (0, 0, -0.6), 110, color=(0.3, 0.7, 0.65), size=1.0)

cam = core.camera((0, -2.5, -0.9), lens=24, dof=None)
core.key_cam(cam, 0.0, loc=(0.05, -2.5, -0.95), look=(0.1, 6, -1.05))
core.key_cam(cam, 2.5, loc=(0.25, 1.0, -1.05), look=(0.25, 10, -1.2))
core.key_cam(cam, 5.0, loc=(0.1, 4.6, -1.15), look=(0.4, 14, -1.3))
core.smooth_all(cam)
amb.parent = cam; amb.location = (0, 0.3, 0)
amb.data.keyframe_insert("energy", frame=F(3.6)); amb.data.energy = 0; amb.data.keyframe_insert("energy", frame=F(4.9))
core.light('AREA', (0, 10, 0.3), 380, color=(0.35, 0.75, 0.7), size=6, target=(0, 10, -2))
core.light('AREA', (0, 2, 0.2), 140, color=(0.35, 0.75, 0.7), size=5, target=(0, 2, -2))
core.handheld(cam, 0, DUR, amp=0.02, rot_amp=0.6, freq=0.4)
sc.eevee.volumetric_end = 30

mode, pts = core.args()
core.render("S03", preview=(pts or [1.0, 3.0, 4.6]) if mode == "preview" else None)
