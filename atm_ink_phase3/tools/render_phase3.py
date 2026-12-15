"""Phase 3 (reference 00:12-00:18): security-ink activation inside the open cash box.

Usage (Blender 5.x python module):
  python render_phase3.py --blend scene/atm_cashbox_master.blend --out renders/frames
         [--start 1 --end 180 --step 1 --pct 100 --samples 32 --frames 1,40,100]

Everything is deterministic: the ink jets, droplets, splats, the stain map, the water
pour and the lifted notes are all functions of the frame number, so any frame can be
re-rendered on its own.
Timeline (seconds from the start of the phase; frame = t*30 + 1):
  0.00-0.12  clean open box (matches Phase 2's last frame)
  0.12-1.05  security dye packs fire: five purple jets spray up out of the notes
  0.20-1.40  droplets land, splat and start soaking in
  1.30-2.30  dye wicks through every note from the edges (camera pushed in close)
  2.30-3.40  camera rises to the overhead view, then back down
  3.45-4.35  water poured on the notes: the ink does not wash off
  4.35-5.00  pull back
  5.00-6.00  stained notes lift and spill out of the box (box still full) -> Phase 4
"""
import bpy, bmesh, math, random, sys, os, time, argparse
import numpy as np
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("--blend", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--start", type=int, default=1); ap.add_argument("--end", type=int, default=180)
ap.add_argument("--step", type=int, default=1); ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--samples", type=int, default=32); ap.add_argument("--frames", default="")
ap.add_argument("--skip-existing", action="store_true"); ap.add_argument("--hide", default=""); ap.add_argument("--no-render", action="store_true"); ap.add_argument("--save-blend", default="")
A = ap.parse_args(argv)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(A.blend))
scn = bpy.context.scene
scn.render.resolution_percentage = A.pct
scn.cycles.samples = A.samples
if A.hide: [setattr(scn.objects[n], 'hide_render', True) for n in A.hide.split(',')]
FPS = 30
BY = -0.03
G = 9.81
INNER = (-0.288, 0.288, BY - 0.188, BY + 0.188)       # inner box x0,x1,y0,y1
OUTER = (-0.305, 0.305, BY - 0.205, BY + 0.205)
RIM_Z = 0.30

def T(f): return (f - 1) / FPS
def F(t): return t * FPS + 1
def smooth(a, b, x):
    x = min(1.0, max(0.0, (x - a) / (b - a))); return x * x * (3 - 2 * x)

notes = sorted([o for o in scn.objects if o.name.startswith("Note.")], key=lambda o: o.name)
note_mats = [bpy.data.materials[n] for n in ("Note500", "Note200", "NoteBed")]

# ------------------------------------------------------------------ heightmap of the note pile
HX, HY = 300, 196
hx = np.linspace(INNER[0], INNER[1], HX); hy = np.linspace(INNER[2], INNER[3], HY)
dg = bpy.context.evaluated_depsgraph_get()
HM = np.zeros((HY, HX), np.float32)
for j, y in enumerate(hy):
    for i, x in enumerate(hx):
        ok, loc, nor, ix, ob, mx = scn.ray_cast(dg, Vector((x, y, 0.6)), Vector((0, 0, -1)))
        HM[j, i] = loc.z if ok else 0.24

def height(x, y):
    if not (INNER[0] <= x <= INNER[1] and INNER[2] <= y <= INNER[3]):
        if OUTER[0] <= x <= OUTER[1] and OUTER[2] <= y <= OUTER[3]:
            return RIM_Z + 0.004
        return 0.0       # vault floor
    i = int((x - INNER[0]) / (INNER[1] - INNER[0]) * (HX - 1))
    j = int((y - INNER[2]) / (INNER[3] - INNER[2]) * (HY - 1))
    return float(HM[j, i])

# ------------------------------------------------------------------ ink jets (dye packs)
rng = random.Random(1234)
JETS = [  # x, y, direction, speed (m/s), start, end, curl phase
    (-0.15, BY - 0.02, (-0.10, 0.14, 1.0), 1.85, 0.12, 0.98, 0.0),
    (0.05, BY + 0.07, (0.12, 0.10, 1.0), 2.05, 0.10, 1.05, 1.3),
    (0.19, BY - 0.05, (0.12, -0.04, 1.0), 1.70, 0.16, 0.92, 2.1),
    (-0.05, BY - 0.06, (-0.10, -0.08, 1.0), 1.55, 0.20, 0.88, 3.7),
    (0.15, BY + 0.10, (-0.20, 0.02, 1.0), 1.80, 0.14, 0.96, 4.4),
    (-0.21, BY + 0.08, (0.14, 0.08, 1.0), 1.60, 0.24, 0.90, 5.2),
]
RATE = 760.0
ink = []     # dict(te, p0, v0, r, tl, pl)

