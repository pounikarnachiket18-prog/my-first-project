"""Render the film's frames, shot by shot (skips frames already on disk, so it can be relaunched).

    SHOTS=S01,S02a  (or S03-S09b, default all)  STEP=1  SAMPLES=16  RES=720x1280
    /root/bpyenv/bin/python blender/render_film.py

Frames: renders/frames/f0000.png ... f2379.png. Overlay anchors: renders/overlay/anchors_<shot>.json.
STEP=n renders every n-th frame (quick previews into renders/preview_frames).
"""
import bpy, os, sys, time, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import master  # noqa: E402
from lib import interchange as X, rig, vehicles, env, materials, roads as R  # noqa: E402
import shots as S  # noqa: E402

ROOT = os.path.dirname(HERE)
STEP = int(os.environ.get("STEP", 1))
OUT = os.path.join(ROOT, os.environ.get("OUTDIR", "renders/frames" if STEP == 1 else "renders/preview_frames"))
ANCH = os.path.join(ROOT, "renders/overlay")
SAMPLES = int(os.environ.get("SAMPLES", 16))
RES = tuple(int(v) for v in os.environ.get("RES", "720x1280").split("x"))
os.makedirs(OUT, exist_ok=True)
os.makedirs(ANCH, exist_ok=True)

# roads that do not exist yet in a shot (hidden at build time; some of them grow inside the shot)
OUTERS = ["outer1", "outer2", "outer3"]
LOOPS = ["loop1", "loop2", "loop3"]
HIDDEN = {
    "S07": ["outer0"] + OUTERS,
    "S08": OUTERS, "S09a": OUTERS, "S09b": OUTERS,
    "S10": ["loop0"] + OUTERS + LOOPS,
    "S11a": OUTERS + LOOPS,
    "S11b": OUTERS + LOOPS,
    "S14": ["cd0", "cd2"],
    "S18": ["exitc0", "exitc2"],
}
ANCHOR_SHOTS = {"S02b", "S03", "S07", "S09a", "S09b", "S13", "S14", "S17", "S18"}
GROW_EXTRA = {"S11b": OUTERS}          # also grow these (outer ramps appear with the last loops)


def pick(spec):
    names = [s[0] for s in S.SHOTS]
    if not spec:
        return names
    out = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += names[names.index(a):names.index(b) + 1]
        else:
            out.append(part)
    return out


class Ctx:
    pass


def build_main(name, stages, tod_names):
    hidden = HIDDEN.get(name, [])
    info = master.build(stages=stages, with_traffic=False, grow={k: 0.0 for k in hidden})
    sc = info["scene"]
    master.setup_render(sc, "CYCLES", SAMPLES, 100, res=RES)
    ctx = Ctx()
    ctx.sc, ctx.P, ctx.M = sc, info["paths"], info["M"]
    ctx.hero = rig.Hero(info["car"])
    rig.hero_headlights(info["car"])
    if any(t in ("dusk", "night") for t in tod_names):
        rig.add_lamp_lights(sc.collection)
    ctx.cam = master.camera(sc)
    ctx.anchors = {}
    ctx.hidden = hidden
    return ctx


