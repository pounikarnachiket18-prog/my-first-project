"""SAPNON KA GHAR: original 58 s film in real cuts. Every shot is its own take, baked per frame into build/film.blend.
   python film.py [every_nth_frame]"""
import sys, os, bpy, math, random, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); A_ = os.environ['DAM_ASSETS']; T0 = time.time()
from mathutils import Vector, Matrix, Quaternion, Euler
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; FPS = 30; NF = 1740; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, NF
import mesh, mats, world, stage, build2
from mats import M
from stage import O, FL
from build2 import WINS, PUL, CAT, LADX
mats.build(); night, sun, sunob = world.build(sc); build2.build(sc); stage.lights(sc)
for n in ('Veer', 'Sandeep', 'Raju', 'Kaka'):
    with bpy.data.libraries.load(f'{A_}/build/{n}.blend') as (a, b): b.collections = [f'CHR_{n}']
    sc.collection.children.link(b.collections[0])
from perform import *
from perform import H as HS
ss_ = lambda a, b, t: ss((t-a)/(b-a)); inn = lambda t, *iv: any(a <= t < b for a, b in iv)
def pop(t, t0, d=.28): u = min(1, max(0, (t-t0)/d)); return 0. if u <= 0 else 1+2.2*(u-1)**3+1.2*(u-1)**2
# ------------------------------------------------------------------ edit: shot start times, then camera keys (t, eye, target) and vertical fov
C = dict(ride=0, off=2.2, face=5.0, pov=6.3, climb=7.6, sleep=10.8, wake=14.1, peek=16.0, haul=17.6, floor=19.3, rain=21.8, roof=23.8, kaka=26.2, chai=28.2, home=31.2, cut=35.6, tv=39.2, glow=41.3, paste=43.2, meet=45.4, offer=47.2, two=50.0, end=52.4)
K_ = list(C); E_ = {k: (list(C.values())+[NF/FPS])[i+1] for i, k in enumerate(K_)}
CAM = dict(
 ride=(68, [(0, (.3, -17.6, .9), (-4.0, -10.5, 2.3)), (.8, (2.9, -17.9, .95), (-1.0, -9.4, 3.4)), (1.6, (4.9, -17.9, 1.0), (1.05, -9.0, 4.1)), (2.2, (5.2, -17.8, 1.0), (1.15, -9.0, 4.2))]),
 off=(50, [(2.2, (4.7, -9.0, 1.5), (1.35, -12.0, 1.12)), (5.0, (3.9, -8.9, 1.5), (1.2, -11.6, 1.2))]),
 face=(40, [(5.0, (.5, -9.4, 1.95), (1.15, -11.6, 1.52)), (6.3, (.62, -9.8, 1.90), (1.15, -11.6, 1.54))]),
 pov=(58, [(6.3, (1.2, -12.4, 1.7), (.2, -1.6, 10.6)), (6.9, (1.1, -12.3, 1.66), (-.9, -1.6, 11.2)), (7.6, (1.5, -10.4, 1.9), (1.4, -1.6, 11.6))]),
 climb=(47, [(7.6, (7.7, -2.2, 9.6), (5.5, .1, 5.6)), (10.8, (7.7, -2.0, 11.2), (5.5, .1, 8.1))]),
 sleep=(58, [(10.8, (2.4, -17.5, 10.2), (.2, -1.6, 10.9)), (12.3, (1.9, -14.5, 10.1), (.2, -1.6, 10.5)), (14.1, (1.0, -7.2, 10.0), (.35, -2.0, 9.15))]),
 wake=(54, [(14.1, (1.9, -4.5, 11.1), (.5, -2.35, 9.0)), (15.0, (1.8, -4.6, 11.3), (.5, -2.5, 8.8)), (16.0, (1.6, -4.5, 12.6), (.5, -2.9, 8.4))]),
 peek=(56, [(16.0, (1.0, .12, 10.5), (5.0, 0, 10.35)), (16.5, (.6, .12, 10.55), (5.0, 0, 10.4)), (17.6, (-4.3, .1, 11.1), (4.6, 0, 10.5))]),
 haul=(56, [(17.6, (10.2, -3.9, 8.3), (5.5, .3, 9.0)), (19.3, (9.6, -3.9, 10.2), (5.5, .3, 10.1))]),
 floor=(60, [(19.3, (6.6, .5, 13.1), (1.2, 0, 8.7)), (21.8, (7.0, .2, 12.0), (1.6, 0, 9.3))]),
 rain=(50, [(21.8, (6.0, -.5, 10.3), (2.2, .05, 10.0)), (23.8, (5.5, -.4, 10.0), (2.2, .05, 10.3))]),
 roof=(74, [(23.8, (4.3, .25, 9.75), (-.4, 0, 12.3)), (26.2, (4.9, .1, 9.5), (.2, 0, 12.4))]),
 kaka=(48, [(26.2, (2.9, 1.75, 1.55), (7.0, -.15, 1.12)), (28.2, (3.1, 1.75, 1.2), (7.0, -.15, 1.4))]),
 chai=(52, [(28.2, (9.2, -2.3, 3.6), (6.0, .5, 2.9)), (28.9, (9.0, -2.3, 6.9), (5.9, .5, 6.7)), (29.5, (8.4, -2.4, 10.3), (5.3, .4, 10.2)), (30.1, (7.6, -2.1, 10.9), (4.9, .35, 10.45)), (31.2, (7.1, -1.9, 10.8), (4.85, .35, 10.5))]),
 home=(50, [(31.2, (-3.4, 7.2, 10.9), (-3.0, 0, 10.9)), (32.2, (-1.9, 7.6, 11.0), (-1.9, 0, 11.0)), (33.6, (.7, 8.6, 11.1), (.5, 0, 11.1)), (34.5, (.4, 13, 11.5), (.1, 0, 11.3)), (35.6, (.2, 18.2, 12.0), (0, 0, 11.3))]),
 cut=(42, [(35.6, (4.7, -4.3, 11.1), (2.3, -1.65, 10.6)), (37.3, (4.3, -4.4, 10.9), (2.3, -1.65, 10.55)), (39.2, (2.9, -4.9, 10.6), (2.15, -1.7, 10.45))]),
 tv=(50, [(39.2, (-.1, 8.2, 11.2), (-.2, 0, 10.7)), (41.3, (-.15, 6.9, 10.9), (-.25, 0, 10.45))]),
 glow=(54, [(41.3, (1.6, -11., 9.7), (1.7, -1.6, 10.8)), (43.2, (3.4, -18.5, 4.5), (.6, -1.6, 10.2))]),
 paste=(56, [(43.2, (-1.9, -7.4, 10.5), (.5, -1.8, 10.2)), (45.4, (-.6, -6.6, 10.4), (1.7, -1.8, 10.2))]),
 meet=(40, [(45.4, (4.9, -4.5, 10.6), (2.62, -1.9, 10.05)), (47.2, (4.6, -4.2, 10.55), (2.52, -1.85, 10.2))]),
 offer=(38, [(47.2, (.1, -4.5, 10.6), (2.52, -1.85, 10.12)), (50.0, (.6, -4.35, 10.55), (2.55, -1.85, 10.16))]),
 two=(44, [(50.0, (2.88, -5.6, 10.5), (2.88, -1.6, 10.35)), (52.4, (2.88, -6.3, 10.5), (2.88, -1.6, 10.40))]),
 end=(49, [(52.4, (3.4, -11.5, 10.2), (1.9, -1.6, 10.5)), (53.9, (14., -15.5, 10.6), (.2, -1.5, 9.8)), (55.3, (26.5, -18.5, 11.5), (-12, -1.0, 8.9)), (58.1, (29, -19., 12.0), (-13.5, -.9, 8.8))]))
NIGHTS = [(0, 99)]
def Nt(t):
    if t < 12.5: return 1.
    if t < 14.1: return 1-ss_(12.5, 13.9, t)
    if t < 39.2: return 0.
    if t < 43.2: return 1.
    if t < 50.: return 0.
    if t < 52.4: return .25+.55*ss_(50.3, 52.3, t)
    return 1.
def over(t): return 1. if inn(t, (21.8, 23.8)) else 1-ss_(25.3, 26.2, t) if inn(t, (23.8, 26.2)) else .25*(1-ss_(26.2, 28, t)) if inn(t, (26.2, 28)) else 0.
TK = []
def take(n, t0, t1, seed=1): p = Perf(n, dict(Veer=1., Sandeep=.945, Raju=.98, Kaka=.95)[n], seed); p.name = n; p.t0, p.t1 = t0, t1; TK.append(p); return p
# ------------------------------------------------------------------ shared hand targets
GL = HS((.13, -.34, 1.12), (-.35, -1, .15), (1, -.35, .1), (.7, .5, -.9), 50); SIP = HS((.085, -.215, 1.415), (-.55, -.55, .45), (.75, -.6, .1), (1, .1, -.5), 50); WAVE = lambda d: HS((.36+d, -.18, 1.66), (.2+2*d, -.2, 1), (.1, 1, 0), (1, .3, -.3), 8)
CHEER = HS((.34, -.28, 1.60), (.1, -.5, .9), (1, 0, .1), (1, .3, -.5), 50); HAM = lambda t: HS((.16, -.44, .80+.26*abs(math.sin(math.pi*3.4*t))), (-.1, -1, .25+.9*abs(math.sin(math.pi*3.4*t))), (1, 0, .2), (.8, .5, -.5), 62)
# ------------------------------------------------------------------ 1-4  a lift home, and a very nice-looking house
def bikex(t):
    if t < 2.2: return 1.9-1.9*max(0, 1.95-t)**2
    return 1.9+2.4*max(0, t-3.55)**2
