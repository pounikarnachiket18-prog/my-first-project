"""Shot renderer: film.py S01,S05 [--at .1,.6] | [--fps 6] [--res 360] [--spp 12] [--mb] -> tmp/stills or tmp/frames/<res>_<fps>/SNN_ffff.jpg"""
import sys, os, bpy, math, time, argparse, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from mathutils import Vector, Matrix
from lib import places, sets, shots as SH, act, stage, drape, world as W, materials as M, anim as an, people, fireworks
a = argparse.ArgumentParser(); a.add_argument("ids"); a.add_argument("--at"); a.add_argument("--fps", type=float, default=6); a.add_argument("--res", type=int, default=360); a.add_argument("--spp", type=int, default=12); a.add_argument("--mb", action="store_true"); a.add_argument("--pad", type=int, default=0); a.add_argument("--fast", action="store_true"); a = a.parse_args(); T = os.path.abspath(os.path.join(stage.B, "..", "..", "tmp"))
want = [s for s in SH.S if (a.ids == "all" or a.at or s["id"] not in SH.OUT) if a.ids == "all" or s["id"] in a.ids.split(",") or s["set"] in a.ids.split(",")]
def outs(s):
    d = s["b"]-s["a"]
    if a.at: return [(f"{T}/stills/{s['id']}_{int(float(q)*100):02d}.jpg", float(q)*d) for q in a.at.split(",")]
    f0, f1 = (math.ceil(q*a.fps-1e-6) for q in SH.USE.get(s["id"], (s["a"], s["b"]))); return [(f"{T}/frames/{a.res}_{a.fps:g}/{s['id']}_{f:04d}.jpg", f/a.fps-s["a"]) for f in range(max(0, f0-a.pad), f1+a.pad)]      # pad: spare frames past each cut for the transitions
def load(name):
    bpy.ops.wm.read_factory_settings(use_empty=True); E = {**sets.SETS, **places.PLACES}[name](); act.an.USED.clear(); act.an.LAST.clear(); sc = bpy.context.scene
    for n in ("ISHAAN", "MEHER"):
        with bpy.data.libraries.load(f"{stage.B}/chr_{n}.blend") as (x, y): y.collections = [c for c in x.collections if c.startswith("CHR_")]
        [sc.collection.children.link(c) for c in y.collections]
    c = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", c); sc.collection.objects.link(co); sc.camera = co; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 24; c.clip_start = .008; c.clip_end = 900; l = [W.area(n, (0, 0, -99), (0, 0, 0), .6, 1) for n in ("key", "rim")]; [(setattr(q, "visible_camera", False), setattr(q.data, "shape", "DISK")) for q in l]; [setattr(q, "visible_glossy", i == 0) for i, q in enumerate(l)]; r = sc.render; r.engine = 'CYCLES'; q = sc.cycles; q.samples = a.spp; q.use_denoising = True; q.max_bounces = 5; q.diffuse_bounces = 2; q.glossy_bounces = 2; q.volume_bounces = 0; q.transparent_max_bounces = 10; q.caustics_reflective = q.caustics_refractive = False; q.volume_step_rate = 4; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = EXPO.get(name, 0); r.use_persistent_data = True; r.resolution_x = a.res; r.resolution_y = a.res*16//9; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.use_motion_blur = a.mb; r.motion_blur_shutter = .5; r.motion_blur_position = 'START'
    if a.fast:      # animatic: a third of the hair at 1.7x width, no subdivision, light denoiser
        q.denoising_prefilter = 'ACCURATE'; q.denoising_quality = 'HIGH'; q.max_bounces = 4; q.sample_clamp_indirect = 4
        for o in sc.objects:
            if o.type == 'CURVES' and o.data.curves and len(o.data.curves) > 3000:
                n = len(o.data.curves); o.data.remove_curves(indices=[i for i in range(n) if i % 3])
                for at in o.data.attributes:
                    if at.name == "radius": v = np.empty(len(at.data), np.float32); at.data.foreach_get("value", v); at.data.foreach_set("value", v*1.7)
            if o.name.split("_")[0] in ("Ishaan", "Meher"): [setattr(m, "render_levels", 0) for m in o.modifiers if m.type == 'SUBSURF']
    from lib import drape; drape.neat_brows(bpy.data.objects["Meher_brows"])
    k = bpy.data.objects.get("Meher_kurta")      # her sleeve ends sit a little proud of the arm, so skin never shows through
    if k:
        me = k.data; co = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); ti = [i for i, m in enumerate(me.materials) if m.name == "Meher_trim"]; tv = np.array(sorted({v for p in me.polygons if p.material_index in ti for v in p.vertices if abs(co[v, 0]) > .2}))
        if len(tv):
            D = np.array([np.sqrt(((co[tv]-c)**2).sum(1)).min() if abs(c[0]) > .2 else 9 for c in co]); w = np.clip(1-D/.045, 0, 1); w = w*w*(3-2*w); nr_ = np.array([v.normal[:] for v in me.vertices]); co += nr_*(w*.0085)[:, None]; me.vertices.foreach_set("co", co.ravel()); me.update()
    sh = bpy.data.objects["Ishaan_shoes"].data; P = np.zeros(len(sh.vertices)*3); sh.vertices.foreach_get("co", P); P = P.reshape(-1, 3)      # the high ankle lining of his shoes came through the trouser leg: keep it well inside
    for side in (P[:, 0] < 0, P[:, 0] >= 0): k = side & (P[:, 2] > .13); c = P[k, :2].mean(0); q = side*np.clip((P[:, 2]-.085)/.045, 0, 1)*.42; P[:, :2] += (c-P[:, :2])*q[:, None]
    sh.vertices.foreach_set("co", P.ravel()); sh.update()
    ch = bpy.data.objects["Meher_churidar"].data; import bmesh; bm = bmesh.new(); bm.from_mesh(ch); bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(v.co.z for v in f.verts) > .30], context='FACES'); bm.to_mesh(ch); bm.free(); ch.update()      # leggings above the shin are never seen and came through the skirt at the knee
    E["people"] = people.People(name, E); return E, act.Actor("Ishaan"), act.Actor("Meher"), l