def build_grid(stages):
    """the repeating-interchange grid (S11d, S21b): straight 1.1 km tiles instanced 7 x 7"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    M = materials.palette()
    tile = bpy.data.collections.new("Tile")
    sc.collection.children.link(tile)
    keep = X.EXTENT
    paths = X.build(tile, M, stages=stages, extent=550.0)
    X.EXTENT = keep
    world = bpy.data.collections.new("World")
    sc.collection.children.link(world)
    env.ground(world, M)
    from lib import village
    roads = [p for p in paths.values() if hasattr(p, "p")]
    keep = village.countryside(tile, M, roads, [], lambda x, y: 0.0, seed=33, villages=[(-330, -330), (330, 330)],
                               n_fields=45, radius=520, cows=12)
    env.trees(tile, M, roads, count=420, radius=545, inner_count=120, keep_out=keep)
    from lib import props
    for key in ("NB", "EB"):
        p = paths[key]
        for a, b in ((p.sc - 540, p.sc - 60), (p.sc + 60, p.sc + 540)):
            props.street_lights(tile, M, p, offset=-8.0, s0=a, s1=b, spacing=60)
    holder = bpy.data.collections.new("Grid")
    sc.collection.children.link(holder)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if i == 0 and j == 0:
                continue
            inst = bpy.data.objects.new(f"tile_{i}_{j}", None)
            inst.instance_type = "COLLECTION"
            inst.instance_collection = tile
            inst.location = (1100 * i, 1100 * j, 0)
            holder.objects.link(inst)
    env.hills(world, M)
    env.sky_and_sun(sc, 42, 150, 2.3, 0.11)
    master.setup_render(sc, "CYCLES", SAMPLES, 100, res=RES)
    ctx = Ctx()
    ctx.sc, ctx.P, ctx.M = sc, paths, M
    ctx.cam = master.camera(sc)
    ctx.anchors = {}
    ctx.hidden = []
    return ctx


def main():
    todo = pick(os.environ.get("SHOTS", ""))
    for (name, f0, f1, mode, stages, tod, setup, exc) in S.SHOTS:
        if name not in todo:
            continue
        frames = [f for f in range(f0, f1) if (f - f0) % STEP == 0 or (STEP > 1 and f == f1 - 1)]
        todo_f = [f for f in frames if not os.path.exists(os.path.join(OUT, f"f{f:04d}.png"))]
        anchored = name in ANCHOR_SHOTS and not os.path.exists(os.path.join(ANCH, f"anchors_{name}.json"))
        if not todo_f and not anchored:
            print(name, "done already", flush=True)
            continue
        t0 = time.time()
        tods = tod if isinstance(tod, tuple) else (tod,)
        ctx = build_main(name, stages, tods) if mode == "main" else build_grid(stages)
        movers = []
        if mode == "main" and S.EXCLUDES[exc] is not None:
            trucks, cars = rig.make_fleet(ctx.sc, n_trucks=14, n_cars=30, seed=5)
            ex = set(S.EXCLUDES[exc]) | set(ctx.hidden)
            movers = rig.populate(S.lanes_for(ctx.P, stages, exclude=ex), trucks, cars, seed=4)
        update = setup(ctx)
        extra = []
        if name in GROW_EXTRA:
            extra = [S.build_shot(ctx, k, "RAMP", 0.1 + 0.3 * i, 1.4 + 0.3 * i, f0, line_lead=0.3)
                     for i, k in enumerate(GROW_EXTRA[name])]
        if len(tods) == 1:
            rig.apply_tod(ctx.sc, tods[0])
        print(name, "built in", round(time.time() - t0, 1), "s;", len(todo_f), "frames", flush=True)
        for fg in frames:                     # pose every frame (overlay anchors), render the missing ones
            if len(tods) == 2:
                rig.apply_tod(ctx.sc, tods[0], tods[1], rig.ease_io((fg - f0) / max(1, f1 - f0 - 1)))
            for m in movers:
                m.update(fg / S.FPS)
            update(fg)
            for g in extra:
                g(fg)
            if fg not in todo_f:
                continue
            ctx.sc.render.filepath = os.path.join(OUT, f"f{fg:04d}.png")
            t = time.time()
            bpy.ops.render.render(write_still=True)
            print(name, fg, round(time.time() - t, 1), flush=True)
        if ctx.anchors:
            path = os.path.join(ANCH, f"anchors_{name}.json")
            old = json.load(open(path)) if os.path.exists(path) else {}
            old.update(ctx.anchors)
            json.dump(old, open(path, "w"))


# ------------------------------------------------------------------- plate fix (logo swapped after render)
PLATE_FIX_TO = int(os.environ.get("PLATE_FIX_TO", "-1"))   # frames <= this were rendered with the old plate
PLATE_LOG = os.path.join(ROOT, "renders", "plate_fixed.json")


def plate_box(ctx):
    """pixel box (x0, y0, x1, y1, from top-left) of the hero's plate faces that face the camera, or None"""
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    bpy.context.view_layer.update()
    sc, cam = ctx.sc, ctx.cam
    rx, ry = sc.render.resolution_x, sc.render.resolution_y
    cpos = cam.matrix_world.translation
    xs, ys = [], []
    for o in ctx.hero.root.children_recursive:
        if o.type != "MESH" or o.hide_render:
            continue
        idx = [i for i, m in enumerate(o.data.materials) if m and m.name.startswith("JKI_Plate")]
        if not idx:
            continue
        mw = o.matrix_world
        for poly in o.data.polygons:
            if poly.material_index not in idx:
                continue
            c = mw @ poly.center
            n = (mw.to_3x3() @ poly.normal).normalized()
            if n.dot((cpos - c).normalized()) < 0.05:
                continue
            for vi in poly.vertices:
                co = world_to_camera_view(sc, cam, mw @ o.data.vertices[vi].co)
                if co.z <= 0:
                    continue
                xs.append(co.x * rx)
                ys.append((1 - co.y) * ry)
    if not xs:
        return None
    x0, x1, y0, y1 = max(min(xs), 0), min(max(xs), rx), max(min(ys), 0), min(max(ys), ry)
    if x1 - x0 < 3 or y1 - y0 < 2:
        return None
    return int(x0) - 8, int(y0) - 8, int(x1) + 9, int(y1) + 9