BY = -12.7
def bikeM(t): return Matrix.Translation((bikex(t), BY, .02))@Matrix.Rotation(math.radians(-1.5*math.sin(t*5)*(1 if t < 1.6 else 0)), 4, 'X')
SEAT = .868
def rider(p, x, pil):
    p.attach = lambda t: bikeM(t)@Matrix.Translation((x, 0, 0))@Matrix.Rotation(math.radians(90), 4, 'Z'); p.k('loc', (0, (0, 0, 0))); p.k('rz', (0, 0)); p.k('hip', (0, (0, 0, (SEAT+.085)/p.sc-p.hipz))); p.k('free', (0, 1)); p.k('knee', (0, .75))
    for S in 'LR': sg = 1 if S == 'L' else -1; p.plant(S, -1, -.9, (sg*.19, -.28+(.0 if pil else .0), .33 if not pil else .41), sg*8, 0, 0)
for a, b in ((0, 2.2), (2.2, 5.0)):
    s = take('Sandeep', a, b, 2); rider(s, -.20, False); s.k('lean', (0, 14)); bar = lambda sd: (lambda t: HS(bikeM(t)@Vector((.30, sd*.33, 1.045)), (.95, -sd*.25, -.1), (.1, 0, 1), (-.3, sd*1., -.3), 62, w=1)); s.hands(0, bar(1), bar(-1)); s.k('look', (0, 0.)); s.k('ex', (0, {'soft': 1}))
s.k('HL', (2.3, HS((.35, -.25, 1.45), (.3, -.3, 1), (.1, 1, 0), (1, .3, -.5), 10)), (3.0, HS((.38, -.25, 1.5), (.3, -.3, 1), (.1, 1, 0), (1, .3, -.5), 10)), (3.35, bar(1))); s.k('look', (2.3, (1.2, -11.4, 1.6)), (3.0, (1.2, -11.4, 1.6)), (3.4, (20, BY, 1.3))); s.k('ex', (2.3, {'joy': .8}), (3.5, {'soft': 1}))
v = take('Veer', 0, 2.2); rider(v, -.58, True); v.k('wob', (0, 1.5)); v.k('lean', (0, 9)); v.k('side', (0, -5), (.7, 9), (1.4, -8), (2.2, 6)); v.hands(0, HS((.24, -.34, 1.28), (-.3, -1, .1), (.4, 0, 1), (.8, .4, -.7), 24)); BOT = lambda x, z: HS((x, -.24, z), (.25, -.55, .8), (1, .1, 0), (1, .3, -.5), 58); v.k('HL', (.1, BOT(.34, 1.62)), (.6, BOT(.46, 1.70)), (1.1, BOT(.30, 1.58)), (1.6, BOT(.48, 1.72)), (2.1, BOT(.40, 1.5))); v.k('look', (0, (20, -18, 3)), (.8, (4, -17, 8)), (1.5, (0, -2, 11))); v.k('ex', (0, {'joy': 1}), (2, {'joy': 1})); v.k('tilt', (0, 8), (1, -10), (2, 9))
v = take('Veer', 2.2, 5.0); v.k('loc', (2.2, (1.2, -11.65, 0)), (2.75, (1.38, -11.45, 0)), (3.3, (1.02, -11.62, 0)), (4.0, (1.32, -11.30, 0)), (4.5, (1.0, -11.42, 0)), (5.0, (1.15, -11.4, 0))); v.k('rz', (2.2, 20), (3.7, 35), (4.55, 175), (5, 178)); v.stance(2.0, (1.2, -11.65, 0), 20, .15, .1); v.stance(2.5, (1.36, -11.46, 0), 30, .19, .2); v.stance(3.05, (1.02, -11.62, 0), 32, .20, .22, order='RL'); v.stance(3.65, (1.30, -11.34, 0), 95, .19, .24); v.stance(4.15, (1.02, -11.42, 0), 172, .20, .24, order='RL')
v.k('wob', (2, 1.9)); v.k('side', (2.2, -6), (2.7, 13), (3.25, -13), (3.95, 12), (4.45, -11), (5, -3)); v.k('hip', (2.2, (0, 0, 0)), (2.7, (.05, 0, -.07)), (3.0, (0, 0, -.02)), (3.25, (-.05, 0, -.08)), (3.7, (0, 0, -.02)), (4.0, (.05, .03, -.08)), (4.6, (0, 0, -.02))); v.k('lean', (2.2, 6), (3, -6), (3.8, 12), (4.4, -7), (5, -5)); bd = HS((.40, -.22, 1.12), (.45, -.85, .35), (1, .3, .1), (.8, .6, -.5), 58); v.hands(2.2, bd, WAVE(0)); [v.k('HR', (t, WAVE(.10*(-1)**i))) for i, t in enumerate(np.arange(2.3, 3.7, .2))]; v.hands(4.0, HS((.60, -.12, 1.40), (.8, -.3, .5), (.5, .1, -.8), (.3, .8, -.7), 58), OUT); v.hands(4.6, bd, REST); v.k('look', (2.2, (2, -14, 1.5)), (3.3, (3.5, -13, 1.4)), (3.9, (14, -10, 1.5)), (4.5, (0, -1.6, 9)), (5, (0, -1.6, 11))); v.k('ex', (2.2, {'joy': 1}), (3.8, {'joy': .8}), (4.5, {'wonder': .8})); v.k('tilt', (2.2, -10), (3.2, 10), (4.4, -9)); v.k('shut', (2.2, .25))
v = take('Veer', 5.0, 6.3); v.k('loc', (5, (1.15, -11.6, 0))); v.k('rz', (5, 180)); v.stance(4.5, (1.15, -11.6, 0), 180, .16, .1); v.k('wob', (5, 1.2)); v.hands(5, REST); v.k('HL', (5.5, REST), (5.9, HS((.16, -.34, 1.52), (-.1, -1, .6), (1, 0, .2), (.8, .4, -.7), 60))); v.k('look', (5, (.6, -1.6, 8)), (5.5, (.4, -1.6, 12))); v.k('hip', (5.28, (0, 0, 0)), (5.33, (0, 0, .03)), (5.45, (0, 0, -.02)), (5.6, (0, 0, 0))); v.k('open', (5.27, 0), (5.33, .35), (5.5, 0)); v.k('ex', (5, {'wonder': .6}), (5.6, {'wonder': .7}), (6.1, {'joy': 1})); v.k('tilt', (5, 9), (6.2, -9)); v.k('shut', (5, .32), (5.5, .1), (6.2, .3))
# ------------------------------------------------------------------ 5  up the ladder
grab = lambda z, side: HS((LADX+.045, side*.275, z), (-.55, -side*.35, .55), (.25, side*1., .25), (1, side*.6, -.5), 66, w=1)
def climb(p, t0, t1, z0, z1, slip=None):
    """facing -X: own left hand side is -Y. Feet only ever stand on rungs."""
    X = LADX+.40; f = lambda t: z0+(z1-z0)*(t-t0)/(t1-t0) if not slip or t < slip else (z0+(z1-z0)*(slip-t0)/(t1-t0) if t < slip+.75 else (lambda a: a+(z1-a)*(t-slip-.75)/(t1-slip-.75))(z0+(z1-z0)*(slip-t0)/(t1-t0))); inv = lambda z: float(np.interp(z, [f(t) for t in np.arange(t0-2, t1+2, .02)], np.arange(t0-2, t1+2, .02)))
    for t in np.arange(t0-.1, t1+.1, 1/30): d = -.20*math.exp(-((t-slip-.22)/.16)**2) if slip else 0; p.k('loc', (t, (X, 0, f(t)+d))); p.k('rz', (t, -90))
    for k in range(40):
        z = .35+.315*k; S = 'L' if k % 2 else 'R'; sg = -1 if S == 'L' else 1
        if z > 8.9: continue
        if z0-.7 < z < z1+.5: tt = inv(z+.02); p.plant(S, tt-.20, tt, (LADX+.07, sg*.11, z+.015), -90, 12, .07)
        zz = z+1.28
        if z0+.3 < zz < z1+2.0: tt = inv(zz-1.30); p.k('H'+S, (tt-.18, grab(zz-.03, sg)), (tt, grab(min(9.95, zz+.30), sg)))
