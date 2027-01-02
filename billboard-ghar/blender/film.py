"""BILLBOARD GHAR: full 62.2 s choreography as one unbroken camera take, baked per frame into build/film.blend.
   python film.py [every_nth_frame]   (timings follow docs/REFERENCE_ANALYSIS.md)"""
import sys, os, bpy, math, random, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); A_ = os.environ['DAM_ASSETS']; T0 = time.time()
from mathutils import Vector, Matrix, Quaternion, Euler
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; FPS = 30; NF = 1866; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, NF
import mesh, mats, world, stage
from mats import M
from stage import O, FL
mats.build(); night, sun, sunob = world.build(sc); before = set(sc.objects); stage.build(sc); H_ = O['HOARD']
for o in set(sc.objects)-before-{H_}:
    if o.parent is None and not o.name.startswith('FOOT') and o.name not in ('num', 'lad'): o.parent = H_
before = set(sc.objects); stage.lights(sc); [setattr(o, 'parent', H_) for o in set(sc.objects)-before if o.name != 'moon']
stage.hay(); stage.leaves(); HAY = Vector((8.9, 4.3, 0)); O['hay'].location = HAY; stage.prize(0, (8.0, -7.2, 0), math.radians(8)); stage.prize(1, (13.6, -1.2, 0), math.radians(4)); DUST = [stage.dust('dust0'), stage.dust('dust1')]
for n in ('Veer', 'Sandeep', 'Raju'):
    with bpy.data.libraries.load(f'{A_}/build/{n}.blend') as (a, b): b.collections = [f'CHR_{n}']
    sc.collection.children.link(b.collections[0])
from perform import *
from perform import H as HS
ss_ = lambda a, b, t: ss((t-a)/(b-a))
def drop(t, t1, d=.30, h=6., b=.10):
    """falls into place at t1 with one small bounce; returns height above rest"""
    if t < t1: return h*(1-min(1, max(0, (t-(t1-d))/d))**2)
    u = (t-t1)/.22; return b*4*u*(1-u) if u < 1 else 0
def pop(t, t0, d=.28): u = min(1, max(0, (t-t0)/d)); return 0. if u <= 0 else 1+2.2*(u-1)**3+1.2*(u-1)**2
# ------------------------------------------------------------------ state of the world
def Nt(t):      # 0 day, 1 night
    if 52 <= t <= 55: return (.5-.5*math.cos(2*math.pi*(t-52)))*.42
    return ss_(31.9, 32.7, t)*(1-ss_(46.35, 47.15, t))
def over(t): return .62*ss_(19.5, 20.5, t)*(1-ss_(26.4, 27.6, t))      # rain cloud
def sway(t):
    if not 11.9 < t < 15.7: return 0.
    e = ss_(12.1, 12.7, t)*(1-ss_(14.9, 15.6, t)); return e*(1.25*math.sin(2*math.pi*(t-12.3)*.92)+.35*math.sin(2*math.pi*(t-12.3)*2.1))
# ------------------------------------------------------------------ VEER
lad = O['ladder_at']; h = Perf('Veer', 1., 1); B = 9.0; X90 = 90
def rail(z, s): p = lad(z); return (p.x+.0, s*(.30-.006*z), z)
def onrail(z, side):      # side -1 = -Y rail
    p = rail(z, side); return HS((p[0]+.075, p[1]+side*.035, p[2]-.03), (-.55, -side*.35, .55), (.25, side*1., .25), (1, .3, -.5), 66, w=1)
def rungfoot(z): p = lad(z); return Vector((p.x+.10, 0, z+.02))
R0 = [.35+.315*k for k in range(40)]; zs = [z for z in R0 if z > 7.0]      # climbing facing -X: own left is -Y
for i, z in enumerate(zs[:6]):
    S = 'L' if i % 2 else 'R'; t1 = -.16+.2*i; sg = -1 if S == 'L' else 1; p = rungfoot(z); p.y = sg*.11
    if z < 8.95: h.plant(S, t1-.22, t1, p, -90, 12, .10)
h.k('loc', (-.3, (lad(7.1).x+.40, 0, 7.15)), (.72, (lad(8.7).x+.38, 0, 8.62)), (1.0, (5.42, 0, 8.98)), (1.35, (4.72, 0, B)), (3.55, (4.72, 0, B))); h.k('rz', (-.3, -90), (3.55, -90))
h.plant('R', .76, 1.02, (5.02, .05, B), -90, 0, .24); h.plant('L', .98, 1.24, (4.62, -.05, B), -90, 0, .30); h.plant('R', 1.3, 1.5, (4.80, .07, B), -85, 0, .05)
for i in range(5):
    S = 'L' if i % 2 else 'R'; sg = -1 if S == 'L' else 1; h.k('H'+S, (-.3+.2*i, onrail(8.35+.3*i+(0 if i else -.1), sg)), (-.16+.2*i, onrail(min(9.95, 8.95+.3*i), sg)))
