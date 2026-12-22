"""Station-master cabin interior at Keshavwadi Halt (close-up set, generic fittings, no railway logos).
  2.2  night: Aditya's cap set down on the train register, his hand still on the book; lamp-lit desk,
       block instrument and the lever frame behind.
  3.2  morning: Bapurao's weathered hands on a points lever, pulling it over.
Cabin-local frame: desk along +X against the front window wall (y = +1.0), lever frame at the back (y = -0.9).
usage: python3 shot_cabin.py -- <shot> <out.png> [w h samples]"""
import math
import os, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, konkan, people  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "2.2"
out = args[1] if len(args) > 1 else "/tmp/cabin.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 32
core.reset(res=res, samples=samples)
t0 = time.time()
coll = core.collection("CABIN")
night = shot == "2.2"
DH = 0.78           # desk height


def box(name, c, s, mat, bevel=0.0, rot=(0, 0, 0)):
    o = core.prim("cube", name, loc=c, rot=rot, scale=(s[0] / 2, s[1] / 2, s[2] / 2), mat=mat, coll=coll)
    if bevel:
        core.bevel(o, bevel, 2, 40)
    return o


# ---- room shell: lime-washed walls, green dado, red-oxide floor, window in the front wall
wall = core.simple("cabin_limewash", (0.46, 0.47, 0.4), 0.85)
dado = core.simple("cabin_dado", (0.07, 0.15, 0.11), 0.55)
floor = core.simple("cabin_floor", (0.2, 0.055, 0.035), 0.4, coat=0.15)
box("floor", (0, 0, -0.02), (4.0, 3.0, 0.04), floor)
box("ceiling", (0, 0, 3.0), (4.0, 3.0, 0.04), wall)
for nm, c, s in (("w_back", (0, -1.5, 1.5), (4.0, 0.08, 3.0)), ("w_left", (-2.0, 0, 1.5), (0.08, 3.0, 3.0)),
                 ("w_right", (2.0, 0, 1.5), (0.08, 3.0, 3.0))):
    box(nm, c, s, wall)
    box(nm + "_dado", (c[0] * 0.99, c[1] * 0.99, 0.55), (max(s[0], 0.09), max(s[1], 0.09), 1.1), dado)
# front wall with a window opening (x -0.9..0.9, z 1.0..2.1)
for nm, c, s in (("wf_l", (-1.45, 1.5, 1.5), (1.1, 0.08, 3.0)), ("wf_r", (1.45, 1.5, 1.5), (1.1, 0.08, 3.0)),
                 ("wf_low", (0, 1.5, 0.5), (1.8, 0.08, 1.0)), ("wf_top", (0, 1.5, 2.55), (1.8, 0.08, 0.9))):
    box(nm, c, s, wall)
frame_m = konkan.painted_wood_mat("cabin_window_frame", (0.04, 0.1, 0.07))
for k, x in enumerate((-0.9, 0.0, 0.9)):
    box(f"win_mullion{k}", (x, 1.5, 1.55), (0.05, 0.1, 1.1), frame_m)
for k, z in enumerate((1.0, 2.1)):
    box(f"win_rail{k}", (0, 1.5, z), (1.85, 0.1, 0.05), frame_m)
for k in range(1, 5):  # window bars
    core.prim("cyl", f"win_bar{k}", loc=(-0.9 + k * 0.36, 1.48, 1.55), scale=(0.008, 0.008, 0.55),
              mat=core.simple("bar_iron", (0.03, 0.03, 0.03), 0.5, metal=0.7), coll=coll)