v = take('Veer', 7.6, 10.8); climb(v, 7.6, 10.7, 4.9, 8.15, 9.05); v.plant('R', 9.1, 9.25, (LADX+.34, .24, 6.05), -90, -18, 0); v.plant('R', 9.55, 9.75, (LADX+.07, .11, 6.35+.315*0), -90, 12, .05)
v.k('wob', (7.6, 1.3)); v.k('lean', (7.6, 9), (9.1, 9), (9.3, 3), (9.8, 9)); v.k('look', (7.6, (5.5, 0, 9)), (9.05, (5.4, 0, 9.2)), (9.3, (6.6, -.6, 4)), (9.7, (7.4, -1.6, 9.5)), (10.1, (5.3, 0, 10.4))); v.k('ex', (7.6, {'joy': .7}), (9.0, {'joy': .7}), (9.15, {'shock': .9}), (9.6, {'nervous': .8}), (10.0, {'joy': .8})); v.k('tilt', (7.6, -8), (8.6, 8), (10, -8))
# ------------------------------------------------------------------ 6  asleep right under the price
v = take('Veer', 10.8, 14.1); LY = Matrix.Translation((.95, -2.14, CAT+.135))@Matrix.Rotation(math.radians(-90), 4, 'Y')@Matrix.Rotation(math.radians(90), 4, 'Z')   # head towards -X
v.attach = lambda t: LY; v.k('loc', (0, (0, 0, 0))); v.k('rz', (0, 0)); v.k('hip', (0, (0, 0, -.02))); v.k('free', (0, 1)); v.plant('L', 0, .1, (.09, -.02, .0), 14, 20, 0); v.plant('R', 0, .1, (-.12, -.16, .22), -10, 15, 0); v.k('knee', (0, .3)); v.k('lean', *[(t, 1+2.0*(i % 2)) for i, t in enumerate(np.arange(10.8, 14.6, .8))]); v.hands(0, HS((.10, -.20, 1.10), (-1, -.05, -.1), (0, -1, .1), (1, .1, -.5), 16), HS((.30, .02, 1.50), (-.7, .1, .7), (.2, .9, .2), (1, .1, .2), 14)); v.k('shut', (0, 1)); v.k('ex', (0, {'smile': .6})); v.k('open', *[(t, .18*(i % 2)) for i, t in enumerate(np.arange(10.8, 14.6, .8))]); v.k('tilt', (0, 6))
# ------------------------------------------------------------------ 7-8  morning: wrong house; then the gap
def sit_edge(p, t0, x, y, z, rz, drop=-.40, reach=.52):
    p.k('loc', (t0, (x, y, z))); p.k('rz', (t0, rz)); p.k('hip', (t0, (0, 0, -p.hipz+.115/p.sc))); p.k('free', (t0, 1)); p.k('pel', (t0, (-6, 0, 0))); R = Matrix.Rotation(math.radians(rz), 3, 'Z'); k = 0
    for t in np.arange(t0-.5, p.t1+.5, .5):
        for S in 'LR': sg = 1 if S == 'L' else -1; k += 1; p.plant(S, t, t+.45, Vector((x, y, z+drop))+R@Vector((sg*.10, -reach-.05*math.sin(k*1.7), .02*math.sin(k))), rz+sg*8, 22+6*math.sin(k*2.3), 0)
v = take('Veer', 14.1, 16.0); sit_edge(v, 14.1, .5, -2.30, CAT, 0); edge = HS((.31, -.02, .97), (.1, -.6, -.7), (.4, .1, 1), (.9, .7, -.1), 34); rub = lambda d: HS((.10+d, -.17, 1.56), (-.5, .2, .8), (.3, -1, .1), (1, 0, -.4), 50)
v.hands(14.1, rub(0), edge); [v.k('HL', (t, rub(.03*(-1)**i))) for i, t in enumerate(np.arange(14.2, 14.9, .14))]; v.hands(15.05, edge, edge); v.hands(15.3, HEAD, HEAD); v.k('shut', (14.1, .9), (14.6, .7), (14.95, 0)); v.k('lean', (14.1, 2), (14.8, 6), (15.05, 24), (15.25, -7), (16, -3)); v.k('look', (14.1, (.6, -8, 9.5)), (14.75, (.7, -6, 10)), (15.0, (.5, -3.4, 2)), (15.4, (1.0, -4.5, 11.2))); v.k('ex', (14.1, {'neutral': 1}), (14.9, {'neutral': 1}), (15.08, {'shock': 1})); v.k('wob', (15.1, 0), (15.3, 1.))
v = take('Veer', 16.0, 17.6); v.k('loc', (16, (5.15, -.06, 9.0)), (16.7, (4.95, -.08, 9.0)), (17.6, (4.8, -.06, 9.0))); v.k('rz', (16, -90)); v.stance(15.5, (5.15, 0, 9.0), -90, .13, .1); v.stance(16.35, (4.9, 0, 9.0), -90, .13, .2); gf = lambda sd: HS((4.72, sd*.62 if sd > 0 else -1.0, 10.45), (-.2, sd*.8, .5), (.9, -sd*.2, .2), (.9, sd*.2, -.8), 40, w=1); shade = HS((.12, -.20, 1.66), (-.75, -.15, .25), (.1, -.5, 1), (1, .1, -.4), 10); v.hands(16, HS((4.72, -.98, 10.40), (-.2, -.8, .5), (.9, .2, .2), (.9, -.2, -.8), 40, w=1), shade); v.hands(16.95, HS((4.72, -.98, 10.40), (-.2, -.8, .5), (.9, .2, .2), (.9, -.2, -.8), 40, w=1), shade); v.k('HR', (17.25, HS((.13, -.17, 1.38), (-.6, -.2, .6), (.3, -1, .1), (1, .1, -.7), 44))); v.k('lean', (16, 4), (16.7, 16), (17.3, 7)); v.k('look', (16, (1, -.8, 11.8)), (16.5, (0, .8, 12.5)), (16.9, (1, 0, 9.0)), (17.25, (.3, .1, 10.8))); v.k('ex', (16, {'nervous': .6}), (16.6, {'wonder': .8}), (17.1, {'knowing': 1}), (17.4, {'smile': 1})); v.k('tilt', (16.9, 0), (17.4, 8))
# ------------------------------------------------------------------ 9-10  planks up, floor down
def bz(t): return 6.9+2.9*max(0, min(1, (t-17.5)/1.7))+.12*math.sin(2*math.pi*(t-17.6)*1.45)
v = take('Veer', 17.6, 19.3); v.k('loc', (17, (4.55, .10, 9.0))); v.k('rz', (17, 90)); v.stance(16, (4.55, .05, 9.0), 90, .10, .1, stag=.10); hl_ = lambda ph: (lambda t: HS((5.18-.16*(.5+.5*math.sin(2*math.pi*(t-17.6)*1.45+ph)), .40, 10.50-.40*(.5+.5*math.sin(2*math.pi*(t-17.6)*1.45+ph))), (.75, .2, .5), (-.1, -.5 if ph else .5, .6), (-.3, .7 if not ph else -.7, -.5), 68, w=1)); v.hands(17, hl_(0), hl_(math.pi)); v.k('lean', *[(t, -12+9*(i % 2)) for i, t in enumerate(np.arange(17.6, 19.6, .345))]); v.k('hip', (17, (0, .06, -.10))); v.k('look', (17, (6.05, .6, 9.3)), (18.8, (6.05, .6, 10.6))); v.k('ex', (17, {'stern': .6}), (18.6, {'stern': .6}), (19, {'joy': .8}))
front = lambda t: -4.6+9.3*min(1, max(0, (t-19.35)/2.1))
v = take('Veer', 19.3, 21.8); ks = np.arange(19.3, 21.5, .36)
for i, a in enumerate(ks):
    x = min(3.3, max(-4.2, front(a+.18)-.9)); y = (.45, -.5, .1, .6, -.35, .3, 0)[i % 7]; r = 90+(-22, 24, 0, -28, 18, -10, 0)[i % 7]; e = a+.36; [v.k(n, (a, q), (e-.002, q)) for n, q in (('loc', (x, y, FL)), ('rz', r), ('lean', 40), ('look', (x+.85, y*.6, FL)))]
    for S in 'LR': sg = 1 if S == 'L' else -1; R = Matrix.Rotation(math.radians(r), 3, 'Z'); v.plant(S, a, a+.001, Vector((x, y, FL))+R@Vector((sg*.15, .10 if S == 'R' else -.16, 0)), r+sg*12, 30 if S == 'R' else 0, 0)
