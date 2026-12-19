"""Cab interior shots.
  5.3  flashback: cab POV, grey dawn fog, rain on glass, boulder on the track ahead
  5.4  Madhav's hand on the brake handle (close)
  5.6  empty driver's seat, cap on the console, fog
  6.2  Nilesh's hand on the horn lever (close)
usage: python3 shot_cab.py -- <shot> <out.png> [w h samples]"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, sky, track, terrain, cab, people  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "5.3"
out = args[1] if len(args) > 1 else "/tmp/cab.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 32
core.reset(res=res, samples=samples)
t0 = time.time()

# ---- outside world: a straight-ish ghat line in dense dawn fog with a fallen boulder
path = track.Path([(-300, 0, 0), (0, 0, 0), (120, 4, 0), (300, 30, 0)])
S_CAB = 200.0
track.build(path, 0, path.length, stone_range=(S_CAB - 80, S_CAB + 160), ohe=True, ohe_side=-1, mast_spacing=55)


def hfn(X, Y):
    d, zt, s_near = terrain.dist_to_path(X, Y, path)
    hill = terrain.fbm(X, Y, 0.01, 5, seed=3) * 18 + np.clip(Y - 8, 0, None) * 0.6   # slope rising on the left
    Z = np.where(Y > 0, hill, hill * 0.2 - np.clip(-Y - 8, 0, None) * 0.4)
    return terrain.carve(Z, d, zt, width=3.3, blend=7.0, depth=0.5)


ground, _ = terrain.heightfield("terrain", (600, 300), (301, 151), hfn, center=(150, 0), mat=terrain.ground_mat(),
                                weights={"trees": lambda X, Y, Z: (terrain.dist_to_path(X, Y, path)[0] > 9) * 1.0})
terrain.scatter_weighted(ground, terrain.tree_collection(), 0.02, "trees", (0.7, 1.25), 3, "trees_gn")
C = cab.build_cab(rain=shot in ("5.3", "5.4", "5.6"), lit=True)
cab.place(C["root"], path, S_CAB)
R = C["root"]
if shot in ("5.3", "5.4", "5.6"):
    # boulder on the line ahead
    bp, bt, bl = path.at(S_CAB + 30.0)
    rock = core.prim("ico", "boulder", loc=(bp[0], bp[1] + 0.3, bp[2] + 0.9), scale=(1.9, 1.5, 1.3), mat=core.simple("basalt_rock", (0.075, 0.07, 0.065), 0.85), subdivisions=3)
    d = rock.modifiers.new("disp", "DISPLACE")
    tex = __import__("bpy").data.textures.new("rock_tex", "CLOUDS")
    tex.noise_scale = 0.6
    d.texture, d.strength = tex, 0.5
    for k in range(6):
        sp = path.at(S_CAB + 28.0 + k * 0.9)[0]
        core.prim("ico", f"rubble{k}", loc=(sp[0] + (k % 3 - 1) * 0.6, sp[1] + (k % 2) * 1.2 - 0.4, sp[2] + 0.25),
                  scale=(0.3 + 0.1 * k % 3, 0.25, 0.2), mat=rock.data.materials[0], subdivisions=2)
    sky.monsoon()
    sky.fog_volume(density=0.04, color=(0.78, 0.8, 0.83), size=(600, 300, 40), loc=(150, 0, 5), falloff_height=0.15)
else:
    # present day, 4:12 AM: dark night, thin mist, no rain on the glass
    sky.night(moon_energy=0.25, sky=0.03)
    sky.fog_volume(density=0.012, color=(0.35, 0.4, 0.5), size=(600, 300, 40), loc=(150, 0, 5), falloff_height=0.2)
import bpy  # noqa: E402
FLOOR = cab.FLOOR
CAB_YAW = math.degrees(R.rotation_euler[2])
W = lambda v: tuple(R.matrix_world @ Vector(v))                 # cab-local point -> world  # noqa: E731
WD = lambda v: tuple(R.matrix_world.to_3x3() @ Vector(v))       # cab-local direction -> world  # noqa: E731


def obj_world(name):
    bpy.context.view_layer.update()
    return bpy.data.objects[name].matrix_world.translation.copy()


def drop_z(x, y, top):
    """World z of the first surface below a cab-local (x, y) point."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = bpy.context.scene.ray_cast(dg, Vector(W((x, y, top))), Vector((0, 0, -1)))
    return loc if hit else None


def soft(name, loc, target, energy, size, color):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = energy, size, color
    lo = bpy.data.objects.new(name, ld)
    core.link(lo)
    lo.location = W(loc)
    core.look_at(lo, tuple(target))
    return lo


DAY = (0.78, 0.84, 0.92)