KEY = dict(haveli0=(20, "#dfe6ff", 10, "#c9d6ff"), lane=(13, "#ffdcb8", 16, "#8fb0ff"), lake=(16, "#ffdcc0", 0, "#ffffff"), haveli=(16, "#ffe6cc", 0, "#ffffff"), garden=(16, "#ffe6cc", 0, "#ffffff"), forest=(30, "#fff0dc", 0, "#ffffff"), colonnade=(24, "#ffe8d0", 0, "#ffffff"), roof=(13, "#ffdab4", 14, "#a9c0ff"), baoli=(20, "#ffe6cc", 0, "#ffffff"), sheesh=(15, "#ffd2a0", 9, "#ffb870"), mustard=(20, "#ffe8c8", 0, "#ffffff"), snow=(15, "#ffdcc4", 8, "#ffb27a"), desert=(20, "#ffcfa4", 0, "#ffffff"), camp=(14, "#ffcf9c", 13, "#a9c0ff"))
EXPO = dict(baoli=.25, sheesh=.3, camp=.35, snow=.1, haveli0=.75, lane=.55, colonnade=.45, forest=.75, roof=.3)
def rig(fr, st, A, ls):
    """key and rim follow the face nearest the lens, fade with distance so wide shots keep the natural light"""
    c = Vector(fr["cam"]); H = [a.w("head")+Vector((0, 0, .06)) for a in A if a.rig.location.z > -40]; k, r = ls
    if not H: k.data.energy = r.data.energy = 0; return
    h = min(H, key=lambda q: (q-c).length); v = c-h; v.z = 0; v = v.normalized() if v.length > .05 else Vector((0, -1, 0)); s = Vector((-v.y, v.x, 0)); D = (c-h).length; w = 1 if D < 3 else max(.25, 1.6-D*.2); e, col, e2, col2 = KEY[st]
    k.visible_glossy = D < 1.9      # catchlight for close faces only; further away the key would show as a disc on silk and marble
    if "light" in fr: k.location, to, p, col = Vector(fr["light"][0]), Vector(fr["light"][1]), fr["light"][2], fr["light"][3]
    else: d = 1.5; k.location = h+(v*.75+s*.8).normalized()*d+Vector((0, 0, .55)); to = h; p = e*w
    k.data.energy = p; k.data.color = W.srgb(col); k.rotation_euler = (to-k.location).to_track_quat('-Z', 'Y').to_euler(); r.location = h-v*1.5-s*.9+Vector((0, 0, 1.0)); r.rotation_euler = (h-r.location).to_track_quat('-Z', 'Y').to_euler(); r.data.energy = e2*w; r.data.color = W.srgb(col2)
def camkey(fr, f):
    co = bpy.context.scene.camera; c = co.data; p, q = Vector(fr["cam"]), Vector(fr["at"]); d = (q-p).normalized()
    if fr.get("up"): u = Vector(fr["up"]); u = (u-d*u.dot(d)).normalized(); x = d.cross(u); R = Matrix((x, u, -d)).transposed().to_quaternion()
    else: R = d.to_track_quat('-Z', 'Y')
    co.rotation_mode = 'QUATERNION'; co.location = p; R = R@Matrix.Rotation(math.radians(fr.get("roll", 0)), 3, 'Z').to_quaternion(); co.rotation_quaternion = R; c.lens = fr["lens"]; c.dof.use_dof = True; c.dof.focus_distance = max(.03, (Vector(fr.get("focus", q))-p).length); c.dof.aperture_fstop = fr.get("f", 8)
    [co.keyframe_insert(k, frame=f) for k in ("location", "rotation_quaternion")]