v.k('hip', (19, (0, .12, -.52)), (21.42, (0, .12, -.52)), (21.5, (0, 0, 0))); v.k('knee', (19, .5), (21.45, .5), (21.5, .12)); v.hands(19.3, HS((.20, -.46, .74), (-.3, -1, -.3), (.2, 0, 1), (.8, .5, -.3), 16), HAM); v.hands(21.42, HS((.20, -.46, .74), (-.3, -1, -.3), (.2, 0, 1), (.8, .5, -.3), 16), HAM); v.hands(21.5, HIPS, HIPS); v.k('lean', (21.5, 2), (22, 0)); v.k('loc', (21.47, (3.3, 0, FL)), (22, (3.3, 0, FL))); v.k('rz', (21.47, 90), (22, 90)); v.stance(21.455, (3.3, 0, FL), 90, .16, .01, lift=0); v.k('look', (21.47, (7, 0, 11.5)), (22, (7, 0, 11.5))); v.k('ex', (19, {'stern': .5}), (21.45, {'stern': .5}), (21.5, {'joy': 1}))
# ------------------------------------------------------------------ 11-12  monsoon, and a film star for a ceiling
v = take('Veer', 21.8, 23.8); v.k('loc', (21, (2.3, .05, FL))); v.k('rz', (21, 78)); v.stance(21, (2.3, .05, FL), 78, .12, .1); v.k('hip', (21, (0, .10, -.30)), (22.8, (0, .10, -.30)), (23.1, (0, 0, -.02))); v.k('knee', (21, .2)); v.k('lean', (21, 20), (22.8, 18), (23.1, -6)); cov = lambda d: HS((.10, -.12+d, 1.79), (-.9, .1, .15), (0, .1, 1), (1, .1, -.1), 12); hug = HS((-.10, -.24, 1.20), (-1, .15, .15), (-.1, -1, .2), (1, -.2, -.8), 22); v.hands(21, cov(0), hug); v.hands(22.75, cov(.02), hug); v.hands(23.1, HALF, HS((.20, -.40, 1.62), (-.05, -.8, .75), (1, 0, .1), (.8, .3, -.7), 62)); v.k('wob', (21, .7), (22.8, .7), (23, 0)); v.k('look', (21, (5, -.2, 9.4)), (22.3, (4.4, 0, 12.5)), (22.9, (4.6, 0, 14.0))); v.k('ex', (21, {'pleading': 1}), (22.5, {'pleading': 1}), (22.95, {'wonder': .8}), (23.3, {'joy': .9})); v.k('shut', (21, .4), (22.5, .3), (22.9, 0))
fr = lambda t: -5.3+10.6*ss_(23.95, 25.55, t)
v = take('Veer', 23.8, 26.2); hx = lambda t: max(-2.6, min(2.1, fr(t)*.72-1.0)); v.walk(24.0, 25.5, [(-2.9, .05, FL), (1.9, .05, FL)], 8, rz0=90, rz1=90, w=.08, lift=.09); v.k('loc', (26.5, (1.9, .05, FL))); rp = lambda sd: HS((.16*1, -.30, 1.60), (-.1, -.2, 1), (1, 0, .2), (1, .3, -.5), 66); v.hands(23.8, rp(1)); v.hands(25.5, rp(1)); v.hands(25.85, OUT, OUT); v.k('lean', (23.8, 12), (25.4, 14), (25.8, -12), (26.2, -12)); v.k('look', (23.8, (4, 0, 13)), (25.4, (4, 0, 13)), (25.8, (.9, 0, 14))); v.k('ex', (23.8, {'stern': .6}), (25.4, {'stern': .5}), (25.75, {'joy': 1}))
# ------------------------------------------------------------------ 13-14  chai by bucket
k = take('Kaka', 26.2, 28.2, 4); k.k('loc', (26, (6.72, .62, 0))); k.k('rz', (26, -78)); k.stance(25, (6.72, .62, 0), -78, .13, .1); bt = lambda d: HS((6.12, .60, 1.17+d), (-.7, 0, -.7), (.6, .1, .6), (.5, .6, .2), 46, w=1); k.hands(26.2, REST, GL); k.hands(26.4, REST, GL); k.k('HR', (26.85, bt(.10)), (27.05, bt(0)), (27.35, GL)); tug = lambda d: HS((6.10, .60, 1.66-d), (-.6, 0, .6), (.5, .5, .2), (.6, .6, -.4), 66, w=1); k.k('HL', (27.1, REST), (27.4, tug(0)), (27.52, tug(.12)), (27.64, tug(0)), (27.76, tug(.12)), (27.9, tug(0))); k.k('look', (26.2, (6.1, .6, 1.2)), (27.2, (6.1, .6, 1.2)), (27.5, (5.3, .4, 10))); k.k('ex', (26, {'smile': .7}), (27.5, {'joy': .8})); k.k('open', (27.5, 0), (27.62, .25), (27.75, .05), (27.9, .25), (28.1, 0)); k.k('lean', (26, 7), (26.9, 11), (27.4, 0))
def cz(t):      # bucket handle height
    if t < 28.2: return 1.50+(.03*math.sin((t-27.4)*26) if 27.4 < t < 27.9 else 0)
    return 2.6+7.95*ss_(28.0, 29.7, t) if t < 29.7 else 10.55
v = take('Veer', 28.2, 31.2); v.k('loc', (28, (4.62, .22, FL)), (29.7, (4.62, .22, FL)), (29.95, (4.72, .30, FL))); v.k('rz', (28, 82)); v.stance(27, (4.64, .22, FL), 82, .13, .1, stag=.08); hp = lambda ph: (lambda t: HS((5.20-.14*(.5+.5*math.sin(2*math.pi*(t-28.2)*2+ph)), .44, 10.62-.36*(.5+.5*math.sin(2*math.pi*(t-28.2)*2+ph))), (.75, .2, .5), (-.1, -.5 if ph else .5, .6), (-.3, .7 if not ph else -.7, -.5), 68, w=1)); v.hands(28, hp(0), hp(math.pi)); v.hands(29.66, hp(0), hp(math.pi))
v.k('HL', (29.8, HS((5.22, .44, 10.5), (.75, .2, .5), (-.1, .5, .6), (-.3, .7, -.5), 68, w=1)), (30.25, HS((5.22, .44, 10.5), (.75, .2, .5), (-.1, .5, .6), (-.3, .7, -.5), 68, w=1)), (30.5, HIPS)); v.k('HR', (29.98, HS((5.90, .56, 10.24), (.8, .2, -.45), (-.4, -.3, .7), (-.2, -.7, .1), 48, w=1)), (30.12, HS((5.90, .56, 10.24), (.8, .2, -.45), (-.4, -.3, .7), (-.2, -.7, .1), 48, w=1)), (30.4, GL), (30.62, SIP), (30.95, SIP), (31.15, CHEER)); v.k('lean', (28, -6), (29.6, -6), (30.0, 17), (30.35, 2), (30.6, -4)); v.k('look', (28, (6, .6, 7)), (29.6, (6, .6, 9.8)), (30.2, (6, .6, 10)), (30.5, (8, -1.5, 10.8)), (31.0, (8, -1.5, 10.8)), (31.15, (7.5, 0, 6))); v.k('ex', (28, {'smile': 1}), (30.4, {'smile': 1}), (30.6, {'soft': 1}), (30.95, {'joy': 1})); v.k('shut', (30.5, 0), (30.62, 1), (30.9, 1), (31, 0))
# ------------------------------------------------------------------ 15  the whole home, opened up like a dolls' house
v = take('Veer', 31.2, 35.6); v.walk(31.3, 34.2, [(-3.1, .30, FL), (-.9, .45, FL), (.72, -.20, FL)], 9, rz0=150, rz1=180, w=.10, turn=.18); v.hands(31.2, REST)
for t, a in ((31.55, 'L'), (32.15, 'R'), (32.8, 'L'), (33.45, 'R')): v.k('H'+a, (t-.28, REST), (t, PALM), (t+.18, PALM), (t+.45, REST))
v.k('look', (31.2, (-3.6, -1.2, 10)), (32.0, (-2.6, -1, 10)), (32.7, (-1.4, -1, 10)), (33.4, (.7, -1, 10)), (34.0, (.5, 6, 11)), (35, (0, 9, 11.2))); v.k('ex', (31.2, {'smile': .8}), (34, {'smile': .8}), (34.5, {'joy': 1}))
def sofa_sit(p, t0, t1, x):
    p.k('loc', (t0, p.num('loc', t0, lin=True) if p.T.get('loc') else (x, -.72, FL)), (t1, (x, -.80, FL))); p.k('rz', (t1, 180)); p.k('hip', (t0, (0, 0, 0)), (t1, (0, 0, -.40))); p.k('pel', (t0, (0, 0, 0)), (t1, (-14, 0, 0))); p.plant('L', t0, t1, (x-.12, -.10, FL), 188, 0, .04); p.plant('R', t0, t1, (x+.13, -.20, FL), 172, 0, .04)
