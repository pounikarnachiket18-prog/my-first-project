"""TERE BAGAIR - the shots. One source for camera, acting, light, cut points, storyboard text and the edit.

f(E, I, H, t, u) poses Ishaan (I) and Meher (H) at t seconds into the shot (u = t/duration) and returns the camera.
Actors face -Y at rz=0. Times are film seconds; every cut sits on a measured accent or phrase of the supplied song.
"""
import math, random, numpy as np
from mathutils import Vector as V, Matrix, Quaternion
from . import anim as an, life, world as W, sets as ST
from .anim import ss, ease
snap = lambda u, p=4: 1-(1-min(1, max(0, u)))**p             # fast in, soft landing
acc = lambda u, p=3: min(1, max(0, u))**p                     # slow start, leaves at speed
mv = lambda a, b, k: V(a).lerp(V(b), k)
lp = lambda a, b, k: a+(b-a)*k
R = math.radians
def orb(c, r, a, z): return V((c[0]+math.sin(R(a))*r, c[1]-math.cos(R(a))*r, z))       # a=0: camera on -Y side
S = []; SHOWN = set()       # SHOWN: hand-made set pieces the current frame uses
def shot(id, a, b, st, title, lyric, size, angle, move, lens, light, out, who="IM", chars=""):
    def deco(f): S.append(dict(id=id, a=a, b=b, set=st, f=f, title=title, lyric=lyric, size=size, angle=angle, move=move, lens=lens, light=light, out=out, who=who)); return f
    return deco
# ---------------------------------------------------------------- acting helpers
def put(A, loc, rz=0): A.__init__(A.rig.name.split("_")[0], loc, R(rz)); A.dr = {}; A.lk = None; return A
def alive(A, t, E, seed=0, blinks=(), extra=None, bl=0.):
    """breath, blinks, tiny head drift, expression"""
    b = life.breath(t, seed); P = A.P; [P.rot(n, x=-b*q) for n, q in (("spine02", .8), ("spine01", 1.0))]; [P.rot("clavicle."+s_, y=(1 if s_ == "L" else -1)*-b*1.1) for s_ in "LR"]; P.rot("head", x=life.wob(t, seed, .3)*.8+b*.5, y=life.wob(t, seed+3, .23)*.9, z=life.wob(t, seed+7, .2)*1.0); A.mix(E, None, max(bl, life.blink(t, blinks)), extra)
def stand(A, loc, rz=0, sway=0.): put(A, loc, rz); A.stand(); A.P.rot("root", y=1.6*sway, z=2*sway); return A
def walk(A, loc, rz, t, T=.62, step=.55, stoop=3, arm=.16, look=(0, 0), lift=.055):
    put(A, loc, rz); w = an.Walk(A.P, step, T, stoop, lift, arm); w.pose(t, look); v = V((math.sin(R(rz)), -math.cos(R(rz)), 0))*(step/T); A.dr = dict(vel=v); return A
def run(A, loc, rz, t, look=(0, 0)): k = "MEHER" in A.rig.name.upper(); return walk(A, loc, rz, t, .30 if k else .335, .82 if k else .92, 7 if k else 9, .22 if k else .30, look, .09 if k else .15)
def sit(A, loc, rz=0, seat=.58, lean=2, **k): put(A, loc, rz); A.sit(seat, lean, **k); [an.rest_arm(A.P, s_, fwd=.12, out=.10, bend=.9, curl=24) for s_ in "LR"]; return A
def pair(I, H, t, gap=.46, c=(0, 0, 0), a=0, lean=5):
    """facing each other around c, turned by a degrees; he on the +Y side"""
    d = V((math.sin(R(a))*-1, math.cos(R(a)), 0)); c = V(c); stand(I, c+d*gap/2, a, life.wob(t, 1, .12)); stand(H, c-d*gap/2, a+180, life.wob(t, 2, .12)); I.P.rot("spine02", x=lean); H.P.rot("spine02", x=lean*.5); return d
def hold(I, H, d, z=1.05, gap=.0):
    """both hands held between them"""
    m = (I.w("spine03")+H.w("spine03"))/2; s = V((d.y, -d.x, 0)); m = V((m.x, m.y, z))
    for S_, q in (("R", 1), ("L", -1)): I.hand(S_, m+s*.10*q*-1+d*.10, -d+V((0, 0, .10)), V((0, 0, 1)), 40)
    for S_, q in (("R", 1), ("L", -1)): H.hand(S_, m+s*.10*q-d*.11-V((0, 0, .035)), d, V((0, 0, -1)), 30)
def embrace(I, H, d):
    s = V((d.y, -d.x, 0)); hb = H.w("spine02"); [I.hand(S_, hb+s*q*.178-d*.015+V((0, 0, z_)), -d*.92-s*q*.36+V((0, 0, .06)), s*q-d*.25, 20, elbow=(q, .3, -.5)) for S_, q, z_ in (("R", -1, -.15), ("L", 1, -.17))]; ib = I.w("spine01"); H.hand("L", ib-d*.105-s*.10*1+V((0, 0, .02)), V((0, 0, 1))+d*.1, -d, 14, elbow=(.8, .1, -.8)); H.hand("R", ib-d*.105+s*.10+V((0, 0, .02)), V((0, 0, 1))+d*.1, -d, 14, elbow=(-.8, .1, -.8))
def petal(E, p, rot, s=1., key="hero"):
    SHOWN.add(key); o = E.get(key)
    if o is None: o = E[key] = W.petal("heropetal"+key, W.leafy("heropetal", "#b30f2b", "#d2233f", .4, .4), .050, .025, .7, .8, 15, 19)
    o.location = p; o.rotation_euler = rot; o.scale = (s,)*3; o.hide_render = s == 0; return o
def rain(E, t, box, n=160, seed=1, speed=.45, wind=(.3, 0, 0), key="rain", kind="petal", scale=(.9, 1.4)):
    key = f"{key}_{kind}{n}"; SHOWN.add(key); P, Q = W.fall(t+10, n, box, seed, speed, wind)
    if key not in E: E[key] = W.petals(key, P, seed, kind, scale)
    W.move_points(E[key], P, Q)
def swing(E, t, amp=3.): a = R(amp*math.sin(1.9*t)); E["pivot"].rotation_euler[0] = a; r = 2.38; return V((0, r*math.sin(a), 2.96-r*math.cos(a)))
def lamps(E, y, k0=1., soft=2.5, inv=False):
    """lane lamps burn where world y is above the line y (or below when inv)"""
    for l, s, e in E["pts"]:
        q = ss(-soft, soft, (l.location.y-y)*(-1 if inv else 1)); l.data.energy = e*k0*q; s.hide_render = q < .05
WARM = dict(soft=1.); 
# ================================================================ I. KAMI - a world with one colour missing (drained court)
def ghost(n, blow, seed=4):
    """rose petals still holding the shape of a dancing woman; blow 0..1 tears them away"""
    g = np.random.default_rng(seed); k = g.choice(4, n, p=(.60, .22, .09, .09)); a = g.uniform(0, math.tau, n); q = g.random(n); P = np.zeros((n, 3)); z = 1.02*(1-q**.6); r = .13+.62*(1-z/1.02)**1.25
    P[:] = np.c_[np.cos(a)*r, np.sin(a)*r, z]; m = k == 1; z = 1.02+.42*q; r = .125+.045*np.sin((z-1.02)/.42*math.pi); P[m] = np.c_[np.cos(a)*r*1.15, np.sin(a)*r*.8, z][m]
    m = k == 2; d = g.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P[m] = (d*(.085, .10, .125)+(0, 0, 1.59))[m]; m = k == 3; A, B = np.array((.14, 0, 1.40)), np.array((.18, -.02, 1.93)); P[m] = (A+(B-A)*q[:, None]+g.normal(size=(n, 3))*.028)[m]; P += (-.12, 0, 0)
    w = np.clip(blow*1.9-g.random(n)*1.0-.25*(1-P[:, 2]/1.9), 0, None)[:, None]; s = g.normal(size=(n, 3)); return P+w*(np.array((-1.5, -.7, .55))+s*(.55, .7, .5))+np.c_[np.sin(P[:, 2]*5+blow*6), np.cos(P[:, 2]*4+blow*5), np.zeros(n)]*w*.35, g.uniform(0, 6.28, (n, 3))+blow*5
HAND0 = V((.04, -.05, 1.93)); GONE = 1.45      # she vanishes on this second
@shot("S00", 0.00, 2.46, "roof", "She dances, and she is gone", "Instrumental, before the first line", "Full two-shot", "Waist height, looking up into the fireworks", "Slow push in; on the biggest burst she breaks into rose petals that blow past the lens", "24 mm", "Fireworks and moon, then only the cold moon", "Petals cover the lens on 2.46")
def _(E, I, H, t, u):
    b = max(0, t-GONE)/1.0; w = ss(GONE, GONE+.5, t); stand(I, (.52, .16, 0), -62); I.hand("R", HAND0+V((.05, .02, .06-.10*w)), (-.3, 0, 1), (.5, 1, 0), 45-25*w, elbow=(-.4, -.6, -.2))
    if t < GONE: q = t/GONE; put(H, (-.12, 0, 0), lp(-215, 25, q**.8)); H.stand(); H.hand("R", HAND0, (0, 0, 1), (0, -1, 0), 35, elbow=(-.6, -.2, .3)); H.look(V((-.4, -2.2, 1.45)), .55*ss(.5, .85, q)); alive(H, t, dict(joy=1), 2); I.look(H.eyes(), .8); H.dr = dict(turn=R(170), lift=.16)
    else:
        SHOWN.add("ghost"); I.look(V((-.12, -.1, 1.5)), .8); P, Q = ghost(5200, .04+b*(.55+.75*b))
        if "ghost" not in E: E["ghost"] = W.petals("ghost", P, 5, "petal", (.75, 1.25))
        W.move_points(E["ghost"], P, Q)
    alive(I, t, dict(smile=1-w, longing=.9*w, wonder=.5*w), 1); sky_l(E, t); k = ease(u); return dict(cam=V((lp(-.60, -.45, k), lp(-2.55, -2.05, k), .98)), at=V((.12, 0, 1.36)), lens=24, f=3.2, focus=(0, 0, 1.4), light=((-1.6, -2.4, 2.1), (0, 0, 1.3), lp(38, 22, w), "#ffd6ae" if t < GONE else "#cdd8ff"))
@shot("S01", 2.46, 4.92, "haveli0", "He sits alone, the seat beside him empty", "Without you, something was missing", "Medium to extreme wide, one take", "Eye level with him, ending high above the court", "Opens on him sitting still, then falls backwards and up; settles as the first line lands", "30 to 21 mm", "Overcast blue-grey. The petal is the only red in frame", "Hard cut on accent 4.92")
def _(E, I, H, t, u):
    s = swing(E, t, 2.2); sit(I, s+V((-.46, .0, -.58)), 0); I.look(s+V((.35, -.5, .1)), .6); alive(I, t, dict(longing=1), 1, (2.1,)); I.hand("R", s+V((-.74, -.02, .05)), (0, -1, -.1), (0, 0, 1), 10); petal(E, s+V((.36, -.10, .012)), (R(4), .05, .7), 1.); k = ease((t-.45)/1.95); z = lp(0, 1, k); q = z**1.8
    c = s+V((lp(-.10, 0, q), lp(-1.75, -6.0, q), lp(.42, 4.0, q))); return dict(cam=c, at=s+V((lp(-.12, 0, q), 0, lp(.12, .30, q))), lens=lp(30, 21, q), f=lp(3.2, 8, z), focus=I.w("head"), roll=lp(-3, 0, z))
