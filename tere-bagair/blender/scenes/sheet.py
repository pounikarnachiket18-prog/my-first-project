"""Character sheet tiles: python scenes/sheet.py WHO [spp] [tiles] -> tmp/sheets/WHO_*.png"""
import sys, os, bpy, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from mathutils import Vector
from lib import stage, act, drape, materials as M
who = sys.argv[1]; spp = int(sys.argv[2]) if len(sys.argv) > 2 else 32; only = sys.argv[3].split(",") if len(sys.argv) > 3 else None; SC = float(sys.argv[4]) if len(sys.argv) > 4 else 1.
OUT = os.path.abspath(os.path.join(stage.B, "..", "..", "tmp", "sheets")); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=f"{stage.B}/chr_{who}.blend"); s = bpy.context.scene; a = act.Actor(who.title()); ez = a.eyes().z
def L(n, loc, sz, pw, col, spec=True):
    l = bpy.data.lights.new(n, 'AREA'); l.size = sz; l.energy = pw; l.color = col; o = bpy.data.objects.new(n, l); s.collection.objects.link(o); o.visible_glossy = spec; o.location = loc; o.rotation_euler = (Vector((0, 0, 1.2))-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
L("key", (-2.3, -3.2, 2.9), 1.8, 150, (1, .90, .79)); L("fill", (3, -3, 1.6), 3, 75, (.85, .91, 1), False); L("rim", (1.9, 2.4, 2.7), 1.0, 260, (1, .82, .60)); L("rim2", (-2.2, 2.2, 2.2), 1.0, 90, (.8, .9, 1))
for loc, rot in (((0, 0, 0), 0), ((0, 14, 0), math.pi/2)): bpy.ops.mesh.primitive_plane_add(size=80, location=loc, rotation=(rot, 0, 0)); bpy.context.object.data.materials.append(M.simple("sheetfloor", M.srgb("#8f8578"), 1.))
w = bpy.data.worlds.new("w"); s.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (*M.srgb("#b7aa9a"), 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); s.collection.objects.link(co); s.camera = co; c.sensor_width = 24; c.sensor_fit = 'VERTICAL'
s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.render.use_persistent_data = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
def shoot(n, yaw, exp, z, h, res, lens=70, k=1., wind=(0, 0, 0)):
    if only and n not in only: return
    a.__init__(a.rig.name.split("_")[0], (0, 0, 0), math.radians(yaw)); a.stand(); a.face(exp, k=k); a.apply(1); s.frame_set(1); drape.update(a, 1.3, wind=wind)
    d = h*lens/24; co.location = (0, -d, z+.02); co.rotation_euler = (Vector((0, 0, z))-co.location).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens
    s.render.resolution_x, s.render.resolution_y = [int(q*SC) for q in res]; s.render.filepath = f"{OUT}/{who}_{n}.png"; bpy.ops.render.render(write_still=True); print("TILE", who, n, flush=True)
for n, y in (("front", 0), ("tq", 38), ("side", 90), ("back", 180)): shoot(n, y, "neutral", .95, 2.08, (520, 1080))
shoot("hero", 28, "soft", ez-.05, .50, (800, 1000)); shoot("wind", -55, "soft", .95, 2.2, (800, 1000), wind=(1.3, .3, 0))
for e in ("neutral", "longing", "soft", "smile", "joy", "wonder", "tender"): shoot("e_"+e, 8, e, ez-.03, .41, (480, 640))
shoot("cloth", 12, "neutral", ez-.42, .66, (640, 720)); shoot("eyes", 4, "soft", ez, .16, (900, 420), 100)