sofa_sit(v, 34.25, 34.6, .72); v.k('lean', (34.2, 3), (34.45, 18), (34.65, -2)); ARM = HS((.56, .10, 1.16), (.9, .05, -.15), (.1, .2, 1), (.3, .8, -.6), 18); v.hands(34.25, REST); v.hands(34.7, ARM, ARM)
# ------------------------------------------------------------------ 16  one painted window becomes a real one
def lean_out(p, t0, x, z=FL): p.k('loc', (t0, (x, -1.14, z))); p.k('rz', (t0, 0)); p.stance(t0-.6, (x, -1.12, z), 0, .13, .1)
sill = lambda x: (HS((x+.25, -1.50, 10.17), (-.5, -.85, .05), (.2, 0, 1), (1, .5, -.2), 14, w=1), HS((x-.25, -1.50, 10.17), (.5, -.85, .05), (-.2, 0, 1), (-1, .5, -.2), 14, w=1))
push = lambda y: (HS((2.44, -1.50+y, 10.55), (0, -.5, .9), (0, 1, .3), (.9, .5, -.6), 6, w=1), HS((2.16, -1.50+y, 10.55), (0, -.5, .9), (0, 1, .3), (-.9, .5, -.6), 6, w=1)); OPEN0 = 37.55
v = take('Veer', 37.4, 39.2); lean_out(v, 37.0, 2.3); v.hands(37.4, *push(0)); v.hands(37.75, *push(-.26)); v.hands(38.05, *sill(2.3)); v.k('lean', (37.4, 2), (37.8, 16), (38.2, 20), (39.2, 18)); v.k('look', (37.4, (2.3, -5, 10.6)), (38.05, (-5, -9, 10)), (38.45, (9, -9, 10)), (38.8, (3.0, -7, 10.9))); v.k('ex', (37.4, {'stern': .4}), (37.9, {'wonder': .8}), (38.7, {'joy': 1}))
# ------------------------------------------------------------------ 17-18  evenings at home; one window alight
v = take('Veer', 39.2, 41.3); v.k('loc', (39, (.72, -.80, FL))); v.k('rz', (39, 172)); v.k('hip', (39, (0, 0, -.40)), (40.1, (0, 0, -.40)), (40.35, (0, -.12, -.10)), (40.6, (0, -.10, -.04)), (41.2, (0, -.1, -.05))); v.k('pel', (39, (-14, 0, 0)), (40.1, (-10, 0, 0)), (40.4, (0, 0, 0))); v.stance(38.4, (.72, -.20, FL), 172, .14, .1); v.hands(39, ARM, GL); v.hands(40.1, ARM, GL); v.hands(40.45, UP, GL); [v.k('HL', (t, HS((.38, -.10, 1.70+.06*(-1)**i), (.22, -.08, 1), (.1, 1, 0), (1, .3, -.1), 50))) for i, t in enumerate(np.arange(40.55, 41.5, .15))]; v.k('look', (39, (-1.3, -.8, 10))); v.k('lean', (39, -2), (39.9, 10), (40.3, 8), (40.6, -4)); v.k('ex', (39, {'smile': .6}), (40, {'nervous': .5}), (40.35, {'joy': 1}))
v = take('Veer', 41.3, 43.2); lean_out(v, 41, 2.3); v.hands(41, HS((2.55, -1.50, 10.17), (-.5, -.85, .05), (.2, 0, 1), (1, .5, -.2), 14, w=1), GL); v.k('HR', (41.9, GL), (42.2, SIP), (42.7, SIP), (43, GL)); v.k('look', (41, (-6, -20, 9)), (43, (8, -20, 8))); v.k('ex', (41, {'smile': 1})); v.k('lean', (41, 8))
# ------------------------------------------------------------------ 19-21  the paster's round
RY = -2.17
q = take('Raju', 43.2, 45.4, 3); q.walk(43.2, 44.0, [(-.5, RY, CAT), (.75, RY, CAT)], 3, rz0=100, rz1=165, w=.09); q.walk(44.55, 45.1, [(.75, RY, CAT), (1.75, RY, CAT)], 2, rz0=165, rz1=165, w=.10); q.k('loc', (45.6, (1.75, RY, CAT)))
def br(t, x0=.62): a = math.sin(2*math.pi*1.15*(t-43.9)); return a
pr = lambda t: HS((.18, -.36, 1.30+.22*br(t)), (-.1, -.55, .85), (1, .1, .1), (.8, .5, -.7), 66); pl_ = lambda t: HS((.02, -.36, 1.02+.22*br(t)), (-.4, -.8, .4), (1, -.2, .1), (.8, .5, -.7), 66); q.hands(43.2, REST, HS((.22, -.24, 1.2), (-.1, -.55, .85), (1, .1, .1), (.8, .5, -.7), 66)); q.hands(43.7, REST, HS((.22, -.24, 1.2), (-.1, -.55, .85), (1, .1, .1), (.8, .5, -.7), 66)); q.hands(44.0, pl_, pr); q.hands(45.5, pl_, pr); q.k('look', (43.2, (3, -2, 10)), (43.9, (.8, -1.6, 10.6)), (45, (1.9, -1.6, 10.6))); q.k('ex', (43, {'soft': 1})); q.k('open', *[(t, .12*(i % 2)) for i, t in enumerate(np.arange(43.2, 45.6, .22))])
OPEN1 = 46.05; RX = 2.92
q = take('Raju', 45.4, 47.2, 3); q.k('loc', (45, (2.72, RY, CAT)), (46.05, (2.72, RY, CAT)), (46.25, (RX, RY-.06, CAT))); q.k('rz', (45, 172), (46.05, 172), (46.3, 205)); q.stance(44.5, (2.72, RY, CAT), 172, .12, .1); q.stance(46.08, (RX, RY-.06, CAT), 200, .14, .13); q.hands(45, pl_, pr); q.hands(46.05, pl_, pr); q.hands(46.25, HS((.28, -.34, 1.36), (.1, -.6, .9), (0, -.9, .4), (.9, .4, -.6), 8), HS((.26, -.28, 1.16), (-.1, -.55, .85), (1, .1, .1), (.8, .5, -.7), 66)); q.k('look', (45, (2.6, -1.6, 10.4)), (46.0, (2.5, -1.6, 10.5)), (46.2, (2.3, -1.35, 10.68))); q.k('ex', (45, {'soft': 1}), (46.02, {'soft': 1}), (46.16, {'shock': 1}), (47.2, {'shock': .8})); q.k('lean', (45, 4), (46.05, 4), (46.25, -9), (47, -6)); q.k('wob', (46, 0), (46.3, .5))
v = take('Veer', 46.0, 47.2); lean_out(v, 45.5, 2.3); v.hands(46, *push(-.05)); v.k('HL', (46.25, push(-.20)[0]), (46.6, sill(2.3)[0])); v.k('HR', (46.0, GL), (46.3, SIP), (47.2, SIP)); v.k('lean', (46, 4), (46.4, 9)); v.k('look', (46, (1.4, -7, 11)), (46.45, (1.4, -7, 11)), (46.62, (RX, RY, 10.15))); v.k('ex', (46, {'soft': 1}), (46.55, {'soft': 1}), (46.7, {'shock': .8})); v.k('shut', (46, 1), (46.4, 1), (46.55, 0))
q = take('Raju', 47.2, 50.0, 3); q.k('loc', (47, (RX, RY-.03, CAT))); q.k('rz', (47, 205)); q.stance(46, (RX, RY-.03, CAT), 205, .14, .1); q.hands(47.2, HS((.28, -.34, 1.36), (.1, -.6, .9), (0, -.9, .4), (.9, .4, -.6), 8), REST); q.k('HL', (47.7, REST)); tk_ = HS((2.66, -1.93, 10.17), (-.75, .55, .1), (.55, .75, .1), (.5, -.5, -1), 48, w=1); q.k('HR', (48.35, REST), (48.72, tk_), (48.86, tk_), (49.15, GL), (49.45, SIP), (49.8, SIP), (50, GL)); q.k('look', (47.2, (2.3, -1.35, 10.68)), (47.9, (.0, -1.6, 10.9)), (48.2, (2.4, -1.7, 10.25)), (48.9, (2.4, -1.7, 10.25)), (49.3, (2.3, -1.35, 10.68))); q.k('ex', (47.2, {'shock': .7}), (47.8, {'suspicious': .9}), (48.6, {'suspicious': .5}), (49.1, {'soft': 1}), (49.8, {'joy': 1})); q.k('shut', (49.35, 0), (49.45, 1), (49.7, 1), (49.8, 0))
v = take('Veer', 47.2, 50.0); lean_out(v, 46.5, 2.3); of = HS((2.52, -1.84, 10.20), (.35, -.95, .05), (-.9, -.3, .1), (-.7, .5, -.6), 50, w=1); v.hands(47.2, sill(2.3)[0], SIP); v.k('HR', (47.6, GL), (48.0, GL), (48.4, of), (48.84, of), (49.15, sill(2.3)[1])); v.k('lean', (47, 9), (48, 8), (48.4, 24), (48.9, 22), (49.3, 14)); v.k('look', (47, (RX, RY, 10.15))); v.k('ex', (47.2, {'nervous': 1}), (48.0, {'nervous': .8}), (48.4, {'pleading': .8}), (49.3, {'smile': 1}), (49.8, {'joy': 1}))
# ------------------------------------------------------------------ 22-23  two windows
for a, b in ((50.0, 52.4), (52.4, 58.1)):
    v = take('Veer', a, b); lean_out(v, a-.5, 2.3); q = take('Raju', a if a > 52 else 50.55, b, 3); lean_out(q, a-.5, 3.45, FL); r_ = HS((3.20, -1.50, 10.17), (.5, -.85, .05), (-.2, 0, 1), (-1, .5, -.2), 14, w=1); l_ = HS((3.70, -1.50, 10.17), (-.5, -.85, .05), (.2, 0, 1), (1, .5, -.2), 14, w=1)
    v.hands(a, GL, sill(2.3)[1]); q.hands(a, l_, GL); v.k('lean', (a, 9)); q.k('lean', (a, 9)); v.k('ex', (a, {'smile': 1})); q.k('ex', (a, {'smile': 1})); v.k('look', (a, (2.9, -9, 10.4))); q.k('look', (a, (2.9, -9, 10.4)))
    if a < 52:
        q.hands(50.55, HS((3.59, -1.50, 10.55), (0, -.5, .9), (0, 1, .3), (.9, .5, -.6), 6, w=1), GL); q.hands(50.85, HS((3.59, -1.72, 10.55), (0, -.5, .9), (0, 1, .3), (.9, .5, -.6), 6, w=1), GL); q.k('HL', (51.1, l_)); q.k('HR', (51.2, GL), (51.45, HS((3.02, -1.93, 10.62), (-.55, -.7, .35), (.7, -.6, .1), (-.4, .2, -1), 50, w=1)), (51.7, HS((3.02, -1.93, 10.62), (-.55, -.7, .35), (.7, -.6, .1), (-.4, .2, -1), 50, w=1)), (51.95, SIP)); v.k('HL', (51.2, GL), (51.45, HS((2.76, -1.93, 10.62), (.55, -.7, .35), (-.7, -.6, .1), (.4, .2, -1), 50, w=1)), (51.7, HS((2.76, -1.93, 10.62), (.55, -.7, .35), (-.7, -.6, .1), (.4, .2, -1), 50, w=1)), (51.95, SIP)); v.k('look', (50.5, (2.9, -9, 10.4)), (50.9, (3.45, -1.8, 10.6)), (51.8, (3.45, -1.8, 10.6)), (52.1, (2.9, -9, 10.4))); q.k('look', (50.9, (2.9, -9, 10.4)), (51.15, (2.3, -1.8, 10.65)), (51.8, (2.3, -1.8, 10.65)), (52.1, (2.9, -9, 10.4))); v.k('ex', (50.9, {'joy': 1})); q.k('ex', (51.1, {'joy': 1})); v.k('lean', (51.1, 9), (51.4, 17)); q.k('lean', (51.1, 9), (51.4, 17))