@shot("S02", 4.92, 7.36, "haveli0", "KAMI in the shadow of the floor", "The feeling of something missing", "Top-down extreme wide", "90 degrees straight down", "Slow clockwise screw while descending; he is one dot off-centre", "24 mm", "Flat blue skylight, long soft shadow of the swing", "Hard cut on accent 7.36")
def _(E, I, H, t, u):
    s = swing(E, t+4.9, 2.); sit(I, s+V((-.46, .0, -.58)), 0); I.look(s+V((0, -2, 0)), .5); alive(I, t, dict(longing=1), 1); petal(E, s+V((.36, -.10, .012)), (R(4), .05, .7), 1.)
    SHOWN.add("kami")
    if "kami" not in E: E["kami"] = W.text3d("kami", "कमी", W.tex("kamist", "marble_01", .4, "#5d6f99", .9, .5, .2), 1.75, .10, .012); E["kami"].location = (0, -2.55, .06)
    E["kami"].scale = (1, 1, max(.02, ss(.15, .55, u))); a = lp(-14, 4, ease(u)); return dict(cam=V((.0, -1.0, lp(9.0, 7.2, snap(u, 2)))), at=V((0, -1.0, 0)), up=(math.sin(R(a)), math.cos(R(a)), 0), lens=30, f=11)
@shot("S03", 7.36, 9.20, "haveli0", "His eyes, and the petal crossing them", "The line resolves on 'was missing'", "Extreme close-up", "Eye level, slightly below", "Creep in; petal wipes across the lens left to right", "85 mm", "Window light on one side, cool catchlight", "Petal wipe", "I")
def _(E, I, H, t, u):
    stand(I, (0, 0, 0), 14); I.look(V((-.4+.5*u, -3, 1.72)), .5, 1); alive(I, t, dict(longing=.9), 1, (.55,)); e = I.eyes(); f = V((0, -1, 0)); petal(E, e+V((lp(.16, -.17, u), -.16, .05-.09*u+.02*math.sin(u*9))), (u*7, u*4, u*5), .8); return dict(cam=e+V((.03, lp(-.62, -.50, u), -.035)), at=e+V((0, 0, -.008)), lens=88, f=2.4, focus=e+V((0, -.05, 0)))
@shot("S04", 9.20, 11.01, "haveli0", "The petal runs, he follows", "First line returns", "Low wide", "Ground level, camera 6 cm off the marble", "Camera slides backwards fast, petal tumbling at the glass", "20 mm", "Pale reflections on wet-looking marble", "Whip right on accent 11.01", "I")
def _(E, I, H, t, u):
    y = -1.6-2.2*u*1.0; walk(I, (.25, .6, 0), 0, t+.3, .56, .60, 5, look=(0, 16)); alive(I, t, dict(longing=.7, wonder=.3), 1); E["pivot"].rotation_euler[0] = R(6*math.sin(1.9*t)*math.exp(-t*.3)); p = V((-.10+.05*math.sin(t*5), y+.42, .07+.06*abs(math.sin(t*6)))); petal(E, p, (t*7, t*3, t*5), 1.5); return dict(cam=V((-.18, y-.18, .07)), at=V((.12, y+1.6, .62)), lens=20, f=4, focus=p, roll=-5)
@shot("S05", 11.01, 13.44, "haveli0", "Pillars keep wiping him away", "Repeat of the missing-something line", "Medium profile", "Shoulder height", "Side-track through the arcade; every column wipes the frame", "50 mm", "Dark arcade, bright court behind: near silhouette", "Column wipe", "I")
def _(E, I, H, t, u):
    x0 = -4.4; walk(I, (x0, 5.6, 0), 90, t, .60, .58, 3); alive(I, t, dict(longing=1), 1, (1.2,)); h = I.w("head"); petal(E, V((h.x+.75+.1*math.sin(t*3), 5.5, 1.45+.1*math.sin(t*4))), (t*4, t*5, t*2), 1.1); return dict(cam=V((h.x+.30, 9.15, 1.52)), at=V((h.x+.30, 5.6, 1.42)), lens=44, f=2.8, focus=h)
@shot("S06", 13.44, 15.86, "haveli0", "Doorway into the dark", "Vocal holds", "Frame within a frame, full figure from behind", "Low, centred", "Fast push that brakes at his shoulders", "24 mm", "Cold court behind the camera, black arch ahead with one warm lamp far away", "Swallowed by the arch", "I")
def _(E, I, H, t, u):
    walk(I, (1.2, 3.6, 0), 180, t, .66, .52, 3); alive(I, t, dict(longing=1), 1); h = I.w("head"); petal(E, V((1.25, h.y+1.0, 1.5+.12*math.sin(t*3))), (t*4, t*2, t*3), 1.2); lan1(E, V((1.2, 8.3, 1.75)), .55); return dict(cam=mv((1.55, -.6, .45), (1.25, h.y-1.0, 1.35), snap(u, 3)), at=mv((1.2, 7, 1.9), (1.2, 7, 1.7), u), lens=24, f=5.6, focus=h)
@shot("S07", 15.86, 18.30, "lane", "From the lamp-lit shrine into the lanes", "Phrase ends, instruments breathe", "Close on a carving of Shiva and Parvati, opening to wide", "Chest height", "Rests on the old carving, then flies after the petal, banking around lamps", "38 to 20 mm", "Two oil lamps on carved stone, then amber lamps on wet cobbles", "Dives to the ground on 18.30", "")
def _(E, I, H, t, u):
    nx, ny, sx = min(E["niche"], key=lambda q: abs(q[1]-6.5)); k = ease((u-.16)/.42); y = lp(ny+.02, ny-15.5, ss(.16, 1.05, u)); x = .5*math.sin(t*2.4+1); z = 1.5+.3*math.sin(t*2.1)-1.1*ss(.76, 1, u); lamps(E, -99)
    n = V((nx-sx*.33, ny, 1.185)); p = n.lerp(V((x, y, z)), k); petal(E, p, (t*8*k+.05, t*5*k, t*6*k+.5), lp(.75, 2.0, k)); return dict(cam=mv((nx-sx*1.35, ny+.42, 1.50), (x*.6, y+1.05, z+.16), k), at=mv((nx-sx*.1, ny, 1.50), (x*1.1, y-3, z-.05), k), lens=lp(38, 20, k), f=lp(2.8, 3.4, k), focus=mv((nx-sx*.13, ny, 1.5), p, ss(.1, .4, u)), roll=-12*math.sin(math.pi*k)*sx)
# ================================================================ II. ANDHERI RAAHEN - the dark lanes
@shot("S08", 18.30, 20.71, "lane", "Shoes in the rain-black street", "Youth wandered", "Low wide", "Worm's eye on the cobbles", "Locked low, then tilts up as he towers past", "18 mm", "Lamp reflections, cool top light", "He walks through the lens", "I")
def _(E, I, H, t, u):
    lamps(E, -99); walk(I, (.10, 1.2, 0), 0, t, .56, .66, 4, look=(20*math.sin(t*1.5), 4)); alive(I, t, dict(longing=.8), 1, (1.,)); petal(E, V((-.25, -3.1, .015)), (0, 0, 1), 1.6); return dict(cam=V((-.32, -3.45, .10)), at=mv((-.05, 0, .35), (.12, -1.2, 1.30), ease(u)), lens=19, f=3.2, focus=I.w("foot.L").lerp(I.w("head"), ease(u)), roll=4)
@shot("S09", 20.71, 22.55, "lane", "Running at the corner", "Wandered on", "Medium, from behind", "Shoulder height", "Hand-held chase, whips past him at the corner", "24 mm", "Lamps strobe past", "Whip left on accent 22.55", "I")
def _(E, I, H, t, u):
    lamps(E, -99); run(I, (.15, 2., 0), 0, t+.4, (0, 0)); alive(I, t, dict(longing=1), 1); h = I.w("head"); j = V((life.wob(t, 2, 1.6)*.05, 0, life.wob(t, 5, 1.9)*.05)); petal(E, V((0, h.y-2.2, 1.7+.1*math.sin(t*5))), (t*8, t*5, t*6), 2.); return dict(cam=V((lp(-.55, .75, ease(u)), h.y+lp(1.7, .9, u), 1.50))+j, at=V((.05, h.y-2.4, 1.45))+j*2, lens=22, f=4, focus=h, roll=5*math.sin(t*3))
@shot("S10", 22.55, 24.98, "lane", "Lost between walls", "Youth in the dark roads", "Top-down wide", "Straight down between the roofs", "Slow rise and roll; one tiny ivory figure turning on the spot", "28 mm", "Pools of light with black between", "Hard cut on accent 24.98", "I")
def _(E, I, H, t, u):
    lamps(E, -99); stand(I, (0, -3, 0), 150*ease(u)); I.look(I.w("head")+V((math.sin(t*2), -2, .4)), .8); alive(I, t, dict(longing=1), 1); a = lp(0, 26, u); return dict(cam=V((0, -3.0, lp(5.2, 9.8, snap(u, 2)))), at=V((0, -3, 0)), up=(math.sin(R(a)), math.cos(R(a)), 0), lens=26, f=8)
@shot("S11", 24.98, 27.90, "lane", "The lamps go out one by one", "On dark roads", "Medium close-up", "Slightly low", "Half orbit against his turn; lamps die behind him towards camera", "35 mm", "Warm falls to cold blue; only the petal keeps colour", "The dark is broken by red", "I")
def _(E, I, H, t, u):
    lamps(E, lp(-22, 6, ease(u*1.05)), soft=1.8); stand(I, (0, -2, 0), 10-30*u); I.look(orb((0, -2), 3, 10-40*u, 1.75), .7); alive(I, t, dict(longing=1), 1, (.8, 2.2)); h = I.w("head"); p = V((h.x+.02, h.y-.42, h.z-.22+.03*math.sin(t*2))); petal(E, p, (t*2, t, t*1.5), 1.1); return dict(cam=orb((0, -2.), 1.35, lp(-48, 34, ease(u)), 1.50), at=h+V((0, 0, -.02)), lens=36, f=2.2, focus=h+V((0, -.1, 0)), light=(h+V((-.5, -1.0, .35)), h, 9, "#ffb9a0"))
# ================================================================ III. SUKOON - she arrives and colour returns
@shot("S12", 27.90, 29.86, "lane", "Red crosses the lens", "Peace came to the heart", "Close foreground to full figure", "Waist height", "Her dupatta wipes the whole frame, then we find her walking away with light around her", "28 mm", "Lamps relight as she passes them", "Fabric wipe, accent 29.86", "M")
def _(E, I, H, t, u):
    walk(H, (.05, -2.2, 0), 0, t+.2, .60, .62, 0, .12); alive(H, t, dict(soft=1), 2); h = H.w("head"); H.dr["wind"] = V((.3, 1.6, .3)); lamps(E, h.y-.6); return dict(cam=V((.45, h.y+lp(.75, 3.0, snap(u, 3)), lp(1.15, 1.25, u))), at=V((lp(.12, 0, u), h.y-1, 1.22)), lens=26, f=3.5, focus=H.w("spine02"))
@shot("S13", 29.86, 31.70, "lane", "Her eyes open", "Heart finds rest", "Extreme close-up", "Eye level", "Tiny drift, lids lift on the vocal", "100 mm", "Lamp blooms gold in both irises", "Match cut: her eyes to his", "M")
def _(E, I, H, t, u):
    lamps(E, -99); stand(H, (0, -6, 0), -8); H.look(V((.05, -9, 1.62)), .4, 1); b = 1-ease((t-.25)/.8); alive(H, t, dict(soft=.8), 2, (), None, max(0, b)); H.dr = dict(wind=V((.7, .2, 0))); e = H.eyes(); return dict(cam=e+V((lp(-.03, .03, u), -.66, .008)), at=e+V((0, 0, .002)), lens=92, f=2.2, focus=e+V((0, -.05, 0)), light=(e+V((-.6, -.9, .35)), e, 9, "#ffd6ae"))
