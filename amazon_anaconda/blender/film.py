"""The film, shot by shot. usage: film.py <outdir> <shots|all> <w> <h> <spp> <step> <threads> [first last]
Each shot builds its set and returns move(t) -> dict(cam=(pos, target, fov, roll), plane=(pos, yaw, pitch, bank)); other motion happens inside. Frames that exist are skipped."""
import sys, os
from strip import *
from life import *
from craft import Plane
FPS = 30; SH = {}; PI = math.pi
def shot(name, a, b, step=2, sun=(40, 262, 9.5), expo=.95, rot=110, fogk={}, shutter=.5):
    def d(f): SH[name] = dict(f=f, a=a, b=b, step=step, sun=sun, expo=expo, rot=rot, fog=fogk, shutter=shutter); return f
    return d
ez = lambda u: ss(0, 1, u)
def V3(*a): return Vector(a)
def cams(f, L, n=5, plane=None):
    KEEP.clear()
    for t in np.linspace(0, L, 14):
        c = f(t)[0]; KEEP.append((c[0], c[1], c[2], 9.))
        if plane: q = plane(t)[0]; KEEP.append((q[0], q[1], q[2] - 3, 9.))
    return Seen([tuple(tuple(q) if i < 2 else q for i, q in enumerate(f(t)[:3])) for t in np.linspace(0, L, n)])
MORN = dict(sun=(27, 30, 9.), expo=.85, rot=250, fogk=dict(col=(.80, .76, .70), low=(1.0, .90, .76), dist=9000., dens=.00030, h=14.))
def wheels_z(pitch): return max(-.86 * math.sin(pitch) + 1.22 * math.cos(pitch) + .27, 4.38 * math.sin(pitch) + .40 * math.cos(pitch) + .10)
PARK = next(p for p in np.linspace(.1, .3, 400) if 4.38 * math.sin(p) + .40 * math.cos(p) + .10 >= -.86 * math.sin(p) + 1.22 * math.cos(p) + .27)
UP = PI / 2
# ------------------------------------------------------------------ scene 1: the airfield, 0 - 8.3
@shot("A0", 0, 2.1, **MORN)
def _(L):
    def cam(t): u = t / L; return (V3(9 - 3 * u, 214 - 13 * u, 2.4 + 1.3 * u), V3(72 - 5 * u, 160, 8.5 - .5 * u), 58)
    sk, g = field(W_, cams(cam, L), mid=260); w = Wind(dict(grass=.10, Fnear=.012, Fmid=.010, U=.03)); b = Flock(W_, 12, (60, 250, 34), -2.6, seed=4, spread=14, t0=-.8)
    def mv(t): sk(t); w.at(t); b.at(t); return dict(cam=cam(t))
    return mv
@shot("A1", 2.1, 5.0, **MORN)
def _(L):
    B_ = [V3(-23, -98, 50), V3(-27, -44, 36), V3(-21, 6, 4.2), V3(-5.9, 8.4, 1.65)]
    def cam(t): u = ss(-.12, 1.02, t / L); q = 1 - u; return (B_[0] * q ** 3 + B_[1] * 3 * q * q * u + B_[2] * 3 * q * u * u + B_[3] * u ** 3, V3(13 * q ** 2, 34 * q ** 2.3 + .1 * u, 1.5 * q + .25 * u), 54 - 10 * u)
    sk, g = field(W_, cams(cam, L)); p = Plane(); p.spin(0); w = Wind(dict(grass=.10, Fnear=.012, Fmid=.010, U=.03)); b = Flock(W_, 14, (-46, 60, 30), .3, seed=4, spread=16, t0=-.8)
    def mv(t): sk(t); w.at(t); b.at(t); p.pose("fly", t * .25, True); p.put((0, 0, wheels_z(PARK)), UP, PARK, prop=.6); return dict(cam=cam(t), plane=p)
    return mv
@shot("A2", 5.0, 6.4, step=1, shutter=.35, **MORN)
def _(L):
    def cam(t): u = ez(t / L); return (V3(-1.45 + .35 * u, 4.55 - .3 * u, .62 + .1 * u), V3(.10, 1.6, 1.72), 46)
    sk, g = field(W_, cams(cam, L), mid=200); p = Plane(); w = Wind(dict(grass=.10, Fmid=.010, U=.03)); th = lambda t: .6 + (.4 * ss(.12, .5, t) * PI + 1.9 * max(0, t - .35) + 34 * max(0, t - .62) ** 2.0)
    def mv(t):
        sk(t); q = ss(.45, 1.35, t); w.at(t, (0, -4, 7, .55 * q)); p.pose("fly", t * .25, True); j = .0025 * math.sin(t * 90) * ss(.3, .6, t) * (1 - .6 * ss(.9, 1.5, t)); p.put((j, 0, wheels_z(PARK) + abs(j)), UP, PARK, j * 1.5, prop=th(t)); p.disc.hide_render = t < .98; p.blades.hide_render = t > 1.22; return dict(cam=cam(t), plane=p, prop=lambda q: th(q))
    return mv
@shot("A3", 6.4, 7.3, **MORN)
def _(L):
    p = Plane()
    def cam(t): u = ez(t / L); return (p.w((1.42 - .10 * u, .72 - .22 * u, .43)), p.w((-.14, 0, .36)), 36)
    p.put((0, 0, wheels_z(PARK)), UP, PARK); sk, g = field(W_, cams(cam, L), grass=False, mid=200); w = Wind(dict(Fmid=.010, U=.03))
    def mv(t): sk(t); w.at(t); p.pose("fly", .1 + t * .42, True); j = .0016 * math.sin(t * 71); y = .8 * ss(.9, 2.4, t); p.put((j, y, wheels_z(PARK) + abs(j)), UP, PARK, j); return dict(cam=cam(t), plane=p)
    return mv