# ------------------------------------------------------------------ baking
FR = np.arange(1, NF+2); TT = (FR-1)/FPS; CUT = {int(round(c*FPS)) for c in C.values()}-{0}; CUTI = np.array([i+1 in CUT for i in range(len(FR))]); AFT = np.roll(CUTI, 1)      # last frame of each shot holds, so nothing blurs across a cut
def bake(idb, chans, interp='LINEAR'):
    a = None
    for path, arr in chans.items():
        arr = np.asarray(arr, float); arr = arr[:, None] if arr.ndim == 1 else arr
        for i in range(arr.shape[1]):
            v = arr[:, i]
            if np.ptp(v) < 1e-6:
                own, _, prop = path.rpartition('.'); ow = idb.path_resolve(own) if own else idb
                if prop.startswith('["') or '[' in prop: continue
                if arr.shape[1] > 1: getattr(ow, prop)[i] = v[0]
                else: setattr(ow, prop, type(getattr(ow, prop))(v[0]))
                continue
            if a is None:
                ad = idb.animation_data_create(); a = ad.action or bpy.data.actions.new(idb.name+'_act'); ad.action = a; slot = ad.action_slot or a.slots.new(idb.id_type, idb.name); ad.action_slot = slot; L = a.layers[0] if a.layers else a.layers.new('l'); st = L.strips[0] if L.strips else L.strips.new(type='KEYFRAME'); cb = st.channelbag(slot, ensure=True)
            keep = np.ones(len(v), bool); keep[1:-1] = (abs(v[1:-1]-v[:-2]) > 1e-7) | (abs(v[1:-1]-v[2:]) > 1e-7); keep |= CUTI | AFT; fr_ = FR[keep]; fc = cb.fcurves.new(path, index=i); fc.keyframe_points.add(len(fr_)); fc.keyframe_points.foreach_set('co', np.stack([fr_, v[keep]], 1).ravel().astype(np.float32)); ip = np.full(len(fr_), dict(CONSTANT=0, LINEAR=1)[interp], np.int32); ip[CUTI[keep]] = 0; fc.keyframe_points.foreach_set('interpolation', ip); fc.update()
def bake_vis(o, iv): v = np.array([0. if any(a-1e-4 <= t < b-1e-4 for a, b in iv) else 1. for t in TT]); bake(o, {'hide_render': v}, 'CONSTANT') if np.ptp(v) else setattr(o, 'hide_render', bool(v[0]))
STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 1; GR = {}
def cont(Q):
    Q = [Quaternion(x) for x in Q]
    for a, b in zip(Q, Q[1:]):
        if a.dot(b) < 0: b.negate()
    return [tuple(x) for x in Q]
for n in ('Veer', 'Sandeep', 'Raju', 'Kaka'):
    rec = {}; ps = [p for p in TK if p.name == n]
    for p in ps:
        idx = [i for i, t in enumerate(TT) if p.t0-1e-4 <= t < p.t1-1e-4]; idx = sorted(set(idx[::STEP]+idx[-1:]))
        for i in idx:
            p.solve(TT[i]); l, r_, _ = p.cur.decompose(); rec[i] = (l.copy(), r_.copy(), {b: p.P.basis[b].decompose()[:2] for b in p.P.basis}, [q_.value for q_ in p.A.kb[1:]]); [GR.__setitem__((n, S, i), (p.A.grip(S), p.A.T.to_quaternion())) for S in 'LR']
    ks = sorted(rec); full = lambda vals: (lambda a: np.stack([np.interp(FR, FR[ks], a[:, j]) for j in range(a.shape[1])], 1))(np.asarray(vals, float)); p = ps[0]; rig = p.rig; rig.rotation_mode = 'QUATERNION'; rig.scale = (p.sc,)*3; ch = {'location': full([rec[i][0] for i in ks]), 'rotation_quaternion': full(cont([rec[i][1] for i in ks]))}
    for b in sorted(set().union(*[rec[i][2].keys() for i in ks])):
        rig.pose.bones[b].rotation_mode = 'QUATERNION'; ch[f'pose.bones["{b}"].rotation_quaternion'] = full(cont([rec[i][2][b][1] if b in rec[i][2] else Quaternion() for i in ks])); L_ = [rec[i][2][b][0] if b in rec[i][2] else Vector() for i in ks]
        if max(l.length for l in L_) > 1e-5: ch[f'pose.bones["{b}"].location'] = full(L_)
    bake(rig, ch); Kv = full([rec[i][3] for i in ks]); bake(p.A.body.data.shape_keys, {f'key_blocks["{q_.name}"].value': Kv[:, j] for j, q_ in enumerate(p.A.kb[1:])}); [bake_vis(o, [(p_.t0, p_.t1) for p_ in ps]) for o in bpy.data.collections['CHR_'+n].all_objects if o.type != 'ARMATURE']; print(n, len(ks), round(time.time()-T0, 1), flush=True)
def grip(n, S, t):
    ks = sorted(i for (a, b, i) in GR if a == n and b == S); i = min(ks, key=lambda i: abs(TT[i]-t)); return GR[(n, S, i)][0]
_gc = {}
def gpos(n, S, t):
    key = (n, S)
    if key not in _gc: ks = sorted(i for (a, b, i) in GR if (a, b) == key); _gc[key] = (np.array(ks), np.array([tuple(GR[(n, S, i)][0].to_translation()) for i in ks]))
    ks, P = _gc[key]; i = t*FPS; return Vector([np.interp(i, ks, P[:, j]) for j in range(3)])
# ------------------------------------------------------------------ props
AN, VIS = {}, {}; rest = {n: (o.location.copy(), o.rotation_euler.copy()) for n, o in O.items() if isinstance(o, bpy.types.Object)}; I4 = Quaternion()
AN['herobike'] = lambda t: (bikeM(t).to_translation(), bikeM(t).to_quaternion(), 1.); VIS['herobike'] = VIS['wheelF'] = VIS['wheelR'] = VIS['numb'] = [(0, 5.0)]
for n in ('wheelF', 'wheelR'): AN[n] = lambda t, n=n: (rest[n][0], Quaternion((0, 1, 0), bikex(t)/.31), 1.)
PB0, PE = 19.35, 21.45
for i in range(34):
    x = rest[f'plank{i}'][0].x; t1 = PB0+(x+4.95)/9.9*2.05; rr = random.Random(i); a = rr.uniform(-.5, .5)
    def f(t, t1=t1, n=f'plank{i}', a=a): u = 1-min(1, max(0, (t-t1+.13)/.13)); return rest[n][0]+Vector((.5*u, 0, .9*u*u)), Euler((a*u, .4*u, a*u)).to_quaternion(), 1.
    AN[f'plank{i}'] = f; VIS[f'plank{i}'] = [(t1-.13, 99)]
VIS['bundle'] = [(17.6, 19.3)]; AN['bundle'] = lambda t: (Vector((PUL.x, PUL.y, bz(t)-1.2)), Euler((0, .03*math.sin(t*3), .5+.25*math.sin(t*1.6))).to_quaternion(), 1.)
VIS['pulley'] = [(17.6, 99)]; VIS['bamboos'] = [(21.8, 99)]; VIS['flex'] = [(23.8, 99)]; VIS['roll'] = [(21.8, 25.6)]
VIS['balti'] = VIS['kettle'] = [(26.2, 99)]; AN['balti'] = lambda t: (Vector((PUL.x, PUL.y, (cz(t) if t < 31.2 else 10.55))), Euler((.05*math.sin(t*3.1), .04*math.sin(t*2.3), .6)).to_quaternion(), 1.)
def rope(a, b): a, b = Vector(a), Vector(b); d = b-a; return a, Vector((0, 0, -1)).rotation_difference(d.normalized()), d.length
handl = lambda t: (gpos('Veer', 'L', t) if t < 31.2 and t < 30.3 else Vector((4.78, .95, 10.1)))
ROPE = {'ropeA': lambda t: rope(PUL+Vector((.1, 0, 0)), (PUL.x, PUL.y, bz(t)+.0 if t < 19.3 else AN['balti'](t)[0].z)), 'ropeB': lambda t: rope(PUL-Vector((.08, .05, 0)), handl(t) if 17.6 <= t < 19.3 or 28.2 <= t < 30.4 else (4.78, .95, 10.1))}; VIS['ropeA'] = [(17.6, 19.3), (26.2, 99)]; VIS['ropeB'] = [(17.6, 19.3), (26.2, 99)]
up = Quaternion()
def glass(n, S, tilt=0.): return lambda t: (gpos(n, S, t)+Vector((0, 0, -.045)), up, 1.)
def glA(t):
    if t < 26.97: return glass('Kaka', 'R')(t)
    if t < 30.08: z = AN['balti'](t)[0].z; return Vector((PUL.x+.03, PUL.y-.03, z-.56+.02)), up, 1.
    if t < 48.80: return glass('Veer', 'R')(t)
    if t < 50.0: return glass('Raju', 'R')(t)
    return glass('Veer', 'L')(t)
