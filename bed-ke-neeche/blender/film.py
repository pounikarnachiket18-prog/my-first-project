"""film.py SHOT,SHOT|all scale% spp step out : every shot of the film on the reference timing (24 fps).
Mouths follow LINES (speaker, start, end); replace those times with the recorded voices later."""
import json
import shots as X
from shots import *
from base import IMG
from rooms import lathe, chai
from thana import landline, handset, cradle, cord, KEYS, clock, set_clock
FPS = 24; DUR = 70.2
LINES = [("M", 600.1, 601.45), ("R", 610.1, 611.55), ("R", 0., 2.6), ("R", 4.2, 4.9), ("M", 9.6, 11.1), ("M", 13.2, 15.0), ("R", 18.9, 19.6), ("R", 20.5, 22.2), ("M", 22.7, 24.8), ("M", 29.3, 31.8), ("R", 32.3, 34.3), ("R", 43.0, 43.5), ("R", 44.0, 45.6), ("M", 46.0, 47.4), ("M", 47.7, 48.9), ("M", 51.0, 51.7), ("R", 58.1, 58.8), ("R", 59.5, 61.5), ("M", 400.1, 401.4), ("M", 401.6, 403.1), ("P", 431.15, 432.8), ("M", 440.1, 441.6), ("M", 441.8, 443.4), ("P", 450.1, 450.95), ("P", 451.1, 452.0), ("M", 300.1, 300.5), ("M", 300.75, 301.15), ("M", 301.4, 302.35)]
ss = lambda a, b, t: (lambda u: u*u*(3-2*u))(max(0., min(1., (t-a)/(b-a))))
lp = lambda a, b, u: V(a).lerp(V(b), u)
def wob(t, s=0., a=1.): return a*(math.sin(t*1.7+s*3.1)+.6*math.sin(t*2.9+s*5.3)+.3*math.sin(t*5.1+s))/1.9
def blink(t, s=0.):
    c = (t+s*1.37) % 2.9; return max(0., 1-abs(c-.10)/.085) if c < .2 else 0.
LIPS = json.load(open(os.path.join(base.B, "lips.json"))) if os.path.exists(os.path.join(base.B, "lips.json")) else {}
def talk(who, T):
    """mouth from the recorded voice (tools/voice.py); without a recording, from LINES"""
    if who in LIPS:
        m = {}
        for a, b, K in LIPS[who]:
            if a-.06 <= T <= b+.10:
                for o, w in ((-1, .22), (0, .56), (1, .22)):
                    i = int((T-a)*24+.5)+o
                    if 0 <= i < len(K) and K[i][1]: m[K[i][0]] = m.get(K[i][0], 0)+w*K[i][1]*.95
        if m or T < 600: return m      # the two opening lines are not recorded yet
    for w, a, b in LINES:
        if w == who and a <= T <= b:
            u = (T-a)*5.6; k = int(u); f = u-k; seq = "AaEAIaOaEaAIOaE"; e = math.sin(math.pi*f)**.7*min(1, (T-a)*9, (b-T)*9); return {seq[(k*7+int(a*3)) % len(seq)]: .95*e, "a": .15*min(1, (b-T)*9)}
    return {}
