"""Storyboard/preview renderer. shot.py SHOT[,SHOT..] [scale%] [spp]"""
import sys, os, bpy, math, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from mathutils import Vector, Matrix
from lib import stage, act; from lib import board; from lib.shots import SHOTS
OUT = os.path.join(stage.B, "..", "..", "tmp", "shots"); os.makedirs(OUT, exist_ok=True)
ids = sys.argv[1].split(","); pc = int(sys.argv[2]) if len(sys.argv) > 2 else 40; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 20
def load(n):
    with bpy.data.libraries.load(f"{stage.B}/chr_{n}.blend") as (a, b): b.collections = [c for c in a.collections if c.startswith("CHR_")]
    [bpy.context.scene.collection.children.link(c) for c in b.collections]
cur = None
for sid in ids:
    t0 = time.time(); sh = SHOTS[sid]
    if cur != sh["set"]:
        bpy.ops.wm.open_mainfile(filepath=f"{stage.B}/{sh['set']}.blend"); cur = sh["set"]; s = bpy.context.scene; [load(n) for n in (("JUDGE", "CLERK") if cur == "courtroom" else ("WOMAN", "HUSBAND", "INSPECTOR", "CONSTABLE"))]
        A = {n: act.Actor(n) for n in (("Judge", "Clerk") if cur == "courtroom" else ("Woman", "Husband", "Inspector", "Constable"))}
        c = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", c); s.collection.objects.link(co); s.camera = co; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 24
        s.render.engine = 'CYCLES'; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2; s.cycles.transparent_max_bounces = 8; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.use_persistent_data = True
    for n in sh.get('extra', ()):
        if n.title() not in A: load(n); A[n.title()] = act.Actor(n.title())
    for o in [o for o in bpy.data.objects if o.name.startswith("TMP_")]: bpy.data.objects.remove(o)
    piv = bpy.data.objects.get('DoorPivot'); 
    if piv: piv.rotation_euler[2] = 0
    [act.Actor.__init__(A[n], n, (3, 40, 0)) for n in ('Girl', 'Boy') if n in A]
    fr = sh["f"](A); [a.apply(1) for a in A.values()]; s.frame_set(1)
    cam, tgt, lens = Vector(fr["cam"]), Vector(fr["at"]), fr.get("lens", 35); co.location = cam; co.rotation_euler = ((tgt-cam).to_track_quat('-Z', 'Y')@__import__("mathutils").Quaternion((0, 0, 1), math.radians(fr.get("roll", 0)))).to_euler(); c.lens = lens; c.clip_start = .01; c.dof.use_dof = "f" in fr; c.dof.focus_distance = (Vector(fr.get("focus", tgt))-cam).length; c.dof.aperture_fstop = fr.get("f", 8)
    for im in bpy.data.images:   # which take each screen is showing
        k = os.path.basename(im.filepath).split(".")[0].split("_")
        if k[0] == "scr" and (k[1] in "whj" or k[1][0] == "w" or k[1] == "ht"): im.filepath = f"{stage.B}/scr_{fr.get('scr', {}).get(k[1][0], k[1][0])}.png"; im.reload()
    for q in bpy.data.materials:
        if q.node_tree and "IMG" in q.node_tree.nodes and q.node_tree.nodes["IMG"].image: q.node_tree.nodes["IMG"].image.reload()
    for a_ in A.values():
        for o in [a_.rig]+list(a_.rig.children_recursive): o.hide_render = a_.rig.name.split("_")[0] in fr.get("hide", ())
    for o in bpy.data.objects:
        if any(q in o.name for q in ('_wire', '_bud1', '_bud-1', '_stem')): o.hide_render = 'ear' in fr.get('hide', ())
        if o.name.startswith('Mon'): o.hide_render = 'Mon' in fr.get('hide', ())
    if "light" in fr:
        lo, to, pw = fr["light"]; l = bpy.data.lights.new("TMP_l", 'AREA'); l.size = .7; l.energy = pw; l.color = (1, .87, .72); o = bpy.data.objects.new("TMP_l", l); s.collection.objects.link(o); o.location = lo; o.rotation_euler = (Vector(to)-Vector(lo)).to_track_quat('-Z', 'Y').to_euler()
    s.view_settings.exposure = fr.get("ev", .0); s.cycles.samples = spp; s.render.resolution_x, s.render.resolution_y = fr.get("res", (1080, 1920)); s.render.resolution_percentage = pc if "res" not in fr else 100; s.render.filepath = os.path.join(OUT, sid+".png"); bpy.ops.render.render(write_still=True); print("SHOT", sid, round(time.time()-t0, 1), flush=True)
    if "ui" in fr:
        from PIL import Image
        im = Image.open(s.render.filepath).convert("RGBA"); u = Image.open(f"{stage.B}/ui_{fr['ui']}.png"); u = u if u.width <= im.width and im.width < 500 else u.resize((int(im.height*.8*480/624)*1, int(im.height*.8))); im.alpha_composite(u, ((im.width-u.width)//2, im.height-u.height)); im.convert("RGB").save(f"{stage.B}/scr_{fr['dst']}.png")