def fly(p0, v0, te, r, max_t=2.0):
    """integrate a ballistic droplet until it lands; returns (tl, landing point)"""
    dt = 1 / 900
    p = Vector(p0); v = Vector(v0); t = 0.0
    while t < max_t:
        v.z -= G * dt
        p += v * dt; t += dt
        if v.z < 0 and p.z <= height(p.x, p.y) + 0.0015:
            p.z = height(p.x, p.y) + 0.0004
            return te + t, p.copy()
    return te + t, p.copy()

for jx, jy, d, spd, t0, t1, ph in JETS:
    d = Vector(d).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < 0.999 else Vector((1, 0, 0))
    up2 = side.cross(d).normalized()
    n = int((t1 - t0) * RATE)
    base_h = height(jx, jy)
    for k in range(n):
        te = t0 + k / RATE
        life = (te - t0) / (t1 - t0)
        env = math.sin(math.pi * min(1, life * 1.15)) ** 0.6           # burst then die off
        pulse = 0.82 + 0.18 * math.sin(2 * math.pi * 7 * te + ph)
        speed = spd * env * pulse + 0.25
        wob = 0.14 * math.sin(2 * math.pi * 2.6 * te + ph) + 0.06 * math.sin(2 * math.pi * 6.1 * te + 2 * ph)
        wob2 = 0.11 * math.cos(2 * math.pi * 2.1 * te + 0.7 * ph)
        dirk = (d + side * wob + up2 * wob2).normalized()
        jit = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * 0.012
        r = 0.0098 * (0.80 + 0.40 * (0.5 + 0.5 * math.sin(te * 260 + ph)))
        if rng.random() < 0.10:                   # spray droplets
            jit *= 9.0; r *= 0.5
        v0 = dirk * speed + jit
        p0 = Vector((jx, jy, base_h - 0.004))
        tl, pl = fly(p0, v0, te, r)
        ink.append(dict(te=te, p0=p0, v0=v0, r=r, tl=tl, pl=pl))
print("ink particles", len(ink))

# ------------------------------------------------------------------ water pour
WX, WY = -0.035, BY - 0.075
WZ = height(WX, WY)
W_ON, W_OFF = 3.45, 4.30
W_SRC = 1.25
water_drops = []
for k in range(int((W_OFF - W_ON - 0.15) * 260)):
    te = W_ON + 0.17 + k / 260
    a = rng.uniform(0, 2 * math.pi); vr = rng.uniform(0.25, 0.75); vz = rng.uniform(0.25, 0.95)
    v0 = Vector((math.cos(a) * vr, math.sin(a) * vr, vz))
    r = rng.uniform(0.0045, 0.0075)
    p0 = Vector((WX, WY, WZ + 0.003))
    tl, pl = fly(p0, v0, te, r)
    water_drops.append(dict(te=te, p0=p0, v0=v0, r=r, tl=tl))

def stream_head(t):  # lowest point reached by the falling column's head
    tt = t - W_ON
    return W_SRC - 0.5 * G * tt * tt - 0.6 * tt if tt > 0 else W_SRC + 1

def stream_tail(t):  # top of the column after the tap stops
    tt = t - W_OFF
    return W_SRC - 0.5 * G * tt * tt - 0.6 * tt if tt > 0 else W_SRC + 1

# ------------------------------------------------------------------ stain map (world XY, 1024x683)
SW, SH = 1024, 683
sx = np.linspace(-0.30, 0.30, SW); sy = np.linspace(BY - 0.20, BY + 0.20, SH)
GX, GY = np.meshgrid(sx, sy)

def fractal(seed, octaves=5):
    r = np.random.default_rng(seed); acc = np.zeros((SH, SW)); amp = 1.0; tot = 0
    for o in range(octaves):
        n = 6 * 2 ** o
        g = r.random((n + 1, int(n * 1.5) + 1))
        ys = np.linspace(0, n, SH); xs = np.linspace(0, int(n * 1.5), SW)
        y0 = np.floor(ys).astype(int).clip(0, n - 1); x0 = np.floor(xs).astype(int).clip(0, int(n * 1.5) - 1)
        fy = (ys - y0)[:, None]; fx = (xs - x0)[None, :]
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
        acc += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy)
        tot += amp; amp *= 0.55
    return acc / tot