# ---- desk with its things
wood = konkan.wood_mat("cabin_desk_teak", base=(0.1, 0.045, 0.018), dark=(0.035, 0.016, 0.008), grain_scale=(18.0, 1.0, 1.0))
box("desk_top", (0.0, 0.95, DH - 0.02), (2.2, 0.75, 0.04), wood, bevel=0.006)
box("desk_body_l", (-0.85, 0.95, (DH - 0.04) / 2), (0.45, 0.7, DH - 0.04), wood)
box("desk_body_r", (0.85, 0.95, (DH - 0.04) / 2), (0.45, 0.7, DH - 0.04), wood)
box("desk_baize", (0.0, 0.92, DH + 0.001), (1.1, 0.55, 0.002), core.simple("desk_baize", (0.03, 0.09, 0.05), 0.95))
# train register: thick ledger, cloth cover, open with ruled pages
cover = core.simple("register_cover", (0.18, 0.04, 0.03), 0.7)
page = core.new_mat("register_page")[0]
pn = page.node_tree.nodes
pb = core.bsdf_of(page)
wave = pn.new("ShaderNodeTexWave")
wave.wave_type, wave.bands_direction = "BANDS", "Y"
wave.inputs["Scale"].default_value = 55.0
wave.inputs["Distortion"].default_value = 0.0
rmp = pn.new("ShaderNodeValToRGB")
rmp.color_ramp.elements[0].position, rmp.color_ramp.elements[0].color = 0.04, (0.25, 0.3, 0.45, 1)
rmp.color_ramp.elements[1].position, rmp.color_ramp.elements[1].color = 0.08, (0.78, 0.74, 0.64, 1)
page.node_tree.links.new(wave.outputs["Fac"], rmp.inputs["Fac"])
page.node_tree.links.new(rmp.outputs["Color"], pb.inputs["Base Color"])
pb.inputs["Roughness"].default_value = 0.85
REG = Vector((0.1, 0.9, DH))
box("register_cover", REG + Vector((0, 0, 0.012)), (0.62, 0.42, 0.024), cover, bevel=0.004)
spread = core.image_mat("register_spread", os.path.join(core.ASSETS, "decals", "register_spread.png"), rough=0.85, alpha=False)
for sd in (-1, 1):
    pg = box(f"register_pages{sd}", REG + Vector((sd * 0.152, 0, 0.03)), (0.3, 0.4, 0.012), page)
    pg.rotation_euler = (0, math.radians(-sd * 3), 0)
    # the handwritten entries (tools/make_register.py): each page shows its half of the spread
    sh = core.prim("plane", f"register_sheet{sd}", loc=tuple(REG + Vector((sd * 0.152, 0, 0.0366))),
                   rot=(0, math.radians(-sd * 3), 0), scale=(0.149, 0.199, 1), mat=spread, coll=coll)
    uvl = sh.data.uv_layers.active.data
    for lp in sh.data.loops:
        u, v = uvl[lp.index].uv
        uvl[lp.index].uv = (u * 0.5 + (0.0 if sd < 0 else 0.5), v)
core.prim("cyl", "register_spine", loc=tuple(REG + Vector((0, 0, 0.026))), rot=(math.pi / 2, 0, 0), scale=(0.007, 0.007, 0.2),
          mat=cover, coll=coll, vertices=12)
pen = core.prim("cyl", "pen", loc=tuple(REG + Vector((0.24, -0.05, 0.043))), rot=(math.pi / 2, 0, math.radians(20)),
                scale=(0.005, 0.005, 0.07), mat=core.simple("pen_black", (0.01, 0.01, 0.012), 0.3), coll=coll)
# desk bell, telephone, hurricane lamp
brass = core.simple("cabin_brass", (0.55, 0.38, 0.14), 0.3, metal=1.0)
core.prim("sphere", "desk_bell", loc=(-0.45, 1.05, DH + 0.035), scale=(0.045, 0.045, 0.035), mat=brass, coll=coll)
core.prim("cyl", "desk_bell_base", loc=(-0.45, 1.05, DH + 0.006), scale=(0.055, 0.055, 0.006), mat=core.simple("bell_base", (0.02, 0.02, 0.02), 0.4), coll=coll)
bake = core.simple("bakelite", (0.012, 0.012, 0.012), 0.25, coat=0.4)
box("phone_base", (0.72, 1.08, DH + 0.04), (0.2, 0.16, 0.08), bake, bevel=0.02)
core.prim("cyl", "phone_dial", loc=(0.72, 1.0, DH + 0.07), rot=(math.radians(-60), 0, 0), scale=(0.045, 0.045, 0.006), mat=core.simple("phone_dial", (0.6, 0.6, 0.58), 0.3, metal=0.6), coll=coll)
hs = box("phone_handset", (0.72, 1.1, DH + 0.11), (0.22, 0.05, 0.035), bake, bevel=0.015)
lamp_glass = core.new_mat("cabin_lamp_glass")[0]
lg = core.bsdf_of(lamp_glass)
lg.inputs["Transmission Weight"].default_value = 1.0
lg.inputs["Roughness"].default_value = 0.08
if night:
    lg.inputs["Emission Color"].default_value = (1.0, 0.62, 0.28, 1)
    lg.inputs["Emission Strength"].default_value = 5.0