h.hands(.86, onrail(9.9, -1), onrail(9.9, 1)); h.hands(1.12, onrail(9.95, -1), onrail(9.95, 1)); h.hands(1.5, HALF); h.hands(2.2, OUT); h.hands(3.5, HALF)
h.k('lean', (-.3, 10), (.9, 12), (1.5, 4), (3.6, 3)); h.k('look', (-.3, (4.5, 0, 10.5)), (.9, (3, 0, 9.2)), (1.5, (3, 0, 9.5)), (2.0, (0, -30, 9)), (3.1, (0, -30, 9)), (3.6, (2.6, 0, 9))); h.k('ex', (0, {'neutral': 1}), (1.6, {'smile': .6}), (3.4, {'smile': .7}), (4.2, {'nervous': .8}), (8.2, {'nervous': .8}), (8.5, {'shock': .7}), (9.3, {'wonder': .8}), (10.5, {'smile': .9}), (11.5, {'joy': .9}), (12.2, {'nervous': .7}), (13., {'shock': .7}), (15.2, {'nervous': .9}), (15.7, {'smile': .9}))
# the beam: arms out, one foot in front of the other
h.walk(3.7, 8.15, [(4.72, 0, B), (2.55, 0, B)], 8, rz0=-90, rz1=-90, w=.035, lift=.09)
tip = lambda d: HS((.66, -.05, 1.33+d), (1, -.05, .25*d), (0, .1, 1), (.1, .8, -.7), 8)
for i, t in enumerate(np.arange(4.1, 8.2, .42)): d = .17*math.sin(i*2.1)+.06*math.sin(i*5); h.hands(t, tip(d), tip(-d)); h.k('side', (t, -d*26))
h.k('wob', (3.6, 0), (4.4, .45), (8.1, .5), (8.5, 0), (9.0, .8), (10.3, .3), (10.7, 0), (12.3, 0), (12.8, 1.3), (14.9, 1.3), (15.5, 0)); h.k('lean', (4., 5), (8.1, 6), (8.38, 22), (8.6, 5), (8.82, 24), (9.3, 8), (10.5, 3)); h.k('look', (4.3, (1.5, 0, 8.6)), (6.0, (0, 0, 8.0)), (8.1, (.5, 0, 8.6)), (8.6, (9, -2, 10)), (9.0, (9, 0, 10.4)), (9.6, (4.2, .5, 9.05)), (10.4, (4.5, -.5, 9.05)), (10.9, (9, 0, 11)), (11.6, (9, -.5, 11)), (12.2, (6, -3, 12)))
# planks arrive: he hops off the beam, spins and lands on a floor
h.k('loc', (8.36, (2.55, 0, B)), (8.44, (2.55, 0, B+.06)), (8.50, (2.56, 0, B+.22)), (8.57, (2.58, 0, B+.34)), (8.64, (2.60, 0, B+.36)), (8.72, (2.62, 0, B+.27)), (8.80, (2.64, 0, FL)), (10.9, (2.64, 0, FL))); h.k('rz', (8.36, -90), (8.46, -60), (8.72, 75), (8.80, 90), (12, 90))
for S, y in (('L', .17), ('R', -.17)): s_ = -1 if S == 'L' else 1; h.plant(S, 8.36, 8.44, (2.55+(.1 if S == 'L' else -.14), s_*.05, B), -90, 30, 0); h.plant(S, 8.45, 8.79, (2.66+(.10 if S == 'R' else -.06), y, FL), 90+(12 if S == 'L' else -12), 0, .36)
h.k('hip', (8.2, (0, 0, 0)), (8.38, (0, .04, -.20)), (8.52, (0, 0, 0)), (8.78, (0, 0, 0)), (8.90, (0, .05, -.26)), (9.25, (0, .02, -.06)), (9.6, (0, .02, -.10)), (10.1, (0, 0, -.03)), (10.6, (0, 0, -.02)))
h.hands(8.34, HALF); h.hands(8.58, UP); h.hands(8.9, tip(.1), tip(-.1)); h.hands(9.25, tip(-.12), tip(.2)); h.hands(9.6, tip(.16), tip(-.1)); h.hands(10.0, tip(-.1), tip(.08)); h.hands(10.5, HALF); h.hands(10.85, UP); h.hands(11.05, HS((.44, -.08, 1.72), (.4, -.1, 1), (.1, 1, 0), (1, .3, -.1), 6)); h.hands(11.25, UP); h.hands(11.5, UP); h.hands(11.9, REST)
h.stance(9.35, (2.68, 0, FL), 90, .13, .16); h.k('hip', (10.8, (0, 0, -.07)), (10.95, (0, 0, .0)), (11.1, (0, 0, -.06)), (11.25, (0, 0, 0)))
# wind: the floor leans, he staggers against it
h.k('loc', (12.55, (2.64, 0, FL)), (12.9, (2.66, -.30, FL)), (13.4, (2.6, .22, FL)), (13.95, (2.56, -.30, FL)), (14.5, (2.52, .15, FL)), (15.0, (2.5, -.12, FL)), (15.4, (2.5, 0, FL)), (15.5, (2.5, 0, FL)))
for t, y in ((12.6, -.30), (13.1, .22), (13.65, -.30), (14.2, .15), (14.75, -.12)): h.stance(t, (2.58, y, FL), 90, .24, .17, yaw=20, order='LR' if y > 0 else 'RL')
fl = lambda a, b: (HS((.60, -.15, 1.33+a), (1, -.3, a*2), (0, .2, 1), (.1, .8, -.7), 10), HS((.60, -.15, 1.33+b), (1, -.3, b*2), (0, .2, 1), (.1, .8, -.7), 10))
for i, t in enumerate(np.arange(12.5, 15.2, .27)): d = .24*math.sin(i*1.9); h.hands(t, *fl(d, -d+.05))
h.k('hip', (12.4, (0, 0, -.02)), (12.9, (0, .05, -.17)), (13.5, (0, .05, -.12)), (14.0, (0, .05, -.19)), (14.6, (0, .05, -.15)), (15.1, (0, .05, -.10)), (15.5, (0, 0, -.02))); h.k('look', (12.8, (4, -2, 10.4)), (13.5, (4, 2, 10.4)), (14.2, (7, 0, 9.6)), (15.0, (8, .5, 10.3)), (15.6, (7, 0, 11.5)), (16.2, (4, 0, 13.5)), (16.8, (4, 0, 12.8)), (17.3, (3.7, -.2, 12.8)), (18.5, (3.7, -.2, 12.8)), (18.75, (7, 0, 10.6)), (19.0, (5, 0, 12.5)), (19.3, (2.9, 0, 15)), (20.0, (3.4, 0, 15)), (20.35, (6, 0, 11)), (21.2, (6, 0, 10.3)), (21.5, (3.0, 0, 13)), (23.3, (3.0, 0, 13.4)))
# braces drop in while he calls them down, then he tests one
h.walk(15.5, 16.05, [(2.5, 0, FL), (3.0, 0, FL)], 2, rz0=90, rz1=90, w=.12); wv = lambda d: HS((.40, -.16, 1.70+d), (.25, -.25-d, 1), (.1, 1, 0), (1, .3, -.1), 10)
for i, t in enumerate((15.75, 16.0, 16.25, 16.5, 16.75, 17.0)): h.hands(t, wv(.05*(-1)**i), wv(.05*(-1)**i))
h.k('ex', (17.0, {'joy': .7}), (17.6, {'knowing': .9}), (18.6, {'smile': .9}), (19.2, {'neutral': 1}), (19.9, {'neutral': 1}), (20.2, {'shock': .7}), (20.7, {'nervous': 1.}), (21.5, {'nervous': .9}), (22.2, {'stern': .5}), (23.2, {'smile': .9}), (24.9, {'smile': .6}), (25.5, {'joy': 1.}), (26.6, {'joy': 1.}), (27.2, {'soft': 1}), (28.0, {'suspicious': .6}), (28.6, {'stern': .7}), (29.6, {'knowing': 1}), (29.95, {'joy': .8}), (30.6, {'smile': .6}), (31.0, {'stern': .5}), (31.7, {'smile': 1}), (32.1, {'neutral': 1}), (32.5, {'nervous': 1}))
h.walk(17.02, 17.55, [(3.0, 0, FL), (3.02, -.12, FL)], 2, rz0=90, rz1=84, w=.10); bk = lambda d: HS((.30, -.22, 1.80+d), (.15, -.2, 1), (.1, 1, 0), (1, .3, -.1), 14)
h.hands(17.1, REST); h.hands(17.75, HIPS, bk(.0)); [h.k('HR', (t, bk(d))) for t, d in ((17.9, .0), (18.02, -.09), (18.12, .01), (18.24, -.08), (18.34, .01), (18.46, -.05), (18.56, 0))]; h.hands(18.5, HIPS, bk(0)); h.hands(18.9, REST)
h.walk(18.7, 19.5, [(3.02, -.12, FL), (2.3, -.02, FL)], 3, rz0=84, rz1=90, w=.10); h.hands(19.5, REST); h.hands(20.0, REST); h.hands(20.25, PALM); h.hands(20.5, PALM); h.hands(20.75, HEAD); h.hands(21.35, HEAD); h.hands(21.62, PUSH); h.k('hip', (19.5, (0, 0, 0)), (20.5, (0, 0, -.02)), (20.8, (0, .04, -.14)), (21.3, (0, .04, -.14)), (21.6, (0, .03, -.15)), (22.3, (0, 0, .0)), (23.4, (0, 0, 0))); h.k('lean', (18.8, 2), (19.2, -8), (20.0, -8), (20.6, 8), (21.3, 9), (21.6, -4), (22.3, -7), (23.3, -7), (23.7, 3))
pu = lambda d, x=0: HS((.27+x, -.13, 1.74+d), (.3, .3, .8), (0, -.95, .3), (1, -.1, 0), 20)
h.hands(21.85, pu(-.06)); h.hands(22.35, pu(.12)); h.hands(22.65, pu(.02, .06)); h.hands(22.9, pu(.12, .08)); h.hands(23.35, pu(.10, .05)); h.hands(23.62, HALF); h.k('wob', (20.6, 0), (20.9, .4), (21.4, .3), (22, .1), (23.5, 0))
# barrel lands; he runs over, opens the tap and has a shower
h.walk(23.62, 24.92, [(2.3, 0, FL), (-.86, .10, FL)], 6, rz0=90, rz1=-90, w=.07, lift=.10, turn=.20); h.hands(23.9, REST); h.hands(24.7, REST); h.k('look', (23.75, (-1.9, 0, 11.6)), (25.0, (-1.3, 0, 11.1)))
tp = HS((-1.16, -.12, 10.89), (-.35, .1, .95), (1, -.1, .2), (.4, .2, -1), 30, w=1); h.hands(24.98, tp, REST); h.hands(25.12, tp, REST); h.hands(25.35, HALF, HALF); h.walk(25.08, 25.42, [(-.86, .10, FL), (-1.22, 0, FL)], 2, rz0=-90, rz1=90, w=.11, turn=.9)
rub = lambda d: HS((.18+d, -.06+d*.6, 1.60+abs(d)*.4), (-.75, .2, .45), (.3, -.1, 1), (1, .1, .15), 26)
for i, t in enumerate(np.arange(25.55, 26.55, .11)): d = .05*(-1)**i; h.hands(t, rub(d), rub(-d))
h.k('shut', (25.3, 0), (25.45, 1), (26.45, 1), (26.6, 0)); h.k('look', (25.4, (3, 0, 11.4)), (26.4, (3, 0, 11.3)), (26.7, (5, 0, 10.4)), (28.0, (5.6, 0, 9.0)), (28.3, (6.4, 0, 5))); h.hands(26.75, REST)
# he notices the ladder man, kneels at the edge and saws
h.walk(26.66, 28.16, [(-1.22, 0, FL), (3.0, -.15, FL), (4.42, -.60, FL)], 7, rz0=90, rz1=90, w=.08, lift=.10); h.hands(28.0, REST); h.k('lean', (28.05, 6), (28.42, 44), (29.72, 44), (30.0, 16), (30.5, 14), (30.95, 30), (31.5, 24), (31.75, 0), (32.2, 3)); h.k('hip', (28.0, (0, 0, 0)), (28.42, (0, .16, -.50)), (29.72, (0, .16, -.50)), (30.05, (0, .03, -.05)), (30.75, (0, .03, -.05)), (31.0, (0, .14, -.20)), (31.5, (0, .10, -.14)), (31.75, (0, 0, 0))); h.k('knee', (28, .12), (28.4, .55), (29.7, .55), (30, .12))
h.stance(28.12, (4.62, -.56, FL), 90, .16, .15, stag=.13, yaw=22); SAW = lambda t: .10*math.sin(2*math.pi*3.1*(t-28.45))*ss_(28.42, 28.55, t)*(1-ss_(29.66, 29.74, t))
sawh = lambda t: HS((5.24, -.70+SAW(t), 9.15), (.75, .45, -.15), (.35, -.6, .75), (.1, .6, 1), 70, w=1); hold = HS((5.38, -.30, 9.62), (.7, .25, .2), (.1, -.8, .5), (.7, .3, .3), 66, w=1)
h.hands(28.38, hold, sawh); h.hands(29.74, hold, sawh); h.hands(29.95, HALF, HALF); h.k('look', (28.45, (5.55, -.1, 9.0)), (29.7, (5.55, -.1, 9.0)), (30.0, (8.0, 2.5, 2)), (30.5, (8.0, 2.5, 1)), (30.9, (5.5, 0, 8)), (31.5, (5.5, 0, 9)), (31.75, (9, 0, 11.5)), (32.2, (9, 0, 11)))
h.walk(29.85, 30.25, [(4.62, -.56, FL), (4.74, 0, FL)], 2, rz0=90, rz1=90, w=.14); th = HS((.20, -.50, 1.0), (0, -1, -.2), (0, 0, 1), (.7, .4, -.6), 20); h.hands(30.2, HS((.2, -.25, 1.15), (0, -1, .3), (0, 0, 1), (.7, .6, -.6), 50)); h.hands(30.36, th); h.hands(30.6, HALF)
def pull(side, a): return lambda t: HS((5.40, side*.20, 9.30+.34*(.5+.5*math.cos(2*math.pi*(t-30.95)*2.4+a))), (.8, 0, -.45), (.2, 0, 1), (-.2, side*.8, -.3), 62, w=1)
h.hands(30.9, pull(1, 0), pull(-1, math.pi)); h.hands(31.55, pull(1, 0), pull(-1, math.pi)); h.hands(31.85, HIPS); h.hands(32.15, HIPS)
# dark
h.walk(32.1, 32.6, [(4.74, 0, FL), (4.55, 0, FL)], 2, rz0=90, rz1=70, w=.12); h.walk(32.6, 33.5, [(4.55, 0, FL), (4.35, -.45, FL)], 3, rz0=70, rz1=20, w=.11); gr = lambda a, b: (HS((.22+a, -.50, 1.24+b), (.1*a, -1, .22), (0, .2, 1), (.6, .4, -1), 6), HS((.22-a, -.50, 1.24-b), (.1*a, -1, .22), (0, .2, 1), (.6, .4, -1), 6))
for i, t in enumerate(np.arange(32.45, 33.9, .3)): h.hands(t, *gr(.10*math.sin(i*2.2), .07*math.cos(i*1.7)))
h.k('look', (32.6, (8, 1, 10.6)), (33.0, (6, -3, 10.4)), (33.5, (4, -4, 10.4)))
# plugs the house into the hoarding's own lights
h.k('loc', (34.3, (4.35, -.45, FL)), (34.31, (3.62, -1.0, FL)), (36.3, (3.62, -1.0, FL))); h.k('rz', (34.3, 20), (34.31, 0), (36.3, 0)); h.stance(34.31, (3.62, -1.0, FL), 0, .14, .02, stag=.10, yaw=20, lift=0); h.k('hip', (34.3, (0, 0, 0)), (34.32, (0, .14, -.46)), (36.05, (0, .14, -.46)), (36.35, (0, 0, 0))); h.k('lean', (34.3, 3), (34.32, 26), (36.05, 26), (36.35, 2)); h.k('knee', (34.3, .12), (34.32, .6), (36.0, .6), (36.3, .12))
pg = HS((3.66, -1.385, 9.56), (.1, -1, -.05), (.9, 0, .5), (.8, .3, -.4), 52, w=1); pb = HS((3.72, -1.22, 9.50), (.1, -1, 0), (.9, 0, .5), (.8, .3, -.4), 52, w=1); pl2 = HS((3.50, -1.36, 9.72), (0, -1, .5), (-.5, 0, .8), (.8, .3, -.5), 16, w=1)
h.hands(34.32, pb, pl2); h.hands(35.75, pb, pl2); h.hands(35.88, pg, pl2); h.hands(36.05, pg, pl2); h.hands(36.4, REST); h.k('look', (34.32, (3.64, -1.55, 9.55)), (36.0, (3.64, -1.55, 9.55)), (36.35, (5, 2, 10.8)), (36.8, (7, 0, 10.8))); h.k('ex', (35.8, {'stern': .5}), (36.2, {'joy': .9}), (39., {'smile': .8}), (39.3, {'stern': .5}), (40.3, {'stern': .5}), (40.8, {'joy': 1}), (43, {'joy': 1}), (45, {'smile': 1}), (45.7, {'joy': .9}), (46.6, {'smile': .8}))
# lamp, fan, television
h.walk(36.3, 37.15, [(3.62, -1.0, FL), (2.4, -.1, FL), (1.24, .02, FL)], 4, rz0=0, rz1=-90, w=.09, turn=.3); h.hands(36.9, REST); lp = HS((1.06, .02, 10.94), (-.4, .0, .95), (1, 0, .3), (.3, .5, -1), 34, w=1); lp2 = HS((1.08, .03, 10.86), (-.4, .0, .95), (1, 0, .3), (.3, .5, -1), 40, w=1)
h.hands(37.28, REST, lp); h.hands(37.38, REST, lp2); h.hands(37.5, REST, lp); h.hands(37.72, HALF, HALF); h.hands(38.0, PALM, HALF); h.hands(38.3, UP, REST); h.k('look', (37.1, (.9, 0, 11.2)), (37.6, (.9, 0, 11.2)), (37.9, (1.3, 1.2, 9.5)), (38.35, (.25, 1.1, 10)), (38.7, (2, -1.5, 10.5)))
h.k('hip', (36.5, (0, 0, 0)), (38.3, (0, 0, 0)))
# the window: on a little teak stool, saw round the pupil, push it out, wave
ST = FL+.25; h.walk(38.25, 38.88, [(1.24, .02, FL), (1.7, -.55, FL), (2.22, -.62, FL)], 3, rz0=-90, rz1=0, w=.10); h.k('loc', (38.95, (2.3, -.66, FL+.02)), (39.14, (2.40, -1.10, ST))); h.k('rz', (39.14, 0), (43.9, 0)); h.plant('L', 38.86, 39.02, (2.50, -1.06, ST), 8, 0, .20); h.plant('R', 39.0, 39.18, (2.24, -1.10, ST), -8, 0, .20); C0 = Vector(stage.WIN); WR = stage.WR
def cutang(t): return math.pi/2+.0-2*math.pi*ss_(39.15, 40.48, t)*.999
def jig(t): a = cutang(t); return Vector((C0[0]+WR*math.cos(a), -1.6, C0[1]+WR*math.sin(a)))
def jh(t): p = jig(t); q = Vector((C0[0]-.02, -1.35, 10.72)); p = p.lerp(q, .0); return HS((p.x*.86+2.2*.14, -1.31, min(11.33, p.z)-.03), (.15, -1, .05), (-.3, .1, 1), (.9, .4, -.5), 58, w=1)
hl = lambda t: HS((2.62, -1.42, 10.40), (.1, -.5, .8), (.3, 1, .2), (.9, .6, -.5), 6, w=1); h.hands(38.9, REST, REST); h.hands(39.16, hl, jh); h.hands(40.48, hl, jh); ps = lambda y: (HS((2.46, -1.38+y, 10.74), (0, -.5, .9), (0, 1, .3), (.9, .5, -.6), 4, w=1), HS((2.12, -1.38+y, 10.74), (0, -.5, .9), (0, 1, .3), (.9, .5, -.6), 4, w=1))
h.hands(40.56, *ps(0)); h.hands(40.78, *ps(-.22)); h.hands(41.05, *ps(0)); wa = lambda d: HS((1.98+d, -1.42, 10.92), (d*3, -.25, 1), (0, 1, -.2), (.9, .3, -.6), 6, w=1); ll = HS((2.64, -1.45, 10.27), (-.5, -.7, -.3), (0, -.3, 1), (.9, .5, -.3), 30, w=1)
for i, t in enumerate(np.arange(41.25, 43.6, .17)): h.hands(t, ll, wa(.07*(-1)**i))
h.hands(43.9, REST, REST); h.k('look', (39.0, (2.3, -1.6, 11.3)), (40.5, (2.3, -1.6, 10.8)), (41.1, (3, -8, 10.9)), (42, (2.4, -8, 10.8)), (43.5, (1, -20, 10.5)))
h.k('lean', (38.9, 2), (39.3, 4), (40.5, 4), (40.75, 12), (41.1, 7), (43.6, 7), (43.95, 2))
# feet up in front of the cricket
SX = .42; h.k('loc', (44.05, (2.40, -1.10, ST)), (44.06, (SX, -1.0, FL)), (46.95, (SX, -1.0, FL))); h.k('rz', (44.05, 0), (44.06, 180), (46.95, 180)); h.k('hip', (44.05, (0, 0, 0)), (44.06, (0, 0, -.42)), (46.95, (0, 0, -.42))); h.k('pel', (44.05, (0, 0, 0)), (44.06, (-22, 0, 0)), (46.95, (-22, 0, 0)), (46.96, (0, 0, 0)))
h.k('lean', (44.05, 2), (44.06, -3), (45.4, -2), (45.55, 3), (45.8, -3), (46.95, -3)); h.plant('L', 44.05, 44.06, (SX-.06, -.13, FL+.0), 186, -28, 0); h.plant('R', 44.05, 44.06, (SX+.10, -.17, FL+.07), 172, -30, 0); ar = HS((.56, .12, 1.12), (.9, .1, -.25), (.1, .2, 1), (.3, .8, -.6), 20); tum = HS((.02, -.25, .98), (-.9, -.1, -.1), (.1, -1, .3), (1, .2, -.5), 22); h.hands(44.06, ar, tum); h.hands(45.3, ar, tum); h.hands(45.55, ar, HS((.30, -.32, 1.45), (.1, -.3, 1), (.2, 1, 0), (1, .3, -.5), 10)); h.hands(45.95, ar, HS((.33, -.30, 1.48), (.1, -.3, 1), (.2, 1, 0), (1, .3, -.5), 10)); h.hands(46.4, ar, tum); h.hands(46.95, ar, tum); h.k('look', (44.05, (1, -20, 10.5)), (44.06, (.25, 1.0, 9.95)), (46.95, (.25, 1.0, 9.95)))
# day again: two stubborn men on the edge
def seated(p, x, y, t0, flip):
    p.k('loc', (t0, (x, y, FL))); p.k('rz', (t0, 90)); p.k('hip', (t0, (0, 0, -p.hipz+.115/p.sc+.0))); p.k('free', (t0, 1)); p.k('pel', (t0, (-8, 0, 0))); z = -.37 if p.sc == 1 else -.40
    for S in 'LR': sg = 1 if S == 'L' else -1; p.plant(S, t0-.01, t0, (x+.56, y+sg*.10, FL+z), 90+sg*8, 24+4*sg, 0)
    k = 0
    for t in np.arange(t0+.3, 62.4, .55):
        for S in 'LR': sg = 1 if S == 'L' else -1; k += 1; p.plant(S, t, t+.5, (x+.56+.05*math.sin(k*1.7), y+sg*.10, FL+z+.02*math.sin(k)), 90+sg*8, 24+8*math.sin(k*2.3), 0)
