"""Scene loading and per-frame set-up shared by the still and film renderers."""
import bpy, math, os
from mathutils import Vector, Quaternion
from . import stage, act, life
CAST = {"courtroom": ("JUDGE", "CLERK"), "home": ("WOMAN", "HUSBAND", "INSPECTOR", "CONSTABLE")}
def load(n):
    with bpy.data.libraries.load(f"{stage.B}/chr_{n}.blend") as (a, b): b.collections = [c for c in a.collections if c.startswith("CHR_")]
    [bpy.context.scene.collection.children.link(c) for c in b.collections]
def open_set(name, who=None):
    bpy.ops.wm.open_mainfile(filepath=f"{stage.B}/{name}.blend"); s = bpy.context.scene; act.an.USED.clear(); act.an.LAST.clear(); who = CAST[name] if who is None else who; [load(n) for n in who]; A = {n.title(): act.Actor(n.title()) for n in who}
    c = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", c); s.collection.objects.link(co); s.camera = co; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 24
    s.render.engine = 'CYCLES'; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2; s.cycles.transparent_max_bounces = 8; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.use_persistent_data = True
    return A
def camera(fr):
    co = bpy.context.scene.camera; c = co.data; cam, tgt = Vector(fr["cam"]), Vector(fr["at"]); co.location = cam; co.rotation_euler = ((tgt-cam).to_track_quat('-Z', 'Y')@Quaternion((0, 0, 1), math.radians(fr.get("roll", 0)))).to_euler()
    c.lens = fr.get("lens", 35); c.clip_start = .01; c.dof.use_dof = "f" in fr; c.dof.focus_distance = (Vector(fr.get("focus", tgt))-cam).length; c.dof.aperture_fstop = fr.get("f", 8); bpy.context.scene.view_settings.exposure = fr.get("ev", .0)
def screens(pick):
    """pick(letter) -> image path for the monitor that shows w(oman), h(usband) or j(udge)"""
    for im in bpy.data.images:
        k = im.get("feed")
        if k is None:
            q = os.path.basename(im.filepath).split(".")[0].split("_"); k = im["feed"] = q[1][0] if len(q) > 1 and q[0] == "scr" and q[1] in ("w", "h", "j", "wl", "ws", "wt", "ht") else ""
        if k and pick(k): im.filepath = pick(k); im.reload()
def hide(A, names):
    for a in A.values():
        for o in [a.rig]+list(a.rig.children_recursive): o.hide_render = a.rig.name.split("_")[0] in names
    for o in bpy.data.objects:
        if any(q in o.name for q in ('_wire', '_bud1', '_bud-1', '_stem')) and 'ear' in names: o.hide_render = True
        if o.name.startswith('Mon'): o.hide_render = 'Mon' in names
def area(fr):
    if "light" in fr and not bpy.data.objects.get("TMP_l"):
        lo, to, pw = fr["light"]; l = bpy.data.lights.new("TMP_l", 'AREA'); l.size = .7; l.energy = pw; l.color = (1, .87, .72); o = bpy.data.objects.new("TMP_l", l); bpy.context.scene.collection.objects.link(o); o.location = lo; o.rotation_euler = (Vector(to)-Vector(lo)).to_track_quat('-Z', 'Y').to_euler()
def frame(sh, A, t, d, T0):
    """pose everything for one moment of a shot"""
    for o in [o for o in bpy.data.objects if o.name.startswith("TMP_") and o.name != "TMP_l"]: bpy.data.objects.remove(o)
    for m in [m for m in bpy.data.meshes if not m.users]: bpy.data.meshes.remove(m)
    life.NOW[0] = t; k = sh.get("like", sh["id"]); fr = sh["f"](A, life.acted(k, t), life.acted(k, d), T0+t); [x.apply(1) for x in A.values()]; bpy.context.scene.frame_set(1); camera(fr); area(fr); hide(A, fr.get("hide", ()))
    if "scr" in fr: screens(lambda k: fr["scr"].get(k))
    return fr