@shot("S14", 31.70, 33.48, "lane", "Slow turn, everything moves but time", "Where the heart found peace", "Medium", "Low, rim-lit", "Quarter orbit against her turn in slow motion", "65 mm", "Lamps behind her as gold discs", "Hard cut on accent 33.48", "M")
def _(E, I, H, t, u):
    lamps(E, -99); a = lp(-95, -12, ease(u)); stand(H, (0, -6, 0), a); H.look(V((-.2, -9, 1.6)), .6); alive(H, t, dict(smile=ss(.3, .9, u), soft=.5), 2, (.4,)); H.dr = dict(turn=1.1*math.sin(math.pi*u), wind=V((1.5, .4, .2))); e = H.w("head"); return dict(cam=orb((0, -6), 1.9, lp(16, -14, u), 1.32), at=e+V((0, 0, -.10)), lens=52, f=2., focus=H.eyes(), light=(e+V((-.8, -1.2, .4)), e, 22, "#ffd6ae"))
@shot("S15", 33.48, 35.36, "lane", "Fingertips", "In your arms", "Extreme close-up of two hands", "Side on", "Push along the gap until it closes; the petal lands between them", "85 mm", "Lamp between the palms", "Touch lands on 35.36")
def _(E, I, H, t, u):
    lamps(E, -99); g = lp(.085, .002, ease(u*1.02)); c = V((0, -6, 1.18)); stand(I, (.12, -5.46, 0), 0); stand(H, (-.12, -6.54, 0), 180); I.press("R", c+V((0, g, .004)), (0, -1, -.10), (-.35, 0, 1), curl=lp(10, 2, u), index=-4); H.press("R", c+V((0, -g, -.004)), (0, 1, .16), (.35, 0, 1), curl=lp(12, 4, u), index=-2); alive(I, t, dict(tender=1), 1); alive(H, t, dict(tender=1), 2); petal(E, c+V((.01, 0, .05+.10*(1-u))), (t*2, t, 0), .9); return dict(cam=c+V((lp(.92, .62, u), lp(.10, 0, u), .10)), at=c+V((0, 0, .015)), lens=66, f=2.4, focus=c+V((.03, 0, 0)), light=(c+V((.2, .2, .7)), c, 7, "#ffd6ae"))
@shot("S16", 35.36, 38.43, "lane", "The lane lights up around them", "Shelter in your arms", "Medium two-shot opening to wide", "Eye level rising to first floor", "180 degree orbit with rising crane; lamps catch outward from the couple", "35 to 24 mm", "A wave of lamps runs down both walls", "Dissolves into water glitter on 38.43")
def _(E, I, H, t, u):
    w = lp(0, 22, ease(u))
    for l, s, e in E["pts"]: q = ss(1.5, -1.5, abs(l.location.y+6)-w); l.data.energy = e*q; s.hide_render = q < .05
    d = pair(I, H, t, .40, (0, -6, 0), 0, 5); embrace(I, H, d); I.look(H.eyes()+V((0, 0, -.02)), .5); H.look(I.eyes()-V((0, 0, .15)), .6); alive(I, t, dict(tender=1), 1, (), None, ss(.35, .6, u)); alive(H, t, dict(tender=1), 2, (), None, ss(.2, .4, u)); H.dr = dict(wind=V((.5, 0, 0))); rain(E, t, ((-1.6, 1.6), (-12, 0), (.2, 6)), 140); k = ease(u); return dict(cam=orb((0, -6), lp(1.25, 1.5, k), lp(74, -40, k), lp(1.45, 2.3, k)) if False else V((lp(1.25, -.9, k), -6+lp(-.9, -4.6, k), lp(1.42, 2.9, k))), at=V((0, -6, lp(1.42, 1.25, k))), lens=lp(38, 24, k), f=2.8, focus=I.w("head"), light=(V((.6, -7.6, 2.2)), (0, -6, 1.4), 26, "#ffd6ae"))
# ================================================================ IV. MAUJ AUR SAAHIL - wave and shore
@shot("S17", 38.43, 40.98, "lake", "Skimming the lake", "I am a lost wave", "Extreme wide", "30 cm above the water", "Racing low flight to the boat, braking at the prow", "18 mm", "Low sun, rose sky, long reflections", "Hard cut on 40.98", "I")
def _(E, I, H, t, u):
    boat(E, t, (0, -30, 0), 0); sit(I, V((0, -30.75, .0))+bob(t), 180, .36, 6); I.look(V((0, -10, 1)), .5); alive(I, t, dict(longing=1), 1); k = snap(u, 3); return dict(cam=mv((7, -60, .55), (2.6, -33.4, .50), k), at=mv((0, -30, 1.6), (.2, -29.6, 1.25), k), lens=20, f=8, focus=(0, -30, 1), roll=lp(12, 0, k), sun=(66, -28, 4.2))
@shot("S18", 40.98, 43.42, "lake", "Adrift", "A wave that lost its way", "Medium, half underwater line", "At the waterline", "Camera floats with the swell, boat turns slowly", "32 mm", "Sun behind him, water glints on the hull", "Hard cut on accent 43.42", "I")
def _(E, I, H, t, u):
    a = 24+20*u; boat(E, t, (0, -30, 0), a); q = Matrix.Rotation(R(a), 3, 'Z'); sit(I, q@V((0, -.75, 0))+V((0, -30, 0))+bob(t), 180+a, .36, 8); I.look(V((-3, -34, .1)), .7); alive(I, t, dict(longing=1), 1, (1.4,)); return dict(cam=V((-2.5+.4*u, -33.0, .20+.05*math.sin(t*1.7))), at=V((.1, -30.4, .82)), lens=33, f=3.5, sun=(70, -60, 4.6), focus=I.w("head"), roll=2.5*math.sin(t*1.7))
@shot("S19", 43.42, 45.26, "lake", "She is the shore", "You are the shore", "Full figure, wide", "Low from the water, looking up the ghat", "Boat-mounted push towards her", "50 mm", "She glows in the last sun, palace gate behind", "Hard cut on 45.26", "M")
def _(E, I, H, t, u):
    boat(E, t, (3, -60, 0), 0); stand(H, (0, 3.9, 1.02), 0, .4*math.sin(t)); H.look(V((0, -14, 1.5)), .5); alive(H, t, dict(soft=1), 2); H.dr = dict(wind=V((1.5, .4, .2))); return dict(cam=V((lp(-1.2, -.5, u), lp(-13, -9.6, u), .50+.05*math.sin(t*2))), at=V((0, 4, lp(2.5, 2.05, ease(u)))), lens=lp(36, 66, ease(u)), sun=(66, -28, 4.4), f=4, focus=H.w("head"), roll=1.6*math.sin(t*2))
@shot("S20", 45.26, 47.69, "lake", "SAAHIL rises from the water", "Shore", "Wide with word", "High three-quarter from behind her", "Crane up and over her shoulder as the word surfaces", "28 mm", "Letters carry the sunset on wet faces", "Whip right on accent 47.69")
def _(E, I, H, t, u):
    SHOWN.add("sahil")
    if "sahil" not in E: E["sahil"] = W.text3d("sahil", "साहिल", W.emis("sahilst", "#ffcf8a", 1.6), 5.2, .55, .04); E["sahil"].rotation_euler = (R(90), 0, R(180))
    E["sahil"].location = (0, -15, lp(-3.2, 2.45, snap(u*1.15, 3))); boat(E, t, (2.1, lp(-9.5, -6.5, u), 0), 180); sit(I, V((2.1, lp(-9.5, -6.5, u)+.75, 0))+bob(t), 180, .36, 2); I.look(V((0, 4, 2.4)), .4); alive(I, t, dict(wonder=.6, soft=.5), 1); stand(H, (0, 3.9, 1.02), 0); H.look(V((0, -14, 1.)), .3); alive(H, t, dict(smile=1), 2); H.dr = dict(wind=V((1.6, .3, .2))); return dict(cam=V((lp(.75, .35, ease(u)), lp(5.4, 8.8, ease(u)), lp(2.75, 4.2, ease(u)))), at=V((0, -10, lp(2.2, 1.6, u))), lens=26, f=8, focus=(0, -14, 2))
# ================================================================ V. MEHFIL - everywhere is her gathering
@shot("S21", 47.69, 49.53, "colonnade", "Now you see her", "Wherever I go", "Medium profile tracking", "Shoulder height", "Fast side-track with him; she appears in the gap between each pair of columns", "35 mm", "Bars of sun and shade", "Column wipe on 49.53")
def _(E, I, H, t, u):
    drapes(E, t, .8); walk(I, (-.15, -5.5, 0), 180, t, .50, .74, 4, look=(35, 0)); alive(I, t, dict(wonder=1), 1); h = I.w("head"); walk(H, (1.15, -4.7, 0), 180, t+.2, .50, .74, 0); alive(H, t, dict(smile=1), 2); H.dr["wind"] = V((-.6, 0, .2)); return dict(cam=V((-1.78, h.y+.62+.35*u, 1.42)), at=V((0, h.y+.52, 1.36)), lens=17, f=3.2, focus=h)
@shot("S22", 49.53, 51.36, "colonnade", "Behind the curtain", "Wherever I turn", "Close-up through fabric", "Eye level", "He turns, curtain lifts, she is there; quick push", "50 mm", "Sun through ivory cotton", "Push through the curtain", "M")
def _(E, I, H, t, u):
    drapes(E, t, .35+.5*ss(.1, .6, u), 5, 1.9*ease((u-.22)/.4)); stand(H, (2.45, 1.3, 0), -90); H.look(V((-.5, 1.3, 1.62)), .7); alive(H, t, dict(soft=1-ss(.4, .8, u), smile=ss(.4, .8, u)), 2, (.5,)); H.dr = dict(wind=V((-.5, .3, .1))); e = H.eyes(); return dict(cam=mv((-.9, 1.0, 1.5), (1.55, 1.25, 1.58), ease(u*1.1)), at=e+V((0, 0, -.03)), lens=lp(38, 48, u), f=2.2, focus=e)
@shot("S23", 51.36, 53.15, "haveli", "The same court, in colour", "It feels like your gathering", "Extreme wide", "High, matching S01's end frame", "Drop and push from the roofline into a court full of flowers", "20 mm", "Golden hour, bougainvillea everywhere", "Match cut to overhead on 53.15")
def _(E, I, H, t, u):
    s = swing(E, t, 3.); put(I, (1.5, -2.2, 0), -60); I.stand(); I.look(V((0, -3, 1.2)), .5); alive(I, t, dict(smile=1), 1); a = t*200; put(H, (0, -2.5, 0), a); H.stand(); arms_out(H, .9); alive(H, t, dict(joy=1), 2); H.dr = dict(turn=3.3, lift=.10); rain(E, t, ((-5, 5), (-6, 5), (.0, 7)), 420, 3); k = ease(u); return dict(cam=mv((0, -4.9, 7.2), (0, -5.7, 2.1), k), at=mv((0, .6, .8), (0, -1.5, 1.35), k), lens=lp(19, 23, k), f=8, focus=(0, -3, 1))
@shot("S24", 53.15, 55.59, "haveli", "Her skirt opens like a flower", "Your gathering, your celebration", "Top-down medium", "90 degrees overhead", "Rising counter-spin over her twirl; crimson fills the frame then becomes a bloom on marble", "35 mm", "Sun rakes across pleats", "Match cut: skirt circle to lamp circle", "M")
def _(E, I, H, t, u):
    swing(E, t, 1.); th = lp(0, 560, 1-(1-u)**1.35); w = 560/2.44*1.35*(1-u)**.35; put(H, (0, -4.0, 0), th); H.stand(); arms_out(H, 1.); H.P.rot("head", x=-24); alive(H, t, dict(joy=1), 2); H.dr = dict(turn=R(w), lift=.26); rain(E, t, ((-2.2, 2.2), (-6.2, -1.8), (.0, 4)), 90, 5, .3); a = -40*u; return dict(cam=V((0, -4.0, lp(2.75, 6.2, snap(u, 2)))), at=V((0, -4.0, 0)), up=(math.sin(R(a)), math.cos(R(a)), 0), lens=32, f=5.6, focus=(0, -4, 1.3))