def seated(who, ik, lean=16, extra=None, x=8.58):
    sx, sy, sz = C["seats"]["driver"]
    ex = {"spine04": [("rot", "X", lean)], "spine02": [("rot", "X", lean * 0.5)], "head": [("rot", "X", -lean * 0.6)]}   # +X leans the seated torso forward; head stays level
    ex.update(extra or {})
    spec = people.preset("sit_bench", curl_L=0.35, curl_R=0.35, extra=ex)
    return people.person(who, loc=W((x, sy, 0)), yaw=CAB_YAW + 90, pose_spec=spec, seat=R.matrix_world.translation.z + sz,
                         ik=ik)


if shot == "5.3":
    e = R.matrix_world @ C["eye"]
    tgt = R.matrix_world @ Vector((40.0, 0.0, 0.2))
    core.camera(loc=tuple(e), target=tuple(tgt), lens=22, fstop=8.0)
elif shot == "5.4":
    # Madhav throws the brake to emergency: right hand closed round the red knob, pushed forward
    C["brake"].rotation_euler = (0, math.radians(32), 0)
    knob = obj_world("brake_knob")
    P = seated("madhav", [("R", tuple(knob + Vector((0, 0, 0.012))), WD((-0.4, -0.7, -0.5)), WD((0.55, 0.05, -0.85)),
                           {"palm": WD((-0.15, 0.0, 1.0))})],   # right hand: palm_axis +Z is the back of the hand
               extra=people.hand("R", 1.0, 0.85))
    soft("window_day", (9.42, 0.35, 3.0), tuple(knob), 20.0, 0.9, DAY)
    cam = W((8.9, -0.36, C["desk_h"] + 0.48))
    core.camera(loc=cam, target=tuple(knob + Vector((0, 0, 0.03))), lens=58, fstop=2.2)
    bpy.context.scene.camera.data.dof.focus_distance = (Vector(cam) - knob).length
elif shot == "5.6":
    # after: empty driver's seat, his cap left on the console, fog outside
    top = drop_z(C["desk_x"] + 0.1, 0.6, 3.2)
    people.loose_cap(C["coll"], tuple(top) if top else W((C["desk_x"] + 0.1, 0.6, C["desk_h"] + 0.1)), yaw_deg=CAB_YAW - 125, tilt_deg=-10)
    soft("window_day", (9.45, 0.25, 3.0), W((8.3, 0.5, FLOOR + 0.6)), 55.0, 1.3, DAY)
    cam = W((8.8, -1.02, FLOOR + 1.47))
    core.camera(loc=cam, target=W((8.72, 0.66, FLOOR + 0.72)), lens=19, fstop=4.0)
    bpy.context.scene.camera.data.dof.focus_distance = (Vector(cam) - Vector(W((8.5, 0.66, FLOOR + 0.7)))).length
elif shot == "6.2":
    # present day: Nilesh's left hand on the horn lever, pulling it back - the three horns
    C["horn"].rotation_euler = (0, math.radians(-38), 0)
    knob = obj_world("horn_knob")
    P = seated("nilesh", [("L", tuple(knob + Vector((0, 0, 0.025))), WD((-0.4, 0.7, -0.5)), WD((0.5, 0.15, -0.85)),
                           {"palm": WD((0.0, 0.0, -1.0)), "palm_axis": (0, 0, -1)})],
               extra=people.hand("L", 0.75, 0.55), lean=12)
    soft("instrument_key", (9.28, 0.88, C["desk_h"] + 0.42), tuple(knob), 5.0, 0.25, (0.62, 0.85, 1.0))
    cam = W((9.33, 1.26, C["desk_h"] + 0.55))
    core.camera(loc=cam, target=tuple(knob + Vector((-0.04, 0, 0))), lens=60, fstop=2.4)
    bpy.context.scene.camera.data.dof.focus_distance = (Vector(cam) - knob).length
if os.environ.get("DEBUG_CAM") and shot in ("5.4", "6.2"):
    rg = P["rig"]
    bpy.context.view_layer.update()
    sd = "R" if shot == "5.4" else "L"
    for b in (f"upperarm01.{sd}", f"wrist.{sd}", "head"):
        print("DBG", b, tuple(round(c, 3) for c in R.matrix_world.inverted() @ (rg.matrix_world @ rg.pose.bones[b].head)))
    print("DBG knob", tuple(round(c, 3) for c in R.matrix_world.inverted() @ knob))
if os.environ.get("DEBUG_CAM"):   # wide check of the staging from the assistant's side
    core.camera(loc=W((8.2, -1.25, FLOOR + 1.6)), target=W((8.75, 0.55, FLOOR + 0.9)), lens=18, fstop=16)
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