def roll(t): return 1.6 * t + 2.1 * t * t                 # metres along the runway
@shot("A4", 7.3, 8.4, **MORN)
def _(L):
    def cam(t): return (V3(-18.2, 17.5, .62), V3(-1.0 + .5 * t, 2.6 + roll(t) * .8, 1.35), 23)
    sk, g = field(W_, cams(cam, L), mid=200); p = Plane(); w = Wind(dict(grass=.16, Fmid=.010, U=.03)); d = Dust(W_)
    def mv(t): sk(t); s = roll(t); w.at(t, (0, s - 5, 7, .5)); d.at(t + 2, lambda q: [(1.06, roll(max(0, q - 2)) + .6), (-1.06, roll(max(0, q - 2)) + .6)], cam(t)[0], size=1.7); p.pose("fly", .3 + t * .3, True); j = .012 * math.sin(t * 15); p.put((0, s, wheels_z(PARK) + abs(j) * .5), UP, PARK, j * .35, roll=s); return dict(cam=cam(t), plane=p)
    return mv
# ------------------------------------------------------------------ scene 2: take-off, 8.4 - 15.2
def run(t): return 40 + 15 * t + 2.2 * t * t              # t from the start of scene 2
def ride(name, a, b, mk, near=60, dust=True, step=2, tail=lambda T: PARK * (1 - ss(1.6, 3.6, T)), grass=True):
    @shot(name, a, b, step=step, **MORN)
    def _(L):
        T0 = a - 8.4; p = Plane(); st = lambda t: ((0, run(T0 + t), wheels_z(tail(T0 + t)) + .008 * math.sin(t * 23)), UP, tail(T0 + t), .008 * math.sin(t * 17))
        def cam(t): q = p.p.copy(), p.R.copy(); p.put(*st(t)); r = mk(p, t / L, t); p.p, p.R = q; return r
        p.put(*st(0)); sk, g = field(W_, cams(cam, L), mid=200, grass=grass); w = Wind(dict(grass=.16, Fmid=.010, U=.03)); d = Dust(W_, 40) if dust else None
        def mv(t):
            sk(t); s = run(T0 + t); w.at(t, (0, s - 6, 8, .5)); p.pose("fly", .2 + t * .3, True)
            if d: d.at(t + 3, lambda q: [(1.06, run(T0 + q - 3) + .55), (-1.06, run(T0 + q - 3) + .55)], cam(t)[0], rate=22, size=2.1, drift=(-.3, 2.))
            p.put(*st(t), roll=s); return dict(cam=cam(t), plane=p)
        return mv
ride("B5", 8.4, 10.0, lambda p, u, t: (V3(-2.55 + .1 * u, p.p.y - .9 + 1.0 * u, .42), V3(-.75, p.p.y + 1.35 + .3 * u, .55), 50), step=1)
ride("B6", 10.0, 11.3, lambda p, u, t: (V3(-2.5 + .4 * u, p.p.y + 5.0, 1.35 + .15 * u), V3(.1, p.p.y + 1.0, 1.62), 40), dust=False)
ride("B7", 11.3, 13.2, lambda p, u, t: (V3(-15.5, p.p.y + 5.5 - 6.5 * u, 1.65), V3(0, p.p.y - .2, 1.75 + .1 * u), 37))
LIFT = lambda t: max(0, t - .35)
def climb(t): q = LIFT(t); return 5.2 * q ** 2.1 / (1 + .10 * q)
@shot("B8", 13.2, 15.3, **MORN)
def _(L):
    y0 = run(4.8); v = lambda t: y0 + 36 * t; pt = lambda t: .16 * ss(.15, 1.0, t)
    def cam(t): u = t / L; return (V3(-8.5 - 3 * u, v(t) - 15 - 13 * u, 1.3 + 2.0 * u + climb(t) * .52), V3(.2, v(t) + 4 * u, 2.1 + climb(t) * .92), 44)
    sk, g = field(W_, cams(cam, L), mid=260); p = Plane(); w = Wind(dict(grass=.16, Fmid=.012, U=.04)); d = Dust(W_, 34); b = Flock(W_, 16, (26, y0 + 130, 34), 1.2, seed=6, spread=14, t0=.3)
    def mv(t): sk(t); b.at(t); w.at(t, (0, v(t) - 6, 9, .5)); d.at(t + 3, lambda q: [(1.06, min(v(q - 3), v(.4)) + .5), (-1.06, min(v(q - 3), v(.4)) + .5)], cam(t)[0], rate=20, size=2.6); p.pose("fly", .2 + t * .3, True); p.put((0, v(t), wheels_z(0) + climb(t) + .05 * math.sin(t * 2.2)), UP, pt(t), .03 * math.sin(t * 2.1), roll=v(t)); return dict(cam=cam(t), plane=p)
    return mv