@shot("S25", 55.59, 57.42, "roof", "A ring of lamps wakes", "This is your gathering", "Wide", "Knee height", "Quarter orbit skimming the flames", "24 mm", "Deep blue dusk, diyas in the foreground", "Flare into sunlight on 57.42")
def _(E, I, H, t, u):
    d = pair(I, H, t, .62, (0, .4, 0), 30, 0); hold(I, H, d, 1.10); I.look(H.eyes(), .7); H.look(I.eyes(), .7); alive(I, t, dict(smile=1), 1); alive(H, t, dict(smile=1), 2); H.dr = dict(wind=V((.8, 0, .1))); sky_l(E, t); return dict(cam=orb((0, .4), 4.6, lp(6, 62, ease(u)), .62+.25*u), at=V((0, .4, 1.35)), lens=30, f=2.4, focus=(0, .4, 1.4))
# ================================================================ VI. CHORUS - she becomes part of his life
@shot("S26", 57.42, 59.23, "garden", "Through the flowers", "You, in such a way", "Low wide", "Ground level inside a flower bed", "They run at the lens; camera drops back through blooms", "20 mm", "Backlit petals, sunset", "Flower wipe on 59.23")
def _(E, I, H, t, u):
    run(I, (1.85, 4.0, 0), 0, t+.1); alive(I, t, dict(joy=1), 1); run(H, (1.1, 3.6, 0), 0, t+.27); alive(H, t, dict(joy=1), 2); H.dr["wind"] = V((0, 1.2, .3)); y = lp(-1.2, -2.9, u); return dict(cam=V((2.62, y, .46)), at=V((1.5, y+3.5, 1.02)), lens=22, f=4, focus=I.w("head"), roll=-4)
@shot("S27", 59.23, 61.70, "garden", "Up over the axis", "In this way, into my life", "Medium to extreme wide", "From waist to 14 m", "Rocket crane straight up and back while they keep running", "24 mm", "Long cypress shadows across marble", "Continues into top-down on 61.70")
def _(E, I, H, t, u):
    run(I, (-1.5, -11, 0), 180, t+.1); alive(I, t, dict(joy=1), 1); run(H, (-2.1, -11.3, 0), 180, t+.27); alive(H, t, dict(joy=1), 2); h = H.w("head"); k = ease(u); return dict(cam=V((lp(-1.8, 0, k), h.y-lp(2.6, 10, k), lp(1.2, 14, k**1.5))), at=V((lp(-1.8, 0, k), h.y+lp(2, 8, k), lp(1.35, 0, k))), lens=24, f=5.6, focus=h)
@shot("S28", 61.70, 64.74, "garden", "ZINDAGI written in roses", "In my life", "Top-down graphic", "90 degrees overhead", "Slow descent; the couple cross the word along the axis", "28 mm", "Rose red on moss green, gold border", "Hold for the word, cut on 64.74")
def _(E, I, H, t, u):
    walk(I, (.35-2.0, -9.4, .0), 180, t+.3, .5, .75, 2); walk(H, (-1.05, -9.55, .0), 180, t+.5, .5, .75, 0); [(q.rig.__setattr__("location", q.rig.location+V((0, 0, .05)))) for q in (I, H)]; alive(I, t, dict(smile=1), 1); alive(H, t, dict(smile=1), 2); rain(E, t, ((-8, 8), (-12, 1), (1, 12)), 120, 6, .5); return dict(cam=V((0, -5.6, lp(21, 16.5, snap(u, 2)))), at=V((0, -5.6, 0)), up=(0, 1, 0), lens=20, f=11)
@shot("S29", 64.74, 67.18, "garden", "Part of me", "You are included in my life", "Close two-shot", "Eye level, through foreground roses", "Fast half orbit settling on her laugh", "50 mm", "Sun flares between their faces", "Whip pan with the drum fill on 67.18")
def _(E, I, H, t, u):
    d = pair(I, H, t, .50, (1.65, -13, 0), 90, 3); hold(I, H, d, 1.12); I.look(H.eyes(), .8); H.look(I.eyes(), .8); alive(I, t, dict(smile=1), 1, (1.3,)); alive(H, t, dict(smile=1-ss(.4, .7, u)*.6, joy=ss(.4, .7, u)*.6), 2, (.7,)); H.dr = dict(wind=V((.4, .4, .1))); rain(E, t, ((0, 3.4), (-15, -11), (.3, 3)), 70, 7, .4); return dict(cam=orb((1.65, -13), 1.75, lp(-75, 22, snap(u, 3)), 1.50), at=V((1.65, -13, 1.50)), lens=40, f=2.2, focus=H.eyes())
# ================================================================ VII. INSTRUMENTAL - the grand sequence
@shot("S30", 67.18, 69.52, "forest", "Lilac tunnel", "Instrumental begins", "Wide profile", "Hip height", "Parallel track at running speed, trunks ripping through the foreground", "28 mm", "Shafts of sun through jacaranda", "Trunk wipe")
def _(E, I, H, t, u):
    run(I, (-.35, 3, 0), 0, t+.1); alive(I, t, dict(joy=1), 1); run(H, (.45, 2.2, 0), 0, t+.27); alive(H, t, dict(joy=1), 2); h = H.w("head"); rain(E, t, ((-5, 5), (-12, 6), (0, 6)), 300, 8, .5, key="jr", kind="petal"); return dict(cam=V((5.6, h.y+.5, 1.05)), at=V((0, h.y+.35, 1.22)), lens=28, f=4, focus=h)
@shot("S31", 69.52, 71.73, "forest", "Hem and petals", "Strings answer", "Close on running feet and hem", "Ground level", "Tracks beside the gold border; petals kick up", "35 mm", "Sun glitter on gold thread", "Cut on 71.73", "M")
def _(E, I, H, t, u):
    run(H, (.1, 0, 0), 0, t+.2); alive(H, t, dict(joy=1), 2); h = H.w("root"); y = h.y; rain(E, t, ((-2, 2), (y-3, y+3), (0, 1.2)), 160, 9, .3, (0, 1.6, 0), "jr2", "petal"); return dict(cam=V((1.35, y-1.25, .22)), at=V((0, y+.05, .40)), lens=46, f=2.8, focus=V((.15, y, .3)), roll=6)
@shot("S32", 71.73, 74.16, "forest", "Hide and seek", "Flute phrase", "Medium", "Eye level", "Camera slides behind a trunk; on the far side she leans out", "40 mm", "Dappled green and lilac", "Trunk wipe, accent 73.5", "M")
def _(E, I, H, t, u):
    x = -3.9; stand(H, (x+.95, -14.2, 0), 28); H.P.rot("spine03", y=-14*ss(.3, .7, u)); H.P.rot("neck01", y=-8*ss(.3, .7, u)); H.look(V((.6, -18, 1.55)), .6); alive(H, t, dict(smile=.4+.6*u, soft=.3), 2, (1.4,)); H.dr = dict(wind=V((.9, 0, .1))); rain(E, t, ((-5, 2), (-18, -11), (0, 5)), 200, 10, .4, key="jr3"); return dict(cam=V((lp(-5.8, -2.3, snap(u, 2)), -16.7, 1.45)), at=mv((-3.9, -14.2, 1.45), H.w("head")+V((0, 0, -.10)), ss(0, .5, u)), lens=44, f=2.4, focus=H.eyes())
@shot("S33", 74.16, 76.56, "forest", "Look up", "Strings climb", "Medium two-shot", "Below the chest, tilting up", "Fast half orbit around them while the blossom canopy turns overhead", "18 mm", "Sky burning through lilac", "Cut on 76.56")
def _(E, I, H, t, u):
    d = pair(I, H, t, .60, (0, -6, 0), 90, 4); hold(I, H, d, 1.12); I.look(H.eyes(), .8); H.look(I.eyes(), .8); alive(I, t, dict(joy=.7, tender=.5), 1); alive(H, t, dict(joy=.9), 2); H.dr = dict(wind=V((.5, .3, .1))); rain(E, t, ((-2.5, 2.5), (-8.5, -3.5), (.4, 6)), 120, 11, .5, key="jr4")
    k = ease(u); return dict(cam=orb((0, -6), lp(2.5, 1.75, k), lp(-62, 58, k), lp(1.0, .72, k)), at=V((0, -6, lp(1.42, 1.72, k))), lens=lp(24, 20, k), f=2.8, focus=(0, -6, 1.6), roll=lp(-7, 7, k))
@shot("S34", 76.56, 79.60, "colonnade", "Curtain race", "Build before the drop", "Wide to close", "Waist height", "Steadicam push down the colonnade, curtains slapping the lens, she looks back", "24 mm", "Sun shafts hang in dust", "Curtain covers lens on the big hit, 79.60", "M")
def _(E, I, H, t, u):
    drapes(E, t, 1.4); walk(H, (.35, -9, 0), 180, t+.2, .40, .85, 3, .2, look=(-60*ss(.35, .6, u)*(1-ss(.85, 1, u)), 0)); alive(H, t, dict(joy=.5, smile=.5), 2); H.dr["vel"] = H.dr["vel"]*.35; H.dr["wind"] = V((-.2, -.1, .0)); h = H.w("head"); return dict(cam=V((lp(-.9, .15, ease(u)), h.y-lp(3.6, 1.15, ease(u)), lp(.9, 1.45, u))), at=h+V((0, .4, -.12)), lens=25, f=3.2, focus=h, roll=4*math.sin(t*2))
@shot("S35", 79.60, 82.92, "lake", "The world opens", "Biggest accent of the song", "Close two-shot to extreme wide", "Behind their heads, rising to 16 m", "Explosive pull-back on the hit: heads, ghat, gate, lake, palace, mountains", "35 to 18 mm", "Full sunset over water", "Glide into boat on 82.92")
def _(E, I, H, t, u):
    boat(E, t, (3.2, -2.6, 0), 80); stand(I, (.27, 3.4, .86), 0); stand(H, (-.24, 3.45, .86), 0); H.look(I.eyes()+V((0, -.6, 0)), .5); H.P.rot("neck01", y=12); I.look(V((-.4, -8, 2.2)), .4); alive(I, t, dict(smile=1), 1); alive(H, t, dict(smile=1), 2); I.hand("R", H.w("spine02")+V((-.10, .15, .02)), (-1, -.15, 0), (0, 1, 0), 14, elbow=(-.6, 1, -.4)); H.dr = dict(wind=V((.9, .2, .1))); k = snap(u*1.02, 3.2); return dict(cam=V((lp(.05, .6, k), lp(4.6, 9.4, k), lp(2.55, 10.5, k))), at=V((0, lp(-10, -14, k), lp(2.3, 1.2, k))), lens=lp(34, 19, k), f=8, focus=(0, 3, 2))
