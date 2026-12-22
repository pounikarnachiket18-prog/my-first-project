"""5.5  FLASHBACK, grey dawn fog and rain: the train has stopped a few metres short of the fallen boulder.
Low beside the line just past the rock, looking back: the rock in front, the loco's lamps glaring through
the fog behind it, the lit coach windows fading into the mist. Same ghat line and boulder as shot_cab.py 5.3.
usage: python3 shot_flashback.py -- <shot> <out.png> [w h samples]"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
from lib import core, sky, track, terrain, train  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "5.5"
out = args[1] if len(args) > 1 else "/tmp/fb.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 32
core.reset(res=res, samples=samples)
t0 = time.time()

# ---- the ghat line of shot_cab.py (same path, slope and boulder position)
path = track.Path([(-300, 0, 0), (0, 0, 0), (120, 4, 0), (300, 30, 0)])
S_CAB = 200.0
S_B = S_CAB + 30.0                       # boulder
track.build(path, 0, path.length, stone_range=(S_B - 220, S_B + 40), ohe=True, ohe_side=-1, mast_spacing=55)


def hfn(X, Y):
    d, zt, s_near = terrain.dist_to_path(X, Y, path)
    hill = terrain.fbm(X, Y, 0.01, 5, seed=3) * 18 + np.clip(Y - 8, 0, None) * 0.6
    Z = np.where(Y > 0, hill, hill * 0.2 - np.clip(-Y - 8, 0, None) * 0.4)
    return terrain.carve(Z, d, zt, width=3.3, blend=7.0, depth=0.5)


ground, _ = terrain.heightfield("terrain", (600, 300), (301, 151), hfn, center=(150, 0), mat=terrain.ground_mat(),
                                weights={"trees": lambda X, Y, Z: (terrain.dist_to_path(X, Y, path)[0] > 9) * 1.0})
terrain.scatter_weighted(ground, terrain.tree_collection(), 0.02, "trees", (0.7, 1.25), 3, "trees_gn")
bp, bt, bl = path.at(S_B)
rock = core.prim("ico", "boulder", loc=(bp[0], bp[1] + 0.3, bp[2] + 0.9), scale=(1.9, 1.5, 1.3),
                 mat=core.simple("basalt_rock", (0.075, 0.07, 0.065), 0.85), subdivisions=3)
ss = rock.modifiers.new("sub", "SUBSURF")
ss.levels = ss.render_levels = 2
d = rock.modifiers.new("disp", "DISPLACE")
tex = bpy.data.textures.new("rock_tex", "CLOUDS")
tex.noise_scale = 0.6
d.texture, d.strength = tex, 0.5
d2 = rock.modifiers.new("disp_fine", "DISPLACE")
tex2 = bpy.data.textures.new("rock_tex_fine", "VORONOI")
tex2.noise_scale = 0.18
d2.texture, d2.strength = tex2, 0.12
for pg in rock.data.polygons:
    pg.use_smooth = True
rm = rock.data.materials[0]
rb = core.bsdf_of(rm)
rb.inputs["Roughness"].default_value = 0.45          # rain-wet basalt
nt = rm.node_tree
nz = nt.nodes.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 3.0
nz.inputs["Detail"].default_value = 10.0
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.035, 0.032, 0.03, 1)
ramp.color_ramp.elements[1].color = (0.13, 0.1, 0.075, 1)    # laterite-stained
nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], rb.inputs["Base Color"])
bm = nt.nodes.new("ShaderNodeBump")
bm.inputs["Strength"].default_value = 0.5
nt.links.new(nz.outputs["Fac"], bm.inputs["Height"])
nt.links.new(bm.outputs["Normal"], rb.inputs["Normal"])
for k in range(6):
    sp = path.at(S_B - 2.0 + k * 0.9)[0]
    rb_ = core.prim("ico", f"rubble{k}", loc=(sp[0] + (k % 3 - 1) * 0.6, sp[1] + (k % 2) * 1.2 - 0.4, sp[2] + 0.2),
                    scale=(0.3 + 0.1 * k % 3, 0.25, 0.2), mat=rock.data.materials[0], subdivisions=2)
    rb_.modifiers.new("sub", "SUBSURF").levels = 1
    dr = rb_.modifiers.new("disp", "DISPLACE")
    dr.texture, dr.strength = tex, 0.25
    rb_.rotation_euler = (k * 0.7, k * 1.3, k * 2.1)
    for pg in rb_.data.polygons:
        pg.use_smooth = True
sky.monsoon()
sky.fog_volume(density=float(os.environ.get("FOG", "0.03")), color=(0.78, 0.8, 0.83), size=(600, 300, 40),
               loc=(150, 0, 5), falloff_height=0.15)

# ---- the train, stopped: loco front GAP metres short of the rock face
GAP = 6.0
tr = train.Train(n_coaches=8, lit_windows=2.5)
tr.place(path, S_B - 1.9 - GAP - 9.8)
for ob in bpy.data.objects:   # the headlamps stay on
    if ob.type == "LIGHT" and "head" in ob.name.lower():
        ob.data.energy *= 1.0

# camera: low on the valley side of the line, just past the boulder, looking back at the loco
cp, ct, cl = path.at(S_B + 8.5)
camp = Vector(cp) + Vector(cl) * float(os.environ.get("CAM_OFF", "2.4"))     # hill side of the line, clear of the masts
camp.z = (core.ground_z(camp.x, camp.y) or 0) + 1.15
tp, _, _ = path.at(S_B - 9.0)
cam = core.camera(loc=tuple(camp), target=(tp[0], tp[1], tp[2] + 1.5), lens=32, fstop=4.0)
cam.data.dof.focus_distance = (Vector(bp) - camp).length + 2.0
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
