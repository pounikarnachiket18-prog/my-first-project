"""Shot runner: sets up the sea, moves fish and cameras, renders each frame to EXR, composites it, skips finished frames."""
import bpy, os, sys, math, json, time
import numpy as np
from core import *
import water, riverbed as rb, fish, fx
from mathutils import Vector
CACHE = os.environ.get("OE_CACHE", "/tmp/claude-0/s/074940700603/scratchpad/cache"); PERIOD, NC = 8., 120
ss = lambda a, b, x: (lambda k: k*k*(3-2*k))(min(1., max(0., (x-a)/(b-a))))
def keys(K, t):
    """Catmull-Rom style smooth interpolation through (time, vector) keys; eased, no overshoot at the ends."""
    T = [k[0] for k in K]; V = [np.array(k[1], float) for k in K]
    if t <= T[0]: return V[0]
    if t >= T[-1]: return V[-1]
    i = next(j for j in range(len(T)-1) if t < T[j+1]); h = T[i+1]-T[i]; s = (t-T[i])/h
    def tan(j): return np.zeros_like(V[0]) if j in (0, len(T)-1) else (V[j+1]-V[j-1])/(T[j+1]-T[j-1])
    return (2*s**3-3*s**2+1)*V[i]+(s**3-2*s**2+s)*h*tan(i)+(-2*s**3+3*s**2)*V[i+1]+(s**3-s**2)*h*tan(i+1)

def caustic_file(t):
    import cv2; os.makedirs(CACHE, exist_ok=True); k = int(round(t/PERIOD*NC)) % NC; p = f"{CACHE}/c{k:03d}.png"
    if not os.path.exists(p): c = water.caustic(k*PERIOD/NC, 512, period=PERIOD); q = p+f".{os.getpid()}.png"; cv2.imwrite(q, np.repeat((np.clip(c/6, 0, 1)*65535).astype(np.uint16)[..., None], 3, 2)); os.replace(q, p)
    return p

class Sea:
    def __init__(s, clarity=1.25, surf=11.5, sun=15., glow=1., exposure=1., shaft=1.):
        water.SURF = surf; s.clarity, s.exposure, s.shaft, s.under = clarity, exposure, shaft, True; f = caustic_file(0); water.water_body(f, clarity, sun, glow); s.im = next(i for i in bpy.data.images if os.path.basename(i.filepath).startswith("c0"))
        s.fog = (np.array([.078, .040, .046])/clarity, np.array([.0050, .046, .056])*glow)
    def tick(s, t): s.im.filepath = caustic_file(t); s.im.reload()

class Fish:
    """path(t) → position. Heading, bank, body curl and tail beat all follow from the motion itself."""
    S = {}
    def __init__(s, sp, path, scale=1., seed=0, beat=None, face=None):
        s.face = face
        if sp not in Fish.S: Fish.S[sp] = fish.School(sp)
        s.sc = Fish.S[sp]; s.path, s.scale = path, scale; r = np.random.default_rng(seed); s.ph = r.random(); L = fish.SP[sp]['L']*scale; s.L = L; s.beat = beat or float(np.clip(1.1/math.sqrt(L), .8, 3.2)); s.o = s.sc.put((0, 0, 0), 0, 0, 0, 0, scale); s.yaw = None
    def tick(s, t):
        p, a, b = (np.array(s.path(t+d), float) for d in (0, -.12, .12)); v = b-a; q = b-p, p-a; sp = np.linalg.norm(v)/.24
        yaw = math.atan2(v[1], v[0]); y0, y1 = math.atan2(q[1][1], q[1][0]), math.atan2(q[0][1], q[0][0]); yaw = yaw if s.face is None else s.face+.16*math.sin(t*.8+s.ph*20); dy = (y1-y0+math.pi) % (2*math.pi)-math.pi; pit = math.atan2(v[2], math.hypot(v[0], v[1])+.05*s.L); s.o.location = p; s.o.rotation_euler = (np.clip(-dy*1.2, -.4, .4), -np.clip(pit, -.6, .6), yaw)
        if s.face is not None: dy = .06*math.sin(t*.9+s.ph*30); s.o.rotation_euler = (0, 0, yaw)
        k = 1 if dy > .05 else -1 if dy < -.05 else 0; ph = (s.ph+t*s.beat*(.85+.12*math.sin(t*.7+s.ph*9))) % 1; s.o.data = s.sc.m[(int(ph*s.sc.P) % s.sc.P, k+1)]