def plate_patch(ctx, fg, box):
    """render only the plate box and paste the changed (plate) pixels into the finished frame"""
    from PIL import Image, ImageChops, ImageFilter
    sc = ctx.sc
    rx, ry = sc.render.resolution_x, sc.render.resolution_y
    x0, y0, x1, y1 = max(box[0], 0), max(box[1], 0), min(box[2], rx), min(box[3], ry)
    r = sc.render
    r.use_border, r.use_crop_to_border = True, False
    r.border_min_x, r.border_max_x = x0 / rx, x1 / rx
    r.border_min_y, r.border_max_y = 1 - y1 / ry, 1 - y0 / ry
    tmp = os.path.join(ROOT, "renders", "_plate_tmp.png")
    r.filepath = tmp
    bpy.ops.render.render(write_still=True)
    r.use_border = False
    dst = os.path.join(OUT, f"f{fg:04d}.png")
    old = Image.open(dst).convert("RGB")
    new = Image.open(tmp).convert("RGB")
    bx = (x0, y0, x1, y1)
    o, n = old.crop(bx), new.crop(bx)
    diff = ImageChops.difference(o, n).convert("L").point(lambda v: 255 if v > 22 else 0)
    mask = diff.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    o.paste(n, (0, 0), mask)
    old.paste(o, (x0, y0))
    old.save(dst)


def plate_fix():
    done = set(json.load(open(PLATE_LOG))) if os.path.exists(PLATE_LOG) else set()
    todo = pick(os.environ.get("SHOTS", ""))
    for (name, f0, f1, mode, stages, tod, setup, exc) in S.SHOTS:
        if name not in todo or mode != "main" or f0 > PLATE_FIX_TO:
            continue
        frames = [f for f in range(f0, f1) if f <= PLATE_FIX_TO and os.path.exists(os.path.join(OUT, f"f{f:04d}.png"))]
        if all(f in done for f in frames):
            print(name, "plate done already", flush=True)
            continue
        tods = tod if isinstance(tod, tuple) else (tod,)
        ctx = build_main(name, stages, tods)
        movers = []
        if S.EXCLUDES[exc] is not None:
            trucks, cars = rig.make_fleet(ctx.sc, n_trucks=14, n_cars=30, seed=5)
            ex = set(S.EXCLUDES[exc]) | set(ctx.hidden)
            movers = rig.populate(S.lanes_for(ctx.P, stages, exclude=ex), trucks, cars, seed=4)
        update = setup(ctx)
        extra = []
        if name in GROW_EXTRA:
            extra = [S.build_shot(ctx, k, "RAMP", 0.1 + 0.3 * i, 1.4 + 0.3 * i, f0, line_lead=0.3)
                     for i, k in enumerate(GROW_EXTRA[name])]
        if len(tods) == 1:
            rig.apply_tod(ctx.sc, tods[0])
        n_fix = 0
        for fg in range(f0, f1):
            if len(tods) == 2:
                rig.apply_tod(ctx.sc, tods[0], tods[1], rig.ease_io((fg - f0) / max(1, f1 - f0 - 1)))
            for m in movers:
                m.update(fg / S.FPS)
            update(fg)
            for g in extra:
                g(fg)
            if fg not in frames or fg in done:
                continue
            box = plate_box(ctx)
            t = time.time()
            if box:
                plate_patch(ctx, fg, box)
                n_fix += 1
            done.add(fg)
            json.dump(sorted(done), open(PLATE_LOG, "w"))
            print(name, fg, "plate" if box else "no plate", round(time.time() - t, 1), flush=True)
        print(name, "plate fixed on", n_fix, "frames", flush=True)


if os.environ.get("PLATE_FIX"):
    plate_fix()
elif os.environ.get("SHOTS") != "NONE":
    main()