h.k('free', (46.95, 0)); seated(h, 4.74, -.60, 46.97, 1); g = Perf('Sandeep', .945, 2); seated(g, 4.74, .62, 46.97, 0); g.k('free', (46, 1)); h.k('lean', (46.97, 10), (51, 8), (54, 9), (56.2, 6), (56.5, -4), (58, 0)); g.k('lean', (46.97, 9), (51, 7), (54, 9), (56.2, 6), (56.5, -4), (58, 0))
edge = HS((.30, -.16, .99), (.1, -.8, -.5), (.4, -.1, 1), (.9, .7, -.1), 30)
for p, o_ in ((h, -1), (g, 1)):
    p.hands(46.97, edge); p.hands(50.6, edge); p.hands(51.1, FOLD_L, FOLD_R); p.hands(56.15, FOLD_L, FOLD_R); p.hands(56.42, UP)
    for i, t in enumerate(np.arange(56.6, 58.4, .2)): d = .07*(-1)**i; q = HS((.40, -.12, 1.72+d), (.3, -.1+d, 1), (.1, 1, 0), (1, .3, -.1), 10); p.hands(t, q)
    p.hands(58.45, UP); grip_ = HS((.36, -.10, .96), (.3, -.5, -.8), (.3, -.1, 1), (.9, .7, -.1), 62); p.hands(58.62, grip_); p.hands(60.45, grip_); p.hands(60.8, UP)      # the hoarding starts to grow
    for i, t in enumerate(np.arange(60.95, 62.3, .2)): d = .07*(-1)**i; p.hands(t, HS((.40, -.12, 1.72+d), (.3, -.1+d, 1), (.1, 1, 0), (1, .3, -.1), 10))
    fr, me = (12, o_*-1.5, 10), (4.9, .62*-o_, 10.3)
    p.k('look', (46.97, (20, -12, 8)), (49.6, (14, -5, 7)), (50.1, (14, -5, 2)), (50.9, (12, 0, 10))); p.k('look', (51.6, fr), (52.3, me if o_ < 0 else fr), (53.0, fr if o_ < 0 else me), (53.6, me), (54.1, fr), (54.7, me), (55.6, fr), (56.3, (16, 2, 7)), (56.8, (15, 1, 2)), (57.5, (22, -12, 8)), (58.35, (22, -12, 8)), (58.55, (7.5, 0, 1)), (59.1, me), (59.35, (7.5, 0, 1)), (60.0, (7.5, -1, 1)), (60.6, me), (61.1, (22, -12, 5)))