def school(sp, n, centre, ext, seed=0, scale=(.75, 1.2), avoid=None, swirl=.35):
    """n fish sharing a moving centre, each with its own slot, wander and speed; avoid(p) may push a point out of solids."""
    r = np.random.default_rng(seed); out = []
    for i in range(n):
        off = np.clip(r.normal(0, 1, 3), -2, 2)*ext; w = r.uniform(.25, .9, 3); f = r.random(3)*6.28; am = np.array(ext)*swirl*r.uniform(.5, 1.2, 3); lag = r.uniform(-.35, .35)
        def path(t, off=off, w=w, f=f, am=am, lag=lag):
            p = np.array(centre(t+lag), float)+off+am*np.sin(w*t+f); p = avoid(p) if avoid else p; p[2] = max(p[2], rb.height(p[0], p[1])+.3); return p
        out.append(Fish(sp, path, r.uniform(*scale), seed*1000+i))
    return out

def hull(cx, cy, ang, L=6.9, W=1.75, top=3.6):
    """Keeps fish outside a tram: points inside its box glide over the roof or round the side, continuously."""
    c, s = math.cos(ang), math.sin(ang)
    def f(p):
        u, v = (p[0]-cx)*c+(p[1]-cy)*s, -(p[0]-cx)*s+(p[1]-cy)*c
        if abs(u) < L+1 and p[2] < top+.8:
            k = min(1, (L+1-abs(u)))*np.clip((top+.8-p[2])/.8, 0, 1); lim = W*k
            if abs(v) < lim+1.0: v2 = math.copysign(lim+abs(v)/(lim+1.0), v if v else 1); p = np.array([cx+u*c-v2*s, cy+u*s+v2*c, p[2]])
        return p
    return f

class Shot:
    def __init__(s, name, f0, f1): s.name, s.f0, s.f1, s.ticks, s.fx, s.look, s.sea, s.fish, s.meta = name, f0, f1, [], [], None, None, [], {}
    def camera(s, pos, tgt, lens=25, fstop=0, focus=None):
        s.cam = camera((0, 0, 0), (0, 1, 0), lens); s.camk = (pos, tgt); s.foc = focus
        if fstop: s.cam.data.dof.use_dof = True; s.cam.data.dof.aperture_fstop = fstop
    def set(s, f):
        t = f/30.; pos, tg = (keys(k, t) if isinstance(k, (list, tuple)) else np.array(k(t), float) for k in s.camk)
        pos = pos+np.array([.03*math.sin(t*.9), .02*math.sin(t*.7+1), .035*math.sin(t*.8+2)])*(1 if s.sea and s.sea.under else .3)
        s.cam.location = pos; s.cam.rotation_euler = Vector(tg-pos).to_track_quat('-Z', 'Y').to_euler()
        if s.cam.data.dof.use_dof: s.cam.data.dof.focus_distance = float(np.linalg.norm(tg-pos)) if s.foc is None else (s.foc(t) if callable(s.foc) else s.foc)
        if s.sea: s.sea.tick(t)
        for q in s.fish: q.tick(t)
        for q in s.ticks: q(t)
        bpy.context.view_layer.update()
    def finish(s, f, exr, out, ow, oh):
        import cv2; t = f/30.; rgb, z = water.read_exr(exr); cam = water.cam_info(s.cam)
        for g in s.fx: rgb = g(rgb.astype(np.float32), z, cam, t)
        if s.sea and s.sea.under:
            c = cv2.imread(caustic_file(t), -1)[..., 0].astype(np.float32)/65535*6; rgb = water.shafts(rgb, z, cam, c, s.sea.clarity, s.sea.shaft, steps=80)
            P, r = fx.motes(t, cam); rgb = fx.splat(rgb.astype(np.float32), z, cam, P, r, (.5, .85, .8), .42, s.sea.fog)
        if s.look: rgb = s.look(rgb, z, cam, t)
        img = water.grade(rgb, s.sea.exposure if s.sea else 1., seed=f) if not s.meta.get('grade') else s.meta['grade'](rgb, f); cv2.imwrite(out, img[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
    def run(s, a):
        d = f"{a.out}/{s.name}"; os.makedirs(d, exist_ok=True); tmp = f"{CACHE}/{s.name}_{os.getpid()}.exr"; cycles(720, 1280, a.pct, a.spp, tmp, 6); sc = bpy.context.scene; sc.cycles.adaptive_threshold = .05; sc.render.threads_mode = 'FIXED' if a.threads else 'AUTO'
        if a.threads: sc.render.threads = a.threads
        F = [int(x) for x in a.frames.split(",")] if a.frames else range(s.f0, s.f1+1, a.step); T0 = time.time(); n = 0
        for f in F:
            o = f"{d}/f_{f:05d}.jpg"
            if os.path.exists(o) and not a.force: continue
            t0 = time.time(); s.set(f); sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); t1 = time.time(); s.finish(f, tmp, o+".tmp.jpg", 0, 0); os.replace(o+".tmp.jpg", o); n += 1; print(f"FRAME {s.name} {f} render {t1-t0:.1f} comp {time.time()-t1:.1f}", flush=True)
        if os.path.exists(tmp): os.remove(tmp)
        print(f"DONE {s.name} {n} frames {time.time()-T0:.0f}s", flush=True)