tin = core.simple("cabin_lamp_tin", (0.06, 0.06, 0.055), 0.45, metal=0.8)
LP = Vector((-0.78, 1.12, DH))
core.prim("cyl", "lamp_base", loc=tuple(LP + Vector((0, 0, 0.04))), scale=(0.07, 0.07, 0.04), mat=tin, coll=coll, vertices=24)
core.prim("sphere", "lamp_globe", loc=tuple(LP + Vector((0, 0, 0.15))), scale=(0.06, 0.06, 0.08), mat=lamp_glass, coll=coll)
core.prim("cone", "lamp_cap", loc=tuple(LP + Vector((0, 0, 0.25))), scale=(0.06, 0.06, 0.03), mat=tin, coll=coll, vertices=20)
# block instrument: wooden cabinet, round window with a needle over three coloured sectors, a commutator handle
inst = box("block_instrument", (0.35, 1.18, DH + 0.24), (0.32, 0.18, 0.48), wood, bevel=0.01)
core.prim("cyl", "block_dial", loc=(0.35, 1.085, DH + 0.36), rot=(math.pi / 2, 0, 0), scale=(0.09, 0.09, 0.004),
          mat=core.simple("block_dial_ivory", (0.7, 0.67, 0.58), 0.4), coll=coll, vertices=40)
for k, (col, ang) in enumerate((((0.5, 0.04, 0.03), -40), ((0.05, 0.3, 0.08), 0), ((0.6, 0.45, 0.04), 40))):
    seg = box(f"block_sector{k}", (0.35 + 0.05 * math.sin(math.radians(ang)), 1.081, DH + 0.36 + 0.05 * math.cos(math.radians(ang))),
              (0.035, 0.002, 0.03), core.simple(f"block_sec{k}", col, 0.5), rot=(0, math.radians(ang), 0))
needle = box("block_needle", (0.35, 1.079, DH + 0.385), (0.006, 0.002, 0.06), core.simple("needle_black", (0.01, 0.01, 0.01), 0.4))
core.prim("cyl", "block_handle", loc=(0.35, 1.07, DH + 0.15), rot=(math.pi / 2, 0, 0), scale=(0.025, 0.025, 0.03), mat=brass, coll=coll, vertices=20)
core.prim("cyl", "block_dome", loc=(0.35, 1.0, DH + 0.53), scale=(0.08, 0.08, 0.02), mat=brass, coll=coll, vertices=24)

# ---- lever frame at the back: levers lean toward the operator (pulled = toward +Y)
LEV = {1: (0.45, 0.03, 0.03), 2: (0.01, 0.01, 0.01), 3: (0.01, 0.01, 0.01), 4: (0.03, 0.1, 0.35)}  # signal red, points black, lock blue
steel = core.simple("lever_steel", (0.62, 0.62, 0.6), 0.22, metal=1.0)
box("lever_frame_bed", (0.0, -0.95, 0.12), (1.6, 0.35, 0.24), core.simple("frame_iron", (0.03, 0.03, 0.032), 0.55, metal=0.5))
box("lever_quadrant", (0.0, -0.95, 0.26), (1.6, 0.12, 0.04), core.simple("frame_iron_top", (0.05, 0.05, 0.05), 0.4, metal=0.6))
levers = {}
for k, col in LEV.items():
    x = -0.6 + (k - 1) * 0.4
    piv = bpy.data.objects.new(f"lever{k}_pivot", None)
    core.link(piv, coll)
    piv.location = (x, -0.95, 0.2)
    pm = core.simple(f"lever_paint{k}", col, 0.45, coat=0.3)
    bar = box(f"lever{k}_bar", (0, 0, 0.5), (0.045, 0.022, 1.0), pm, bevel=0.004)
    grip = core.prim("cyl", f"lever{k}_grip", loc=(0, 0, 1.08), scale=(0.022, 0.022, 0.08), mat=steel, coll=coll, vertices=16)
    catch = box(f"lever{k}_catch", (0, 0.038, 0.95), (0.03, 0.014, 0.15), steel, bevel=0.004)   # catch handle on the operator side
    plate = box(f"lever{k}_plate", (0, 0.012, 0.78), (0.04, 0.003, 0.05), core.simple("enamel_white", (0.75, 0.75, 0.72), 0.3, coat=0.5))
    for o in (bar, grip, catch, plate):
        o.parent = piv
    piv.rotation_euler = (math.radians(12), 0, 0)    # normal position: leaning back, away from the operator (+X tips to -Y)
    levers[k] = piv

