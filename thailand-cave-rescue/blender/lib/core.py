"""Scene, render, camera and light helpers shared by every shot."""
import bpy, math, os, sys, random, time
from mathutils import Vector, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RENDERS = os.path.join(ROOT, "renders")
RENDER_FPS = 12          # rendered, then motion-interpolated to 30 in post
RES = tuple(int(v) for v in os.environ.get("R_RES", "960x540").split("x"))   # rendered small, upscaled to 1080p in prep_plates

def reset(fps=RENDER_FPS):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = fps
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.engine = 'BLENDER_EEVEE'
    ee = sc.eevee
    ee.taa_render_samples = int(os.environ.get("R_TAA", "4"))
    try:
        ee.use_shadows = True
        ee.shadow_ray_count = 1; ee.shadow_step_count = 4
    except Exception: pass
    try: ee.use_raytracing = False
    except Exception: pass
    ee.volumetric_tile_size = '8'
    ee.volumetric_samples = 32
    try: ee.shadow_pool_size = os.environ.get("R_SHPOOL", "256")
    except Exception: pass
    try: ee.shadow_resolution_scale = float(os.environ.get("R_SHRES", "0.5"))
    except Exception: pass
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 93
    w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
    set_world_color((0, 0, 0), 0.0)
    return sc

def secs(t):
    """seconds -> frame number at the scene fps (frame 1 = t 0)."""
    return 1 + int(round(t * bpy.context.scene.render.fps))

def set_range(duration):
    sc = bpy.context.scene
    sc.frame_start = 1; sc.frame_end = secs(duration) - 1 if duration > 0 else 1

def set_world_color(rgb, strength):
    w = bpy.context.scene.world; nt = w.node_tree
    bg = nt.nodes.get("Background")
    bg.inputs[0].default_value = (*rgb, 1); bg.inputs[1].default_value = strength

def world_sky(sun_elev=12, sun_rot=200, strength=0.6, haze=0.0, haze_color=(0.8, 0.85, 0.9)):
    w = bpy.context.scene.world; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    sky = nt.nodes.new("ShaderNodeTexSky")
    for t in ('NISHITA', 'MULTIPLE_SCATTERING', 'SINGLE_SCATTERING'):
        try: sky.sky_type = t; break
        except Exception: pass
    try:
        sky.sun_elevation = math.radians(sun_elev); sky.sun_rotation = math.radians(sun_rot)
        sky.sun_disc = False
    except Exception: pass
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs[1].default_value = strength
    nt.links.new(sky.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])
    if haze > 0: add_world_volume(haze, haze_color)
    return sky

def add_world_volume(density, color=(0.8, 0.85, 0.9), anis=0.3):
    if os.environ.get("R_NOVOL"): return
    w = bpy.context.scene.world; nt = w.node_tree
    out = [n for n in nt.nodes if n.type == 'OUTPUT_WORLD'][0]
    vs = nt.nodes.new("ShaderNodeVolumePrincipled")
    vs.inputs['Density'].default_value = density
    vs.inputs['Color'].default_value = (*color, 1)
    vs.inputs['Anisotropy'].default_value = anis
    nt.links.new(vs.outputs[0], out.inputs['Volume'])
    bpy.context.scene["has_volume"] = density
    ee = bpy.context.scene.eevee
    ee.volumetric_end = 400
    ee.volumetric_tile_size = '4'; ee.volumetric_samples = 64
    try: ee.volumetric_shadow_samples = 16; ee.volumetric_ray_depth = 8
    except Exception: pass

def camera(loc, look_at=None, lens=35, rot=None, dof=None, fstop=2.8, name="Cam", sensor=36):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = sensor
    cd.clip_start = 0.02; cd.clip_end = 2000
    cam = bpy.data.objects.new(name, cd); bpy.context.collection.objects.link(cam)
    cam.location = loc
    if rot: cam.rotation_euler = Euler([math.radians(a) for a in rot])
    if look_at is not None: aim(cam, look_at)
    if dof is not None:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        if isinstance(dof, (int, float)): cd.dof.focus_distance = dof
        else: cd.dof.focus_object = dof
    bpy.context.scene.camera = cam
    return cam

