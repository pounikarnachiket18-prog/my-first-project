"""Character design sheet tiles: sheet.py WHO [spp] -> tmp/sheets/WHO_*.png (composited by tools/sheets.js)"""
import sys, os, bpy, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from mathutils import Vector
from lib import stage, act, materials as M
who = sys.argv[1]; spp = int(sys.argv[2]) if len(sys.argv) > 2 else 32; only = sys.argv[3].split(",") if len(sys.argv) > 3 else None
OUT = os.path.abspath(os.path.join(stage.B, "..", "..", "tmp", "sheets")); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=f"{stage.B}/chr_{who}.blend"); s = bpy.context.scene; a = act.Actor(who.title()); ez = a.eyes().z
def L(n, loc, sz, pw, col, spec=True):
    l = bpy.data.lights.new(n, 'AREA'); l.size = sz; l.energy = pw; l.color = col; o = bpy.data.objects.new(n, l); s.collection.objects.link(o); o.visible_glossy = spec; o.location = loc; o.rotation_euler = (Vector((0, 0, 1.15))-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
L("key", (-2.3, -3.2, 2.9), 1.5, 165, (1, .89, .76)); L("fill", (3, -3, 1.6), 3, 75, (.85, .91, 1), False); L("rim", (1.9, 2.4, 2.7), 1.0, 210, (1, .84, .64)); L("rim2", (-2.2, 2.2, 2.2), 1.0, 90, (.8, .9, 1))
bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(M.simple("sheetfloor", M.srgb("#8f8578"), 1.))
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 14, 0), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(M.simple("sheetfloor", M.srgb("#8f8578"), 1.))
w = bpy.data.worlds.new("w"); s.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (*M.srgb("#b7aa9a"), 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); s.collection.objects.link(co); s.camera = co; c.sensor_width = 24; c.sensor_fit = 'VERTICAL'
s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.render.use_persistent_data = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
def shoot(n, yaw, exp, z, h, res, lens=70, k=1.):
    if only and n not in only: return
    a.__init__(a.rig.name.split("_")[0], (0, 0, 0), math.radians(yaw)); a.stand(); a.face(exp, k=k); a.apply(1); s.frame_set(1)
    d = h*lens/24; co.location = (0, -d, z+.02); co.rotation_euler = (Vector((0, 0, z))-co.location).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens
    s.render.resolution_x, s.render.resolution_y = res; s.render.filepath = f"{OUT}/{who}_{n}.png"; bpy.ops.render.render(write_still=True); print("TILE", who, n, flush=True)
EX = {"JUDGE": ("neutral", "stern", "suspicious", "knowing", "angry", "shock"), "WOMAN": ("neutral", "nervous", "pleading", "fear", "shock", "stern"), "HUSBAND": ("neutral", "cold", "suspicious", "angry", "shock", "fear")}.get(who, ("neutral", "stern", "suspicious"))
for n, y in (("front", 0), ("tq", 38), ("side", 90), ("back", 180)): shoot(n, y, "neutral", .93 if who not in ("INSPECTOR", "CONSTABLE") else 1.0, 2.02 if who not in ("INSPECTOR", "CONSTABLE") else 2.18, (460, 1080))
shoot("hero", 24, {"WOMAN": "nervous", "HUSBAND": "cold"}.get(who, "stern"), ez-.05, .46, (800, 1000))
for e in EX: shoot("e_"+e, 6, e, ez-.03+(.03 if who in ("INSPECTOR", "CONSTABLE") else 0), .41, (480, 750), k=1.7)
shoot("cloth", 12, "neutral", ez-.40, .62, (640, 720))