NOISE = fractal(7) - 0.5
NOISE2 = fractal(11) - 0.5
KX = np.fft.fftfreq(SW, d=0.6 / SW); KY = np.fft.fftfreq(SH, d=0.4 / SH)
K2 = (KX[None, :] ** 2 + KY[:, None] ** 2)

def gblur(img, sigma):
    return np.real(np.fft.ifft2(np.fft.fft2(img) * np.exp(-2 * (math.pi ** 2) * K2 * sigma * sigma)))

def to_px(p):
    return int((p.x + 0.30) / 0.6 * (SW - 1)), int((p.y - (BY - 0.20)) / 0.4 * (SH - 1))

AGE_BINS = [0.0, 0.04, 0.10, 0.2, 0.35, 0.6, 1.0, 9.0]

def stain_map(t):
    R = np.zeros((SH, SW)); Gw = np.zeros((SH, SW))
    landed = [q for q in ink if q["tl"] <= t]
    if landed:
        for b in range(len(AGE_BINS) - 1):
            acc = np.zeros((SH, SW)); cnt = 0; ages = []
            for q in landed:
                age = t - q["tl"]
                if AGE_BINS[b] <= age < AGE_BINS[b + 1]:
                    i, j = to_px(q["pl"])
                    if 0 <= i < SW and 0 <= j < SH:
                        acc[j, i] += 0.45 * (q["r"] / 0.0098) ** 2; cnt += 1; ages.append(age)
            if cnt:
                age = float(np.mean(ages))
                sig = 0.0045 + 0.020 * math.sqrt(age)          # capillary wicking
                R += gblur(acc, sig) * (2 * math.pi * sig * sig) / (2 * math.pi * 0.0045 ** 2) * 0.9 ** (b)
        f = np.clip(R * 2.2, 0, 4)
        st = np.clip((f + NOISE * 0.9 - 0.35) / 0.25, 0, 1)
        Gw = st * np.clip(1.0 - (t - 1.3) / 1.4, 0.35, 1.0)
        R = st
    # water wetness
    B = np.zeros((SH, SW))
    if t > W_ON + 0.15:
        rad = 0.012 + 0.05 * smooth(W_ON + 0.15, W_OFF + 0.4, t)
        d = np.sqrt((GX - WX) ** 2 + (GY - WY) ** 2)
        B = np.clip((rad + NOISE2 * 0.02 - d) / 0.006, 0, 1) * (1.0 - 0.5 * smooth(W_OFF + 0.2, 6.0, t))
    img = np.zeros((SH, SW, 4), np.float32)
    img[..., 0] = R; img[..., 1] = Gw; img[..., 2] = B; img[..., 3] = 1
    return img

def soak_front(t):
    return -0.2 if t < 1.30 else -0.02 + 0.80 * smooth(1.30, 2.30, t)

# ------------------------------------------------------------------ per-frame liquid geometry
INK_MB = bpy.data.objects["InkJet"].data
WAT_MB = bpy.data.objects["WaterFlow"].data
SPLATS = bpy.data.objects["InkSplats"]
WSPL = bpy.data.objects["WaterSplash"]

def dome(verts, faces, c, R, H, seed, seg=14, noise=0.25, closed=False):
    r = random.Random(seed)
    base = len(verts)
    verts.append((c.x, c.y, c.z + H))
    rings = [(0.55, 0.82), (0.85, 0.42), (1.0, 0.0)]
    offs = [1 + noise * (r.random() - 0.5) for _ in range(seg)]
    for rr, hh in rings:
        for s in range(seg):
            a = 2 * math.pi * s / seg
            verts.append((c.x + math.cos(a) * R * rr * offs[s], c.y + math.sin(a) * R * rr * offs[s], c.z + H * hh))
    for s in range(seg):
        faces.append((base, base + 1 + s, base + 1 + (s + 1) % seg))
    if closed:
        o = base + 1 + (len(rings) - 1) * seg
        faces.append(tuple(o + s for s in reversed(range(seg))))
    for k in range(len(rings) - 1):
        o0 = base + 1 + k * seg; o1 = o0 + seg
        for s in range(seg):
            faces.append((o0 + s, o1 + s, o1 + (s + 1) % seg, o0 + (s + 1) % seg))