h.k('ex', (46.97, {'smile': .7}), (49.8, {'wonder': .8}), (51.0, {'stern': .6}), (52.5, {'suspicious': .9}), (54.0, {'stern': .8}), (55, {'suspicious': .8}), (56.2, {'shock': .6}), (56.6, {'joy': 1}), (58.35, {'joy': 1}), (58.5, {'shock': 1}), (60.4, {'shock': 1}), (60.8, {'joy': 1})); g.k('ex', (46, {'smile': .6}), (49.8, {'wonder': .8}), (51.0, {'stern': 1}), (53, {'suspicious': .9}), (55, {'stern': 1}), (56.2, {'shock': .6}), (56.6, {'joy': 1}))
h.k('hd', (0, .75), (8, .55), (8.5, .75)); g.k('wob', (46, .15)); h.k('wob', (46.97, .15), (56, .15), (56.5, .5))
# ------------------------------------------------------------------ RAJU on the ladder: hangs a new hoarding for a living, and is not expecting this
q = Perf('Raju', .98, 3); a0 = Vector((6.55, 0, 0)); ld = (lad(10)-lad(0)).normalized(); fd = Vector((math.cos(math.radians(66)), math.sin(math.radians(66)), .0)); Q1 = ld.rotation_difference((fd+Vector((0, 0, .035))).normalized()); Q1 = Quaternion((fd+Vector((0, 0, .035))).normalized(), math.radians(62))@Q1
def ladf(t): return 0. if t < 29.72 else min(1., ((t-29.72)/.86)**2.3) if t < 30.58 else 1-.035*math.sin(math.pi*min(1, (t-30.58)/.25))
def ladM(t): return Matrix.Translation(a0)@Quaternion().slerp(Q1, ladf(t)).to_matrix().to_4x4()@Matrix.Translation(-a0)
def cz(t): return 1.3+1.25*(min(t, 29.45)-26.9)        # climb height (feet)
def rj(t):
    if t < 29.72: return None
    z = cz(29.5); base = Matrix.Translation((lad(z).x+.40, 0, z))@Matrix.Rotation(math.radians(-90), 4, 'Z'); u = ladf(t)
    if t < 30.22: return ladM(t)@base
    X = ladM(30.22)@base; v = (ladM(30.22)@base).to_translation()-(ladM(30.20)@base).to_translation(); w = t-30.22; p = X.to_translation()+v*50*w*.6; p.z -= 4.9*w*w; k = ss(w/.45); end = HAY+Vector((0, 0, 1.0)); p = p.lerp(end, k); R = X.to_quaternion().slerp(Quaternion((0, 0, 1), math.radians(200))@Quaternion((1, 0, 0), math.radians(-88)), k); return Matrix.Translation(p)@R.to_matrix().to_4x4()
q.attach = rj
for i, z in enumerate(R0):
    S = 'L' if i % 2 else 'R'; sg = -1 if S == 'L' else 1; tt = 26.9+(z-1.3)/1.25
    if 24 < tt < 29.6: p = rungfoot(z); p.y = sg*.11; q.plant(S, tt-.3, tt, p, -90, 12, .08)
    zz = z+1.25; tt = tt+.05
    if 24 < tt < 29.5: q.k('H'+S, (tt-.2, onrail(zz-.02, sg)), (tt, onrail(min(8.9, zz+.02), sg)))
for t in np.arange(26, 29.8, .1): q.k('loc', (t, (lad(cz(t)).x+.40, 0, cz(t)))); q.k('rz', (t, -90))
q.k('lean', (26, 8), (29.7, 6), (30.2, -6)); q.k('look', (26, (5.5, 0, 9)), (28.6, (5.5, 0, 9.4)), (29.6, (5.5, -.3, 9.4))); q.k('ex', (26, {'smile': .5}), (28.9, {'suspicious': 1}), (29.6, {'shock': 1}), (31, {'shock': 1}))
# after the fall his limbs are free in body space
_solve = q.solve
def solve_q(t):
    if t < 29.72: return _solve(t)
    u = ss_(30.1, 30.3, t); f = 17*t; q.T.pop('HL', 0); q.T.pop('HR', 0); q.T['look'] = [(0, 0.3)]
    fl_ = HS((.45, -.15+.1*math.sin(f), 1.65), (.4, -.2, 1), (.1, 1, 0), (1, .3, -.1), 12); hl_ = HS((.24, -.40, 1.30), (-.1, -.6, .8), (1, .1, 0), (.6, .4, -1), 66); q.k('HL', (30.1, hl_), (30.3, fl_)); q.k('HR', (30.1, hl_), (30.3, fl_)); q.feet = {S: [(0, 0, Vector(((.11 if S == 'L' else -.11), -.12-.15*u*math.sin(f+(0 if S == 'L' else 3)), .03+.16*(S == 'L')+.1*u)), 0, 10, 0)] for S in 'LR'}; q.k('loc', (40, (0, 0, 0))); return _solve(t)
# ------------------------------------------------------------------ rigid props: name -> t -> (loc, rot quaternion | None, scale)
E0 = Quaternion(); AN = {}; VIS = {}; rest = {n: (o.location.copy(), o.rotation_euler.copy()) for n, o in O.items() if isinstance(o, bpy.types.Object)}
def flyin(n, t1, d=.30, h=5., frm=(0, 0, 0), spin=(0, 0, 0), b=.05, scale=False):
    l, r = rest[n]
    def f(t):
        u = 1-min(1, max(0, (t-(t1-d))/d)); z = drop(t, t1, d, h, b); return l+Vector(frm)*u*u+Vector((0, 0, z)), (Euler((r.x+spin[0]*u, r.y+spin[1]*u, r.z+spin[2]*u)).to_quaternion()), (pop(t, t1-d, .2) if scale else 1.)
    AN[n] = f; VIS[n] = [(t1-d, 99)]