AN['glassA'] = glA; VIS['glassA'] = [(26.2, 31.2), (39.2, 43.2), (46.0, 58.1)]; AN['glassB'] = glass('Raju', 'R'); VIS['glassB'] = [(50.55, 58.1)]
HMAT = {}
def hammer():
    from mesh import MB; m = MB(); m.cyl((0, 0, -.06), (0, 0, .22), .013, M['teak'], 8); m.box((.02, 0, .22), (.12, .032, .035), M['bstl']); o = m.obj('hammer', .003); O['hammer'] = o
def bottle():
    from mesh import MB; m = MB(); m.lathe((0, 0, -.10), (0, 0, 1), [(0, .0), (.002, .034), (.15, .034), (.185, .016), (.245, .013), (.25, .016), (.26, .015)], M['bottle'], 18); m.lathe((0, 0, -.05), (0, 0, 1), [(0, .0345), (.07, .0345)], M['cream'], 18, False); O['bottle'] = m.obj('bottle')
mats.pl('bottle', (.05, .16, .05), .08, spec=.8); bottle(); VIS['bottle'] = [(0, 5.0)]; AN['bottle'] = lambda t: (gpos('Veer', 'L', t), grip('Veer', 'L', t).to_quaternion(), 1.)
hammer(); VIS['hammer'] = [(19.3, 21.46)]; AN['hammer'] = lambda t: (gpos('Veer', 'R', t), grip('Veer', 'R', t).to_quaternion(), 1.)
# home arrives in the order the camera meets it
def popin(n, t0, d=.32, h=.0): l, r = rest[n]; AN[n] = lambda t: (l+Vector((0, 0, h*(1-min(1, max(0, (t-t0)/d)))**2)), r.to_quaternion(), max(.001, pop(t, t0, d))); VIS[n] = [(t0, 99)]
for n, t0 in (('drum', 31.32), ('kitchen', 31.45), ('clock', 32.3), ('poster0', 33.0), ('shelf', 33.45), ('fan', 33.65), ('poster1', 33.8), ('washing', 34.05), ('devghar', 31.85), ('fridge', 32.05), ('tv', 32.55), ('cal', 32.9), ('rug', 33.05), ('lamp', 33.2), ('sofa', 33.3), ('toran', 33.55), ('kandil', 33.95), ('tulsi', 34.15)): popin(n, t0)
VIS['tvq'] = VIS['tv']; VIS['blades'] = VIS['fan']; VIS['smear'] = [(43.95, 50.)]; AN['blades'] = lambda t: (rest['blades'][0], Quaternion((1, 0, 0), 30*t), 1.);  VIS['gaddi'] = VIS['cushions'] = VIS['bolsters'] = VIS['sofa']; CUTAWAY = [(31.2, 35.6), (39.2, 41.3)]; inv_ = lambda iv: [(0, iv[0][0])]+[(a[1], b[0]) for a, b in zip(iv, iv[1:])]+[(iv[-1][1], 99)]
for n in ('skinB_in', 'skinB_out', 'frameB'): VIS[n] = inv_(CUTAWAY)
KT0, KT1 = 35.75, 37.3; CTU = lambda t: O['per']*min(1, max(0, (t-KT0)/(KT1-KT0)))
for i in range(22): VIS[f'kerf{i}'] = [(KT0+(KT1-KT0)*(i+.9)/22, OPEN0)]
VIS['handsaw'] = [(35.6, 37.34)]
def saw(t): x, z = O['edge'](min(CTU(t), O['per']-.01)); return Vector((x, -1.50+.10*math.sin(2*math.pi*4.2*t), z-.03)), Euler((0, 0, math.radians(-90))).to_quaternion(), 1.
AN['handsaw'] = saw; VIS['jigsaw'] = []
def sash(t, T, sg, full=150):
    for a, b in T:
        if a <= t < b: u = (t-a)/.34; e = 1-(1-min(1, u))**3; return math.radians(sg*(full*e+(6*math.sin((t-a-.34)*9)*math.exp(-(t-a-.34)*3) if u > 1 else 0)))
    return 0.
AN['sash0'] = lambda t: (rest['sash0'][0], Quaternion((0, 0, 1), sash(t, [(OPEN0, 39.2), (40.0, 43.2), (OPEN1, 99)], -1)), 1.); AN['sash1'] = lambda t: (rest['sash1'][0], Quaternion((0, 0, 1), sash(t, [(50.62, 99)], 1)), 1.)
VIS['brush'] = [(43.2, 47.2)]; AN['brush'] = lambda t: (gpos('Raju', 'R', t), Euler((math.radians(-30), 0, 0)).to_quaternion() if t < 46.1 else Euler((math.radians(-15), .2, 0)).to_quaternion(), 1.); VIS['paste'] = [(43.2, 50.)]; AN['paste'] = lambda t: (Vector((.15 if t < 45.4 else 3.5, -2.05, CAT)), Euler((0, 0, 1.3)).to_quaternion(), 1.)
rf = lambda t: Vector((.05*math.sin(t), 0, 4.-((t*11.) % 14.)-4.)); AN['rain_in'] = AN['rain_out'] = lambda t: (rf(t), None, 1.); VIS['rain_in'] = [(21.8, 24.7)]; VIS['rain_out'] = [(21.8, 25.9)]
for n, f in AN.items():
    R_ = [f(t) for t in TT]; o = O[n]; ch = {'location': [tuple(r[0]) for r in R_]}
    if R_[0][1] is not None: o.rotation_mode = 'QUATERNION'; ch['rotation_quaternion'] = cont([r[1] for r in R_])
    ch['scale'] = [(r[2],)*3 for r in R_]; bake(o, ch)
for n, f in ROPE.items(): R_ = [f(t) for t in TT]; o = O[n]; o.rotation_mode = 'QUATERNION'; bake(o, {'location': [tuple(r[0]) for r in R_], 'rotation_quaternion': cont([r[1] for r in R_]), 'scale': [(1, 1, r[2]) for r in R_]})
rad = lambda t: .10+.13*(1-ss_(23.95, 25.55, t)); o = O['roll']; o.rotation_mode = 'QUATERNION'; bake(o, {'location': [(fr(t) if t >= 23.8 else 4.5, 0, 14.13+rad(t)) for t in TT], 'scale': [(rad(t), 1, rad(t)) for t in TT], 'rotation_quaternion': [tuple(Quaternion((0, 1, 0), (fr(t) if t > 23.8 else 0)/.16)) for t in TT]}); nt = M['flexmat'].node_tree; bake(nt, {'nodes["FRONT"].outputs[0].default_value': np.array([fr(t) for t in TT])})
# ------------------------------------------------------------------ light
N = np.array([Nt(t) for t in TT]); D = np.array([over(t) for t in TT]); W = sc.world.node_tree; nd = {n.name: n for n in W.nodes}; sock = lambda node, i: f'nodes["{node.name}"].inputs[{i}].default_value'; A1 = lambda f: np.array([f(t) for t in TT], float); bg = next(n for n in W.nodes if n.type == 'BACKGROUND'); wb = lambda a, b: A1(lambda t: a <= t < b)
bake(W, {sock(nd['NIGHT'], 0): N, sock(nd['CLOUD'], 0): D, sock(bg, 1): 1.0*(1-.15*D)}); bake(sun, {'energy': 4.4*(1-N)**1.6*(1-.93*D)}); bake(O['moon'].data, {'energy': .75*N})
def sunrot(t):
    az = 0.
    if 12.3 < t < 14.1: az = -50*(1-ss_(12.5, 14.1, t))
    if 19.3 <= t < 21.8: az = -45+90*(t-19.3)/2.5
    return tuple((Quaternion((0, 0, 1), math.radians(az))@Vector(world.SUN).to_track_quat('Z', 'Y')))