def set_mesh(ob, verts, faces):
    me = bpy.data.meshes.new(ob.data.name + "_f")
    me.from_pydata(verts, [], faces)
    for p in me.polygons: p.use_smooth = True
    for m in ob.data.materials: me.materials.append(m)
    old = ob.data; ob.data = me; bpy.data.meshes.remove(old)

def ink_state(t):
    INK_MB.elements.clear()
    verts, faces = [], []
    absorb = smooth(1.25, 2.15, t)
    for k, q in enumerate(ink):
        if t < q["te"]:
            continue
        if t < q["tl"]:
            tt = t - q["te"]
            p = q["p0"] + q["v0"] * tt + Vector((0, 0, -0.5 * G * tt * tt))
            e = INK_MB.elements.new(type='BALL'); e.co = p; e.radius = q["r"]
        else:
            age = t - q["tl"]
            rv = q["r"] * 0.46
            R = rv * (1.0 + 1.1 * (1 - math.exp(-age / 0.04))) * (1 + 0.5 * absorb)
            H = rv * 0.65 * (0.25 + 0.75 * math.exp(-age / 0.30)) * (1 - absorb)
            if H < 0.00015:
                continue      # soaked into the paper (the stain map takes over)
            dome(verts, faces, q["pl"], R, H, k)
    set_mesh(SPLATS, verts, faces)

def water_state(t):
    WAT_MB.elements.clear()
    verts, faces = [], []
    head = stream_head(t); tail = stream_tail(t)
    top = min(W_SRC, tail); bot = max(WZ, head)
    if t > W_ON and top > bot + 0.005:
        # tapered, slightly wobbling glass column as a tube mesh
        seg, n = 16, 90
        rings = []
        for i in range(n + 1):
            z = bot + (top - bot) * i / n
            fall = max(0.0, W_SRC - z)
            r = 0.0062 / max(1.0, (1 + 2 * G * fall / 0.36) ** 0.25)
            ox = (W_SRC - z) * -0.028 + 0.0008 * math.sin(z * 70 + t * 40)
            oy = 0.0008 * math.cos(z * 55 + t * 33)
            rings.append(len(verts))
            for s in range(seg):
                a = 2 * math.pi * s / seg
                verts.append((WX + ox + r * math.cos(a), WY + oy + r * math.sin(a), z))
        for i in range(n):
            for s in range(seg):
                a0 = rings[i] + s; a1 = rings[i] + (s + 1) % seg
                faces.append((a0, a1, a1 + seg, a0 + seg))
        # caps
        for ridx, zc in ((rings[0], bot), (rings[-1], top)):
            c = len(verts); verts.append((WX, WY, zc - 0.002 if ridx == rings[0] else zc + 0.002))
            for s in range(seg):
                faces.append((c, ridx + s, ridx + (s + 1) % seg))
    # splash droplets
    for q in water_drops:
        if q["te"] <= t < q["tl"] and t < W_OFF + 0.3:
            tt = t - q["te"]
            p = q["p0"] + q["v0"] * tt + Vector((0, 0, -0.5 * G * tt * tt))
            e = WAT_MB.elements.new(type='BALL'); e.co = p; e.radius = q["r"]
    # crown + puddle on the notes
    if t > W_ON + 0.17:
        on = 1 - smooth(W_OFF, W_OFF + 0.25, t)
        R = 0.012 + 0.03 * smooth(W_ON + 0.17, W_OFF + 0.4, t)
        H = 0.0022 * (0.35 + 0.65 * on)
        dome(verts, faces, Vector((WX, WY, WZ + 0.0004)), R, H, 99, seg=28, noise=0.35)
        if on > 0.05:
            # crown of water where the column hits (metaball ring, closed surface)
            for k in range(22):
                a = 2 * math.pi * k / 22 + t * 3
                j = 1 + 0.3 * math.sin(a * 5 + t * 30)
                e = WAT_MB.elements.new(type='BALL')
                e.co = (WX + math.cos(a) * 0.012 * j, WY + math.sin(a) * 0.012 * j, WZ + 0.004 + 0.004 * on * j)
                e.radius = 0.0075 * on
    set_mesh(WSPL, verts, faces)