def aim(obj, target):
    d = Vector(target) - obj.location
    # compatible with the current rotation, so keys either side of +-180 deg yaw don't interpolate the long way round
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler('XYZ', obj.rotation_euler)

def key_cam(cam, t, loc=None, look=None, lens=None, focus=None):
    f = secs(t)
    if loc is not None: cam.location = loc; cam.keyframe_insert("location", frame=f)
    if look is not None: aim(cam, look); cam.keyframe_insert("rotation_euler", frame=f)
    if lens is not None: cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
    if focus is not None: cam.data.dof.focus_distance = focus; cam.data.dof.keyframe_insert("focus_distance", frame=f)

def smooth_all(obj, interp='BEZIER'):
    ad = obj.animation_data
    if not ad or not ad.action: return
    for fc in fcurves_of(ad.action):
        for k in fc.keyframe_points:
            k.interpolation = interp
            if interp == 'BEZIER': k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'

def fcurves_of(action):
    """Blender 5 layered actions: collect fcurves from all channelbags."""
    try:
        return list(action.fcurves)
    except Exception:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
        return out

def linear_keys(obj):
    smooth_all(obj, 'LINEAR')

def handheld(cam, t0, t1, amp=0.01, rot_amp=0.4, freq=0.7, seed=1):
    """Add subtle organic camera shake via noise modifiers on fcurves."""
    if not (cam.animation_data and cam.animation_data.action):
        cam.keyframe_insert("location", frame=secs(t0)); cam.keyframe_insert("rotation_euler", frame=secs(t0))
    have = {(fc.data_path, fc.array_index) for fc in fcurves_of(cam.animation_data.action)}
    for path in ("location", "rotation_euler"):
        for i in range(3):
            if (path, i) not in have: cam.keyframe_insert(path, index=i, frame=secs(t0))
    for fc in fcurves_of(cam.animation_data.action):
        if fc.data_path in ("location", "rotation_euler"):
            m = fc.modifiers.new('NOISE')
            m.scale = 15.0 / freq * (bpy.context.scene.render.fps / 15)
            m.strength = (amp if fc.data_path == "location" else math.radians(rot_amp)) * 2
            m.phase = seed * 7.3 + fc.array_index * 13.1

def light(kind, loc, energy, color=(1, 1, 1), rot=None, size=None, spot=None, blend=0.3, name=None, target=None, shadow=True):
    ld = bpy.data.lights.new(name or kind, kind)
    ld.energy = energy; ld.color = color
    if size is not None:
        if kind == 'AREA': ld.size = size
        else: ld.shadow_soft_size = size
    if kind == 'SPOT' and spot is not None:
        ld.spot_size = math.radians(spot); ld.spot_blend = blend
    if kind == 'SUN' and size is not None: ld.angle = math.radians(size)
    try: ld.use_shadow = shadow
    except Exception: pass
    ob = bpy.data.objects.new(name or kind, ld); bpy.context.collection.objects.link(ob)
    ob.location = loc
    if rot: ob.rotation_euler = Euler([math.radians(a) for a in rot])
    if target is not None: aim(ob, target)
    return ob

def output(shot_id, sub=None):
    d = os.path.join(RENDERS, shot_id if not sub else f"{shot_id}_{sub}")
    os.makedirs(d, exist_ok=True)
    bpy.context.scene.render.filepath = os.path.join(d, "f_")
    return d