sunob.rotation_mode = 'QUATERNION'; bake(sunob, {'rotation_quaternion': cont([sunrot(t) for t in TT])})
fl_ = np.clip(N*1.6-.3, 0, 1)*A1(lambda t: .55 if 39.2 <= t < 99 else 1.)
for i in range(4): bake(O[f'flood{i}'].data, {'energy': 330*fl_})
lamp = wb(39.2, 43.2)+wb(50., 99); tv_ = wb(33, 35.6)+wb(39.2, 43.2)+wb(50, 99); O['bulb'].location = (.45, 0, 12.45); bake(O['bulb'].data, {'energy': 190*lamp}); O['tvglow'].location = (-1.1, -.35, 10.0); O['tvglow'].rotation_euler = (Vector((.8, -.8, 10.0))-Vector((-1.1, -.35, 10.0))).to_track_quat('-Z', 'Y').to_euler(); bake(O['tvglow'].data, {'energy': 24*tv_*(.1+.9*N)}); O['fill'].location = (2.9, -.1, 12.4); O['fill'].rotation_euler = (Vector((2.9, -1.3, 10.2))-Vector((2.9, -.1, 12.4))).to_track_quat('-Z', 'Y').to_euler(); bake(O['fill'].data, {'energy': 70*lamp}); [setattr(O[f'fairyl{i}'].data, 'energy', 0) or setattr(O[f'fairyl{i}'], 'hide_render', True) for i in range(3)]
# one travelling soft light per shot: what a gaffer would bring
KEY = dict(ride=((4.5, -17.5, 5), (1, -12.6, 1.2), 420, (1., .80, .55)), off=((3.8, -7.6, 4.8), (1.2, -11.8, 1.2), 300, (1., .80, .55)), face=((.2, -8.3, 4.2), (1.15, -11.6, 1.5), 280, (1., .88, .70)), pov=((0, -8, 4), (0, -12, 1), 0, (1, 1, 1)), climb=((8.0, -2.5, 11.0), (5.6, 0, 7.0), 420, (1., .84, .62)), sleep=((.5, -5.5, 12.5), (.3, -2.2, 8.8), 60, (1., .88, .70)), wake=((2.5, -6.5, 12.5), (.5, -2.3, 9.3), 120, (1., .93, .84)), peek=((1.2, 0, 12.3), (4.9, 0, 10.4), 130, (1., .93, .84)), haul=((9.5, -3.5, 12.5), (5, .3, 10), 110, (1., .95, .88)), floor=((6.3, 0, 14.5), (1, 0, 9), 160, (1., .95, .88)), rain=((5.6, -.8, 12.6), (2.3, 0, 10), 110, (.80, .90, 1.)), roof=((4.8, 0, 10.2), (0, 0, 13.6), 260, (1., .93, .84)), kaka=((3.6, 2.6, 3.8), (6.5, .5, 1.2), 110, (1., .95, .88)), chai=((8.5, -2.8, 12.4), (4.8, .3, 10.4), 120, (1., .95, .88)), home=((.0, 9., 14.0), (0, 0, 10.5), 1500, (1., .95, .88)), cut=((3.5, -6.0, 13), (2.3, -1.5, 10.5), 160, (1., .95, .88)), tv=((0, 7, 14), (0, 0, 10), 150, (1., .72, .44)), glow=((2.3, -.2, 11.6), (2.3, -1.3, 10.6), 30, (1., .66, .34)), paste=((0, -6.5, 13), (1, -2, 10), 170, (1., .95, .88)), meet=((4.2, -5.5, 12.6), (2.6, -1.9, 10.3), 130, (1., .95, .88)), offer=((.5, -5.5, 12.6), (2.5, -1.9, 10.3), 130, (1., .95, .88)), two=((2.9, -6, 12.8), (2.9, -1.5, 10.6), 110, (1., .80, .62)), end=((2.9, -5.5, 12.), (2.9, -1.5, 10.6), 50, (1., .84, .62)))
l = bpy.data.lights.new('key', 'AREA'); l.size = 2.2; ko = bpy.data.objects.new('key', l); sc.collection.objects.link(ko); ko.rotation_mode = 'QUATERNION'; sh_ = [next(k_ for k_ in reversed(K_) if C[k_] <= t+1e-4) for t in TT]; bake(ko, {'location': [KEY[s][0] for s in sh_], 'rotation_quaternion': [tuple((Vector(KEY[s][1])-Vector(KEY[s][0])).to_track_quat('-Z', 'Y')) for s in sh_]}); bake(l, {'energy': [KEY[s][2] for s in sh_], 'color': [KEY[s][3] for s in sh_]})
for s_, a, b in mats.NIGHTLY: nt = s_.id_data; bake(nt, {f'nodes["{s_.node.name}"].inputs[1].default_value': a+(b-a)*N})
def emit(mat, v): nt = M[mat].node_tree; n = next(x for x in nt.nodes if x.type == 'EMISSION'); bake(nt, {f'nodes["{n.name}"].inputs[1].default_value': v})
emit('floodface', .25+14*fl_); emit('lampbulb', .15+22*lamp); emit('tvscreen', .02+1.35*np.minimum(1, tv_)*(1+.15*N)); [emit(m_, .95-.6*N) for m_ in ('rainin', 'rainout')]
hz = mesh.haze_group(); hd, hn, hr = np.array([.50, .67, .89]), np.array([.012, .022, .05]), np.array([.50, .56, .62]); col = hd[None]*(1-D[:, None])+hr[None]*D[:, None]; col = col*(1-N[:, None])+hn[None]*N[:, None]; bake(hz, {'nodes["COL"].inputs[0].default_value': np.concatenate([col, np.ones((len(col), 1))], 1), 'nodes["DIST"].inputs[1].default_value': -(1000-640*D)})
# warm paper-blind glow behind the two windows for the wide night shots, and the neighbours lighting up
from world import quad
mats.em('blind', (1., .42, .09), 0.); emit('blind', 1.5*(wb(41.3, 43.2)+wb(52.4, 99)))
for i, (x, z) in enumerate(WINS): q_ = quad(f'blind{i}', (x, -.80, z), (1, 0, 0), (0, 0, 1), 1.10, 1.7, M['blind']); bake_vis(q_, [(41.3, 43.2), (52.4, 99)] if i == 0 else [(52.4, 99)])
for i, (g, fr_o, em_, mt) in enumerate(O['glow']):
    t1 = 55.1+.42*i; e = A1(lambda t: 0 if t < t1 else 3.4*(1+.35*math.exp(-(t-t1)*6))); nt = M[f'nbw{i}'].node_tree; n = next(x for x in nt.nodes if x.type == 'EMISSION'); bake(nt, {f'nodes["{n.name}"].inputs[1].default_value': e}); bake_vis(g, [(t1, 99)]); bake_vis(fr_o, [(t1, 99)])
    b_ = next((x for x in mt.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
    if b_: bake(mt.node_tree, {f'nodes["{b_.name}"].inputs["Emission Strength"].default_value': .02+.55*N})
# ------------------------------------------------------------------ camera
sm = lambda a, s=3: gaussian_filter1d(a, s, axis=0, mode='nearest'); rng = np.random.default_rng(3); hn_ = np.stack([sm(rng.normal(0, 1, len(TT)), 12) for _ in range(4)], 1); hn_ /= hn_.std(0); c = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', c); sc.collection.objects.link(cam); sc.camera = cam; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.clip_end = 3000; c.clip_start = .05; cam.rotation_mode = 'QUATERNION'; P_, Q_, L_ = [], [], []
for k_ in K_:
    fov, ks = CAM[k_]; idx = [i for i, s in enumerate(sh_) if s == k_]; t = TT[idx]; kt = [q_[0] for q_ in ks]; e = [PchipInterpolator(kt, [q_[j] for q_ in ks])(np.clip(t, kt[0], kt[-1])) for j in (1, 2)]; e = [sm(a) for a in e] if len(ks) > 2 else e
    for n_, i in enumerate(idx): p, g = Vector(e[0][n_]), Vector(e[1][n_]); d = (g-p).length; a = {'ride': 2.2, 'off': 2.2, 'pov': 9, 'climb': 2.2, 'face': 2}.get(k_, 1.); g += Vector((hn_[i, 3]*.5, hn_[i, 0], hn_[i, 1]))*.0017*d*a; ro = .14*hn_[i, 2]*a+(7*math.sin(TT[i]*3.1) if k_ == 'pov' else 0); P_.append(tuple(p)); Q_.append((g-p).to_track_quat('-Z', 'Y')@Quaternion((0, 0, 1), math.radians(ro))); L_.append(12/math.tan(math.radians(fov)/2))
bake(cam, {'location': P_, 'rotation_quaternion': cont(Q_)}); bake(c, {'lens': L_})
# ------------------------------------------------------------------ highway traffic
tr = world.Traffic(); R = random.Random(21); EV = [('bus', 1, 0, 14, 41.9, 3), ('truck', -1, 0, 14, 42.5, 2), ('truck', 1, 0, 15, 15.2, 2), ('bus', 1, 1, 14, 54.6, -6), ('truck', 1, 0, 14, 56.2, -12)]
for d in (1, -1):
    for ln in (0, 1):
        v_ = (13, 18)[ln]; t = -6.
        while t < 64:
            t += R.uniform(2.2, 4.6)
            if any(e[1] == d and e[2] == ln and abs(e[4]-t) < 2.6 for e in EV): continue
            EV.append((R.choice(('car', 'car2', 'car3', 'auto', 'bike', 'bike2', 'bike', 'bus', 'truck', 'auto')), d, ln, v_, t, 0.))
for (o, f), ev in zip(tr.build(EV), EV):
    X = np.array([f(t) for t in TT]); ins = np.abs(X) < 190
    if ev[1] == 1: ins &= ~(TT < 7.6)
    if not ins.any(): o.hide_render = True; continue
    bake(o, {'location': np.stack([X, np.full(len(X), o.location.y), np.full(len(X), .03)], 1)}); bake(o, {'hide_render': 1.-ins}, 'CONSTANT')
for n, iv in VIS.items(): bake_vis(O[n] if n in O else bpy.data.objects[n], iv)
# ------------------------------------------------------------------ render settings
r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.samples = 8; cy.use_adaptive_sampling = False; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_prefilter = 'FAST'; cy.denoising_quality = 'BALANCED'; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 10; cy.use_light_tree = False; cy.use_fast_gi = True; cy.fast_gi_method = 'REPLACE'; cy.ao_bounces_render = 1; sc.world.light_settings.distance = 6.; cy.sample_clamp_indirect = 4.; cy.caustics_reflective = cy.caustics_refractive = False; r.use_persistent_data = True; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .25; r.use_motion_blur = True; r.motion_blur_shutter = .40; r.motion_blur_position = 'START'
for o in sc.objects:
    if o.type == 'MESH' and (o.name.startswith(('rain', 'leaves', 'grass', 'cane')) or o.find_armature()): o.cycles.use_deform_motion = False
for n in ('rain_in', 'rain_out'): O[n].cycles.use_motion_blur = False
bpy.ops.wm.save_as_mainfile(filepath=f'{A_}/build/film.blend', compress=False); print('saved', round(time.time()-T0, 1), flush=True)
