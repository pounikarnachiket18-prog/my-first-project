"""Whoever is heard is seen. A close-up for every line whose speaker the film did not show: the same set and light as a scene that already exists, the camera in front of the speaker's face, their lips on the recording (isl/lips.json).
It replaces frames a..b of the shot it is named after. usage: say.py <shot[@n]> <outdir> <f0> <f1> <step> [w h spp threads]   |   say.py list"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
#  shot: [(first frame, last+1, who, (file, scene, its time), where they stand (None: where the scene has them), camera (side angle, distance, lens, height), face, gesture, face light, png)]
C, F, Y = 'captain', 'senior', 'sailor_ben'
SAY = dict(
 north=[(0, 57, C, ('wave', 'north', 0), None, (30, 1.9, 44, 2.15), 'calm', 'wheel', 40, 1)],
 fight=[(45, 131, C, ('fury', 'fight', 1.5), None, (32, 1.9, 42, 2.2), 'shout', 'wheel', 70, 1)],
 roughen=[(12, 104, Y, ('wave', 'faces', .0), None, (24, 1.75, 46, 1.34), 'shock', 'point', 60, 1)],
 ots=[(0, 92, F, ('proto', 'ots', 0), (-12.4, .95, 80), (28, 1.8, 46, 1.36), 'shout', 'point', 90, 1)],
 cannonrun=[(0, 56, Y, ('wave', 'faces', .6), None, (-14, 1.7, 46, 1.34), 'terror', 'wave', 60, 1)],
 pound=[(100, 140, F, ('proto', 'ots', 1.6), (-12.4, .95, 80), (-22, 1.7, 46, 1.36), 'scream', 'cup', 90, 1)],
 drag=[(50, 150, F, ('wave', 'faces', 0), (-12.0, .45, 14), (18, 1.8, 46, 1.36), 'shout', 'point', 60, 1)],
 faces=[(5, 56, Y, ('wave', 'faces', .15), None, (10, 1.7, 46, 1.30), 'awe', 'still', 60, 1)],
 lip=[(90, 120, C, ('wave', 'faces', 1.3), None, (-10, 1.8, 44, 1.32), 'scream', 'wave', 50, 1)],
 flagwest=[(31, 90, C, ('after', 'cmpface', 1.7), None, (-26, 1.9, 44, 1.36), 'shock', 'point', 8, 0)],
 mark=[(0, 40, F, ('after', 'navface', 0), None, (-16, 1.65, 46, 1.34), 'worry', 'map', 6, 0), (134, 170, F, ('after', 'navface', 1.2), None, (12, 1.5, 48, 1.34), 'shock', 'map', 6, 0)],
 orders=[(44, 125, C, ('after', 'orders', 1.4), None, (18, 1.9, 46, 1.36), 'stern', 'point', 10, 0)],
 watch_order=[(34, 135, C, ('hunt', 'watch_order', 1.1), None, (30, 1.8, 46, 1.36), 'stern', 'still', 6, 0)],
 fallen=[(44, 105, Y, ('hunt', 'strike', .1), None, (-14, 1.75, 46, 1.34), 'terror', 'cup', 20, 0)],
 hole=[(76, 135, C, ('after', 'order2', .8), None, (22, 1.9, 44, 1.36), 'worry', 'still', 20, 0)],
 tracks=[(69, 132, F, ('follow', 'command', .2), None, (20, 1.9, 46, 1.36), 'shock', 'down', 20, 0)],
 rears=[(18, 72, F, ('hunt', 'strike', .2), None, (12, 1.7, 46, 1.34), 'terror', 'still', 20, 0)],
 sign=[(20, 68, Y, ('lost', 'puzzled', .3), None, (-14, 1.75, 46, 1.34), 'worry', 'still', 10, 0)],
 farhut=[(44, 100, F, ('lost', 'atdoor', 2.0), (-.55, 6.95, 4), (16, 1.75, 46, 1.36), 'shock', 'still', 25, 0)],
 atdoor=[(86, 140, C, ('lost', 'atdoor', 1.4), (.42, 7.35, -4), (-16, 1.85, 46, 1.36), 'stern', 'come', 25, 0)],
 found=[(84, 140, C, ('hut', 'found', 2.8), (-.55, -2.05, 176), (-18, 1.6, 44, 1.36), 'terror', 'still', 5, 0)],
 face=[(18, 106, Y, ('hut', 'found', 3.6), (.62, -2.0, 182), (18, 1.6, 44, 1.34), 'terror', 'cup', 5, 0)])
if __name__ == '__main__' and sys.argv[1] == 'list':
    for k, L in SAY.items(): [print(f'{k}@{n}:{q[0]}:{q[1]}') for n, q in enumerate(L)]
    sys.exit()
if '@' in sys.argv[1]: sys.argv[1], N = sys.argv[1].split('@')
else: N = 0
from after import *; import importlib, isl.act as AC, isl.world as WL
def closeup(name, n):
    a, b, who, (mod, fn, t0), place, (az, dist, lens, hz), face, gest, lit, png = SAY[name][n]; m = importlib.import_module(mod); ships = []; i0 = DeckCam.__init__
    def init(s, ship, *q, **k): ships.append(ship); i0(s, ship, *q, **k)
    DeckCam.__init__ = init; base = getattr(m, fn)(); g = base.__globals__; T = [0.]; done = []; gone_ = []; deck = bool(ships)
    q = [p for p in AC.PERSONS if p.name == who]
    p = q[0] if q else (crew(ships[0], who, *place, 'worry') if deck else cast(who)); key = area((0, 0, 0), (0, 0, 1), .8, lit, '#fff0dc' if not png else '#dfeaf0'); key.visible_glossy = False
    if place and not deck: M_ = p.root
    def gesture(t, lp):
        b_ = osc(t, 2, 2.2); j = lp[0] if lp else 0; k = swing(t, a/30+.18, .4); hl, hr = V3(-.29, -.06, .65), V3(.29, -.06, .65)
        G = dict(point=(hl, (.52, -.34, 1.18+.03*b_)), cup=((-.13, -.33, 1.14), (.13, -.33, 1.14)), wave=((-.44, -.20, 1.10+.10*b_), (.46, -.22, 1.24-.10*b_)), map=((-.16, -.38, .84), (.16, -.40, .86)), down=(hl, (.24, -.50, .74)), come=(hl, (.40, -.40, 1.10+.05*b_)), wheel=((-.30, -.36, .96), (.30, -.36, .96)), still=(hl, hr))[gest]
        p.pose(hl=mixv(hl, G[0], k), hr=mixv(hr, G[1], k), bob=-.02+.007*b_+.014*j, lean=(6+4*j, 0, 2.5*b_), head=(-3-7*j+(6 if gest in ('map', 'down') else 0), 1.5*b_, 4*b_), fl=(-.13, .05, .055), fr=(.13, -.05, .055))
    def shoot(c):
        t = T[0]; lp = AC.lip(p, t)
        if place:
            if deck: p.place((place[0], place[1], D(place[0])), place[2])
            else: tr = m_tr(); p.place((place[0], place[1], (tr.z(place[0], place[1])+.02) if tr else 0), place[2])
        gesture(t, lp); f0 = a/30; act(p, t, [(0, face)], look=((0, (0, .05)), (f0+.55, (.12, .1)), (f0+1.3, (-.08, .02)), (f0+2.1, (0, .06))), blink=(f0+.38, f0+1.75, f0+2.9)); bpy.context.view_layer.update()
        W = p.root.matrix_world; R3 = W.to_3x3(); k = R3.col[0].length; fr = -(R3.col[1]); fr.z = 0; fr.normalize(); sd = Vector((-fr.y, fr.x, 0)); up = Vector((0, 0, 1)); B = W@Vector((0, 0, 0)); u = (t-f0); z_ = dist*(1-.035*u); s_ = .010 if png else .004
        A_ = B+(fr*math.cos(R(az))+sd*math.sin(R(az)))*z_*k+up*hz*k+(sd*math.sin(t*5.1)+up*math.sin(t*6.7+1))*s_*k; P = W@Vector((0, 0, 1.27))+sd*.02*k; aim(c, A_, P); c.data.lens = lens; focus_(c, W@Vector((0, -.15, 1.35)), 3.2)
        key.location = A_+up*.75*k-sd*(1 if az > 0 else -1)*.7*k; key.rotation_euler = (P-key.location).to_track_quat('-Z', 'Y').to_euler()
        if not done:      # nobody stands between the lens and the face
            done.append(1); d = (P-A_); L = d.length; d /= L; seen = set()
            for o in bpy.data.objects:
                if o.parent is None and o.type != 'EMPTY' or o.type != 'EMPTY' or not (o.name.startswith('mate_root') or any(o is r_.root for r_ in AC.PERSONS)) or o is p.root: continue
                X = o.matrix_world@Vector((0, 0, 1.0))-A_; h = X.dot(d); off = (X-d*h-up*(X-d*h).z).length
                if -.6*k < h < L-.10*k and off < (.42+.12*max(0, h/k))*k or name == 'drag' and -1.2*k < h < .8*L and off < 1.3*k:      # in 'drag' an arm swung past the lens
                    [setattr(q_, 'hide_render', True) for q_ in o.children_recursive]; seen.add(o.name); gone_.append(o)
            print('out of the way:', len(seen), 'speaker', tuple(round(x, 2) for x in B), 'scale', round(k, 2))
        for o in gone_: [setattr(q_, 'hide_render', True) for q_ in o.children_recursive]      # faces are drawn anew every frame: a hidden person's new eyes are hidden too
    def m_tr():
        for c_ in (base.__closure__ or ()):
            if hasattr(c_.cell_contents, 'z') and hasattr(c_.cell_contents, 'mid'): return c_.cell_contents
    focus_ = focus; CAM = [None]; DeckCam.at = lambda s, *q, **k: CAM.__setitem__(0, s.c); g['fly'] = lambda c, *q, **k: CAM.__setitem__(0, c); g['focus'] = lambda *q, **k: None
    def close(t):
        if not done:      # who is hidden is settled once for the whole close-up, from its start, middle and end, so that nobody comes or goes between two render slices
            for q_ in (a, (a+b)//2, b-1): done.clear(); step(q_/30)
            step(t)      # rain and spray follow the camera of the frame before: give the first frame one too
        step(t)
    def step(t): T[0] = t; base(t0+max(0, t-a/30)*(.62 if name == 'fallen' else 1)); shoot(CAM[0])      # after everything the scene itself does with its camera
    close.__qualname__ = 'close'; return close, png
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (768, 432, 3, 1))]; t0 = time.time(); reset(); shot, png = closeup(what, int(N)); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); (run if png else film)(shot, out, range(a, b, st), w, h, spp, th)