def pose(E, I, H, s, t, f):
    SH.SHOWN.clear(); d = s["b"]-s["a"]; I.rig.location = H.rig.location = (0, 0, -50); fr = s["f"](E, I, H, t, min(1, max(0, t/d)))
    for A in (I, H):
        if A.rig.location.z > -40: A.apply(f)
        [A.rig.keyframe_insert(k, frame=f) for k in ("location", "rotation_euler")]
    return fr
# where the moon hangs: azimuth from +Y, elevation, apparent width in degrees. Lane shots without an entry get it at the end of the street they look down
MOON = dict(S00=(-14, 20, 15), S25=(-38, 21, 11), S39=(-14, 23, 15), S40=(10, 44, 13), S41=(-17, 9, 10), S42=(5, 15, 15), S43=(0, 45, 11), S44=(33, 4, 9), S45=(7, 6, 12), S49=(6, 15, 15), S56=(4, 16, 15), S58=(-6, 19, 15), S08=(4, 36, 17), S16=(3, 15, 14), S14=(-9, 15, 12))
def luna(E, s, fr, t):
    if "luna" not in E: return
    v = Vector(fr["at"])-Vector(fr["cam"]); az, el, deg = MOON.get(s["id"], (0 if v.y > 0 else 176, 23, 15)); W.aim_moon(E["luna"], fr["cam"], az, el, deg); n = sc.world.node_tree.nodes.get("twinkle")
    if n: n.outputs[0].default_value = t*1.6
done = 0; FIXED = {}; SUN0 = {}
for name in dict.fromkeys(s["set"] for s in want):
    todo = [(s, o, t) for s in want if s["set"] == name for o, t in outs(s) if not os.path.exists(o) or a.at]
    if not todo: continue
    E, I, H, l = load(name); last = None; FIXED[name] = set(E)
    for s, o, t in todo:
        t0 = time.time(); sc = bpy.context.scene
        if last != s["id"]:      # set pieces made by one shot stay out of the others
            for A in (I, H): A.rig.animation_data_clear()
            sc.camera.animation_data_clear(); act.an.LAST.clear(); last = s["id"]
            tr = []; tf = []; d = s["b"]-s["a"]
            for q in [i/12 for i in range(13)]:
                fr = pose(E, I, H, s, q*d, 1); tr.append((s["a"]+q*d, Vector(fr["cam"]), [Vector(A.w("spine04")) for A in (I, H) if A.rig.location.z > -40])); tf.append((s["a"]+q*d, Vector(fr["cam"]), Vector(fr["at"]), fr["lens"]))
            E["people"].cue(tr, s["a"], 7 if s["id"] == "S46" else .80)
            if name == "roof": E.setdefault("fire", fireworks.Fire()).cue(s["id"], tf)
            for A in (I, H): A.rig.animation_data_clear()
            sc.camera.animation_data_clear(); act.an.LAST.clear()
        if a.mb: fr2 = pose(E, I, H, s, t+1/30, 2); camkey(fr2, 2)
        fr = pose(E, I, H, s, t, 1); camkey(fr, 1); rig(fr, name, (I, H), l); luna(E, s, fr, t+s["a"]); E["people"].show(t+s["a"])
        if "fire" in E: E["fire"].show(t+s["a"], fr["cam"], (0, 0, 1.2))
        for k, q in E.items():
            if isinstance(q, bpy.types.Object) and k not in FIXED[name]: q.hide_render = k not in SH.SHOWN or q.scale[0] == 0
        su = next((q for q in sc.objects if q.type == 'LIGHT' and q.data.type == 'SUN'), None)
        if su:
            z = SUN0.setdefault(name, (tuple(su.rotation_euler), su.data.energy)); su.rotation_euler, su.data.energy = z; su.visible_glossy = name != "lake"
            if "sun" in fr: su.rotation_euler = (math.radians(fr["sun"][0]), 0, math.radians(fr["sun"][1])); su.data.energy = fr["sun"][2]
        sc.frame_set(1)
        for A in (I, H):
            v = A.rig.location.z > -40; [q.__setattr__("hide_render", not v) for q in A.rig.children_recursive if q.type != 'ARMATURE']
            if v: drape.update(A, t+s["a"], **{k: q for k, q in A.dr.items()})
        os.makedirs(os.path.dirname(o), exist_ok=True); sc.render.filepath = o; bpy.ops.render.render(write_still=True); done += 1; print("FRAME", s["id"], os.path.basename(o), round(time.time()-t0, 1), flush=True)
print("DONE", done, flush=True)