def popin(n, t0, d=.3): l, r = rest[n]; AN[n] = lambda t: (l, r.to_quaternion(), max(.001, pop(t, t0, d))); VIS[n] = [(t0, 99)]
rr = random.Random(5)
for i in range(34): flyin(f'plank{i}', 8.50+.021*i, .27, 3.6+rr.uniform(0, 1.5), (1.6, rr.uniform(-.5, .5), 0), (rr.uniform(-.5, .5), rr.uniform(-.4, .4), rr.uniform(-.25, .25)), .03)
for i in range(4): flyin(f'truss{i}', 16.62+.13*i, .30, 5.5, (.5, 0, 0), (0, .5*(-1)**i, 0), .05)
VIS['tarp'] = [(21.3, 99)]; VIS['ties'] = [(22.75, 99)]
def tank(t):
    l, r = rest['tank']; u = min(1, max(0, (t-23.28)/.42)); e = u*u*(3-2*u); p = Vector((6.5, .2, 12.9)).lerp(l, e); p.z += .55*math.sin(math.pi*u)*(1 if u < 1 else 0)+(drop(t, 23.70, .01, 0, .05) if t > 23.7 else 0); return p, Euler((0, 1.5*(1-e), 2.2*(1-e))).to_quaternion(), 1.
AN['tank'] = tank; VIS['tank'] = [(23.28, 99)]; VIS['tanklabel'] = VIS['pipe'] = VIS['tank']; VIS['runnel'] = [(23.85, 26.9)]; VIS['shower'] = [(25.2, 26.75)]; AN['shower'] = lambda t: (Vector((0, 0, 10.9-5.6*(t-25.2))), None, 1.) ; popin('bucket', 24.1)
VIS['rain_in'] = [(20.0, 23.0)]; VIS['rain_out'] = [(20.0, 26.9), (52.15, 53.35)]
rf = lambda t: Vector((.05*math.sin(t), 0, 4.-((t*11.) % 14.)-4.)); AN['rain_in'] = lambda t: (rf(t), None, 1.); AN['rain_out'] = lambda t: (rf(t), None, 1.)
VIS['leaves'] = [(53.25, 55.3)]; AN['leaves'] = lambda t: (Vector((2.6-1.3*(t-53.2), .5*math.sin(t*2), 12.2-4.4*(t-53.2))), Euler((.25*math.sin(t*2.3), .2*math.sin(t*1.7), .5*t)).to_quaternion(), 1.)
VIS['stub'] = [(0, 99)]; VIS['ropeladder'] = [(30.16, 99)]; VIS['hay'] = [(0, 99)]
def lmat(t): X = ladM(t); return X@Matrix.Translation(a0), None
AN['lad'] = lambda t: ((ladM(t)@Matrix.Translation(a0)).to_translation(), ladM(t).to_quaternion(), 1.)
def disc(t): u = min(1, max(0, (t-40.60)/.55)); a = 158*(1-(1-u)**3)+(7*math.sin((t-41.0)*9)*math.exp(-(t-41.0)*3) if t > 41.0 else 0); return rest['disc'][0], Quaternion((0, 0, 1), -math.radians(a)), 1.
AN['disc'] = disc
for i in range(24):
    tk = next((x for x in np.arange(39.15, 40.6, 1/60) if cutang(x) < math.pi/2-(i+.6)*2*math.pi/24), 40.5); VIS[f'kerf{i}'] = [(tk, 40.56)]