@shot("S36", 82.92, 85.80, "lake", "Drifting together", "Strings soften", "Medium two-shot", "From the prow, seat height", "Slow lateral arc around the canopy posts", "40 mm", "Sun behind the canopy, garland swinging", "Cut to water on 85.80")
def _(E, I, H, t, u):
    b = bob(t); boat(E, t, (0, -40, 0), 0); sit(I, V((.23, -39.25, 0))+b, 0, .24, -4, feet=-.55); sit(H, V((-.24, -39.22, 0))+b, 0, .24, -4, feet=-.55); H.P.rot("neck01", y=14); H.look(V((-.3, -42.5, .9)), .4); I.look(H.eyes()+V((0, -.1, 0)), .7); alive(I, t, dict(tender=1), 1, (1.,)); alive(H, t, dict(soft=1), 2, (), None, ss(.4, .7, u)); H.dr = dict(wind=V((.7, .4, .1))); return dict(cam=V((lp(-1.0, .9, ease(u)), -42.3, 1.12)), at=V((0, -39.3, 1.0)), lens=37, f=2.5, focus=H.eyes(), sun=(68, -40, 3.6))
@shot("S37", 85.80, 88.24, "lake", "One petal, one ripple", "A single plucked note", "Extreme close-up to top-down", "Over the water", "Petal lands, camera rises with the ring until the boat drifts through it", "60 to 24 mm", "Rose sky mirrored in black water", "Ripple ring match cuts to spinning court", "")
def _(E, I, H, t, u):
    boat(E, t, (lp(4.6, 2.3, u), -40, 0), 20); I.rig.location = H.rig.location = (0, 0, -50); p = V((0, -40, lp(.5, .012, ease(min(1, u*3))))); petal(E, p, (t*3*(1-min(1, u*3)), .12, t*.5), 2.6); r = ss(.33, 1, u)*3.0
    for i in range(3):
        k = f"rip{i}"; SHOWN.add(k)
        if k not in E: E[k] = W.lathe(k, [(.955, 0), (.97, .010), (.985, .014), (1, .008), (1.02, 0)], W.water("ripw", "#23636e", .0, 1, .02), 96)
        q = max(.001, r-i*.45); E[k].location = (0, -40, 0); E[k].scale = (q, q, .8); E[k].scale = (0, 0, 0) if r-i*.45 < .02 else E[k].scale
    k = ease((u-.2)/.8); return dict(cam=V((lp(.25, 0, k), -40-lp(.45, .02, k), lp(.22, 7.5, k))), at=V((0, -40, 0)), lens=lp(50, 26, k), f=lp(2.8, 8, k), focus=p, up=(0, 1, 0) if k > .98 else None)
@shot("S38", 88.24, 91.32, "haveli", "He stands still, the world turns", "Melody returns, wider", "Medium to wide", "Chest height", "Full 360 orbit; on the far side of the turn she is suddenly beside him", "28 mm", "Sun crosses the lens once per turn", "Completes the circle on 91.32")
def _(E, I, H, t, u):
    swing(E, t, 2.); stand(I, (0, -4., 0), 0); on = u > .46; I.look(V((-.9 if on else 0, -5.2, 1.6)), .7 if on else .2); alive(I, t, dict(soft=1-ss(.45, .7, u), smile=ss(.5, .75, u)), 1, (.5,)); stand(H, (-.52, -4.25, 0) if on else (0, 0, -50), 65); H.look(I.eyes(), .6); alive(H, t, dict(smile=1), 2); H.dr = dict(wind=V((.9, .3, .2))); rain(E, t, ((-5, 5), (-7, 4), (.0, 7)), 420, 3, key="rn38"); return dict(cam=orb((0, -4.), 2.25, lp(10, 370, ease(u)*.5+u*.5), lp(1.25, 1.55, u)), at=V((-.12, -4.1, 1.42)), lens=26, f=3.5, focus=I.w("head"))
@shot("S39", 91.32, 94.41, "roof", "Dance on the roof", "Rhythm lifts", "Low full figure", "Floor level", "Counter-orbit at floor height while he spins her under his arm", "20 mm", "Moon, lanterns, polished floor", "Cut on 94.41")
def _(E, I, H, t, u):
    a = 330*ease(u); stand(I, (.38, .2, 0), -70); put(H, (-.22, 0, 0), a); H.stand(); w = V((.04, .08, 1.93)); H.hand("R", w, (0, 0, 1), (0, -1, 0), 35, elbow=(-.6, -.2, .3)); I.hand("R", w+V((.05, .02, .06)), (-.3, 0, 1), (.5, 1, 0), 45, elbow=(-.4, -.6, -.2)); I.look(H.eyes(), .8); alive(I, t, dict(smile=1), 1); alive(H, t, dict(joy=1), 2); H.dr = dict(turn=R(330/3.09*1.9)*math.sin(math.pi*u), lift=.16*math.sin(math.pi*u)); sky_l(E, t); return dict(cam=orb((0, 0), 2.7, lp(28, -32, u), .22), at=V((0, 0, 1.12)), lens=22, f=3.5, focus=H.w("head"), light=((-1.6, -2.6, 2.0), (0, 0, 1.2), 34, "#ffd6ae"))
@shot("S40", 94.41, 97.50, "roof", "Letting the lantern go", "Quiet before the last verse", "Medium close-up", "Slightly low", "Crane up with the lantern from their hands into a sky of hundreds", "35 mm", "Paper glow on both faces", "Tilt ends on her, 97.50")
def _(E, I, H, t, u):
    stand(I, (.36, .2, 0), -25); stand(H, (-.36, .2, 0), 25); k = ease((u-.35)/.65); p = V((0, -.30, 1.42+3.4*k*k)); lan1(E, p, 1.05); q = 1-ss(.35, .5, u)
    for A, s in ((I, -1), (H, 1)):
        for S_, x in (("L", .5), ("R", .5)): pass
    I.hand("R", p*q+V((.15, -.18, 1.55))*(1-q)+V((.20, .04, .0))*q, (-.35, -.6, .5), (.8, 0, -.4), 20); H.hand("L", p*q+V((-.15, -.18, 1.55))*(1-q)+V((-.20, .04, .0))*q, (.35, -.6, .5), (-.8, 0, -.4), 20); hp = V((0, -1.1*min(1, 2*k), min(p.z+.2, 2.0))); I.look(hp, .75, gaze=p); H.look(hp, .75, gaze=p); alive(I, t, dict(soft=1), 1); alive(H, t, dict(wonder=.5, soft=.7), 2); sky_l(E, t); return dict(cam=V((lp(-.3, .1, u), -2.3, lp(1.25, 1.1, u))), at=V((0, 0, 1.60))+V((0, 0, 1.5))*k**1.5, lens=lp(38, 28, k), f=2.8, focus=I.w("head"), light=(p+V((0, -.12, .15)), (0, .2, 1.5), 11, "#ff9f4d"))
# ================================================================ VIII. JAMAAL - her radiance lights his universe
@shot("S41", 97.50, 100.08, "roof", "Lit from within", "By your radiance", "Close-up", "Slightly low, near profile to three-quarter", "Slow arc as she lifts a diya; light travels over her face", "75 mm", "Single flame against indigo", "Hard cut on 100.08", "M")
def _(E, I, H, t, u):
    stand(H, (0, 0, 0), lp(-34, 0, ease(u))); p = V((.02, -.36, lp(1.12, 1.235, ease(u)))); H.hand("R", p+V((-.10, .10, -.055)), (.75, -.6, .1), (0, .1, -1), 26); H.hand("L", p+V((.10, .10, -.055)), (-.75, -.6, .1), (0, .1, -1), 26); H.look(V((-.1, -2, lp(1.2, 1.7, ease(u)))), .8); alive(H, t, dict(soft=1), 2, (.8,)); H.dr = dict(wind=V((.4, 0, .05))); diya1(E, p); sky_l(E, t); e = H.eyes(); return dict(cam=e+V((lp(.55, .12, ease(u)), -1.05, -.10)), at=e+V((0, 0, -.075)), lens=54, f=1.9, focus=e, light=(p+V((0, -.02, .06)), e, 5.5, "#ffbe80"))
@shot("S42", 100.08, 103.14, "roof", "Her light crosses the city", "My universe is lit", "Extreme wide from behind her", "Above the parapet", "Pull back and up while windows ignite outward street by street", "20 mm", "Dark town, then a spreading tide of gold", "Accent 103.14, wave reaches the horizon", "M")
def _(E, I, H, t, u):
    stand(H, (0, 4.35, 0), 180); [H.hand(S_, H.w("head")+V((x, .42, .12)), (0, .4, .9), (0, -1, 0), 14) for S_, x in (("R", .16), ("L", -.16))]; H.look(V((0, 30, 4)), .4); alive(H, t, dict(joy=.5), 2); H.dr = dict(wind=V((.8, -.6, .2))); lan1(E, H.w("head")+V((0, .45, .30+1.6*u*u)), 1.); wave(E, lp(10, 210, acc((u-.08)/.85, 1.8))); sky_l(E, t); k = ease(u); return dict(cam=V((0, lp(2.6, -1.6, k), lp(1.9, 4.4, k))), at=V((0, 30, lp(1.6, -3.6, k))), lens=lp(28, 20, k), f=5.6, focus=(0, 4.3, 1.5))
@shot("S43", 103.14, 105.60, "roof", "ROSHAN, written in lanterns", "Is illuminated", "Wide with word", "Low, looking up", "Steady tilt; lanterns drift into the word", "24 mm", "Word is made only of paper lights", "Hard cut on 105.60")
def _(E, I, H, t, u):
    SHOWN.add("ro")
    if "ro" not in E: P = W.inside("रोशन", 11., .52, jit=.12); r = np.random.default_rng(3); E["roP"] = np.c_[P[:, 0], np.full(len(P), 34.), P[:, 1]+15.5]; E["ro0"] = E["roP"]+np.c_[r.normal(size=len(P))*7, r.normal(size=len(P))*3, -r.uniform(3, 16, len(P))]; E["ro"] = W.scatter("ro", E["ro0"], W.protos("slw", [W.lantern(k=7.)]), np.full(len(P), 1.0), tilt=.05)
    k = snap(u*1.5, 3); W.move_points(E["ro"], E["ro0"]*(1-k)+E["roP"]*k+np.c_[np.sin(t+np.arange(len(E["ro0"])))*.05]*[1, 0, 1]); stand(I, (.27, 3.6, 0), 180); stand(H, (-.26, 3.6, 0), 180); I.look(V((0, 34, 14)), .7); H.look(V((0, 34, 14)), .7); alive(I, t, dict(wonder=1), 1); alive(H, t, dict(wonder=1), 2); H.dr = dict(wind=V((.7, 0, .1))); sky_l(E, t, .4); return dict(cam=V((0, lp(-.6, -1.4, u), .85)), at=V((0, 34, lp(12.2, 11.2, u))), lens=23, f=5.6, focus=(0, 3.6, 1.6))
@shot("S44", 105.60, 108.07, "roof", "Seen", "Second pass of the radiance line", "Tight two-shot", "Eye level", "Rack focus from her profile to his eyes, then back", "85 mm", "Lantern glow both sides, moon rim", "Cut on 108.07")
def _(E, I, H, t, u):
    d = pair(I, H, t, .56, (0, 0, 0), 60, 6); I.look(H.eyes(), .8); H.look(I.eyes(), .8); alive(I, t, dict(tender=1), 1, (.9,)); alive(H, t, dict(tender=1), 2, (1.7,)); hold(I, H, d, 1.12); H.dr = dict(wind=V((.5, 0, .1))); sky_l(E, t); c = (I.eyes()+H.eyes())/2; k = ss(.35, .55, u)*(1-ss(.8, .95, u)); return dict(cam=orb(c, 1.7, lp(-44, -24, u), 1.56), at=c+V((0, 0, -.06)), lens=60, f=1.9, focus=H.eyes().lerp(I.eyes(), k), light=(c+V((-.2, -1.3, .35)), c, 15, "#ffd0a0"))