# ---- light
if night:
    ld = bpy.data.lights.new("lamp_flame", "POINT")
    ld.energy, ld.shadow_soft_size, ld.color = 45.0, 0.03, (1.0, 0.6, 0.28)
    lo = bpy.data.objects.new("lamp_flame", ld)
    core.link(lo, coll)
    lo.location = tuple(LP + Vector((0, 0, 0.15)))
    moon = bpy.data.lights.new("window_moon", "AREA")
    moon.energy, moon.size, moon.color = 26.0, 1.6, (0.5, 0.62, 1.0)
    bg = bpy.context.scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[1].default_value = 0.02
else:
    moon = bpy.data.lights.new("window_day", "AREA")
    moon.energy, moon.size, moon.color = 95.0, 1.7, (1.0, 0.86, 0.68)
mo = bpy.data.objects.new(moon.name, moon)
core.link(mo, coll)
mo.location = (0.0, 1.9, 1.6)
core.look_at(mo, (0.0, 0.0, 0.8))

if shot == "2.2":
    # cap set down on the register; Aditya's right hand still resting on the open page
    people.loose_cap(coll, tuple(REG + Vector((-0.2, 0.02, 0.037))), yaw_deg=160, tilt_deg=0)
    spec = people.preset("stand", curl_R=0.15, extra={"spine04": [("rot", "X", 20)], "spine02": [("rot", "X", 10)], "head": [("rot", "X", 18)]})
    people.person("aditya", loc=(0.38, 0.36, 0.0), yaw=180, pose_spec=spec,
                  ik=[("R", tuple(REG + Vector((0.17, -0.1, 0.05))), (0.6, -0.5, -0.6), (-0.1, 1.0, -0.15), {"palm": (0.0, 0.0, -1.0)})])
    cam = Vector((-0.42, 0.3, DH + 0.5))
    core.camera(loc=tuple(cam), target=tuple(REG + Vector((0.09, 0.06, 0.03))), lens=35, fstop=2.4)
    bpy.context.scene.camera.data.dof.focus_distance = (REG - cam).length
elif shot == "3.3":
    # next morning: low across the left page, the entries receding — every line ends "किमी 418 — तीन हॉर्न"
    cam = REG + Vector((-0.06, -0.34, 0.2))
    tgt = REG + Vector((-0.1, 0.0, 0.036))
    core.camera(loc=tuple(cam), target=tuple(tgt), lens=50, fstop=2.8)
    bpy.context.scene.camera.data.dof.focus_distance = (tgt - cam).length
elif shot == "3.2":
    # lever 2 (points) pulled over: both hands on it, the catch squeezed
    levers[2].rotation_euler = (math.radians(-18), 0, 0)
    bpy.context.view_layer.update()
    PM = levers[2].matrix_world
    grip = PM @ Vector((0, 0, 1.08))
    on_bar = lambda z, dy=0.0: PM @ Vector((0, dy, z))  # noqa: E731  point on the lever, pivot frame
    spec = people.preset("stand", curl_R=0.85, curl_L=0.8, extra={"spine04": [("rot", "X", 12)], "head": [("rot", "X", 14)]})
    people.person("bapurao", loc=(-0.2 + 0.02, -0.2, 0.0), yaw=0, pose_spec=spec,
                  # right hand over the top of the grip (palm arg = back of the right hand), left hand round the bar lower down
                  ik=[("R", tuple(on_bar(1.1, 0.02)), (0.5, 0.4, -0.6), (0.0, -0.6, -0.8), {"palm": (0.0, 0.5, 0.85)}),
                      ("L", tuple(on_bar(0.93, 0.045)), (-0.5, 0.4, -0.6), (1.0, -0.3, 0.0),
                       {"palm": (0.0, -1.0, 0.0), "palm_axis": (0, 0, -1)})])
    tgt = on_bar(0.98, 0.03)
    cam = Vector((0.5, -0.42, 0.98))
    core.camera(loc=tuple(cam), target=tuple(tgt), lens=75, fstop=2.4)
    key = bpy.data.lights.new("hands_key", "AREA")      # morning sun bounced off the platform, through the side door
    key.energy, key.size, key.color = 30.0, 0.6, (1.0, 0.82, 0.6)
    ko = bpy.data.objects.new("hands_key", key)
    core.link(ko, coll)
    ko.location = (0.9, -0.1, 1.5)
    core.look_at(ko, tuple(tgt))
    bpy.context.scene.camera.data.dof.focus_distance = (tgt - cam).length
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