VIS['cable_out'] = [(34.3, 99)]; VIS['cable_in'] = [(36.9, 99)]; VIS['socket'] = [(34.3, 99)]
popin('rug', 36.75); flyin('fridge', 36.80, .25, 4, scale=True); popin('lamp', 36.9); flyin('fan', 37.98, .22, 2.6, spin=(0, 0, 3), scale=True)
AN['blades'] = lambda t: (rest['blades'][0], Quaternion((1, 0, 0), 30*max(0, t-38.05)), 1.); VIS['blades'] = VIS['fan']
def sofa(t): l, r = rest['sofa']; u = min(1, max(0, (t-37.72)/.55)); e = 1-(1-u)**2.2; p = Vector((7.2, -1.3, 10.9)).lerp(l, e); p.z += .45*math.sin(math.pi*e); return p, Euler((.5*(1-e), 1.3*(1-e), 2.4*(1-e))).to_quaternion(), 1.
AN['sofa'] = sofa; VIS['sofa'] = [(37.72, 99)]; VIS['gaddi'] = VIS['cushions'] = VIS['bolsters'] = VIS['sofa']
flyin('tv', 38.42, .24, 3.2, (0, .0, 0), (0, 0, 1.2), .05, True); VIS['tvq'] = VIS['tv']; flyin('kitchen', 38.95, .25, 3., scale=True); popin('toran', 39.2); popin('cal', 38.75); popin('devghar', 39.0); flyin('stool', 38.82, .2, 1.6, scale=True); VIS['fairyb'] = VIS['fairyw'] = [(44.35, 99)]
VIS['jigsaw'] = [(38.95, 40.55)]; VIS['handsaw'] = [(28.25, 29.85)]
for i, t1 in ((0, 50.0), (1, 56.62)): flyin(f'prize{i}', t1, .36, 13., (0, 0, 0), (0, .06, .15), .22)
def sky_fade(): pass
def cable_sw(t): return 0
# ------------------------------------------------------------------ camera: one take
CAM = [(0, (8.6, -1.1, 12.9), (5.0, 0, 7.9)), (.5, (10.0, -2.6, 10.5), (3.2, .9, 10.2)), (1.0, (10.6, -7.2, 10.5), (2.6, 0, 10.5)), (1.5, (8.6, -17., 10.8), (1.1, 0, 9.9)), (2.0, (2.4, -33, 9.0), (.9, 0, 9.5)), (2.55, (1.5, -34, 9.0), (.8, 0, 9.5)), (3.0, (3.6, -14.5, 11.8), (2.2, 0, 10.4)), (3.5, (5.2, -7.2, 16.2), (3.3, -.6, 10.2)), (4.0, (6.4, -3.6, 15.6), (4.2, .2, 9.2)), (4.5, (8.0, -1.3, 13.3), (3.4, .1, 9.0)), (5.0, (8.0, -.9, 12.2), (3.0, .2, 9.5)), (5.5, (7.6, -.5, 12.3), (2.8, .2, 9.3)), (6.0, (6.6, 0, 13.3), (3.0, 0, 8.9)), (6.5, (5.9, .2, 13.9), (2.9, 0, 8.6)), (7.2, (5.5, .25, 14.0), (2.6, 0, 8.6)), (8.0, (6.0, .1, 13.5), (2.2, 0, 8.9)), (8.5, (7.5, 0, 11.7), (2.0, 0, 9.9)), (9.0, (7.3, 0, 11.2), (1.0, 0, 10.35)), (11.0, (7.3, 0, 11.1), (1.0, 0, 10.4)), (11.55, (7.5, 0, 11.1), (1.0, 0, 10.4)), (12.0, (8.8, -1.9, 11.2), (1.7, -.1, 10.5)), (12.5, (10.6, -8.8, 11.3), (1.3, -.5, 10.7)), (13.0, (10.4, -9.6, 11.3), (1.1, -.5, 10.7)), (13.5, (10.5, -8.8, 11.3), (1.3, -.5, 10.7)), (14.0, (9.9, -3.9, 11.3), (1.8, -.3, 10.6)), (14.5, (7.6, 0, 11.0), (1.0, 0, 10.3)), (15.0, (7.0, 0, 10.8), (1.0, 0, 10.2)), (15.5, (6.6, 0, 10.7), (1.0, 0, 10.4)), (16.0, (6.3, 0, 10.6), (1.0, 0, 10.9)), (17, (6.35, 0, 10.6), (1.0, 0, 10.9)), (18.2, (6.0, 0, 10.6), (1.0, -.1, 10.85)), (19, (6.0, 0, 10.6), (1, 0, 10.9)), (20, (5.1, 0, 10.5), (.5, 0, 10.85)), (21, (5.3, 0, 10.5), (.5, 0, 10.9)), (22, (6.1, 0, 10.6), (1, 0, 11.1)), (23.4, (6.1, 0, 10.6), (1, 0, 11.0)), (24.2, (4.4, 0, 10.6), (-1, 0, 10.6)), (25.0, (2.5, 0, 10.5), (-2, 0, 10.6)), (26.1, (2.1, 0, 10.5), (-2, 0, 10.6)), (26.7, (4.4, 0, 11.4), (-.6, 0, 9.9)), (27.1, (6.3, 0, 12.7), (1.9, 0, 9.0)), (27.6, (7.9, -.7, 13.3), (4.5, .15, 8.9)), (28.2, (8.3, -1.5, 13.0), (5.0, .35, 8.2)), (29.5, (8.1, -1.55, 12.8), (5.0, .30, 8.3)), (30.3, (8.5, -1.4, 12.8), (5.1, .25, 8.3)), (31.0, (9.0, -.6, 12.0), (4.3, 0, 9.0)), (31.5, (8.9, 0, 11.3), (3.8, 0, 9.7)), (32.0, (8.4, 0, 11.0), (2.0, 0, 10.0)), (32.6, (8.5, -.3, 11.0), (2.0, 0, 10.0)), (33.1, (9.4, -1.6, 11.1), (2.2, -.1, 10.2)), (33.55, (10.2, -4.6, 11.2), (2.0, -.3, 10.5)), (34.0, (8.0, -15., 10.6), (1.0, -.4, 10.1)), (34.5, (2.4, -32, 9.0), (.8, 0, 9.5)), (35.0, (2.2, -32, 9.0), (.8, 0, 9.5)), (35.5, (5.6, -17., 10.6), (1.0, -.5, 10.4)), (35.8, (8.9, -6.2, 11.3), (2.4, -.7, 10.6)), (36.05, (8.3, 1.0, 11.2), (3.2, -1.1, 10.0)), (36.3, (8.0, 1.0, 11.0), (3.0, -1.0, 10.1)), (36.9, (6.2, .2, 10.9), (.6, 0, 10.2)), (37.4, (4.9, 0, 10.7), (-1, 0, 10.3)), (38.0, (4.8, 0, 10.6), (-1, 0, 10.25)), (38.5, (5.0, .5, 10.6), (-.4, -.1, 10.15)), (39.0, (5.3, .9, 10.5), (1.3, -.7, 10.2)), (39.5, (5.3, .95, 10.5), (1.9, -1.1, 10.35)), (40.0, (5.2, .95, 10.55), (2.1, -1.3, 10.45)), (40.45, (5.9, .3, 10.7), (2.2, -1.5, 10.6)), (40.75, (6.6, -2.6, 10.9), (2.3, -1.6, 10.75)), (41.1, (5.4, -4.9, 10.9), (2.1, -1.6, 10.8)), (41.6, (3.1, -4.7, 10.85), (2.1, -1.6, 10.8)), (42.1, (2.5, -4.1, 10.8), (2.15, -1.6, 10.8)), (42.5, (2.3, -5.2, 10.8), (1.9, -1.6, 10.75)), (43.0, (1.6, -11.2, 10.6), (.9, -1.6, 10.5)), (43.5, (.9, -13.8, 10.4), (.4, -1.6, 10.3)), (44.1, (2.6, -12.8, 10.6), (.6, -1.5, 10.4)), (44.6, (7.2, -9.2, 11.0), (1.4, -1.1, 10.7)), (45.0, (8.9, -4.4, 11.2), (1.6, -.6, 10.6)), (45.3, (6.4, -.1, 10.9), (.0, 0, 10.35)), (45.5, (5.1, .1, 10.7), (-.6, 0, 10.3)), (46.1, (4.9, .1, 10.7), (-.6, 0, 10.3)), (46.55, (7.0, -.5, 11.0), (.4, 0, 10.4)), (47.0, (8.6, -10.5, 11.2), (1.2, -.5, 10.6)), (47.5, (2.4, -36, 9.2), (.6, 0, 9.0)), (48.0, (2.2, -40, 8.6), (.5, 0, 8.4)), (48.5, (8.4, -36.5, 8.6), (.9, 0, 8.6)), (49.0, (17.5, -30, 8.8), (1.4, 0, 8.4)), (49.5, (24.2, -14.2, 8.6), (2.2, 0, 8.0)), (50.4, (24.6, -13.2, 8.6), (2.4, 0, 7.9)), (50.75, (20.0, -9.2, 10.0), (3.8, 0, 8.4)), (51.1, (12.6, -2.5, 11.7), (3.6, 0, 9.1)), (51.6, (9.7, -.5, 11.1), (3.0, 0, 9.45)), (52.2, (9.2, -.2, 11.0), (2.4, 0, 9.6)), (53, (9.0, .1, 11.0), (2.2, 0, 9.6)), (54, (8.9, .35, 11.0), (2.1, -.05, 9.6)), (55, (9.1, .0, 11.0), (2.2, 0, 9.6)), (55.5, (11.2, -.5, 11.3), (2.9, 0, 9.4)), (56.0, (16.2, -5.2, 10.6), (3.0, 0, 8.4)), (56.45, (23.2, -12.4, 9.0), (3.3, 0, 7.6)), (57.0, (25.2, -13.9, 8.8), (4.2, 0, 7.2)), (58.2, (25.7, -14.2, 8.8), (4.3, 0, 7.15)), (59.1, (25.6, -15.4, 9.2), (3.0, -.3, 9.4)), (59.9, (25.4, -17.6, 10.2), (1.9, -.4, 12.0)), (60.75, (23.4, -19.8, 11.8), (1.0, -.5, 14.4)), (61.25, (11.5, -17.0, 18.0), (.3, -1.2, 20.3)), (62.3, (10.2, -16.4, 18.6), (.2, -1.2, 20.6))]
ROLL = [(0, -14), (.5, 0), (4.5, 0), (5.5, -5), (6.3, 4), (7.0, 0), (7.6, -9), (8.3, 0), (27.0, 0), (27.6, 12), (28.3, 8), (29.8, 8), (31, 0), (63, 0)]
FR = np.arange(1, NF+2); TT = (FR-1)/FPS; ct = [c[0] for c in CAM]; sm = lambda a, s=1.9: gaussian_filter1d(a, s, axis=0, mode='nearest')
cp = sm(PchipInterpolator(ct, [c[1] for c in CAM])(TT)); cg = sm(PchipInterpolator(ct, [c[2] for c in CAM])(TT)); cr = sm(PchipInterpolator(*zip(*ROLL))(TT)); nz = np.random.default_rng(3); hand_ = np.stack([sm(nz.normal(0, 1, len(TT)), 11) for _ in range(4)], 1); hand_ /= hand_.std(0)
c = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', c); sc.collection.objects.link(cam); sc.camera = cam; c.sensor_fit = 'VERTICAL'; c.angle = math.radians(62); c.clip_end = 3000; c.clip_start = .05; cam.rotation_mode = 'QUATERNION'
def camq(i):
    p, g_ = Vector(cp[i]), Vector(cg[i]); d = (g_-p).length; g_ += Vector((0, hand_[i, 0], hand_[i, 1]))*.0016*d; return p, (g_-p).to_track_quat('-Z', 'Y')@Quaternion((0, 0, 1), math.radians(cr[i]+.12*hand_[i, 2]))
# ------------------------------------------------------------------ baking helpers (Blender 5 layered actions)
def bake(idb, chans, interp='LINEAR'):
    """chans: {data_path: array [frames, components]}; constant channels are simply set"""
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
            keep = np.ones(len(v), bool); keep[1:-1] = (abs(v[1:-1]-v[:-2]) > 1e-7) | (abs(v[1:-1]-v[2:]) > 1e-7); fr = FR[:len(v)][keep]; fc = cb.fcurves.new(path, index=i); fc.keyframe_points.add(len(fr)); co = np.stack([fr, v[keep]], 1).ravel().astype(np.float32); fc.keyframe_points.foreach_set('co', co); fc.keyframe_points.foreach_set('interpolation', np.full(len(fr), dict(CONSTANT=0, LINEAR=1)[interp], np.int32)); fc.update()
def bake_vis(o, iv): v = np.array([0. if any(a <= t < b for a, b in iv) else 1. for t in TT]); bake(o, {'hide_render': v}, 'CONSTANT') if np.ptp(v) else setattr(o, 'hide_render', bool(v[0]))
# ------------------------------------------------------------------ run the performance
STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 1
def run(p, t0, t1, solve, hook=None):
    idx = [i for i, t in enumerate(TT) if t0 <= t <= t1]; idx = idx[::STEP]; rec = []; kbs = [q_.name for q_ in p.A.kb[1:]]
    for i in idx:
        t = TT[i]; solve(t); M4 = p.cur; loc, qr, _ = M4.decompose(); fr = {n: p.P.basis[n].decompose()[:2] for n in p.P.basis}; kv = [q_.value for q_ in p.A.kb[1:]]; rec.append((i, loc.copy(), qr.copy(), fr, kv)); hook and hook(i, t, p)
    def full(vals):      # frames that were skipped or lie outside the shot are held / interpolated
        vals = np.asarray(vals, float); return np.stack([np.interp(FR, FR[idx], vals[:, j]) for j in range(vals.shape[1])], 1)
    def quats(Q):
        Q = [Quaternion(x) for x in Q]
        for a, b in zip(Q, Q[1:]):
            if a.dot(b) < 0: b.negate()
        return full([tuple(x) for x in Q])
    rig = p.rig; rig.rotation_mode = 'QUATERNION'; rig.scale = (p.sc,)*3; rig.parent = H_; ch = {'location': full([r[1] for r in rec]), 'rotation_quaternion': quats([r[2] for r in rec])}
    for n in sorted(set().union(*[r[3].keys() for r in rec])):
        rig.pose.bones[n].rotation_mode = 'QUATERNION'; ch[f'pose.bones["{n}"].rotation_quaternion'] = quats([r[3][n][1] if n in r[3] else Quaternion() for r in rec])
        L_ = [r[3][n][0] if n in r[3] else Vector() for r in rec]
        if max(l.length for l in L_) > 1e-5: ch[f'pose.bones["{n}"].location'] = full(L_)
    bake(rig, ch); K = full([r[4] for r in rec]); bake(p.A.body.data.shape_keys, {f'key_blocks["{n}"].value': K[:, j] for j, n in enumerate(kbs)})
    coll = bpy.data.collections['CHR_'+p.A.body.name.split('_')[0]]; [bake_vis(o, [(t0, t1+.04)]) for o in coll.objects if o.type not in ('ARMATURE', 'EMPTY')]