lerp = lambda a, b, u: a+(b-a)*u
def tphone(nm="TMP_ph", col="#a8242e"): return phone(nm, col)
def tear(a, S="R", col="#a8242e", nm="TMP_ph"): to_ear(a, S, tphone(nm+a.rig.name[:2], col), off=.088, d=.004, w=(.050, .018, -.050), curl=46)
def lamp(n, loc, at, e, size=.16, col=(.75, .9, 1.)):
    l = bpy.data.lights.new("TMP_"+n, 'AREA'); l.energy = e; l.size = size; l.color = col; o = link(bpy.data.objects.new("TMP_"+n, l)); o.location = loc; o.rotation_euler = (V(at)-V(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
def step(a, ph, L=.26):
    """walk legs; ph in cycles"""
    for S, o in (("L", 0.), ("R", .5)):
        p = (ph+o) % 1; r = a.P.rest["foot."+S].to_translation(); y, z = (L*(-.5+p/.55), 0) if p < .55 else (L*(.5-(p-.55)/.45), .09*math.sin(math.pi*(p-.55)/.45)); a.P.ik("upperleg01."+S, "lowerleg01."+S, "foot."+S, V((r.x*.75, r.y+y, r.z+z)), (0, -1, 0))
def power(t, *cuts):
    """bijli: 1 = on. stutters, dies, stutters back"""
    for a, b in cuts:
        if a-.25 <= t < a: return .25 if int((t-a+.25)*24) % 3 == 1 else .85
        if a <= t < b: return 0.
        if b <= t < b+.22: return .2 if int((t-b)*24) % 3 == 1 else .9
    return 1.
BASE = {}
def set_power(k, gl=True):
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.visible_glossy = gl
    for l in bpy.data.lights:
        if not l.name.startswith("TMP_"): l.energy = BASE.setdefault(l.name, l.energy)*(k if k > 0 else .10)
F = []
def sh(t0, t1, s, who): return lambda f: (F.append((f.__name__, t0, t1, s, who, f)), f)[1]
def hand_cam(fr, T, a=.005): c = V(fr["cam"]); fr["cam"] = tuple(c+V((wob(T, 1, a), 0, wob(T, 2, a)))); fr["at"] = tuple(V(fr["at"])+V((wob(T, 3, a), 0, wob(T, 4, a*.8)))); return fr
# ---------- bed and phone
PH0 = V((-.36, -.20, .0055))
def floor_phone(p, rz=.5): o = tphone(); o.matrix_world = Matrix.Translation(p)@Matrix.Rotation(rz, 4, 'Z')@Matrix.Rotation(-math.pi/2, 4, 'X'); lamp("g", p+V((-.10, .0, .05)), (-.66, .46, .28), 1.9); return o
def reach(A, hx): r = A["Riya"]; sit(r, (.40, -.10, 0), -1.25, seat=.16, lean=74, feet=-.20); r.look(V((1.6, -1.6, .8)), .5); r.mix({"nervous": .2}, {}, 0); r.hand("R", hx, (-1, .25, -.2), (0, -.3, 1), 18, elbow=(.2, -.4, .9))
def chor_bed(A, T, ex, gaze=(-.45, -2.6, .30), y=.46, x=1.02, bl=None): c = A["Chor"]; lying(c, (x, y, .235), .10); c.hand("L", (x-1.13, y-.29, .055), (-.55, -.85, -.10), (0, .1, 1), 16, elbow=(.5, -.2, .9)); c.look(V(gaze), .6, roll=wob(T, 5, 1.)); c.mix(ex, {}, blink(T, 2) if bl is None else bl); return c
def dark(y=.50):
    """nothing can be seen past this: only a hand comes out through it"""
    m = bpy.data.materials.get("dk") or M.simple("dk", (0, 0, 0), 1.); m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0; box("TMP_dark", (-.1, y, .238), (2.4, .01, .476), m, 0)
PHU = V((-.30, .20, .0055))
VO_HELLO = ((.15, .55), (.75, 1.15), (1.35, 1.80))      # Mummy's "hello... hello? Riya?" in o4
def live(c, talk_=False):
    """the call on the screen: c = seconds since the phone fell"""
    i = bpy.data.images.load(IMG(f"lc{max(0, min(7, int(c)))}{1+int(c*9) % 3 if talk_ else 0}"), check_existing=True)
    for m in bpy.data.materials:
        if m.name.endswith("_call"): [setattr(n, "image", i) for n in m.node_tree.nodes if n.type == 'TEX_IMAGE']
@sh(630., 632., "bedroom", ())
def o4(A, t, d, T):
    """close on the phone under the bed: Mummy is still on the line"""
    dark(); k = any(a <= t <= b for a, b in VO_HELLO); o = floor_phone(PHU+V((0, 0, .0006*math.sin(t*150)*k)), .30); live(1+t, k); lamp("s", PHU+V((.02, -.02, .22)), PHU, .25, .2, (.6, .9, 1.)); return hand_cam(dict(cam=lp(PHU+V((-.02, -.30, .30)), PHU+V((-.01, -.24, .25)), ss(0, d, t)), at=PHU+V((0, -.012, 0)), lens=50, f=5, focus=PHU, ev=.45), T, .002)
def thief(A, at, curl): c = A["Chor"]; lying(c, (.76, .74, .235), .10); c.hand("L", at, (1, -.42, -.16), (0, .1, 1), curl, elbow=(-1, .1, .5)); return c
@sh(0, 1.1, "bedroom", ("RIYA",))
def a01(A, t, d, T):
    """her hand feels about for it under the bed"""
    dark(); floor_phone(PHU, .5); live(3+t); reach(A, (-.02-.06*ss(.1, .5, t)+.05*math.sin(t*6), .06+.05*math.sin(t*5), .06+.012*math.sin(t*9))); return hand_cam(dict(cam=lp((-.50, -.74, .20), (-.47, -.68, .18), t/d), at=(-.22, .22, .13), lens=34, f=5, focus=PHU, ev=.55), T, .003)
@sh(1.1, 2.7, "bedroom", ("CHOR",))
def a02(A, t, d, T):
    """a hand comes out of the dark and pushes the phone towards her"""
    dark(.41); u = ss(.75, 1.45, t); k = ss(.05, .65, t); q = V((.13*u, -.07*u, 0)); floor_phone(PHU+q, .5-.25*u); live(4.1+t); thief(A, V((-.52, .30, .06)).lerp(PHU+V((-.155, .05, .045)), k)+q, 12+10*math.sin(t*8)*(1-k)); return hand_cam(dict(cam=lp((-.40, -.50, .20), (-.36, -.42, .18), t/d), at=(-.27, .25, .075), lens=40, f=4, focus=PHU, ev=.5), T, .003)
@sh(2.7, 3.6, "bedroom", ("CHOR", "RIYA"))
def a03(A, t, d, T):
    """she takes it; the other hand is already slipping back into the dark"""
    dark(.41); u = ss(.05, .38, t); v = ss(.48, .9, t); w = ss(.0, .42, t); p = PHU+V((.13+.22*v, -.07-.14*v, .12*v)); floor_phone(p, .25); live(5.7+t); g = PHU+V((.13, -.07, 0))+V((.13, .0, .035)); reach(A, tuple(V((.06, -.02, .09)).lerp(g, u)+V((.22*v, -.14*v, .12*v)))); thief(A, (PHU+V((-.03, -.02, .045))).lerp(V((-.62, .34, .06)), w), 14); return dict(cam=(-.42, -.60, .19), at=(-.20, .20, .10), lens=36, f=5, focus=PHU, ev=.55)
# ---------- Riya on the bed
def rb(A, t, T, ex, at, gz=None, roll=-3, hold=True, lean=3, face=0.):
    r = A["Riya"]; sit(r, (0, .32, 0), face, seat=.66, lean=lean+wob(T, 1, .7), feet=-.38); r.look(V(at)+V((wob(T, 2, .05), 0, wob(T, 3, .03))), .8, roll=roll+wob(T, 4, 1.), gaze=V(gz)+V((wob(T*1.6, 6, .05), 0, 0)) if gz else None); r.mix(ex, talk("R", T), blink(T)); r.hand("L", (.20, -.06, .80), (-.2, -1, -.2), (.2, -.2, 1), 24)
    if hold: tear(r)
    return r
def cu(r, a, b, u, lens=42, dz=-.07, **k): e = V((-.01, .22, 1.34)); e = r.eyes() if r else e; return dict(cam=lp(a, b, u), at=(e.x*.6-.03, e.y, e.z*.6+1.335*.4+dz), lens=lens, f=2.8, focus=e, ev=.35, **k)
SLIP = 1.95
@sh(610., 612.75, "bedroom", ("RIYA",))
def o2(A, t, d, T):
    """talking to Mummy before bed; the phone slips out of her hand"""
    q = t-SLIP; g = max(0, q); r = rb(A, t, T, {"warm": .8*(1-ss(SLIP-.12, SLIP+.08, t)), "shock": .75*ss(SLIP, SLIP+.2, t)}, (-.30, -2., 1.28-.9*ss(SLIP+.13, SLIP+.43, t)), (-.3, -2., 1.3) if t < .9 else ((.5, -1.6, 1.2) if t < SLIP-.07 else (-.22, -.5, .6)), roll=-3+2*math.sin(t*2), hold=q < 0)
    if q >= 0:
        o = tphone(); tear(r); bpy.context.view_layer.update(); M0 = bpy.data.objects["TMP_ph"+r.rig.name[:2]].matrix_world.copy() if "TMP_ph"+r.rig.name[:2] in bpy.data.objects else o.matrix_world.copy(); bpy.data.objects.remove(o); o = bpy.data.objects["TMP_ph"+r.rig.name[:2]]; z = 4.9*g*g; o.matrix_world = Matrix.Translation(M0.to_translation()+V((.16*g, -1.0*g, -z)))@Matrix.Rotation(7*g, 4, V((.7, .4, .2)))@M0.to_3x3().to_4x4(); h = ss(.08, .34, g); r.hand("R", V((-.13, .12, 1.27)).lerp(V((-.25, -.10, 1.10)), h), (-.1, -.9, -.5), (-.5, 0, .9), 10, elbow=(-.9, .1, -.5), thumb=5)
    return hand_cam(cu(r, (-.28, -1.02, 1.34), (-.24, -.98, 1.30), ss(0, d, t), 50, -.07), T)
@sh(620., 621., "bedroom", ())
def o3(A, t, d, T):
    """the phone hits the tiles and slides in under the bed"""
    a = .20; b = .40; x0 = V((-.16, -.34, 0))
    if t < a: p = x0+V((0, -.06*(a-t)/a, 1.25*(1-((t+.30)/(a+.30))**2))); R3 = Matrix.Rotation(6*(t-a), 4, V((.8, .5, .2)))@Matrix.Rotation(-1.1, 4, 'X')
    elif t < a+b: q = (t-a)/b; p = x0+V((-.05*q, .20*q, .0055+.34*q*(1-q)*.5)); R3 = Matrix.Rotation(.5+2.6*q, 4, 'Z')@Matrix.Rotation(-math.pi/2+1.3*math.sin(math.pi*q)*(1-q), 4, 'X')
    else: q = 1-(1-min(1, (t-a-b)/.36))**2; p = (x0+V((-.05, .20, .0055))).lerp(PHU, q); R3 = Matrix.Rotation(3.1+(.5+2*math.pi-3.1)*q, 4, 'Z')@Matrix.Rotation(-math.pi/2, 4, 'X')
    dark(); o = tphone(); live(t); o.matrix_world = Matrix.Translation(p)@R3; lamp("g", p+V((-.10, 0, .06)), (-.66, .46, .28), 1.2); sh_ = .012*math.exp(-9*max(0, t-a))*math.sin(t*90)*(t > a); return hand_cam(dict(cam=lp((-.62, -1.20, .24), (-.56, -1.08, .20), ss(0, d, t))+V((0, 0, sh_)), at=(-.22, .0, .15), lens=33, f=5, focus=(p.x, p.y, .03), ev=.55), T, .003)
@sh(3.6, 5.3, "bedroom", ("RIYA",))
def a04(A, t, d, T): r = rb(A, t, T, {"nervous": .25, "warm": .25}, (-.35, -2., 1.28)); return hand_cam(cu(r, (-.30, -1.0, 1.36), (-.27, -.94, 1.36), t/d, 40, -.10), T)
@sh(5.3, 8.3, "bedroom", ("RIYA",))
def a05(A, t, d, T):
    u = ss(0, .5, t); k = ss(1.4, 3., t); r = rb(A, t, T, {"nervous": .3+.5*k, "fear": .55*k}, (-.06, -.55, 1.02), (-.06, -.35, 1.02) if t < 3.3 else (-.3, -.7, .35), roll=-2, hold=False, lean=6); c = V((-.10, -.24, 1.02+.05*u+wob(T*2.5, 3, .003))); o = tphone(); R3 = Matrix.Rotation(math.pi, 4, 'Z')@Matrix.Rotation(math.radians(9), 4, 'X'); o.matrix_world = Matrix.Translation(c)@R3; r.hand("R", c+V((-.055, .012, -.115)), (.30, -.05, 1), (-.25, -1, .1), 34, elbow=(-.8, -.1, -.7), thumb=12); lamp("s", c+V((0, .03, .02)), r.eyes(), .75, .10); return hand_cam(cu(r, (-.10, -.98, 1.33), (-.08, -.80, 1.36), ss(0, d, t), 40, -.10), T)
@sh(8.3, 9.5, "bedroom", ("CHOR", "RIYA"))
def m01(A, t, d, T):
    """the almirah mirror: Riya on the bed, and the man under it, looking at us"""
    r = rb(A, t, T, {"nervous": .5, "fear": .5*ss(.4, .8, t)}, (1.2, -1.7, 1.1), roll=2, hold=False, lean=8); o = tphone(); o.matrix_world = Matrix.Translation(V((.16, -.16, 1.0)))@Matrix.Rotation(math.pi, 4, 'Z'); r.hand("L", (.20, -.15, .90), (-.30, -.05, 1), (.25, -1, .1), 34, elbow=(.8, -.1, -.7)); u = ss(.35, .9, t); c = chor_bed(A, T, {"cold": 1., "knowing": .8*u}, gaze=lp((-.45, -2.6, .3), (1.9, -2.4, .9), u), y=.50, x=1.16, bl=0); lamp("m", (.5, -1.3, .25), (-.3, .3, .2), 7, .3, (.7, .85, 1.)); return hand_cam(dict(cam=lp((.02, -1.34, .66), (.14, -1.42, .58), ss(0, d, t)), at=lp((1.86, -2.38, .74), (1.80, -2.42, .64), ss(0, d, t)), lens=lerp(50, 68, ss(0, d, t)), f=9, focus=(4.4, -4.4, .9), ev=.7, gl=False), T, .003)
@sh(11.2, 12., "bedroom", ("RIYA",))
def a07(A, t, d, T): r = rb(A, t, T, {"fear": .9, "pleading": .3}, (-.2, -2., 1.3), lp((-.3, -1.5, 1.2), (-.9, -.7, .4), ss(.15, .4, t))); return hand_cam(cu(r, (-.10, -.78, 1.36), (-.10, -.70, 1.36), t/d, 46), T)
@sh(12., 13.1, "bedroom", ("CHOR",))
def a08(A, t, d, T):
    """what Riya sees when she looks down: a hand creeping out from under the bed"""
    u = ss(.05, .9, t); c = chor_bed(A, T, {"cold": 1.}, y=.34); c.hand("L", V((-.06, -.06, .055)).lerp(V((-.10, -.24, .050)), u), (.30, -1, -.16), (0, .1, 1), 7+9*math.sin(t*7), elbow=(.5, .5, .8)); lamp("h", (-.55, -.75, .75), (-.10, -.2, 0), 5, .18, (.75, .87, 1.)); return hand_cam(dict(cam=lp((-.16, -.62, 1.16), (-.14, -.58, .98), ss(0, d, t)), at=(-.10, -.20, .02), lens=32, f=4, focus=(-.10, -.25, .06), ev=.5), T, .005)
@sh(15.4, 22.7, "bedroom", ("RIYA",))
def a10(A, t, d, T):
    k = ss(0, 2.2, t); g = (-1.1, -.9, .55) if .9 < t < 1.9 or 4.5 < t < 5.0 else (-.25, -1.9, 1.28); r = rb(A, t, T, {"fear": .75-.25*ss(3, 3.6, t), "pleading": .35+.45*k}, (-.25, -2., 1.28), g, roll=-3+2*ss(3, 4, t)); return hand_cam(cu(r, (-.22, -.90, 1.36), (-.12, -.66, 1.355), ss(0, d, t), 42), T)
@sh(25.2, 27., "bedroom", ("RIYA",))
def a12(A, t, d, T):
    r = A["Riya"]; sit(r, (0, .32, 0), 0, seat=.66, lean=4, feet=-.38); r.look(V((.2, -3.4, 1.2)), .8); r.mix({}, {}, 0); tear(r); u = ss(0, d, t); lamp("w", (-.6, -1.2, 2.5), (-.1, -3.4, 1.3), 16, .8, (1., .86, .66)); return dict(cam=lp((.40, 1.34, 1.62), (.37, 1.20, 1.60), u), at=(.28, -1.6, 1.05), lens=30+3*u, f=6, focus=(.2, -3., 1.), ev=.75)
@sh(27., 29.3, "bedroom", ("RIYA",))
def a13(A, t, d, T): g = (.25, -3.4, 1.2) if t < 1.15 else (-.9, -.7, .4); r = rb(A, t, T, {"fear": .7, "nervous": .5}, (.25, -3., 1.3), g, roll=-2); e = r.eyes(); return hand_cam(dict(cam=lp((-.62, -.50, 1.36), (-.54, -.46, 1.36), t/d), at=(e.x, e.y-.02, e.z-.06), lens=40, f=2.8, focus=e, ev=.4), T)
@sh(32., 34.4, "bedroom", ("RIYA",))
def a15(A, t, d, T): r = rb(A, t, T, {"fear": .45, "pleading": .55, "warm": .25}, (-.3, -2., 1.28), (-.9, -.8, .5) if 1.2 < t < 1.6 else (-.3, -1.9, 1.28)); return hand_cam(cu(r, (-.24, -.86, 1.36), (-.20, -.80, 1.36), t/d), T)
# ---------- five steps
def walk(A, y, ph, ex, T, gz): r = A["Riya"]; stand(r, (.12, y, .012*math.cos(ph*4*math.pi)), 0, 2); step(r, ph); r.look(V((.1, -3.6, 1.45)), .8, roll=wob(T, 1, 1), gaze=V(gz)); r.mix(ex, {}, blink(T)); tear(r); r.hand("L", (.42, y-.05+.05*math.sin(ph*6.28), .84), (.15, -.3, -1), (1, 0, .1), 26); return r
@sh(34.4, 36.2, "bedroom", ("CHOR", "RIYA"))
def a16(A, t, d, T):
    u = ss(.4, 1.3, t); r = A["Riya"]; stand(r, (.16, -.34, -.30*(1-u)), 0, 26*(1-u))
    for S in "LR": q = r.P.rest["foot."+S].to_translation(); r.P.ik("upperleg01."+S, "lowerleg01."+S, "foot."+S, V((q.x*.9, q.y, q.z+.30*(1-u))), (0, -1, 0))
    r.look(V((.2, -3, 1.3)), .5); r.mix({}, {}, 0); c = chor_bed(A, T, {"cold": .9, "suspicious": .4}, gaze=lp((-.45, -2.6, .3), (.5, -.9, .9), ss(.6, 1.2, t)), bl=0); return dict(cam=lp((-.42, -1.32, .34), (-.40, -1.26, .33), t/d), at=(-.20, .3, .36), lens=31, f=5, focus=c.eyes(), ev=.6)
@sh(36.2, 38.4, "bedroom", ("CHOR", "RIYA"))
def a17(A, t, d, T): ph = t/1.1*.5; y = -.55-.52*t/1.1; r = walk(A, y, ph, {"fear": .75, "pleading": .4}, T, (.1, -3.6, 1.4) if t < 1.1 else (-1.1, -1.6, .9)); c = chor_bed(A, T, {"cold": 1.}, gaze=(.1, y-.2, .8), y=.46-.16*ss(.6, 2.2, t)); return hand_cam(dict(cam=lp((-.10, -3.0, 1.22), (-.08, -3.1, 1.28), t/d), at=(-.06, -.6, 1.00), lens=29, f=6, focus=r.eyes(), ev=.45), T)
@sh(38.4, 39.3, "bedroom", ("CHOR", "RIYA"))
def a18(A, t, d, T): r = walk(A, -1.62-.45*t, .25+t*.55, {"fear": .7}, T, (.1, -3.6, 1.4)); u = ss(0, .9, t); c = chor_bed(A, T, {"cold": 1., "angry": .3}, gaze=(.1, -2.4, .9), y=.28-.50*u, x=.98, bl=0); c.hand("L", (-.16, -.14-.50*u, .05), (-.2, -1, -.15), (0, .1, 1), 14, elbow=(.5, .5, .7)); return hand_cam(dict(cam=lp((-.52, -2.25, .17), (-.48, -2.05, .16), u), at=(-.40, -.3, .25), lens=32, f=4, focus=c.eyes(), ev=.6), T, .005)
@sh(39.3, 40., "bedroom", ("RIYA", "CHOR"))
def a19(A, t, d, T): r = walk(A, -1.72-.35*t, .1+t*.6, {"fear": .9, "pleading": .35}, T, (.3, -3.5, 1.35) if t < .25 else (-1.2, -1.9, 1.3)); c = A["Chor"]; stand(c, (-.34, -.95-.62*t, 0), .08, 6); step(c, .3+t*.7, .34); c.look(r.eyes(), .8, roll=-4); c.mix({"cold": 1., "angry": .5}, {}, 0); c.hand("R", (-.44, -1.15-.62*t, 1.0+.25*ss(0, .7, t)), (.3, -1, .1), (-.3, 0, 1), 24); return hand_cam(dict(cam=(-.01, -3.0-.3*t, 1.48), at=(-.03, -1.7, 1.38), lens=36, f=4, focus=r.eyes(), ev=.4), T, .012)
# ---------- corridor
def door(ang=0., bolt=1., rattle=0.): bpy.data.objects["cdoor"].rotation_euler[2] = math.pi-math.radians(ang)+rattle; bpy.data.objects["Bolt"].location.x = -.37-.085*bolt+.085; bpy.data.objects["Bolt"].location.x = -.335-.10*bolt
@sh(40., 40.5, "corridor", ("RIYA",))
def a20(A, t, d, T): u = ss(0, .42, t); door(62*(1-u), 0); r = A["Riya"]; stand(r, (.28, -.62, 0), math.pi-.35, 6); r.look(V((-.3, 0, 1.15)), .8); r.mix({"fear": .9}, {}, 0); a = math.radians(62*(1-u)); hd = V((.46-.82*math.cos(a), -.06+.82*math.sin(a), 1.05)); r.hand("R" if False else "L", hd if hd.y < .25 else V((-.1, .2, 1.05)), (-.3, 1, 0), (0, 0, 1), 46); return hand_cam(dict(cam=(.72, -1.95, 1.52), at=(-.02, 0, 1.22), lens=30, f=6, focus=(0, -.3, 1.2), ev=.4), T, .014)
@sh(40.5, 41.3, "corridor", ("RIYA",))
def a21(A, t, d, T): u = ss(.08, .30, t); door(0, u, .004*math.sin(t*60)*(t > .42)); r = A["Riya"]; stand(r, (.0, -.50, 0), math.pi, 2); x = -.305-.10*u; r.hand("L", (x+.080+.05*ss(.45, .8, t), -.125-.08*ss(.45, .8, t), 1.285), (-1, .45, .1), (.3, -1, .2), 52, elbow=(.6, -.6, -.6)); return dict(cam=(-.30, -.62, 1.36), at=(-.33, 0, 1.30), lens=34, f=4, focus=(-.36, -.05, 1.30), ev=.5)
@sh(41.3, 42.8, "corridor", ("RIYA",))
def a22(A, t, d, T): door(0, 1, .003*math.sin(t*70)*(math.sin(t*9) > .2)); u = ss(0, 1.1, t); r = A["Riya"]; stand(r, (.20, -.62-.42*u, 0), math.pi+.1, 1); step(r, -t*.55, .22*(1-u)+.02); r.look(V((-.2, 0, 1.2)), .8); r.mix({"fear": .9}, {"a": .3}, 0); return hand_cam(dict(cam=(.86, -2.15, 1.60), at=(-.05, -.2, 1.15), lens=29, f=6, focus=(.1, -.8, 1.3), ev=.4), T, .007)
def rd(A, T, loc, rz, ex, at, gz, roll=-3, lean=2): r = A["Riya"]; stand(r, loc, rz, lean+wob(T, 1, .6)); r.look(V(at)+V((wob(T, 2, .04), 0, wob(T, 3, .03))), .8, roll=roll+wob(T, 4, 1), gaze=V(gz)); r.mix(ex, talk("R", T), blink(T)); tear(r); return r
@sh(42.8, 46., "corridor", ("RIYA",))
def a23(A, t, d, T): door(); r = rd(A, T, (.10, -.50+.012*math.sin(t*5), 0), 0, {"nervous": .5*(1-ss(0, 1.5, t)), "warm": .55*ss(.4, 1.8, t), "pleading": .35}, (-.1, -2.6, 1.42), (-.1, -2.2, 1.42)); e = r.eyes(); return hand_cam(dict(cam=lp((-.10, -1.72, 1.46), (-.08, -1.60, 1.46), t/d), at=(.02, e.y, e.z-.07), lens=42, f=3, focus=e, ev=.35), T)
@sh(48.8, 50.2, "corridor", ("RIYA",))
def a25(A, t, d, T): door(); u = ss(.1, .9, t); r = rd(A, T, (-.86, -1.6, 0), math.pi/2+.35, {"warm": .35, "pleading": .4*(1-u)}, lp((.9, -1.9, 1.45), (.6, -1.9, 1.80), u), (.9, -1.9, 1.5), 4, -3); r.mix({"warm": .30, "pleading": .4}, {"a": .5*math.sin(math.pi*min(1, t/1.1))}, .95*ss(.15, .45, t)); e = r.eyes(); return hand_cam(dict(cam=(.38, -2.0, 1.46), at=(e.x+.02, e.y-.04, e.z-.05), lens=40, f=3, focus=e, ev=.45), T)
def saaya(A, x, y, ph, L=.28, lean=4): s = A["Saaya"]; stand(s, (x, y, 0), math.pi, lean); step(s, ph, L); return s
@sh(54.7, 62., "corridor", ("RIYA", "SAAYA"))
def a27(A, t, d, T):
    door(); k = ss(2.1, 3.1, t); m = ss(1.0, 2.6, t); n = ss(4.3, 6.9, t); pw = power(t, (1.75, 2.55), (6.15, 6.75)); a_, b_ = t > 2.2, t > 6.45; s = A["Saaya"]; stand(s, (-.34 if b_ else -.42, -2.72 if b_ else (-3.55 if a_ else -9.), 0), math.pi, 4+wob(T, 7, .5)); g = (.1, .2, 1.45) if t < 2.3 else ((-.9, .2, 1.45) if t < 3.2 or 5.6 < t < 6.2 else (.15, .2, 1.42)); r = rd(A, T, (.30, -1.75, 0), math.pi, {"shock": .5*(1-k), "fear": .35+.65*k, "pleading": .2+.35*k}, (.08, .4, 1.45), g); e = r.eyes(); return hand_cam(dict(cam=lp((.08, -.42, 1.50), (.10, -.56, 1.50), ss(0, d, t)), at=(.07, -1.8, 1.42), lens=34, f=6, focus=e, ev=.4, pw=pw), T, .004)
@sh(62., 63.8, "corridor", ())
def a28(A, t, d, T): q = sum(math.exp(-9*(t-x))*(t > x) for x in (.25, .55, 1.15, 1.4)); door(0, 1, .010*q*math.sin(t*95)); return dict(cam=lp((.10, -1.02, 1.28), (.02, -.86, 1.28), t/d), at=(-.22, 0, 1.24), lens=30, f=5, ev=.4)
@sh(63.8, 65.3, "corridor", ("RIYA", "SAAYA"))
def a29(A, t, d, T): door(); r = rd(A, T, (-.36, -2.0, 0), math.pi, {"fear": .9}, (.1, .4, 1.4), (-.6, .2, 1.4)); s = saaya(A, .0, -3.35+.28*t, t*.55, .22); return dict(cam=lp((.02, -1.02, 1.52), (-.02, -1.14, 1.52), t/d), at=(-.10, -3.2, 1.40), lens=36, f=3.5, focus=(-.26, -3.3, 1.5), ev=.5)
@sh(65.3, 67.3, "corridor", ("RIYA", "SAAYA"))
def a30(A, t, d, T): door(); saaya(A, -.34, -3.0+.1*t, .1, .05); r = rd(A, T, (.16, -1.55, 0), math.pi, {"fear": .9, "pleading": .7}, (.0, .4, 1.42), (-.9, .1, 1.45) if t < .9 else (1.0, .1, 1.4)); e = r.eyes(); return hand_cam(dict(cam=lp((.10, -.80, 1.48), (.10, -.90, 1.48), t/d), at=(e.x-.02, e.y, e.z-.05), lens=46, f=3, focus=e, ev=.4), T)
@sh(67.3, 70.2, "corridor", ("RIYA", "SAAYA"))
def a31(A, t, d, T): door(); u = ss(.2, 2.7, t); saaya(A, -.12, -2.95+.42*u, u*1.1, .24 if 0 < u < 1 else .03); r = rd(A, T, (.14, -1.9, 0), math.pi+.5, {"fear": 1.}, (-.5, -.2, 1.35), (-.9, -2.3, 1.4)); return dict(cam=lp((-.74, -.20, 2.12), (-.70, -.34, 2.06), t/d), at=(.06, -2.35, .92), lens=23, f=9, focus=r.eyes(), ev=.55)
# ---------- Mummy
def mm(A, T, ex, gz=(-.1, -1.6, 1.42), roll=3, lean=2, bl=None, other=False):
    m = A["Mummy"]; stand(m, (0, .25, 0), .06, lean+wob(T, 1, .6)); m.look(V((-.15, -1.6, 1.40))+V((wob(T, 2, .05), 0, wob(T, 3, .03))), .8, roll=roll+wob(T, 4, 1.2), gaze=V(gz)); m.mix(ex, talk("M", T), blink(T, 1) if bl is None else bl); tear(m, "R", "#1d3f6e")
    if other: p = V((.13, -.16, 1.14+.006*math.sin(T*9))); o = tphone("TMP_p2", "#26282c"); o.matrix_world = Matrix.Translation(p)@Matrix.Rotation(math.pi, 4, 'Z')@Matrix.Rotation(math.radians(35), 4, 'X'); m.hand("L", p+V((.055, .03, -.11)), (-.30, -.15, 1), (.25, -1, .1), 34, elbow=(.8, 0, -.7), thumb=10+14*abs(math.sin(T*7)))
    return m
def mc(m, a, b, u, lens=44, dz=-.06): e = m.eyes(); return dict(cam=lp(a, b, u), at=(.02, e.y, e.z*.5+1.39*.5+dz), lens=lens, f=3, focus=e, ev=.3)
def mshot(t0, t1, n, ex, a, b, lens=44, **k):
    def f(A, t, d, T): return hand_cam(mc(mm(A, T, ex(t), **{q: (v(t) if callable(v) else v) for q, v in k.items()}), a, b, ss(0, d, t), lens), T)
    f.__name__ = n; sh(t0, t1, "mother", ("MUMMY",))(f)
mshot(600., 601.8, "o1", lambda t: {"warm": .9}, (-.10, -1.20, 1.44), (-.10, -1.12, 1.44), 42)
mshot(9.5, 11.2, "a06", lambda t: {"nervous": .6, "shock": .25}, (-.10, -1.12, 1.44), (-.10, -1.05, 1.44))
mshot(13.1, 15.4, "a09", lambda t: {"fear": .45, "pleading": .7}, (-.10, -.92, 1.44), (-.08, -.80, 1.44))
mshot(22.7, 25.2, "a11", lambda t: {"fear": .5, "pleading": .4, "stern": .3}, (-.02, -1.50, 1.40), (-.02, -1.38, 1.40), 40, other=True, gz=lambda t: (.13, -.2, 1.15) if t < 1.2 else (-.1, -1.6, 1.42))
mshot(29.3, 32., "a14", lambda t: {"fear": .55, "stern": .5, "pleading": .3}, (-.10, -.90, 1.44), (-.08, -.78, 1.44), lean=6)
mshot(46., 48.8, "a24", lambda t: {"warm": .75*ss(0, .5, t), "pleading": .7}, (-.10, -.98, 1.44), (-.08, -.90, 1.44), bl=lambda t: .95*ss(.2, .4, t)*(1-ss(1.2, 1.45, t)))
mshot(50.2, 52., "a26", lambda t: {"warm": .5*(1-ss(.0, .4, t)), "fear": 1.*ss(.2, .6, t), "pleading": .4}, (-.10, -.98, 1.44), (-.06, -.76, 1.44), gz=lambda t: (.6, -1.6, 1.3) if t < .8 else (-.1, -1.6, 1.42))
# ---------- NEW: the guard sees it on the CCTV
def screen(T): k = max(0, min(CCN-1, int((T-52.)*12))); i = bpy.data.images.load(IMG(f"cctv{k:02d}"), check_existing=True); m = bpy.data.materials["cctv"]; [setattr(n, "image", i) for n in m.node_tree.nodes if n.type == 'TEX_IMAGE']
CCN = 33
def steam(p, T):
    for k in range(5): q = ((T*.55+k*.2) % 1); o = lathe("TMP_st", (p.x+.010*math.sin(q*7+k), p.y, p.z+.09+.13*q), [(0, -.014), (.010+.012*q, 0), (0, .014)], steam_m(), 10)
def steam_m():
    m = bpy.data.materials.get("steamy") or M.simple("steamy", (.9, .92, 1.), 1.); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .07; return m
@sh(52., 53.05, "cabin", ("GUARD",))
def g01(A, t, d, T):
    """chai stops half way to his mouth"""
    screen(T); g = A["Guard"]; u = ss(.25, .65, t); sit(g, (0, .05, 0), 0, seat=.50, lean=10+7*u, feet=-.35); g.look(V((.20, -.86, 1.0)), .7, roll=2+2*u, gaze=V((.20+.10*math.sin(t*9)*(1-u), -.86, 1.0))); g.mix({"suspicious": .5*(1-u), "shock": .75*u, "fear": .45*u}, {}, blink(T, 1)*(1-u)); e = g.eyes(); p = lp((-.055, e.y-.20, e.z-.19), (-.10, e.y-.27, e.z-.33), u)+V((0, 0, .002*math.sin(t*50)*u)); o = chai(); o.location = p; steam(p, T); g.hand("R", p+V((-.062, .060, .055)), (.55, -.80, .10), (.75, .45, 0), 44, elbow=(-.9, -.1, -.6), thumb=10); g.hand("L", (.24, -.52, .775), (.1, -1, -.05), UP, 14, elbow=(.9, .2, -.5)); return hand_cam(dict(cam=lp((-.34, -1.28, 1.30), (-.24, -1.12, 1.27), ss(0, d, t)), at=(.02, e.y, e.z-.10), lens=34, f=4, focus=e, ev=.45), T, .004)
@sh(53.05, 54.7, "cabin", ("GUARD",))
def g02(A, t, d, T):
    """over his shoulder: two men on the screen, the second one looks up at the camera"""
    screen(T); g = A["Guard"]; sit(g, (.02, .05, 0), 0, seat=.50, lean=17, feet=-.35); g.look(V((.20, -.86, 1.0)), .7); g.mix({"shock": .8}, {}, 0); g.hand("L", (.26, -.50, .775), (.1, -1, -.05), UP, 14, elbow=(.9, .2, -.5)); u = ss(.1, .5, t); g.hand("R", V((-.10, -.52, .80)).lerp(V((.02, -.70, 1.03)), u), (.45, -1, .1), (0, .2, 1), 30, elbow=(-.9, .2, -.5)); p = V((-.42, -.80, .757)); chai().location = p; steam(p, T); k = ss(0, d, t); return hand_cam(dict(cam=lp((.36, .10, 1.42), (.24, -.16, 1.10), k), at=lp((.17, -.86, .98), (.20, -.86, 1.0), k), lens=30, f=5, focus=(.2, -.86, 1.), ev=.35), T, .003)
# ---------- NEW: both of them understand at the same moment. Rendered at t=100 / t=200, joined as a split screen inserted at 62 s (see captions.py)
@sh(100., 102.5, "mother", ("MUMMY",))
def s01(A, t, d, T):
    """mummy: eyes, gasp, hand to mouth; the diya goes out behind her"""
    u = ss(.18, .42, t); h = ss(.55, .95, t); m = mm(A, T, {"pleading": .5*(1-u), "shock": 1.05*u, "fear": .8*u}, roll=3-5*u, lean=2-7*u+2*ss(.5, 2.4, t), bl=0 if t > .18 else .9*ss(.02, .1, t), gz=(-.1, -1.6, 1.42)); m.mix({"pleading": .5*(1-u), "shock": 1.05*u, "fear": .8*u}, {"A": .75*u*(1-.5*h)}, 0); e = m.eyes(); m.hand("L", V((.30, -.05, .95)).lerp(V((e.x+.085, e.y-.085, e.z-.175)), h), (-.55*h, -.1, 1), (-.25, 1, .1), 26, elbow=(.9, -.2, -.7))
    for o in bpy.data.objects:
        if o.name.startswith("flm"): o.hide_render = t > .95
    if t > .95: [steam(V((x, 1.262, 1.25)), T+x) for x in (-.52, -.33)]
    k = ss(.15, .5, t)*.7+.3*ss(.5, 2.5, t); return hand_cam(dict(cam=lp((-.12, -1.10, 1.44), (-.07, -.80, 1.46), k), at=(-.03, e.y, e.z-.05), lens=44, f=3.5, focus=e, ev=.3), T, .003+.010*u*(1-ss(.5, 1.1, t)))
@sh(200., 202.5, "corridor", ("RIYA", "SAAYA"))
def s02(A, t, d, T):
    """riya: hears the breath behind her"""
    door(); u = ss(.30, .55, t); saaya(A, -.30, -2.90+.10*ss(.9, 2.4, t), .1, .03); r = rd(A, T, (.10, -1.55, 0), math.pi, {"fear": .5*(1-u)+.9*u, "shock": 1.05*u}, (.02, .4, 1.42), (-.05, .1, 1.45) if t < 1.25 else (-1.0, .1, 1.42), lean=2-5*u); r.mix({"fear": .5+.4*u, "shock": 1.05*u}, {"A": .85*u*(1-.45*ss(1., 2., t))}, 0); e = r.eyes(); k = ss(.25, .6, t)*.7+.3*ss(.6, 2.5, t); return hand_cam(dict(cam=lp((.06, -.62, 1.48), (.06, -.82, 1.48), k), at=(e.x-.05, e.y, e.z-.04), lens=44, f=5, focus=e, ev=.45), T, .003+.010*u*(1-ss(.6, 1.2, t)))
@sh(300., 302.5, "mother", ("MUMMY",))
def s03(A, t, d, T):
    """mummy panics: turns this way and that, hand to her forehead, shouting into the phone"""
    for o in bpy.data.objects:
        if o.name.startswith('flm'): o.hide_render = True
    m = A["Mummy"]; x = .07*math.sin(t*3.6); stand(m, (x, .22+.03*math.sin(t*5), 0), .06+.22*math.sin(t*3.6+.6), 5+3*math.sin(t*4.4)); g = ss(1.25, 1.55, t); side = math.sin(t*5.2); m.look(lp((.9*side, -1.4, 1.30), (-.1, -1.6, 1.42), g), .8, roll=5*math.sin(t*4.1)+wob(T, 4, 2), gaze=lp((1.3*side, -1.4, 1.25), (-.1, -1.6, 1.42), g)); m.mix({"fear": 1., "pleading": .75, "shock": .25}, {k: min(1., v*1.15) for k, v in talk("M", T).items()}, .8*max(0, math.sin(t*6.5+1))**12); tear(m, "R", "#1d3f6e"); e = m.eyes(); k = ss(.15, .5, t)*(1-ss(1.35, 1.7, t))
    m.hand("L", V((.20+.03*math.sin(t*13), -.24, 1.20+.03*math.sin(t*11))).lerp(V((e.x+.10, e.y-.075, e.z+.015+.006*math.sin(t*30))), k), lp((-.25, -.4, 1), (-.75, .05, .8), k), lp((0, -1, .2), (-.2, 1, -.1), k), 22, elbow=(.95, -.2, -.5)); u = ss(0, d, t); return hand_cam(dict(cam=lp((-.10, -1.30, 1.43), (-.06, -.92, 1.45), u), at=(e.x*.5-.02, e.y, e.z*.5+1.39*.5-.08), lens=42, f=4, focus=e, ev=.3), T*2.2, .016)
# ---------- NEW: mummy dials 100 on the landline; replaces a11 in the film (order in edl.py)
LT = V((.06, -.26, .90))
def table(): box("TMP_tt", (.10, -.30, .875), (.74, .44, .03), M.simple("ttw", M.srgb("#6a3b22"), .4), .006); box("TMP_tc", (.10, -.30, .8925), (.60, .40, .004), M.simple("ttc", M.srgb("#efe9da"), .95), .001); [box("TMP_tb", (.10+i*.055, -.30+s*.185, .8948), (.030, .016, .0016), M.simple("ttr", M.srgb("#a8242e"), .9), 0) for i in range(-5, 6) for s in (-1, 1)]
@sh(400., 403.25, "mother", ("MUMMY",))
def p1(A, t, d, T):
    """beta, tu ghabra mat"""
    k = ss(1.35, 1.75, t); m = mm(A, T, {"pleading": .7*(1-.5*k), "warm": .45*(1-k), "fear": .35+.25*k, "stern": .35*k}, gz=lp((-.1, -1.6, 1.42), (.9, -1.2, 1.0), k*(1-ss(2.5, 2.8, t))), roll=3, lean=5); return hand_cam(mc(m, (-.10, -.98, 1.44), (-.07, -.80, 1.44), ss(0, d, t), 44), T, .006)
@sh(410., 412.75, "mother", ("MUMMY",))
def p2(A, t, d, T):
    """close on the landline: 1 . 0 . 0, riya's call still open on the mobile beside it"""
    PR = ((.55, "1"), (1.20, "0"), (1.85, "0")); n = sum(t >= a for a, _ in PR); down = next((k for a, k in PR if a <= t < a+.20), None); table(); w, hs = landline(LT, math.pi, lcd=n, down=down); hs.matrix_world = Matrix.Translation((.3, .05, 1.9)); key = lambda k: w@V((*KEYS[k], .047)); up = V((-.02, .03, .034))
    K = [(0, V((-.07, .05, .06))+key("1")), (.45, key("1")+up), (.55, key("1")), (.72, key("1")), (.84, key("1")+up), (1.10, key("0")+up), (1.20, key("0")), (1.37, key("0")), (1.48, key("0")+up*.8), (1.76, key("0")+up*.8), (1.85, key("0")), (2.02, key("0")), (2.35, V((-.07, .06, .06))+key("0")), (9, V((-.07, .06, .06))+key("0"))]; i = next(j for j in range(len(K)-1) if t < K[j+1][0]); tip = K[i][1].lerp(K[i+1][1], ss(K[i][0], K[i+1][0], t))
    m = A["Mummy"]; stand(m, (0, .28, 0), 0, 10); m.look(LT, .7); m.mix({"fear": .5}, {}, 0); m.press("R", tip, (.10, -.90, -.55), (.0, -.55, .85), 62, 10, elbow=(-.9, .3, -.4)); cord(w@V((-.095, .09, .02)), (.34, .10, 1.25), sag=.03)
    o = tphone("TMP_mb", "#1d3f6e"); o.matrix_world = Matrix.Translation((-.155, -.30, .9005))@Matrix.Rotation(math.pi-.25, 4, 'Z')@Matrix.Rotation(-math.pi/2, 4, 'X'); u = ss(0, d, t); return hand_cam(dict(cam=lp((.03, -.10, 1.36), (.03, -.15, 1.24), u), at=lp((.03, -.275, .90), (.03, -.27, .90), u), lens=lerp(30, 36, u), f=7, focus=key("5"), ev=.45), T, .003)
def beacon(T): a = int(T*7) % 4; [setattr(bpy.data.objects[n], "hide_render", not on) for n, on in (("beR", a in (0, 1)), ("beB", a in (2, 3)))]; lamp("bcn", (2.2, -4.6, 2.5), (.2, -1, 1.0), 120, .3, (1., .05, .03) if a in (0, 1) else (.05, .16, 1.))
@sh(420., 422., "thana", ("CONSTABLE",))
def p3(A, t, d, T):
    """the police station at night"""
    beacon(T); c = A["Constable"]; stand(c, (-1.12, -1.55, .20), .15+.1*ss(.6, 1.4, t), 0); c.look(V((lerp(-2., 1.2, ss(.5, 1.5, t)), -6, 1.5)), .7); c.mix({"stern": .3}, {}, blink(T)); c.hand("R", (-1.42, -1.72, 1.22), (.1, -.4, 1), (-1, 0, .1), 60, elbow=(-.8, .2, -.6)); box("TMP_lt", (-1.40, -1.80, 1.0), (.028, .028, 1.6), M.simple("tlathi", M.srgb("#a87843"), .6), .008); u = ss(0, d, t); return dict(cam=lp((-.50, -9.4, 1.25), (-.35, -8.3, 1.35), u), at=lp((.28, 0, 2.35), (.22, 0, 2.25), u), lens=27, f=11, focus=(0, -1.5, 1.5), ev=.7)
def insp(A, T, ex, at, roll=0, lean=4, up=0.): i = A["Inspector"]; (stand(i, (0, .62-.06*up, 0), 0, 6*up+3) if up >= 1 else sit(i, (0, .66, 0), 0, seat=.50, lean=lean, feet=-.30)); i.look(V(at), .8, roll=roll+wob(T, 4, 1.), gaze=V(at)); i.mix(ex, talk("P", T), blink(T, 3)); return i
PH = V((.43, .10, .752))
K3 = ("KAIDIA", "KAIDIB", "KAIDIC")
def kaidi(A, T, u=0., turn=0., far=False):
    """three men at the bars; u = how shocked they are"""
    for j, (n, x, y, lag) in enumerate((("Kaidia", -1.565, 2.20, 0.), ("Kaidib", -1.22, 2.27, .07), ("Kaidic", -.85, 2.20, .03))):
        a = A[n]; stand(a, (x, y-.03*u, 0), (.10, 0, -.10)[j], 2+4*u+wob(T, j, .6)); w = (-1.05, .3, 1.5); o = (-1.22 if j != 1 else (-.8 if turn > 0 else -1.5)); a.look(lp(V((w[0]+.5*(j-1), w[1], w[2]-.35*(1-u))), V((o, 1.9+.25*(j == 1), 1.52)), turn*.75), .75, roll=(6, -4, 5)[j]*(1-u)+wob(T, j+9, 1.5)); a.mix({"shock": 1.1*u, "fear": .35*u, "nervous": .25*(1-u)}, {("O", "A", "a")[j]: (.85, .75, .6)[j]*u}, (1-u)*max(blink(T, j), .45 if j == 2 else .15)*(u < .5))
        for S, sg in (("L", 1), ("R", -1)): bx = -1.85+.126*round((x+sg*.15+1.85)/.126); a.hand(S, (bx+sg*.030, 1.975, (1.27, 1.25, 1.30)[j]+.03*sg+.05*u), (-sg*.45, -.9, .25), (sg*.9, -.35, .2), 74, elbow=(sg*.7, .5, -.8), thumb=40)
@sh(460., 461.75, "kamra", K3)
def p7(A, t, d, T):
    """the men in the lock-up hear it too"""
    u = ss(.28, .48, t); kaidi(A, T, u, ss(1.05, 1.3, t)); k = ss(.22, .50, t)*.6+.4*t/d; return hand_cam(dict(cam=lp((-1.12, .42, 1.50), (-1.18, .66, 1.50), k), at=(-1.20, 2.1, 1.50), lens=38, f=6, focus=(-1.22, 2.15, 1.5), ev=.75), T, .003+.008*u*(1-ss(.5, 1., t)))
@sh(430., 434., "kamra", ("INSPECTOR", "CONSTABLE", *K3))
def p4(A, t, d, T):
    """the phone rings; he picks it up"""
    kaidi(A, T); k = ss(.50, .95, t); w, hs = landline(PH, .15, "#a8231c"); shake = .0025*math.sin(t*140)*(t < .42); i = insp(A, T, {"stern": .35, "suspicious": .35*ss(1.8, 2.6, t)}, lp((.43, -.1, .9), (-.25, -2., 1.3), ss(.55, 1.05, t)), lean=6-3*k); C = cradle(w); to_ear(i, "L", hs, off=.100, d=.012, w=(.052, .022, -.030), curl=50); E = hs.matrix_world.copy()
    if k < 1: q = C.to_quaternion().slerp(E.to_quaternion(), k); p = C.translation.lerp(E.translation, k)+V((.05, -.10, .06))*math.sin(math.pi*k); hs.matrix_world = Matrix.Translation(p+V((shake, 0, abs(shake))))@q.to_matrix().to_4x4(); g = ss(0, .42, t); wr = p+V((.02, .09, .075)); hh = V((.34, .16, .80)).lerp(wr, g); i.hand("L", hh.lerp(E.translation+V((.05, .02, -.03)), ss(.6, 1, k)), lp((-.1, -1, -.25), (-.1, -.2, .9), ss(.4, 1, k)), lp((0, .1, 1), (.9, .3, .1), ss(.4, 1, k)), 20+26*g, elbow=(.9, .2, -.6))
    cord(w@V((-.095, .09, .02)), hs.matrix_world@V((0, .01, -.10)), "#a8231c", .05); i.hand("R", (-.22, -.02, .775), (.2, -1, -.03), UP, 14, elbow=(-.9, .2, -.5)); c = A["Constable"]; stand(c, (1.02, 1.28, 0), -.5, 4); c.look(V((.9, .7, 1.1)) if t < .9 else V((0, .6, 1.3)), .7); c.mix({}, {}, blink(T, 5)); box("TMP_fl", (.90, 1.0, 1.16), (.24, .02, .32), M.simple("cfl", M.srgb("#b98a55"), .8), .003).rotation_euler = (-.9, 0, -.4); c.hand("L", (1.06, 1.02, 1.08), (-.6, -1, .2), (.6, -.2, -.6), 30); c.hand("R", (.80, 1.16, 1.06), (.6, -.9, .2), (-.6, -.2, -.6), 30)
    e = i.eyes(); u = ss(0, d, t); return hand_cam(dict(cam=lp((-.30, -2.05, 1.50), (-.20, -1.60, 1.40), u), at=lp((-.14, .5, 1.24), (-.12, .6, 1.22), u), lens=lerp(28, 33, u), f=7, focus=e, ev=.45), T, .004)
@sh(440., 443.5, "mother", ("MUMMY",))
def p5(A, t, d, T):
    """handset at one ear, riya's call held against her heart"""
    m = A["Mummy"]; stand(m, (.02*math.sin(t*2.6), .25, 0), .10+.05*math.sin(t*2.1), 5+wob(T, 1, 1.2)); k = ss(1.5, 1.8, t); m.look(V((.35-.45*k, -1.5, 1.32+.08*k)), .8, roll=4*math.sin(t*2.7)+wob(T, 4, 1.5), gaze=V((.5-.6*k, -1.5, 1.2+.2*k))); m.mix({"fear": .75, "pleading": .85}, talk("M", T), blink(T, 1)); hs = handset(); to_ear(m, "R", hs, off=.100, d=.012, w=(.052, .022, -.030), curl=50); cord(hs.matrix_world@V((0, .01, -.10)), (-.05, -.20, .78), sag=.04)
    p = V((.10, -.045, 1.16+.004*math.sin(T*17))); o = tphone("TMP_p2", "#1d3f6e"); o.matrix_world = Matrix.Translation(p)@Matrix.Rotation(.25, 4, 'Y')@Matrix.Rotation(-.12, 4, 'X')@Matrix.Rotation(math.pi, 4, 'Z'); m.hand("L", p+V((.085, -.035, -.055)), (-.8, -.25, .55), (.15, -1, .15), 30, elbow=(.9, -.1, -.7), thumb=14); return hand_cam(mc(m, (-.06, -1.34, 1.42), (-.06, -1.05, 1.43), ss(0, d, t), 42, -.10), T*1.5, .010)
@sh(450., 453.75, "kamra", ("INSPECTOR", "CONSTABLE", *K3))
def p6(A, t, d, T):
    """he is on his feet: gaadi nikaalo"""
    kaidi(A, T, ss(1.72, 1.95, t)); k = ss(1.48, 1.72, t); w, hs = landline(PH, .15, "#a8231c"); i = insp(A, T, {"stern": .75, "angry": .25*k}, lp((-.15, -2., 1.55), (.7, -1.2, 1.5), k), up=1); to_ear(i, "L", hs, off=.100, d=.012, w=(.052, .022, -.030), curl=50); cord(w@V((-.095, .09, .02)), hs.matrix_world@V((0, .01, -.10)), "#a8231c", .05); i.hand("R", V((-.24, .05, .80)).lerp(V((-.20, .18, 1.30)), k), lp((.1, -1, 0), (.55, -.85, .12), k), lp((0, 0, 1), (-.3, 0, 1), k), 12+45*k, elbow=(-.9, -.1, -.5), index=6)
    c = A["Constable"]; g = ss(2.65, 3.7, t); stand(c, (1.02+.85*g, 1.20-.35*g, 0), -.5+1.9*ss(2.4, 2.75, t), 4+6*g); step(c, g*1.3, .34 if g > 0 else .0); c.look(V((0, .6, 1.5)) if t < 2.45 else V((3, 0, 1.5)), .5+.3*ss(1.6, 1.85, t)); c.mix({"stern": .4, "shock": .5*ss(1.7, 1.85, t)}, {}, 0); e = i.eyes(); u = ss(0, d, t); return hand_cam(dict(cam=lp((-.42, -1.75, 1.50), (-.34, -1.50, 1.52), u), at=(-.06, .6, 1.40), lens=30, f=7, focus=e, ev=.45), T, .007)
F.sort(key=lambda q: q[1])
if __name__ == "__main__":
    ids, pc, spp, stp, out = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; os.makedirs(out, exist_ok=True); cur = None
    for n, t0, t1, s, who, f in sorted([q for q in F if ids == "all" or q[0] in ids.split(",")], key=lambda q: (q[3], q[4])):
        fs = [k for k in range(math.ceil(t0*FPS-1e-6), math.ceil(t1*FPS-1e-6)) if k % stp == 0 and not os.path.exists(f"{out}/{k:05d}.jpg")]
        if not fs: continue
        if cur != (s, who): A = R.open_set(s, who); cur = (s, who); BASE.clear()
        sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = round(1080*pc/200)*2, round(1920*pc/200)*2; sc.cycles.samples = spp; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 96
        for k in fs:
            for o in [o for o in bpy.data.objects if o.name.startswith("TMP_")]: bpy.data.objects.remove(o)
            for m in [m for m in bpy.data.meshes if not m.users]: bpy.data.meshes.remove(m)
            T = k/FPS; fr = f(A, T-t0, t1-t0, T); set_power(fr.pop("pw", 1.), fr.pop("gl", True)); [a.apply(1) for a in A.values()]; sc.frame_set(1); R.camera(fr); sc.render.filepath = f"{out}/{k:05d}.jpg"; bpy.ops.render.render(write_still=True)
        print("SHOT", n, len(fs), flush=True)