# ------------------------------------------------------------------ camera path (matches reference timing)
cam = bpy.data.objects["Camera"]; tgt = bpy.data.objects["CamTarget"]
cam.animation_data_clear(); tgt.animation_data_clear()
KEYS = [  # t, camera, target, interpolation to next
    (0.00, (-0.03, -0.74, 1.08), (0.0, BY + 0.05, 0.13), 'BEZIER'),
    (1.00, (-0.02, -0.50, 0.70), (0.0, BY + 0.05, 0.20), 'BEZIER'),
    (1.40, (-0.04, -0.33, 0.43), (-0.02, BY + 0.06, 0.255), 'BEZIER'),
    (2.20, (-0.03, -0.31, 0.42), (-0.02, BY + 0.08, 0.26), 'BEZIER'),
    (3.05, (0.00, -0.66, 1.34), (0.0, BY - 0.02, 0.08), 'BEZIER'),
    (3.25, (0.00, -0.65, 1.31), (0.0, BY - 0.02, 0.09), 'BEZIER'),
    (3.62, (-0.01, -0.44, 0.58), (-0.02, BY + 0.02, 0.23), 'BEZIER'),
    (4.40, (-0.01, -0.43, 0.57), (-0.02, BY + 0.02, 0.23), 'BEZIER'),
    (4.97, (0.00, -0.70, 0.86), (0.0, BY + 0.04, 0.17), 'CONSTANT'),     # cut
    (5.00, (0.06, -0.74, 0.50), (0.0, BY + 0.02, 0.33), 'BEZIER'),
    (5.30, (0.07, -0.80, 0.53), (0.0, BY + 0.0, 0.33), 'CONSTANT'),      # cut
    (5.33, (0.06, -1.55, 0.78), (0.0, BY - 0.25, 0.02), 'BEZIER'),
    (6.00, (0.06, -1.62, 0.82), (0.0, BY - 0.25, 0.02), 'BEZIER'),
]
for t, c, g, interp in KEYS:
    f = F(t)
    cam.location = c; tgt.location = g
    cam.keyframe_insert("location", frame=f); tgt.keyframe_insert("location", frame=f)
for ob in (cam, tgt):
    for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, "fcurves") else []:
        pass

def set_interp(ob):
    ad = ob.animation_data
    act = ad.action
    curves = []
    try:
        curves = list(act.fcurves)
    except AttributeError:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    curves += list(cb.fcurves)
    for fc in curves:
        for kp in fc.keyframe_points:
            t = (kp.co.x - 1) / FPS
            for kt, _, _, interp in KEYS:
                if abs(kt - t) < 1e-3:
                    kp.interpolation = interp
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
set_interp(cam); set_interp(tgt)

# ------------------------------------------------------------------ notes spilling out at the end
rng2 = random.Random(55)
top = [o for o in notes if o["layer"] >= 4]
top.sort(key=lambda o: o.location.y)     # front notes first
lift = top[:30]
for k, ob in enumerate(lift):
    p0 = ob.location.copy(); r0 = ob.rotation_euler.copy()
    ts = 5.0 + 0.32 * k / len(lift) + rng2.uniform(0, 0.06)
    v0 = Vector((rng2.uniform(-0.22, 0.22), -rng2.uniform(0.32, 0.55), rng2.uniform(0.70, 0.95)))
    w = Vector((rng2.uniform(-5, 5), rng2.uniform(-5, 5), rng2.uniform(-2.5, 2.5)))
    ph = rng2.uniform(0, 6.28)
    for f in range(int(F(ts)) - 1, 181):
        tt = max(0.0, T(f) - ts)
        p = p0 + v0 * tt + Vector((0, 0, -0.5 * 2.8 * tt * tt))
        p.x += 0.025 * math.sin(9 * tt + ph) * min(1, tt * 4)
        if p.z < -0.574:
            p.z = -0.574
        ob.location = p
        ob.rotation_euler = Euler((r0.x + w.x * tt * 0.6, r0.y + w.y * tt * 0.6, r0.z + w.z * tt * 0.6))
        ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)

# ------------------------------------------------------------------ frame loop
smap = bpy.data.images["StainMap"]
os.makedirs(A.out, exist_ok=True)
frames = [int(x) for x in A.frames.split(",")] if A.frames else list(range(A.start, A.end + 1, A.step))
for f in frames:
    path = os.path.join(A.out, f"p3_{f:04d}.png")
    if A.skip_existing and os.path.exists(path):
        continue
    t0 = time.time()
    t = T(f)
    scn.frame_set(f)
    ink_state(t)
    water_state(t)
    smap.pixels.foreach_set(stain_map(t).ravel())
    smap.update()
    for m in note_mats:
        m.node_tree.nodes["SoakFront"].outputs[0].default_value = soak_front(t)
    if A.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=A.save_blend, copy=True)
    if A.no_render:
        continue
    scn.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} t={t:.2f} {time.time() - t0:.1f}s", flush=True)