SAWM, JIGM = {}, {}
def props(i, t, p):
    if 28.1 < t < 30: SAWM[i] = (p.A.T@Matrix.Identity(4), p.A.w('wrist.R').copy(), p.A.grip('R'))
    if 38.8 < t < 40.7: JIGM[i] = p.A.grip('R')
run(h, 0, 62.3, h.solve, props); print('veer', time.time()-T0, flush=True); run(g, 46.97, 62.3, g.solve); run(q, 26.6, 31.0, solve_q); print('others', time.time()-T0, flush=True)
# tools follow the hands that hold them
def tool(name, D, f):
    ks = sorted(D); loc = []; rot = []
    for k_ in ks: X = f(k_, D[k_]); l, r, _ = X.decompose(); loc.append(l); rot.append(r)
    for a, b in zip(rot, rot[1:]):
        if a.dot(b) < 0: b.negate()
    o = O[name]; o.rotation_mode = 'QUATERNION'; g_ = lambda A: np.stack([np.interp(FR, FR[ks], np.array([tuple(x) for x in A])[:, j]) for j in range(len(A[0]))], 1); bake(o, {'location': g_(loc), 'rotation_quaternion': g_(rot)})
def sawX(i, d):      # blade lies flat across both rails at the cut line; the handle sits in the fist
    gp = d[2].to_translation(); x = (Vector((lad(9.02).x+.01, .30, 9.02))-gp); x = x.normalized(); z = Vector((1, 0, 0)); y = z.cross(x).normalized(); z = x.cross(y); R = Matrix((x, y, z)).transposed().to_4x4(); return Matrix.Translation(gp)@R@Matrix.Translation((.06, 0, -.06))
tool('handsaw', SAWM, sawX)
def jigX(i, gp):
    t = TT[i]; p = jig(max(39.15, min(40.48, t))); k = ss_(38.95, 39.16, t)*(1-ss_(40.48, 40.56, t)); b = Quaternion((0, 0, 1), math.radians(-90)).to_matrix().to_4x4(); a = Matrix.Translation(Vector((p.x, -1.6+.125+.006*math.sin(t*130), p.z)))@Matrix.Rotation(math.radians(-90), 4, 'X')@Matrix.Rotation(math.pi/2, 4, 'Z')@Matrix.Translation((-.05, 0, 0)); g2 = Matrix.Translation(gp.to_translation())@a.to_quaternion().to_matrix().to_4x4(); return Matrix.Translation(g2.to_translation().lerp(a.to_translation(), k))@a.to_quaternion().to_matrix().to_4x4()
tool('jigsaw', JIGM, jigX)
# props, visibility
for n, f in AN.items():
    R_ = [f(t) for t in TT]; o = O[n]; ch = {'location': [tuple(r[0]) for r in R_]}
    if R_[0][1] is not None:
        Q = [r[1].copy() for r in R_]; [b.negate() for a, b in zip(Q, Q[1:]) if a.dot(b) < 0]
        for a, b in zip(Q, Q[1:]):
            if a.dot(b) < 0: b.negate()
        o.rotation_mode = 'QUATERNION'; ch['rotation_quaternion'] = [tuple(x) for x in Q]
    ch['scale'] = [(r[2],)*3 for r in R_]; bake(o, ch)
VIS['np'], VIS['np.001'] = VIS['prize0'], VIS['prize1']
for n, iv in VIS.items(): bake_vis(O[n] if n in O else bpy.data.objects[n], iv)
for k_ in (0, 1):      # dust rings of the two landings
    t1 = (50.0, 56.62)[k_]; base = O[f'prize{k_}'].location.copy() if False else Vector(((8.0, -7.2, 0), (13.6, -1.2, 0))[k_])
    for o, a, r, v in DUST[k_]:
        L_, S_, C_ = [], [], []
        for t in TT: u = max(0, t-t1+.02); e = 1-math.exp(-u*3.2); d = Vector((math.cos(a)*(3.9+1.9*v*e), math.sin(a)*(2.9+1.9*v*e), .25+.75*v*e*r)); L_.append(tuple(base+d)); S_.append((max(.01, r*(.45+1.35*e)),)*3); C_.append((1, 1, 1, .30*min(1, u/.05)*(1-ss_(.35, 1.5, u))))
        bake(o, {'location': L_, 'scale': S_, 'color': C_}); bake_vis(o, [(t1-.02, t1+1.5)])
# deforming props and the wind
bake(O['tarp'].data.shape_keys, {'key_blocks["bundle"].value': [1-ss_(21.75, 22.45, t)**.8 if t < 22.45 else -.05*math.sin((t-22.45)*16)*math.exp(-(t-22.45)*7) for t in TT], 'key_blocks["billow"].value': [(.9*math.sin(t*7)*(1-ss_(22.6, 24, t)) if t > 21.7 else 0)+.28*math.sin(t*2.3)+.15*math.sin(t*3.7)+.5*math.sin(t*9)*max(0, ss_(52, 52.3, t)-ss_(53.2, 53.5, t)) for t in TT]})
AN['tarp'] = lambda t: (Vector((0, 0, 3.2*(1-ss_(21.3, 21.62, t)))), None, 1.); bake(O['tarp'], {'location': [tuple(AN['tarp'](t)[0]) for t in TT]})
def rl(t):
    if t < 30.2: return 1.
    if t < 30.9: u = (t-30.2)/.38; return 1-min(1, u*u) if u < 1 else .03*math.sin((u-1)*9)*math.exp(-(u-1)*3)
    return ss_(30.95, 31.58, t)+.02*math.sin(t*15)*(1-ss_(31.5, 32, t)) if t > 30.95 else 0.
bake(O['ropeladder'].data.shape_keys, {'key_blocks["bundle"].value': [rl(t) for t in TT], 'key_blocks["sway"].value': [1.5*math.sin((t-30.3)*5)*math.exp(-max(0, t-30.5)*1.5)*(1-rl(t)) if t > 30.2 else 0 for t in TT]}) ; [setattr(kb, 'slider_min', -3) for kb in list(O['ropeladder'].data.shape_keys.key_blocks)[1:]+list(O['tarp'].data.shape_keys.key_blocks)[1:]]
gu = [.9*ss_(11.8, 12.6, t)*(1-ss_(14.6, 15.4, t))*(.55+.45*math.sin((t-12)*5.8)) for t in TT]
for n in ('skinF_out', 'skinF_in', 'skinB_out', 'skinB_in'): bake(O[n].data.shape_keys, {'key_blocks["gust"].value': np.array(gu)*(-.25 if n[4] == 'F' else 1.)})
PUSH = ((58.55, 3.1), (59.2, 3.2), (59.85, 3.9))
def lift(t):      # height is for sale here, so the hoarding buys some
    z = 0.
    for t1, a in PUSH: u = (t-t1)/.38; z += 0 if u <= 0 else a*(1-(1-u)**2.6) if u < 1 else a*(1-.035*math.sin((u-1)*7)*math.exp(-(u-1)*2.2))
    return z
shk = lambda t: .035*math.sin(t*71)*(ss_(58.2, 58.5, t)*(1-ss_(60.2, 60.7, t)))
H_.rotation_mode = 'XYZ'; bake(H_, {'rotation_euler': [(math.radians(sway(t)+6*shk(t)), math.radians(4*shk(t+.3)), 0) for t in TT], 'location': [(0, 0, lift(t)) for t in TT]})
# ------------------------------------------------------------------ the eyes on the hoarding are awake
GAZE = [(0, 0, 0), (1.5, 0, 0), (1.72, -.36, -.16), (1.95, -.36, -.16), (2.75, .36, -.16), (2.95, .36, -.14), (3.12, 0, 0), (3.5, 0, 0), (3.64, .36, .04), (11.5, .36, .04), (11.7, 0, 0), (34.8, 0, -.1), (34.9, 0, .30), (35.2, 0, .0), (35.45, -.2, 0), (35.75, .2, 0), (36, 0, 0), (42.7, 0, 0), (43.0, .37, 0), (43.75, .37, 0), (43.95, 0, 0), (44.5, .1, 0), (46.9, 0, 0), (47.35, -.36, -.18), (47.7, -.36, -.18), (48.95, .36, -.18), (49.5, .36, -.1), (49.66, .25, .36), (49.85, .25, .36), (50.03, .28, -.34), (50.6, .28, -.34), (51., 0, 0), (56.2, 0, 0), (56.35, .3, .34), (56.5, .3, .34), (56.64, .33, -.30), (57.4, .33, -.30), (57.6, .15, 0), (58.3, .15, 0), (58.5, 0, -.37), (60.4, .1, -.37), (60.65, .26, -.05), (62.3, .26, -.05)]
SHUT = [(0, 0), (3.05, 0), (3.12, 1), (3.22, 0), (32.3, 0), (33.0, 1), (34.86, 1), (34.93, 0), (35.2, 0), (35.27, 1), (35.36, 0), (35.44, 1), (35.53, 0), (43.80, 0), (43.87, 1), (43.97, 0), (48.1, 0), (48.17, 1), (48.27, 0), (50.06, 0), (50.11, .9), (50.25, 0), (56.66, 0), (56.71, .9), (56.85, 0), (58.3, 0), (61.2, 0), (61.32, 1), (61.66, 1), (61.8, 0), (62.3, 0)]
gz = np.stack([np.interp(TT, [a[0] for a in GAZE], [a[i] for a in GAZE]) for i in (1, 2)], 1); gz = gaussian_filter1d(gz, 1.0, axis=0); sh_ = np.interp(TT, *zip(*SHUT))
for k_, x_ in (('L', -2.3), ('R', 2.3)):
    bake(O['iris'+k_], {'location': np.stack([x_+gz[:, 0], np.full(len(TT), O['iris'+k_].location.y), stage.WIN[1]+gz[:, 1]], 1)}); bake(O['lid'+k_].data.shape_keys, {'key_blocks["shut"].value': sh_})
    for n in ('eyew', 'iris', 'lid'): bake_vis(O[n+k_], [(0, 11.75), (15.6, 38.6 if k_ == 'R' else 99)])      # the right eye gives way to the real window