# ------------------------------------------------------------------ over the Amazon
def bob(t, k=1.): return (.10 * k * math.sin(1.7 * t) + .05 * k * math.sin(3.9 * t + 1), .010 * k * math.sin(1.3 * t + .5), .022 * k * math.sin(1.05 * t) + .008 * k * math.sin(2.9 * t))      # lift, pitch, bank of ordinary air
def wild(L, path, cam, setup=None, near=0, mid=260, falls_=False, reg=(-3500, 4500, -1800, 6500), fine=None, extra=None, k=1., pilot=True, uw=True, wind=True, far=5200, huge=False):
    """A flight over the forest: path(t) -> pos, yaw, pitch, bank."""
    sn = cams(cam, L, 6, path); c0 = sn.c[len(sn.c) // 2][0]; xs = axis(fine[0] if fine else c0[0], 60 if fine else 120, 7500, fine[2] if fine else 2.6, 110); ys = axis(fine[1] if fine else c0[1], 60 if fine else 160, 8500, fine[2] if fine else 2.6, 110)
    if falls_: e_ = float(edge(c0[1] + 300)); xs = np.unique(np.concatenate([xs, np.arange(e_ - 130, e_ + 90, 3.5)])); ys = np.unique(np.concatenate([ys, np.arange(c0[1], c0[1] + 1500, 7.)])); crags(W_, sn, c0[1] - 200, c0[1] + 2200)
    if huge: far = 4300; grow = lambda v: np.concatenate([v[0] - np.arange(9000, 0, -160.), v, v[-1] + np.arange(160., 14000, 160.)]); xs, ys = grow(xs), grow(ys); horizon(W_, sn, (-9000, 11000, -2500, 17000), 4200, 15500)
    terrain(W_, xs, ys); water(W_, (-16000, 18000, -12000, 22000)); forest(W_, sn, reg, near_d=near, mid_d=mid, far_max=far)
    if uw: under(W_, sn, (c0[0] - 900, c0[0] + 900, c0[1] - 900, c0[1] + 2400))
    if falls_: falls(W_, c0)
    p = Plane(pilot=pilot); w = Wind(dict(Fnear=.014, Fmid=.012, U=.03)) if wind else None; ex = extra(sn) if extra else None
    def mv(t):
        q, yw, pi_, bk = path(t); b = bob(t, k); p.pose("fly", .1 + t * .22, True); p.put(Vector(q) + Vector((0, 0, b[0])), yw, pi_ + b[1], bk + b[2]); w and w.at(t); ex and ex(t); return dict(cam=cam(t), plane=p)
    return mv
def mist(sn, spots, col=(.90, .93, .94), dens=.40):
    m = puffmat("mist", col, dens); c = Vector(sn.c[0][0]); [card(W_, q[:3], q[3], q[4], m, c) for q in spots]
def rays(sn, L, col=(1., .90, .66), k=.10):
    """soft shafts of sun through the wet air."""
    k_ = M("rays"); m = k_.math; uv = k_.node("SeparateXYZ", {0: k_.coord("UV")}).outputs; a = m('MULTIPLY', m('SINE', m('MULTIPLY', uv[0], PI)), m('MULTIPLY', mapr(k_, uv[1], 0., .35), mapr(k_, uv[1], 1., .55))); e = k_.node("Emission", {"Color": (*col, 1), "Strength": m('MULTIPLY', a, k)}); ad = k_.node("AddShader"); k_.link(k_.node("BsdfTransparent").outputs[0], ad.inputs[0]); k_.link(e.outputs[0], ad.inputs[1]); k_.link(ad.outputs[0], k_.out.inputs[0]); k_.m.cycles.emission_sampling = 'NONE'; c = Vector(sn.c[0][0])
    for x, y, z, h, w, lean in L: d = Vector((x, y, 0)) - Vector((c.x, c.y, 0)); s = Vector((-d.y, d.x, 0)).normalized(); t = Vector((x, y, z + h)) + s * lean; o = fmesh("ray", [Vector((x, y, z)) - s * w * .75, Vector((x, y, z)) + s * w * .75, t + s * w * .5, t - s * w * .5], [[0, 1, 2, 3]], k_.m, W_, smooth=False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
@shot("C9", 15.3, 19.7, expo=.92, sun=(33, 285, 9.5))
def _(L):
    """The forest opens: from just behind the aircraft the camera climbs away until the plane is a speck over endless canopy."""
    pa = lambda t: (V3(-70 + 6 * t, -930 + 46 * t, 172 + 13 * t), UP - .13, .16 - .10 * ss(0, 4, t), .03)
    def cam(t): u = ss(-.03, 1.06, t / L); q = pa(t)[0]; e = u ** 1.7; return (q + V3(-9 - 70 * e, -30 - 330 * e, 9 + 385 * e), q + V3(4 + 130 * e, 40 + 420 * e, -5 + 60 * e * (1 - e) + 55 * e), 52 + 4 * e)
    return wild(L, pa, cam, falls_=True, huge=True, uw=False, mid=200, extra=lambda sn: (mist(sn, [(-160, 250, 40, 520, 90), (320, 520, 44, 620, 90), (-500, 900, 60, 900, 130), (520, 1300, 70, 900, 130), (60, 1500, 60, 800, 110), (-900, 1700, 90, 1300, 170), (200, 3200, 90, 2600, 200), (-1800, 4200, 140, 3200, 260)]), None)[1])
@shot("C10", 19.7, 22.0, sun=(36, 285, 9.5))
def _(L):
    """High over the river with the forest running to the skyline."""
    def pa(t): y = -700 + 50 * t; return (V3(float(rx(-560)) * .6 - 10 + 7 * t, y, 330 + 1.5 * t), UP - .10 * math.sin(t * .8) - .05, .0, .10 * math.sin(t * .8 + .4))
    def cam(t): u = t / L; q = pa(t)[0]; return (q + V3(-9 + 7 * u, -25 + 2 * u, 7.5 - 1.5 * u), q + V3(7, 40, -8.0), 54)
    return wild(L, pa, cam, falls_=True, huge=True, uw=False, mid=120)
@shot("C11", 22.0, 24.2, sun=(36, 255, 9.5))
def _(L):
    def pa(t): return (V3(430, 300 + 46 * t, 262 + .6 * t), UP, .01, .03)
    def cam(t): u = t / L; q = pa(t)[0]; return (q + V3(-27 + 1.5 * u, 6 - 11 * u, 8 - 1.5 * u), q + V3(30, 1.5 + 1.5 * u, -5.5), 54)
    return wild(L, pa, cam, falls_=True, huge=True, reg=(-1500, 5200, -2500, 4500), uw=False)
@shot("C12", 24.2, 25.8, expo=.90, sun=(52, 235, 9.5))
def _(L):
    """Straight down: a toy-sized aircraft over a carpet of crowns."""
    pa = lambda t: (V3(float(rx(-1500)) + 92 + 9 * t, -1520 + 52 * t, 250), UP - .17, 0, .03 * math.sin(t))
    def cam(t): u = t / L; return (V3(float(rx(-1500)) + 78, -1478 + 14 * u, 455 + 45 * u), V3(float(rx(-1500)) + 78.5, -1474 + 14 * u, 0), 46)
    f = wild(L, pa, cam, uw=True)
    def mv(t): r = f(t); r["upv"] = V3(-.30 + .12 * t, 1, 0); return r
    return mv
def low(y, h=13.): return h + max(float(height(np.array([rx(y) + 95.]), np.array([y + d]))[0]) for d in (-20, 0, 20)) + 33
def lowpath(t, y0, x=96., v=43.):
    y = y0 + v * t; g = lambda yy: float(np.mean([low(q) for q in np.linspace(yy - 70, yy + 70, 9)])); z = g(y); return (V3(x + 5 * math.sin(t * .7), y, z), UP + .05 * math.cos(t * .7) * -1, math.atan2(g(y + 10) - g(y - 10), 20) * .8, .07 * math.sin(t * .9 + .6))
@shot("D12", 31.7, 33.2, sun=(40, 215, 9.5))
def _(L):
    pa = lambda t: lowpath(t, -900)
    def cam(t): u = t / L; q = pa(t)[0]; return (q + V3(9.5 - 3.5 * u, 15.5 - 2.5 * u, -.4 + 2.2 * u), q + V3(-1.0, -3, .2), 47)
    return wild(L, pa, cam, near=55, mid=300)
@shot("D13", 33.2, 34.6, sun=(38, 275, 9.5))
def _(L):
    pa = lambda t: lowpath(t, -760)
    def cam(t): u = t / L; q = pa(t)[0]; return (q + V3(4.5 - 7 * u, -15.5 + 1 * u, 2.4 - 1.6 * u), q + V3(-.5, 14, -.7), 50)
    return wild(L, pa, cam, near=60, mid=300)
@shot("D14", 34.6, 36.5, sun=(40, 240, 9.5))
def _(L):
    y0 = -470.; gz = low(y0, 0); pa = lambda t: (V3(97 - 1.5 * t, y0 - 62 + 43 * t, gz + 11 + 1.2 * t), UP + .03, .02, .05)
    def cam(t): return (V3(88.5, y0 + 21, gz - 1.2 + .3 * t), V3(95 + 2 * ez(t / L), y0 - 16, gz + 6.6 + 3.4 * ez(t / L)), 54)
    def ex(sn): f = [Flock(W_, 26, (94, y0 - 4, gz - 1.5), 1.35, seed=11, spread=7, t0=.12, up=.55), Flock(W_, 9, (97, y0 + 2, gz - 1.5), 1.0, col=(.62, .030, .018), tip=(.02, .10, .55), seed=12, spread=5, size=.75, t0=.02, up=.45)]; return lambda t: [q.at(t) for q in f]
    return wild(L, pa, cam, near=60, mid=260, extra=ex)
def cockpit(L, clip, path, cv, site_=False, sway=1., extra=None, far=4200):
    p = Plane(); fl_ = bpy.data.lights.new('fill', 'AREA'); fl_.energy = 34; fl_.size = 1.1; fl_.color = (1., .95, .86); fo = bpy.data.objects.new('fill', fl_); W_.objects.link(fo); fo.parent = p.root; fo.location = (.95, 1.5, .55); fo.rotation_euler = (Vector((-.13, 0, .38)) - fo.location).to_track_quat('-Z', 'Y').to_euler()
    def put(t): q, yw, pi_, bk = path(t); b = bob(t, sway); p.put(Vector(q) + V3(0, 0, b[0]), yw, pi_ + b[1], bk + b[2])
    def cam(t): put(t); a, b, f = cv(t / L, t); h = V3(.003 * wob(t, 1), .003 * wob(t, 2), .004 * wob(t, 3)); return (p.w(V3(*a) + h), p.w(V3(*b)), f, p.R @ V3(0, 0, 1))
    sn = Seen([(tuple(c[0]), tuple(c[1]), 95.) for c in (cam(t) for t in np.linspace(0, L, 4))])
    if site_: an = Anaconda(W_); an.at(0); site(W_, sn, an, near=60, mid=260, far=far, dense=.7)
    else:
        c0 = sn.c[0][0]; terrain(W_, axis(c0[0], 120, 7500, 3., 110), axis(c0[1], 160, 8500, 3., 110)); water(W_, (-8000, 8000, -9000, 11000)); forest(W_, sn, (-3500, 4500, -2500, 5500), mid_d=200, far_max=far); an = None
    ex = extra(p) if extra else None
    def mv(t):
        clip(p, t); an and an.at(t); ex and ex(t); c = cam(t); return dict(cam=c, plane=p, upv=c[3])
    return mv
@shot("D15", 25.8, 27.5, expo=1.0, sun=(38, 150, 8.5))
def _(L): return cockpit(L, lambda p, t: p.pose("notice", (t - .05) / 1.25), lambda t: (V3(60, -330 + 42 * t, 262), UP, 0, .02 + .08 * ss(.8, 1.7, t)), lambda u, t: ((.60 - .05 * u, .30, .45), (-.12, .085, .40), 43))
@shot("D16", 29.5, 31.7, sun=(40, 262, 9.5))
def _(L):
    """He rolls left and lets the nose fall towards the trees."""
    fall = lambda t: 30 * .22 * math.log(1 + math.exp((t - .75) / .22))
    def pa(t): return (V3(120 - 17 * t * ss(.3, 2.2, t), -1160 + 47 * t, 222 - fall(t)), UP + .34 * ss(.3, 2.2, t), -.56 * ss(.25, 1.15, t), .72 * ss(.05, .75, t) - .42 * ss(1.0, 2.1, t))
    def cam(t): u = t / L; q = pa(t)[0]; g = ss(.4, 1.9, t); return (q + V3(11 - 5 * u, -18 - 2 * u, 5.0 + 6.0 * g), q + V3(-3, 11, -2.2 - 6.5 * g), 52)
    return wild(L, pa, cam, mid=300)
# ------------------------------------------------------------------ scene 5: the anaconda
SITE = dict(sun=(50, 250, 9.5), expo=.95); LOW = dict(dens=.00045)
def snake_set(cam, L, gap=7.5, near=130, mid=420, n=6, sp=2.6, dense=1., hide=0., close=.8, reg=(-1500, 2400, -900, 3500), wind=True, plane=None):
    an = Anaconda(W_); an.at(0); sn = cams(cam, L, n, plane); site(W_, sn, an, near=near, mid=mid, gap=gap, sp=sp, dense=dense, hide=hide, close=close, reg=reg); w = Wind(dict(Fnear=.012, Fmid=.010, U=.03, bank=.045)) if wind else None; return an, w, sn
@shot("E17", 36.5, 39.0, fogk=LOW, **SITE)
def _(L):
    pa = lambda t: (V3(-26 + 3 * t, -190 + 34 * t, 66 - 2.2 * t), UP - .09, -.05, .10 * math.sin(t + .3))
    def cam(t): u = t / L; q = pa(t)[0]; return (q + V3(-5.5 + 1.5 * u, -15 + 1 * u, 6.2 + .5 * u), q + V3(5.5, 21, -7.4 - 1 * u), 52)
    an, w, sn = snake_set(cam, L, plane=pa); p = Plane()
    def mv(t): an.at(t); w.at(t); q, yw, pi_, bk = pa(t); b = bob(t); p.pose("fly", .1 + t * .2, True); p.put(q + V3(0, 0, b[0]), yw, pi_ + b[1], bk + b[2]); return dict(cam=cam(t), plane=p)
    return mv
@shot("D17", 27.5, 29.5, fogk=LOW, expo=1.0, sun=(50, 250, 9.5))
def _(L):
    """What he sees from up there: the undergrowth on one bank shakes, and something long and dark slides through a gap."""
    def cam(t): u = t / L; return (V3(-104 + 9 * t + .5 * wob(t, 4), -58 + 6 * t + .5 * wob(t, 5), 158 - 2 * t), V3(15.5 + .4 * wob(t * 1.3, 6), 10 + .4 * wob(t * 1.3, 7), 3.), 19 - 3 * ss(.2, 1.7, t))
    an, w, sn = snake_set(cam, L, near=0, mid=420, gap=2.4, hide=.6, dense=2.2)
    def mv(t): an.at(t, head=48., speed=6.5); p = an.C[int(len(an.C) * .45)]; w.at(t, (float(p[0]), float(p[1]), 13., .30)); return dict(cam=cam(t))
    return mv
@shot("E18", 39.0, 41.8, fogk=LOW, **SITE)
def _(L):
    def cam(t): u = ez(t / L) * .7 + .3 * t / L; return (V3(-38 + 12 * u, 6 - 14 * u, 37 - 6 * u), V3(8 - 3 * u, -1 - 5 * u, .8), 40)
    an, w, sn = snake_set(cam, L, gap=6., near=160)
    def mv(t): an.at(t, speed=.5); w.at(t); return dict(cam=cam(t))
    return mv
@shot("E19", 41.8, 44.8, fogk=LOW, sun=(46, 235, 9.5), expo=.92)
def _(L):
    def pt(q): return Vector(an0(q))
    an0 = Track(); 
    def cam(t): u = t / L; s = 63 - 14 * (u * .55 + .45 * ez(u)); a = pt(s); b = pt(s - 7); a.z = max(a.z, 0.) ; b.z = max(b.z, 0.); d = (b - a).normalized(); n = V3(d.y, -d.x, 0); n = n if n.x < 0 else -n; return (a + n * (6.6 - 1.0 * u) + d * -3.5 + V3(0, 0, 2.5 + .5 * u), a + d * 3.0 + V3(0, 0, 1.15), 44)
    an, w, sn = snake_set(cam, L, dense=.75, close=.45)
    def mv(t): an.at(t, speed=.75); w.at(t); return dict(cam=cam(t))
    return mv
@shot("E20", 44.8, 48.0, fogk=LOW, **SITE)
def _(L):
    pa = lambda t: (V3(-46 + 34 * (t - .9), 26 - 9 * (t - .9), 46), -.26, 0, .10)
    def cam(t): u = ss(-.10, 1.0, t / L); return (V3(-17 + 13 * u, -38 + 21 * u, 15 + 72 * u), V3(-9 + 6 * u, -25 + 13 * u, 0), 46)
    an, w, sn = snake_set(cam, L, n=8); p = Plane()
    def mv(t): an.at(t, speed=.6); w.at(t); q, yw, pi_, bk = pa(t); p.pose("fly", .1 + t * .2, True); p.put(q, yw, pi_, bk); return dict(cam=cam(t), plane=p)
    return mv
# ------------------------------------------------------------------ scene 6: the photographs
CEN = V3(-3, -13, 0)
def orbit(t, a0, R=76., h=56., v=32.): a = a0 + v / R * t; return (CEN + V3(R * math.cos(a), R * math.sin(a), h), a + PI / 2, .02, .50)
@shot("F21", 48.0, 50.4, fogk=LOW, **SITE)
def _(L):
    pa = lambda t: orbit(t, math.radians(178))
    def cam(t): u = t / L; q = pa(t)[0]; o = (q - CEN); o.z = 0; o.normalize(); f = V3(-o.y, o.x, 0); return (q + o * (17.5 - 2 * u) - f * (6 - 6 * u) + V3(0, 0, 14.5 + 2 * u), q - o * 14 + f * 3 + V3(0, 0, -10.5), 50)
    an, w, sn = snake_set(cam, L, plane=pa); p = Plane()
    def mv(t): an.at(t); w.at(t); q, yw, pi_, bk = pa(t); b = bob(t); p.pose("notice", 1.); p.put(q + V3(0, 0, b[0]), yw, pi_ + b[1], bk + b[2]); return dict(cam=cam(t), plane=p)
    return mv
@shot("F22", 50.4, 52.4, step=1, expo=1.0, sun=(44, 20, 8.5))
def _(L): return cockpit(L, lambda p, t: p.pose("notice", 1.) if t < .55 else p.pose("raise", (t - .55) / 1.3), lambda t: orbit(t, math.radians(-60)), lambda u, t: ((.60, .285 - .02 * u, .50), (-.08, .075, .345), 52), site_=True)
@shot("F23", 52.4, 54.4, expo=1.15, fogk=LOW, sun=(50, 200, 9.))
def _(L): return cockpit(L, lambda p, t: p.pose("shoot", .1 + t * .16, True), lambda t: (V3(-78 + 13 * t, -12 - 13 * t, 44), -PI / 4, .01, .40), lambda u, t: ((-.66 + .05 * u, -.30, .68), (-.66 + .70, -.30 + .71, .68 - .40), 58), site_=True)
def openside():
    """takes the two window posts out of the lens's way for one close-up."""
    import bmesh; o = bpy.data.objects['YELLOW_frame']; bm = bmesh.new(); bm.from_mesh(o.data); sg = [(V3(.05, .42, .1), V3(.02, .33, .77)), (V3(.05, .42, .1), V3(.40, .33, .775))]
    def on(p): return any((p - q0 - (q1 - q0) * max(-.3, min(1.1, (p - q0).dot(q1 - q0) / (q1 - q0).length_squared))).length < .10 for q0, q1 in sg)
    [setattr(q, 'hide_render', True) for q in bpy.data.objects if q.name.startswith('YELLOW_struts')]; seen_ = set(); kill = []
    for v in bm.verts:
        if v in seen_: continue
        isl = [v]; seen_.add(v)
        for q in isl:
            for ed in q.link_edges:
                z_ = ed.other_vert(q)
                if z_ not in seen_: seen_.add(z_); isl.append(z_)
        zz = [q.co.z for q in isl]
        if max(zz) - min(zz) > .4 and all(q.co.y > .1 and on(q.co) for q in isl): kill += isl
    print("posts removed, vertices:", len(kill), flush=True); bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free()
def flash(p, times):
    l = bpy.data.lights.new("fl", 'POINT'); l.energy = 0; l.shadow_soft_size = .02; o = bpy.data.objects.new("fl", l); W_.objects.link(o); o.parent = p.slr; o.location = (0, .05, .085)
    def up(t): k = max([math.exp(-((t - a) / .035) ** 2) for a in times] + [0]); l.energy = 26 * k; p.flash.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 34 * k
    return up
@shot("F24", 54.4, 55.8, step=1, expo=1.0, sun=(42, 60, 8.5))
def _(L): return cockpit(L, lambda p, t: p.pose("shoot", .5 + t * .16, True), lambda t: orbit(t, math.radians(5)), lambda u, t: ((.44 - .03 * u, .98 - .06 * u, .35), (.07, .13, .43), 28), extra=lambda p: (openside(), flash(p, (.50, 1.05)))[1])
@shot("F25", 55.8, 58.2, fogk=LOW, **SITE)
def _(L):
    pa = lambda t: (V3(11.5 - 3.4 * t, -42 + 23 * t, 44), 1.718, 0, .10)
    def cam(t): u = t / L; return (V3(0, -14, 92 - 9 * u), V3(0, -12.9, 0), 46)
    an, w, sn = snake_set(cam, L, n=4); p = Plane()
    def mv(t): an.at(t, speed=.6); w.at(t); q, yw, pi_, bk = pa(t); p.pose("shoot", t * .16, True); p.put(q, yw, pi_, bk); c = cam(t); return dict(cam=c, plane=p, upv=V3(-.35 + .14 * t, 1, 0))
    return mv
@shot("F26", 58.2, 60.2, fogk=LOW, sun=(46, 215, 9.5), expo=.85)
def _(L):
    pa = lambda t: orbit(t, math.radians(62), 60., 40.)
    def cam(t): u = t / L; q = pa(t)[0]; o = (q - CEN); o.z = 0; o.normalize(); f = V3(-o.y, o.x, 0); return (q - o * (11.5 - 1.5 * u) + f * (6.5 - 5 * u) + V3(0, 0, -2.8 + .6 * u), q - o * .4 + f * .2 + V3(0, 0, .15), 40)
    an, w, sn = snake_set(cam, L, plane=pa); p = Plane(); fl = flash(p, (.75, 1.45))
    def mv(t): an.at(t); w.at(t); fl(t); q, yw, pi_, bk = pa(t); b = bob(t); p.pose("shoot", t * .16, True); p.put(q + V3(0, 0, b[0]), yw, pi_ + b[1], bk + b[2]); return dict(cam=cam(t), plane=p)
    return mv
# ------------------------------------------------------------------ scene 7: it looks back
@shot("G27", 60.2, 62.0, fogk=LOW, sun=(44, 292, 10.), expo=1.15)
def _(L):
    an = Anaconda(W_); an.at(0, tongue=0); H_ = an.h.matrix_world; E_ = an.eyes[0].matrix_world.translation.copy(); f = H_.to_3x3().col[1].normalized(); s = H_.to_3x3().col[0].normalized()
    if s.x > 0 and an.eyes[0].location.x < 0: pass
    def cam(t): u = ez(t / L); return (E_ - s * (2.75 - .85 * u) + f * (1.25 - .25 * u) + V3(0, 0, .42), E_ + f * .10 + V3(0, 0, .14 - .12 * u), 25)
    sn = cams(cam, L); site(W_, sn, an, near=140, dense=.35); w = Wind(dict(Fnear=.012, Fmid=.010, U=.03, bank=.04)); p = Plane(pilot=False); pa = lambda t: (E_ - s * -62 + f * (-34 + 32 * t) + V3(0, 0, 30), math.atan2(f.y, f.x), 0, .2)
    def mv(t): an.at(t, tongue=0, speed=0); an.pup.outputs[0].default_value = 1.35 - .75 * ss(.55, .85, t); bl = bpy.data.objects[an.eyes[0]["ball"]]; bl.rotation_mode = 'XYZ'; g = ss(.50, .72, t); bl.rotation_euler = (0, -.16 * g, .22 * g); w.at(t); p.put(*pa(t)); return dict(cam=cam(t), plane=p)
    return mv
@shot("G28", 62.0, 64.2, fogk=LOW, sun=(46, 200, 10.), expo=1.05)
def _(L):
    an = Anaconda(W_); an.at(0); n0 = Vector(an.C[0]); pa = lambda t: (n0 + V3(19 - 6.5 * t, 65 - 26 * t, 34 - .5 * t), -PI / 2 - .245, .02, .16)
    def cam(t): u = ez(t / L); return (n0 + V3(-6.3, -12.5 + .6 * u, 1.0 + .5 * u), n0 + V3(1.5, 2.5, 3.6 + 1.6 * u), 48)
    sn = cams(cam, L, 5, pa); site(W_, sn, an, near=140, dense=.8); w = Wind(dict(Fnear=.012, Fmid=.010, U=.03, bank=.04)); p = Plane()
    def mv(t): q, yw, pi_, bk = pa(t); an.at(t, lift=.05 + 6.2 * ss(.05, 1.75, t), look=(q, .85 * ss(.35, 1.3, t)), speed=.2, sway=.25); w.at(t); p.pose("shoot", t * .16, True); p.put(q, yw, pi_, bk); return dict(cam=cam(t), plane=p)
    return mv
@shot("G29", 64.2, 65.6, step=1, expo=1.0, sun=(42, 130, 8.5))
def _(L): return cockpit(L, lambda p, t: p.pose("shock", t / 1.15), lambda t: orbit(t, math.radians(110)), lambda u, t: ((.58 - .07 * u, .20, .45), (-.12, .085, .405), 38))
@shot("G30", 65.6, 67.7, sun=(30, 275, 9.5), expo=.80)
def _(L):
    pa = lambda t: (V3(18 + 17 * t, 95 + 52 * t, 112 + 7 * t), UP - .32, .12, -.10)
    def cam(t): u = t / L; return (V3(-46 - 14 * u, -62 - 34 * u, 128 + 46 * u), V3(130 + 30 * u, 900, 52), 50)
    return wild(L, pa, cam, falls_=True, extra=lambda sn: (mist(sn, [(-150, 700, 40, 600, 80), (420, 900, 50, 800, 100), (0, 1700, 70, 1200, 130)]), None)[1])
@shot("G31", 67.7, 70.0, fogk=LOW, sun=(34, 285, 8.5), expo=.72)
def _(L):
    tr = Track(); n0 = Vector(tr(31.)); 
    def cam(t): u = ss(-.15, 1.0, t / L); return (n0 + V3(-15 + 8.2 * u, -19 + 9.5 * u, 14.5 - 12.6 * u), n0 + V3(1.2, 4.2 - 1.2 * u, .9), 43)
    an = Anaconda(W_); an.at(0, head=31.); sn = cams(cam, L); site(W_, sn, an, near=150, dense=2.1, hide=.62); w = Wind(dict(Fnear=.012, Fmid=.010, U=.03, bank=.05))
    def mv(t): an.at(t, head=31., speed=1.15, tongue=1.); w.at(t); return dict(cam=cam(t))
    return mv
# ------------------------------------------------------------------ renderer
def main():
    global W_
    out, which, w, h, spp, step, th = sys.argv[1], sys.argv[2], *[int(v) for v in sys.argv[3:8]]; names = sorted(SH, key=lambda q: SH[q]["a"]) if which == "all" else which.split(","); lim = [float(v) for v in sys.argv[8:10]]; os.makedirs(out, exist_ok=True); base = dict(FOG)
    for n in names:
        s = SH[n]; f0, f1 = round(s["a"] * FPS), round(s["b"] * FPS); st = step if step > 1 else 1; st = s["step"] * st if step <= 1 else step; fr = [f for f in list(range(f0, f1, st)) + [f1 - 1] if not lim or lim[0] <= (f - f0) / FPS <= lim[1]]
        if step >= 900: fr = [f0 + int((f1 - f0) * (step - 900) / 100)]
        fr = [f for f in sorted(set(fr)) if not os.path.exists(f"{out}/{f:05d}.jpg")]
        if not fr: continue
        T0 = time.time(); reset(); mats.__globals__['_m'].clear(); WATER.clear(); FT.clear(); FOG.clear(); FOG.update(base); FOG.update(s["fog"]); W_ = coll("W"); setup_render(w, h, spp, s["expo"], th); sc = bpy.context.scene; sc.render.use_persistent_data = True; cy = sc.cycles; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.max_bounces = 4; cy.transparent_max_bounces = 14; cy.denoising_prefilter = 'FAST'; sky(math.radians(s["rot"]), 1.15, s["sun"][0], s["sun"][1], s["sun"][2]); L = s["b"] - s["a"]; mv = s["f"](L); co = look_cam((0, 0, 0), (0, 1, 0), 50); co.data.clip_start = .03; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 96; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = s["shutter"]; print(n, "built", round(time.time() - T0, 1), len(fr), flush=True)
        def rig(t):
            r = mv(t); c = r["cam"]; d = (Vector(c[1]) - Vector(c[0])).normalized(); u = Vector(r.get("upv", (0, 0, 1))); x = d.cross(u).normalized(); y = x.cross(d); q = Matrix((x, y, -d)).transposed().to_quaternion(); return r, Vector(c[0]), q, c[2]
        for f in fr:
            t1 = time.time(); t = (f - f0) / FPS; K = []
            for j in (-1, 1, 0): r, p, q, fv = rig(t + j / FPS); K.append((j, p.copy(), q.copy(), (r["plane"].p.copy(), r["plane"].R.to_quaternion()) if "plane" in r else None, [a.rotation_euler.y for a in r["plane"].axles] if "plane" in r else None, r["prop"](t + j / FPS) if "prop" in r else None))
            tick(t + s["a"]); obs = [(co, 1, 2)] + ([(r["plane"].root, 3, None)] if "plane" in r else []); [o.animation_data_clear() for o, *_ in obs]; q0 = K[2][2]; g0 = K[2][3]
            for j, p, q, pl, ax, pr in K:
                if q.dot(q0) < 0: q.negate()
                co.location = p; co.rotation_quaternion = q; co.keyframe_insert("location", frame=10 + j); co.keyframe_insert("rotation_quaternion", frame=10 + j)
                if pl:
                    o = r["plane"].root; a, b = pl
                    if b.dot(g0[1]) < 0: b.negate()
                    o.location = a; o.rotation_quaternion = b; o.keyframe_insert("location", frame=10 + j); o.keyframe_insert("rotation_quaternion", frame=10 + j)
                    for e, v in zip(r["plane"].axles, ax): e.rotation_euler = (0, v, 0); e.keyframe_insert("rotation_euler", frame=10 + j)
                    if pr is not None: e = r["plane"].prop; e.rotation_euler = (pr, 0, 0); e.keyframe_insert("rotation_euler", frame=10 + j)
            for o in bpy.data.objects:
                if o.animation_data and o.animation_data.action:
                    for lay in o.animation_data.action.layers:
                        for sp_ in lay.strips:
                            for cb in sp_.channelbags:
                                for fc in cb.fcurves:
                                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
            co.data.angle = math.radians(fv); sc.frame_set(10); sc.render.filepath = f"{out}/tmp_{n}.jpg"; bpy.ops.render.render(write_still=True); os.replace(f"{out}/tmp_{n}.jpg", f"{out}/{f:05d}.jpg"); print(n, f, round(time.time() - t1, 1), flush=True)
if __name__ == "__main__": main()