@shot("S45", 108.07, 112.94, "roof", "From her eye to the whole city", "My universe is lit by you", "Iris macro to extreme wide, one take", "Eye level to 40 m up", "Exponential pull-out: iris, face, both, terrace, hill, town of lights, lantern sky", "90 to 18 mm", "Warm centre, cool edges at every scale", "Longest shot, lands on accent 112.94")
def _(E, I, H, t, u):
    stand(H, (0, 0, 0), 0); H.look(V((0, -5, 1.62)), .3, 1); stand(I, (.33, .22, 0), -28); I.look(H.eyes(), .7); I.hand("R", H.w("spine02")+V((-.03, .17, 0)), (-1, 0, .1), (0, 1, 0), 14, elbow=(-.5, 1, -.4)); alive(H, t, dict(soft=1-ss(.15, .4, u), smile=ss(.15, .4, u)), 2, (1.5,)); alive(I, t, dict(tender=1), 1); H.dr = dict(wind=V((.6, .2, .1))); sky_l(E, t); e = H.w("eye.R")+V((0, -.012, 0)); D = math.exp(lp(math.log(.07), math.log(58), ease(u*1.02)**.92)); k = ss(.5, 30, D); el = R(lp(0, 36, k)); return dict(cam=e+V((.0+.16*min(1, D), -D*math.cos(el), D*math.sin(el))), at=e.lerp(V((0, 6, -3)), ss(.3, 26, D)), lens=lp(70, 22, ss(.1, 6, D)), f=lp(4, 11, ss(.07, 3, D)), focus=e, light=(e+V((-.5, -.9, .3)), e, 8*(1-ss(4, 9, D))+.01, "#ffd0a0"))
@shot("S46", 112.94, 115.38, "garden", "Lifted", "Universe line resolves", "Low full figure", "Below the hip, looking up", "Quarter orbit as he lifts and turns her against the sky", "24 mm", "Sun behind her, skirt as a crimson sail", "Petal blows to lens, 115.38")
def _(E, I, H, t, u):
    a = 60+62*ease(u); c = V((1.65, -18, 0)); put(I, c, a); I.stand(); up = .34*math.sin(math.pi*min(1, u*1.05))**.7; f = V((math.sin(R(a)), -math.cos(R(a)), 0)); put(H, c+f*.47+V((0, 0, up)), a+180); H.stand(); H.P.rot("spine02", x=8); s = V((f.y, -f.x, 0)); [I.hand(S_, H.w("spine04")+s*x-f*.05, (f+V((0, 0, .5))), s*(1 if x > 0 else -1), 16) for S_, x in (("R", .15), ("L", -.15))]; [H.hand(S_, I.w("clavicle."+("L" if S_ == "R" else "R"))+f*-.02+V((0, 0, .06))+s*x, -f, (0, 0, 1), 16) for S_, x in (("R", -.10), ("L", .10))]; I.look(H.eyes(), .8); H.look(I.eyes(), .8); alive(I, t, dict(joy=.8), 1); alive(H, t, dict(joy=1), 2); H.dr = dict(turn=R(28)*math.sin(math.pi*u), lift=.02, wind=V((.5, 0, .1))); rain(E, t, ((-1, 4.5), (-21, -15), (.2, 5)), 130, 12, .4, key="r46"); return dict(cam=orb((c.x, c.y), 2.7, lp(-62, -12, u), .62), at=c+V((0, 0, 1.24)), lens=27, f=4, focus=H.w("head"))
# ================================================================ IX. The seat is no longer empty
@shot("S47", 115.38, 117.80, "haveli", "The petal comes home", "'My search...'", "Extreme close-up", "Seat level, same as shot one", "Exact reverse of the opening frame; her hand settles over the petal, his over hers", "60 mm", "Golden instead of blue", "Match on action")
def _(E, I, H, t, u):
    s = swing(E, t, 2.2); couple_seat(I, H, s, t, u); H.dr["seat"] = seat_m(E); r = 1-ease(u*2.4); petal(E, s+V((-.13*r, -.17-.05*r, .012+.25*r)), (R(4)+3*(1-ease(u*2.4)), .05, .7), 1.); p = s+V((.0, -.15, .02)); return dict(cam=p+V((lp(.03, .0, u), lp(-.42, -.60, u), lp(.20, .27, u))), at=p+V((0, 0, .025)), lens=52, f=2.6, focus=p+V((0, .0, .02)))
@shot("S48", 117.80, 120.98, "haveli", "Nothing missing", "Final phrase and last note", "Medium to extreme wide", "Eye level rising to the opening height", "The opening pull-back repeated, now with two people and all the colour", "40 to 21 mm", "Golden hour, petals falling", "Soft fade on the last 0.6 s with the audio")
def _(E, I, H, t, u):
    s = swing(E, t+2.42, 2.2); couple_seat(I, H, s, t+2.42, 1.); H.dr["seat"] = seat_m(E); petal(E, s, (0, 0, 0), 0); rain(E, t, ((-5, 5), (-6, 5), (.0, 7)), 420, 3); k = ease(u*1.02); q = k**1.6; return dict(cam=s+V((lp(.1, 0, q), lp(-1.9, -6.1, q), lp(.75, 4.0, q))), at=mv(s+V((0, .05, .72)), (0, .2, 1.05), q), lens=lp(38, 20, q**.7), f=lp(3, 8, q), focus=I.w("head").lerp(H.w("head"), .5))
# ================================================================ X. THE LAST VERSE - what I searched for stays
@shot("S49", 121.00, 123.40, "baoli", "He searches the old stepwell", "My search", "Close to extreme wide", "Over the green water, rising", "Pulls back from him until the zigzag stairs fill the frame; she is already there, higher up", "32 to 20 mm", "Morning sun on carved sandstone, lamps on the ledges", "Push on")
def _(E, I, H, t, u):
    walk(I, (-1.9, 5.48, .16), 90, t+.2, .62, .52, 2, look=(22*math.sin(1+t*2.2), -8)); alive(I, t, dict(longing=.4, wonder=.5), 1); walk(H, (2.7, 7.58, 2.76), -90, t+.4, .62, .46, 0, .12); H.look(I.w("head"), .5); alive(H, t, dict(smile=1), 2); H.dr["wind"] = V((.7, -.3, .2)); rain(E, t, ((-7, 7), (-6, 6), (0, 9)), 160, 9, .4, key="r49"); h = I.w("head"); k = ease(u*1.02); return dict(cam=mv((h.x+.7, 2.7, 1.75), (0, -8.2, 4.6), k), at=mv(h+V((0, 0, -.1)), (0, 6.4, 4.3), k), lens=lp(30, 21, k), f=lp(2.8, 8, k), focus=h)
@shot("S62", 123.40, 125.83, "baoli", "He looks up, and there she is", "Your charm", "Medium two-shot in height", "Low behind his shoulder, looking up the steps", "Rises over his shoulder towards her", "35 mm", "Sun on her from above, flames at her feet", "Flare to flame")
def _(E, I, H, t, u):
    stand(I, (-.46, 5.42, .16), 176); stand(H, (.05, 6.42, 1.46), -6); I.look(H.eyes(), .8*ss(.1, .4, u)); H.look(I.eyes(), .7); H.P.rot("spine02", x=5); alive(I, t, dict(wonder=1), 1); alive(H, t, dict(smile=1, soft=.3), 2, (1.,)); H.dr = dict(wind=V((.8, -.3, .15))); rain(E, t, ((-3, 3), (3, 7), (0, 6)), 110, 9, .4, key="r62"); k = ease(u); return dict(cam=V((lp(.75, .45, k), lp(3.3, 4.0, k), lp(1.25, 1.75, k))), at=mv((-.15, 6., 1.95), (.02, 6.4, 2.65), k), lens=lp(27, 33, k), f=2.8, focus=H.eyes())
@shot("S50", 123.40, 125.90, "sheesh", "She turns to him", "Your charm", "Close-up", "Eye level", "Her turn finishes on the lens, hair and dupatta arrive a beat later", "65 mm", "A thousand small mirrors, each holding a flame", "Curtain whip", "M")
def _(E, I, H, t, u):
    stand(H, (0, 0, 0), lp(-165, 8, snap(u*1.15, 2.6))); H.look(V((.1, -3, 1.60)), .7*ss(.25, .6, u)); alive(H, t, dict(smile=ss(.35, .7, u), joy=.12*ss(.55, .9, u), soft=.4), 2, (.5,)); H.dr = dict(turn=2.0*(1-ss(.35, .8, u)), wind=V((.8, .3, .2))); h = H.w("head"); return dict(cam=V((lp(.45, .07, u), lp(-2.1, -1.75, u), 1.50)), at=h+V((0, 0, -.07)), lens=46, f=2.2, focus=H.eyes())
@shot("S51", 125.90, 128.65, "sheesh", "Found", "Let it remain", "Close two-shot", "Eye level", "Slow half orbit, foreheads almost touching, the mirrors turning behind them", "60 mm", "Warm flames near and far", "Flare to flame")
def _(E, I, H, t, u):
    d = pair(I, H, t, .44, (0, 0, 0), 90, 5); hold(I, H, d, 1.12); I.look(H.eyes()-V((0, 0, .03)), .8); H.look(I.eyes(), .7); alive(I, t, dict(tender=1, smile=.3*u), 1, (1.1,), None, ss(.65, .85, u)); alive(H, t, dict(tender=.7, smile=.6*u), 2, (.7,), None, ss(.55, .75, u)); H.dr = dict(wind=V((.5, .2, .1))); c = (I.w("head")+H.w("head"))/2; return dict(cam=orb((0, 0), 1.75, lp(-34, 16, ease(u)), 1.50), at=c+V((0, 0, -.08)), lens=42, f=2.2, focus=H.eyes())
@shot("S52", 128.65, 132.03, "lake", "One flame, two pairs of hands", "God grant that this madness remains", "Medium two-shot", "From the water, just below the eyes", "Slow push as they lift one lamp together", "45 mm", "Dusk behind, flame on both faces", "Tilt down to the water")
def _(E, I, H, t, u):
    boat(E, t, (3.6, -8, 0), 60); stand(I, (.27, 3.9, 1.02), -22); stand(H, (-.27, 3.9, 1.02), 22); p = V((0, 3.52, 1.02+lp(1.10, 1.22, ease(u)))); I.hand("R", p+V((.095, .085, -.062)), (-1, -.30, .05), (0, 0, -1), 10, elbow=(-.3, .6, -1)); I.hand("L", p+V((.182, -.015, -.040)), (-1, -.05, .05), (0, 0, -1), 12, elbow=(.8, .3, -1)); H.hand("L", p+V((-.095, .085, -.052)), (1, -.30, .05), (0, 0, -1), 10, elbow=(.3, .6, -1)); H.hand("R", p+V((-.120, -.020, -.046)), (1, -.05, .05), (0, 0, -1), 12, elbow=(-.8, .3, -1))
    diya1(E, p); k = ss(.3, .55, u); I.look(p, .7*(1-.4*k)); H.look(p, .7*(1-.4*k)); alive(I, t, dict(tender=1), 1, (), None, k); alive(H, t, dict(soft=1), 2, (), None, k); H.dr = dict(wind=V((.7, .3, .1))); return dict(cam=V((lp(-.35, .15, ease(u)), lp(1.5, 1.95, ease(u)), 2.42)), at=V((0, 3.9, 2.42)), lens=33, f=2.6, focus=H.eyes(), sun=(82, 176, 2.6), light=(p+V((0, -.05, .10)), V((0, 3.9, 2.6)), 9, "#ffb060"))