bake_vis(O['tash'], [(0, 11.75), (15.6, 99)])
for i in range(6):
    zt = O[f'ft{i}'].location.z+.35; t0 = next(t for t in np.arange(58.5, 62, 1/60) if lift(t) > zt+.05); bake(O[f'ft{i}'], {'scale': [(max(.001, pop(t, t0, .22)),)*3 for t in TT]}); bake_vis(O[f'ft{i}'], [(t0, 99)])
VIS_d = [(0, 99)]; bpy.data.objects['disc'].data.shape_keys
# ------------------------------------------------------------------ light
N = np.array([Nt(t) for t in TT]); D = np.array([over(t) for t in TT]); fl_on = np.array([min(1, max(0, (t-34.85)/.06)) if t < 34.93 else 1. for t in TT]); fl_on *= np.array([1. if not 34.95 < t < 35.03 else .35 for t in TT]); fl_ = fl_on*np.clip(N*1.6-.3, 0, 1); lamp_on = np.array([0. if t < 37.42 else 1. for t in TT]); W = sc.world.node_tree; ndn = {n.name: n for n in W.nodes}
def sock(tree, node, i): return f'nodes["{node.name}"].inputs[{i}].default_value'
bg = next(n for n in W.nodes if n.type == 'BACKGROUND'); bake(W, {sock(W, ndn['NIGHT'], 0): N, sock(W, bg, 1): 1.0*(1-.45*D)}); bake(sun, {'energy': 4.6*(1-N)**1.6*(1-.72*D)}); bake(O['moon'].data, {'energy': .75*N})
for i in range(4): bake(O[f'flood{i}'].data, {'energy': 330*fl_})
inner = lamp_on*(.18+.82*N); bake(O['bulb'].data, {'energy': 230*inner}); tvon = np.array([0. if t < 38.5 else 1.+.12*math.sin(t*13)*math.sin(t*5.1) for t in TT]); bake(O['tvglow'].data, {'energy': 20*tvon*(.1+.9*N)}); bake(O['fill'].data, {'energy': 190*inner+110*N*(1-lamp_on)*np.array([1-ss_(34.2, 34.6, t)*.3 for t in TT])}); fon = np.array([0. if t < 44.4 else 1. for t in TT]); [bake(O[f'fairyl{i}'].data, {'energy': 17*fon*N}) for i in range(3)]
# soft daylight bouncing in through the open end (stronger once the tarp shades the room)
l = bpy.data.lights.new('dayfill', 'AREA'); l.size = 3.2; l.color = (1., .93, .84); o = bpy.data.objects.new('dayfill', l); sc.collection.objects.link(o); o.parent = H_; o.location = (6.3, 0, 12.6); o.rotation_euler = (Vector((.5, 0, 9.8))-Vector(o.location)).to_track_quat('-Z', 'Y').to_euler(); tp_ = np.array([ss_(21.9, 22.6, t) for t in TT]); bake(l, {'energy': (90+330*tp_)*(1-N)*(1-.35*D)}); O['dayfill'] = o
l = bpy.data.lights.new('winfill', 'AREA'); l.size = .5; l.color = (1., .80, .58); o = bpy.data.objects.new('winfill', l); sc.collection.objects.link(o); o.parent = H_; o.location = (1.75, -1.46, 11.75); o.rotation_euler = (Vector((2.35, -1.0, 10.7))-Vector(o.location)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; O['winfill'] = o      # lights his face while he waves through the eye
bake(l, {'energy': np.array([26*ss_(40.7, 41.1, t)*(1-ss_(44.0, 44.5, t)) for t in TT])})
for s_, a, b in mats.NIGHTLY: nt = s_.id_data; bake(nt, {f'nodes["{s_.node.name}"].inputs[1].default_value': (a+(b-a)*N)*1.})
def emit(mat, v, k=None): nt = M[mat].node_tree; n = next(x for x in nt.nodes if x.type == 'EMISSION'); bake(nt, {f'nodes["{n.name}"].inputs[1].default_value': v})
emit('floodface', .25+14*fl_); emit('lampbulb', .15+28*lamp_on*(.35+.65*N)); emit('fairy', .1+11*fon*(.22+.78*N)); emit('tvscreen', .02+1.35*np.minimum(1, tvon)*(1+.15*N))
hz = mesh.haze_group(); hd = np.array([.50, .67, .89]); hn = np.array([.030, .052, .100]); hr = np.array([.50, .56, .62]); col = hd[None]*(1-D[:, None])+hr[None]*D[:, None]; col = col*(1-N[:, None])+hn[None]*N[:, None]; bake(hz, {'nodes["COL"].inputs[0].default_value': np.concatenate([col, np.ones((len(col), 1))], 1), 'nodes["DIST"].inputs[1].default_value': -(1000-640*D)})
for m_ in ('rainin', 'rainout'): nt = M[m_].node_tree; n = next(x for x in nt.nodes if x.type == 'EMISSION'); bake(nt, {f'nodes["{n.name}"].inputs[1].default_value': .95-.6*N})
bake(cam, {'location': [tuple(camq(i)[0]) for i in range(len(TT))]}); Q = [camq(i)[1] for i in range(len(TT))]
for a, b in zip(Q, Q[1:]):
    if a.dot(b) < 0: b.negate()
bake(cam, {'rotation_quaternion': [tuple(x) for x in Q]})
# ------------------------------------------------------------------ traffic on both carriageways for the whole take
tr = world.Traffic(); R = random.Random(21); EV = [('truck', 1, 0, 15, 2.30, 1.5), ('car', 1, 1, 21, 2.55, 3.), ('bus', 1, 0, 15, 47.95, 1.), ('bike2', 1, 1, 13, 2.05, 0.), ('auto', 1, 1, 11, 48.25, 3.5), ('truck', -1, 0, 15, 34.5, 4), ('auto', 1, 0, 12, 34.9, -3)]
for d in (1, -1):
    for ln in (0, 1):
        v = (13, 18)[ln]; t = -6.
        while t < 64:
            t += R.uniform(2.2, 4.6); 
            if any(e[1] == d and e[2] == ln and abs(e[4]-t) < 2.6 for e in EV): continue
            EV.append((R.choice(('car', 'car2', 'car3', 'auto', 'bike', 'bike2', 'bike', 'bus', 'truck', 'auto')), d, ln, v, t, 0.))
for o, f in tr.build(EV):
    X = np.array([f(t) for t in TT]); ins = np.abs(X) < 190
    if not ins.any(): o.hide_render = True; continue
    a = o.animation_data_create(); i0, i1 = 0, len(TT)-1; bake(o, {'location': np.stack([X, np.full(len(X), o.location.y), np.full(len(X), .03)], 1)}); bake_vis(o, [(TT[np.argmax(ins)], TT[len(ins)-1-np.argmax(ins[::-1])])])
# ------------------------------------------------------------------ render settings
r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.samples = 8; cy.use_adaptive_sampling = False; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_prefilter = 'FAST'; cy.denoising_quality = 'BALANCED'; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 10; cy.use_light_tree = False; cy.use_fast_gi = True; cy.fast_gi_method = 'REPLACE'; cy.ao_bounces_render = 1; sc.world.light_settings.distance = 6.; cy.sample_clamp_indirect = 4.; cy.caustics_reflective = cy.caustics_refractive = False; r.use_persistent_data = True; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .15; r.use_motion_blur = True; r.motion_blur_shutter = .38
for o in sc.objects:
    if o.type == 'MESH' and (o.name.startswith(('rain', 'leaves', 'grass', 'cane')) or o.find_armature()): o.cycles.use_deform_motion = False
for n in ('rain_in', 'rain_out'): O[n].cycles.use_motion_blur = False
bpy.ops.wm.save_as_mainfile(filepath=f'{A_}/build/film.blend', compress=False); print('saved', time.time()-T0, flush=True)