def render(shot_id, preview=None, frames=None):
    """preview: list of seconds to render as stills (look-dev); else full animation.
    Skips frames already on disk so renders can resume."""
    sc = bpy.context.scene
    d = output(shot_id)
    E = os.environ
    if "R_TAA" in E: sc.eevee.taa_render_samples = int(E["R_TAA"])
    if "R_VTILE" in E: sc.eevee.volumetric_tile_size = E["R_VTILE"]
    if "R_VSAMP" in E: sc.eevee.volumetric_samples = int(E["R_VSAMP"])
    if E.get("R_NODOF") and sc.camera: sc.camera.data.dof.use_dof = False
    if E.get("R_NOVOL"):
        for o in sc.objects:
            if o.name.startswith(("WaterVol", "Murk")): o.hide_render = True
        if sc.world.node_tree:
            for l in list(sc.world.node_tree.links):
                if l.to_socket.name == "Volume": sc.world.node_tree.links.remove(l)
    if "R_PCT" in E: sc.render.resolution_percentage = int(E["R_PCT"])
    if E.get("R_HIDE"):                       # benchmarking: hide objects whose name or collection starts with a prefix
        pf = tuple(E["R_HIDE"].split(","))
        for o in sc.objects:
            if o.name.startswith(pf) or any(c.name.startswith(pf) for c in o.users_collection): o.hide_render = True
    if "R_SHADOWS" in E:                      # keep shadows on only the N strongest lights (EEVEE shadow cost scales with lights x geometry)
        L = sorted((o for o in sc.objects if o.type == 'LIGHT' and o.data.type != 'SUN'), key=lambda o: -o.data.energy)
        for o in L[int(E["R_SHADOWS"]):]: o.data.use_shadow = False
    if E.get("R_STATS"):                      # print the heaviest objects and the light count, render nothing
        dg = bpy.context.evaluated_depsgraph_get(); rows = []
        for o in sc.objects:
            if o.hide_render or o.type != 'MESH': continue
            e = o.evaluated_get(dg)
            try: n = len(e.data.polygons)
            except Exception: n = 0
            rows.append((n, o.name, len(o.modifiers)))
        rows.sort(reverse=True); tot = sum(r[0] for r in rows)
        print("STATS total polys", tot, "objects", len(rows), "lights", sum(1 for o in sc.objects if o.type == 'LIGHT' and not o.hide_render))
        for r in rows[:25]: print("STATS", r)
        return
    if preview is not None:
        sc.render.resolution_percentage = int(os.environ.get("PREVIEW_PCT", "100"))
        pd = os.path.join(RENDERS, "_preview"); os.makedirs(pd, exist_ok=True)
        for t in preview:
            sc.frame_set(secs(t))
            sc.render.filepath = os.path.join(pd, f"{shot_id}_{t:05.2f}.jpg")
            t0 = time.time(); bpy.ops.render.render(write_still=True); print("PREVIEW_TIME", shot_id, t, round(time.time() - t0, 1))
        return
    rng = list(frames or range(sc.frame_start, sc.frame_end + 1))
    wk = os.environ.get("RENDER_WORKER")          # e.g. "0/2": this process renders every 2nd frame
    if wk:
        i, n = (int(x) for x in wk.split("/")); rng = [f for f in rng if f % n == i]
    for f in rng:
        fp = os.path.join(d, f"f_{f:04d}.jpg")
        if os.path.exists(fp) and os.path.getsize(fp) > 1000: continue
        sc.frame_set(f); sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)

def args():
    """Parse '-- preview 1.0,2.0' or '-- full' from argv."""
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    mode = a[0] if a else "preview"
    pts = [float(x) for x in a[1].split(",")] if len(a) > 1 and mode == "preview" else None
    return mode, pts

def link(ob, col=None):
    (col or bpy.context.collection).objects.link(ob); return ob

def seed(s):
    random.seed(s)

def ground(x, y, z_from=200.0, ignore=()):
    """Z of the first surface below (x, y) via scene raycast (for placing people on terrain)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    origin = Vector((x, y, z_from)); d = Vector((0, 0, -1))
    for _ in range(8):
        hit, loc, nrm, idx, ob, mtx = bpy.context.scene.ray_cast(dg, origin, d)
        if not hit: return 0.0
        if ob is not None and (ob.name in ignore or ob.name.startswith(("Water", "Beam", "Particles", "Rain")) or nrm.z < 0.25):
            origin = loc + d * 0.01; continue
        return loc.z
    return 0.0