@shot("S53", 132.03, 134.05, "mustard", "Hand in hand", "Your faithfulness", "Close on their hands", "Hip height, following", "Follows their joined hands along the path through the mustard", "45 mm", "Sun between them", "Flower wipe")
def _(E, I, H, t, u):
    walk(I, (.33, -8.0, .0), 180, t+.2, .62, .50, 0, .02); walk(H, (-.33, -8.0, .0), 180, t+.2, .62, .50, 0, .02); alive(I, t, dict(smile=1), 1); alive(H, t, dict(smile=1), 2); y = I.w("spine02").y; m = V((-.03, y+.03+.03*math.sin(t*5), .83)); I.hand("L", m+V((.040, .017, .055)), (-.50, 0, -1), (.15, 1, 0), 34, elbow=(-.1, -1, -.2)); H.hand("R", m+V((-.036, -.017, .055)), (.50, 0, -1), (-.15, -1, 0), 40, elbow=(.1, -1, -.2)); H.dr["wind"] = V((.2, -.4, .1)); return dict(cam=V((lp(-.22, .02, u), y-lp(.95, 1.25, u), lp(.80, .93, u))), at=V((0, y+.3, lp(.84, .95, u))), lens=40, f=2.6, focus=m)
@shot("S54", 134.05, 136.49, "haveli", "Higher", "Closing music", "Medium, on the swing's arc", "Seat height, moving with her", "She swings into the lens, laughing; he pushes from behind", "28 mm", "Golden court, petals in the air", "Petal wipe")
def _(E, I, H, t, u):
    a = R(20*math.sin(2.55*t-1.35)); E["pivot"].rotation_euler[0] = a; q = V((0, 2.38*math.sin(a), 2.96-2.38*math.cos(a))); s = q; sit(H, s+V((0, -.15, -.56)), 0); H.P.rot("spine02", x=-4); alive(H, t, dict(joy=1), 2); H.look(V((.3, -4.5, 1.4)), .6); H.dr = dict(wind=V((.2, 2.2*math.cos(2.55*t-1.35), .3)), seat=seat_m(E)); b = max(0, s.y); stand(I, (0, 1.25, 0), 0); I.P.rot("spine02", x=8); [I.hand(S_, V((x, lp(.72, .86, min(1, b*2)), 1.22)), (0, -1, .5), (0, -.4, -1), 8) for S_, x in (("L", .17), ("R", -.17))]; I.look(H.w("head"), .6); alive(I, t, dict(smile=1), 1); rain(E, t, ((-4, 4), (-5, 4), (0, 6)), 260, 3, key="rn54"); return dict(cam=V((lp(.75, .30, ease(u)), s.y*.35-2.35, .92)), at=V((0, s.y*.5, 1.12)), lens=26, f=3.5, focus=H.w("head"), roll=lp(-4, 3, u))
@shot("S55", 136.03, 138.45, "mustard", "Round and round", "You are the reason", "Full figure", "Low, circling against them", "They lean back and spin, holding both hands", "24 mm", "Sun crosses between them", "Carries the spin on")
def _(E, I, H, t, u):
    a = -100+250*u; d = pair(I, H, t, .98, (0, -12, 0), a, -9); m = (I.w("spine03")+H.w("spine03"))/2; s = V((d.y, -d.x, 0)); m.z = 1.20; [I.hand(S_, m+s*.12*q+d*.075, -d+V((0, 0, .1)), (0, 0, 1), 36) for S_, q in (("R", -1), ("L", 1))]; [H.hand(S_, m+s*.12*q-d*.085-V((0, 0, .03)), d, (0, 0, -1), 30) for S_, q in (("R", 1), ("L", -1))]; I.look(H.eyes(), .8); H.look(I.eyes(), .8); alive(I, t, dict(joy=1), 1); alive(H, t, dict(joy=1), 2); H.dr = dict(turn=1.9, lift=.05); return dict(cam=orb((0, -12), 2.55, lp(16, -40, u), 1.35), at=V((0, -12, 1.18)), lens=24, f=4, focus=(0, -12, 1.4), roll=lp(-4, 4, u))
@shot("S58", 142.09, 145.18, "camp", "Waltz in the desert camp", "Your gathering", "Full figure", "Knee height", "Orbits against their turn inside a ring of lanterns", "24 mm", "Moon, lit tents, lanterns on the sand", "Lantern glow")
def _(E, I, H, t, u):
    a = lp(-50, 120, u); d = pair(I, H, t, .46, (0, .1, 0), a, 2); s = V((d.y, -d.x, 0)); hb = H.w("spine02"); I.hand("R", hb+s*.10-d*.135, (s*-.9+V((0, 0, .25))), d, 12, elbow=(-1, .2, -.4)); H.hand("L", I.w("clavicle.R")+s*-.06-d*.03+V((0, 0, .04)), d+V((0, 0, .2)), (0, 0, -1), 14); w = (I.w("spine04")+H.w("spine04"))/2+s*.50; w.z = 1.42; I.hand("L", w+d*.02, s-d*.2+V((0, 0, .4)), -d+V((0, 0, .3)), 34); H.hand("R", w-d*.03+V((0, 0, .02)), s+d*.2+V((0, 0, .4)), d, 34); I.look(H.eyes(), .8); H.look(I.eyes(), .8); alive(I, t, dict(smile=1), 1); alive(H, t, dict(joy=.6, smile=.4), 2); H.dr = dict(turn=.9, lift=.06, wind=V((.4, .1, .05))); return dict(cam=orb((0, .1), 2.75, lp(26, -18, ease(u)), .50), at=V((0, .1, 1.18)), lens=23, f=3.5, focus=H.w("head"), light=((-1.6, -2.6, 2.0), (0, 0, 1.2), 34, "#ffd6ae"))
@shot("S59", 144.65, 147.59, "lake", "Held, with the whole lake behind", "You, in such a way, in my life", "Medium two-shot", "From the steps above, over the water", "Quarter orbit around the embrace", "40 mm", "Last sun over the water palace", "Pull back")
def _(E, I, H, t, u):
    boat(E, t, (2.2, -14, 0), 70); d = pair(I, H, t, .40, (0, 3.9, 1.02), 90, 5); embrace(I, H, d); I.look(H.eyes()+V((0, 0, -.02)), .5); H.look(I.eyes()-V((0, 0, .15)), .6); alive(I, t, dict(tender=1), 1, (), None, ss(.3, .5, u)); alive(H, t, dict(tender=1, smile=.5), 2, (), None, ss(.2, .4, u)); H.dr = dict(wind=V((1.0, -.3, .1))); return dict(cam=orb((0, 3.9), lp(2.0, 2.4, u), lp(150, 196, ease(u)), 2.62), at=V((0, 3.9, 2.32)), lens=33, f=3.2, focus=H.w("head"))
@shot("S60", 147.59, 151.61, "lake", "SHAAMIL, in floating lamps", "Part of me", "Wide with word", "High over the steps, looking down on the water", "Rises from one floating lamp until the word can be read, the two of them at the water's edge", "24 mm", "Evening. The word is made only of small flames on black water", "Dissolve on the last word")
def _(E, I, H, t, u):
    SHOWN.update(("sh", "shb"))
    if "sh" not in E:
        P = W.inside("शामिल", 4.3, .21, jit=.08); P = np.c_[-P[:, 0], -7.4-P[:, 1]*1.75, np.full(len(P), .0)]; E["shP"] = P; c, f = W.diya(); c.scale = f.scale = (1, 1, 1); E["shb"] = W.scatter("shb", P, W.protos("shbp", [c]), np.full(len(P), 1.5), tilt=0.); E["sh"] = W.scatter("sh", P, W.protos("shfp", [f]), np.full(len(P), 2.1), tilt=.0)
    P = E["shP"]+np.c_[.03*np.sin(t*.9+E["shP"][:, 1]*2), .03*np.cos(t*.8+E["shP"][:, 0]*2), .012*np.sin(t*2+E["shP"][:, 0]*3)]; [W.move_points(E[k], P) for k in ("sh", "shb")]
    boat(E, t, (0, -34, 0), 90); stand(I, (.27, 3.05, .69), 0); stand(H, (-.25, 3.05, .69), 0); H.P.rot("neck01", y=12); H.look(V((0, -7, 0)), .4); I.look(V((0, -7, 0)), .4); alive(I, t, dict(smile=1), 1); alive(H, t, dict(smile=1), 2); H.dr = dict(wind=V((.6, .2, .1))); k = ease(min(1, u*1.35)); return dict(cam=V((0, lp(-2.6, 6.2, k), lp(.9, 10.2, k))), at=V((0, lp(-6.0, -4.6, k), lp(.0, .0, k))), lens=lp(30, 25, k), f=lp(3.5, 9, k), focus=(0, lp(-5.4, -6.5, k), 0), sun=(86, 170, .5))
@shot("S63", 160.00, 162.46, "sheesh", "The still centre", "Your charm", "Top-down full figure", "From the dome, straight down", "Slow turn against her turn; rings of flame around the skirt", "20 mm", "Two rings of oil lamps", "Rotation carries over", "M")
def _(E, I, H, t, u):
    a = 40+330*u; put(H, (0, 0, 0), a); H.stand(); arms_out(H, .9); alive(H, t, dict(joy=1), 2); H.dr = dict(turn=3.0, lift=.10); b = lp(10, -22, u); return dict(cam=V((0, .02, lp(4.1, 3.55, ease(u)))), at=V((0, 0, 0)), up=(math.sin(R(b)), math.cos(R(b)), 0), lens=22, f=6, focus=(0, 0, 1.2), light=((.6, -.8, 3.0), (0, 0, .9), 60, "#ffe0bc"))
def flakes(E, t, box, n=500, seed=3):
    SHOWN.add("snowfall"+str(n)); k = "snowfall"+str(n); P, Q = W.fall(t+20, n, box, seed, .55, (.35, -.1, 0))
    if k not in E: E[k] = W.scatter(k, P, E["flakes"], (.6, 1.5), tilt=0)
    W.move_points(E[k], P)
@shot("S64", 163.00, 165.45, "snow", "First snow", "God grant", "Close-up", "Eye level", "Drifts in as she catches the snow in her palms and looks up", "60 mm", "Blue dusk, warm house light behind", "Breath of white", "M")
def _(E, I, H, t, u):
    stand(H, (0, -4, 0), lp(-26, -6, ease(u))); p = V((-.02, -4.36, lp(1.10, 1.20, ease(u)))); H.hand("R", p+V((-.07, .10, -.03)), (.55, -.75, .1), (0, .1, -1), 16); H.hand("L", p+V((.07, .10, -.03)), (-.55, -.75, .1), (0, .1, -1), 16); k = ss(.35, .7, u); H.look(p.lerp(V((.3, -6.5, 2.6)), k), .75); alive(H, t, dict(wonder=.7*k, smile=.5+.4*k, soft=.4), 2, (.6,)); H.dr = dict(wind=V((.5, .1, .05))); flakes(E, t, ((-3, 3), (-6.4, 1), (0, 4)), 420); e = H.eyes(); return dict(cam=e+V((lp(.45, .15, ease(u)), lp(-1.45, -1.25, u), -.10)), at=e+V((0, 0, -.13)), lens=lp(42, 47, u), f=2.2, focus=e)
@shot("S65", 166.00, 169.32, "snow", "The whole valley", "This madness", "Medium two-shot to extreme wide", "From beside them to high over the pines", "Explosive pull-back on the hit: two figures, clearing, forest, mountains", "35 to 20 mm", "Last pink light on the peaks, one lit house", "Push back in")
def _(E, I, H, t, u):
    a = 40*u; d = pair(I, H, t, .95, (0, -3, 0), 60+230*u, -7); m = (I.w("spine03")+H.w("spine03"))/2; s = V((d.y, -d.x, 0)); m.z = 1.18; [I.hand(S_, m+s*.12*q+d*.075, -d+V((0, 0, .1)), (0, 0, 1), 36) for S_, q in (("R", -1), ("L", 1))]; [H.hand(S_, m+s*.12*q-d*.085-V((0, 0, .03)), d, (0, 0, -1), 30) for S_, q in (("R", 1), ("L", -1))]; I.look(H.eyes(), .8); H.look(I.eyes(), .8); alive(I, t, dict(joy=1), 1); alive(H, t, dict(joy=1), 2); H.dr = dict(turn=1.6, lift=.05); flakes(E, t, ((-7, 7), (-16, 6), (0, 12)), 900, 5); k = snap(u*1.02, 3.); return dict(cam=V((lp(.5, 2.0, k), lp(-6.2, -25, k), lp(1.2, 15.5, k))), at=V((0, lp(-3, 14, k), lp(1.25, 7.0, k))), lens=lp(28, 20, k), f=8, focus=(0, -3, 1.4))
@shot("S66", 170.00, 172.90, "snow", "Warm in the snow", "May it remain", "Close two-shot", "Eye level", "Slow arc, snow in their hair, the lit house behind", "55 mm", "Cold blue air, warm window light", "Flower wipe")
def _(E, I, H, t, u):
    d = pair(I, H, t, .40, (0, -4, 0), 80, 5); embrace(I, H, d); I.look(H.eyes()+V((0, 0, -.02)), .5); H.look(I.eyes()-V((0, 0, .10)), .6); alive(I, t, dict(tender=1, smile=.4), 1, (), None, ss(.5, .7, u)); alive(H, t, dict(tender=.6, smile=.7), 2, (), None, ss(.35, .55, u)); H.dr = dict(wind=V((.5, .2, .05))); flakes(E, t, ((-3, 3), (-7, 1), (0, 4)), 420); return dict(cam=orb((0, -4), lp(1.9, 1.7, u), lp(-34, 14, ease(u)), 1.52), at=V((0, -4, 1.47)), lens=42, f=2.3, focus=H.w("head"))
@shot("S67", 173.00, 174.98, "mustard", "Into the yellow", "All my happiness", "Low wide", "Flower height, moving back", "They run at the lens, the field streaming past", "22 mm", "Low sun behind them", "Spin")
def _(E, I, H, t, u):
    run(I, (.34, 5.0, 0), 0, t+.1); alive(I, t, dict(joy=1), 1); walk(H, (-.30, 4.5, 0), 0, t+.27, .27, .62, 5, .2); alive(H, t, dict(joy=1), 2); H.dr["wind"] = V((.1, 1.2, .3)); y = H.w("head").y; return dict(cam=V((lp(-.45, .30, u), y-2.5, lp(.95, 1.15, u))), at=V((.02, y+.2, 1.22)), lens=24, f=4, focus=H.w("head"), roll=lp(-3, 3, u), light=(V((-.9, y-2.0, 2.1)), V((0, y, 1.2)), 70, "#ffe8c8"))
@shot("S68", 175.00, 177.22, "desert", "The same walk: desert", "Wherever I go", "Medium two-shot", "Chest height, moving back with them", "One stride carried through four places, same framing", "32 mm", "Huge sun sinking behind the dunes", "Match cut on their stride")
def _(E, I, H, t, u): return stroll(E, I, H, t, u, 0, -1.5, 0, "desert")
@shot("S69", 177.22, 178.73, "snow", "The same walk: snow", "It feels like", "Medium two-shot", "Chest height, moving back with them", "Same framing and stride", "32 mm", "Blue dusk", "Match cut on their stride")
def _(E, I, H, t, u): flakes(E, t, ((-3, 3), (-8, 1), (0, 4)), 420); return stroll(E, I, H, t, u, 0, -2.0, 0, "snow")
@shot("S70", 178.73, 179.97, "mustard", "The same walk: mustard", "Your gathering", "Medium two-shot", "Chest height, moving back with them", "Same framing and stride", "32 mm", "Low gold sun", "Match cut on their stride")
def _(E, I, H, t, u): return stroll(E, I, H, t, u, 0, 2.0, 0, "mustard")
@shot("S71", 179.97, 181.64, "sheesh", "The same walk: mirrors", "Your gathering", "Medium two-shot", "Chest height, moving back with them", "Same framing and stride", "32 mm", "Flames repeated without end", "Match cut on their stride")
def _(E, I, H, t, u): return stroll(E, I, H, t, u, 0, 1.3, 0, "sheesh")
@shot("S72", 182.00, 184.56, "desert", "Inside the sun", "Your gathering", "Full figures, silhouette", "Low on the sand", "Long lens, slow sideways drift; the sun is bigger than the two of them", "75 mm", "Backlight only", "Sun flares to lantern")
def _(E, I, H, t, u):
    d = pair(I, H, t, .56, (0, -1.0, 0), 90, 4); hold(I, H, d, 1.10); I.look(H.eyes(), .8); H.look(I.eyes(), .8); alive(I, t, dict(tender=1), 1); alive(H, t, dict(tender=1), 2); H.dr = dict(wind=V((1.5, .1, .25))); return dict(cam=V((lp(-1.25, -.55, u), -11.0, .34)), at=V((0, -1.0, 1.12)), lens=62, f=5.6, focus=(0, -1, 1.4), light=((0, 0, -9), (0, 0, -20), .01, "#ff9f58"))
# ---------------------------------------------------------------- shared set pieces
def seat_m(E): p = E["pivot"]; return Matrix.Translation(p.location)@p.rotation_euler.to_matrix().to_4x4()
def couple_seat(I, H, s, t, u):
    sit(I, s+V((-.30, 0, -.58)), 0); sit(H, s+V((.36, 0, -.58)), 0); k = ease(u*1.5); H.hand("R", s+V((.02, -.13, .050+.16*(1-k))), (.05, -1, -.12), (0, 0, 1), 8); I.hand("L", s+V((-.02, -.12, .085+.22*(1-ease(u*1.5-.4)))), (.12, -1, -.12), (0, 0, 1), 10); H.P.rot("neck01", y=12); I.P.rot("neck01", y=-6); I.look(H.eyes(), .6); H.look(s+V((-.6, -2.0, .75)), .4); alive(I, t, dict(smile=1), 1, (1.6,)); alive(H, t, dict(smile=1), 2, (.9,)); H.dr = dict(wind=V((.5, .2, .1)))
def stroll(E, I, H, t, u, x, y, z, st):
    """walking side by side towards the lens, hand in hand; the same framing in every place so the cuts match on the stride"""
    if st == "lane": lamps(E, -99)
    walk(I, (x+.31, y, z), 0, t+.2, .62, .55, 0, .02); walk(H, (x-.31, y, z), 0, t+.2, .4735, .42, 0, .02); h = I.w("spine02"); m = V((x-.03, h.y-.03, .83+z)); I.hand("R", m+V((.022, 0, .035)), (-.18, -.12, -1), (-1, 0, -.1), 30, elbow=(-.1, 1, -.2)); H.hand("L", m+V((-.022, 0, .035)), (.18, -.12, -1), (1, 0, -.1), 30, elbow=(.1, 1, -.2)); I.look(H.eyes()+V((0, -.5, 0)), .5); H.look(I.eyes()+V((0, -.6, 0)), .4); alive(I, t, dict(smile=1), 1); alive(H, t, dict(joy=.5, smile=.5), 2); H.dr["wind"] = V((.4, .6, .2)); return dict(cam=V((x+lp(-.16, .16, u), h.y-2.2, 1.22+z)), at=V((x, h.y, 1.24+z)), lens=29, f=3.2, focus=h+V((0, -.05, .3)))
def arms_out(A, k=1.):
    for S_, sg in (("L", 1), ("R", -1)): h = A.w("upperarm01."+S_); f = A.T.to_3x3(); A.hand(S_, h+f@V((sg*.50*k, -.10, .02)), f@V((sg, -.15, .12)), f@V((0, -.2, 1)), 12, elbow=f@V((0, .6, -1)))
def bob(t): return V((0, 0, .035*math.sin(1.7*t)))
def drapes(E, t, w, k=-1, dy=0.): [(c.__setattr__("location", (1.80, (i-4.5)*2.6+(dy if i == k else 0), 3.15)), ST.blow(c, t, w, i)) for i, c in enumerate(E["cur"])]
def boat(E, t, loc, rz): b = E["boat"]; b.location = V(loc)+bob(t); b.rotation_euler = (R(1.2*math.sin(1.3*t)), R(1.6*math.sin(1.7*t+.6)), R(rz)); n = E["water"].node_tree.nodes["flow"].inputs['Location']; n.default_value = (t*.10, t*.22, t*.18)
def sky_l(E, t, k=1.): P = E["sky"].copy(); i = np.arange(len(P)); P[:, 2] = -12+np.mod(P[:, 2]+12+t*(.35+.25*np.sin(i)), 54); P[:, 0] += np.sin(t*.4+i)*.4; W.move_points(E["lan"], P); (E["lan1"].__setattr__("location", (0, 0, -90)) if "lan1" in E and not E.get("keep") else None); E["keep"] = 0; (E["dy1"][0].__setattr__("location", (0, 0, -90)), E["dy1"][1].__setattr__("location", (0, 0, -90))) if "dy1" in E and not E.get("kd") else None; E["kd"] = 0; (wave(E, 480) if not E.get("kw") else None); E["kw"] = 0
def lan1(E, p, s=1.):
    SHOWN.add("lan1")
    if "lan1" not in E: E["lan1"] = W.lantern(k=5.)
    E["lan1"].location = p; E["lan1"].scale = (s*.8,)*3; E["keep"] = 1
def diya1(E, p):
    if "dy1" not in E: E["dy1"] = W.diya()
    [o.__setattr__("location", p) for o in E["dy1"]]; E["kd"] = 1
def wave(E, r): [(m.inputs[1].__setattr__("default_value", r), m.inputs[2].__setattr__("default_value", r+14)) for m in E["wave"]]; E["kw"] = 1
# ================================================================ THE EDIT
# Every shot is staged on its own clock (its place in the first recording, or after 121 s). The film is the list below: shot, start in film seconds, seconds skipped at the head of the shot.
# Song: tools/song_edit.py - the instrumental plays its tune once, then the full recording runs on to the end of the verse. 150 s.
DUR = 150.0; GAP = 23.65
CUT = [(s["id"], s["a"], 0) for s in S if s["a"] < 67.3]+[("S33", 68.37, 0), ("S39", 70.77, 0)]+[(s["id"], round(s["a"]-GAP, 2), 0) for s in S if 97 < s["a"] < 115]+[
    ("S49", 91.73, 0), ("S62", 94.13, 0), ("S50", 96.56, 0), ("S63", 99.06, 0), ("S51", 101.52, 0), ("S52", 104.27, 0), ("S64", 107.65, 0), ("S65", 110.09, 0), ("S66", 113.41, 0), ("S53", 116.29, 0), ("S67", 118.31, 0), ("S55", 120.29, 0),
    ("S68", 122.71, 0), ("S69", 124.93, 0), ("S70", 126.44, 0), ("S71", 127.68, 0), ("S72", 129.35, 0), ("S58", 131.91, 0), ("S59", 135.00, 0), ("S60", 137.94, 0), ("S54", 141.96, 0), ("S47", 144.40, 0), ("S48", 146.82, 0)]
def edit():
    """shots in film order: src = where the cut enters the shot's own clock, a and b = its place in the film"""
    D = {s["id"]: s for s in S}; R = []
    for (i, a, skip), b in zip(CUT, [c[1] for c in CUT[1:]]+[DUR]):
        s = D[i]; assert s["a"]+skip+b-a <= s["b"]+.012, (i, "needs", b-a, "has", s["b"]-s["a"]-skip); R.append(dict(s, src=round(s["a"]+skip, 3), a=a, b=b))
    return R
USE = {r["id"]: (r["src"], r["src"]+r["b"]-r["a"]) for r in edit()}; OUT = {s["id"] for s in S}-set(USE)
