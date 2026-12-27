"""Continuous acting: faces that blend instead of swapping, gestures with weight, and true motion blur."""
import math, os, sys, json, bpy
from lib import people as PP
from lib.people import *
#            size  tilt   lift  half-width curve  open  round
FACE = dict(calm=(1, 0, 0, .045, -.008, 0, 0), stern=(1, -.022, -.004, .05, .010, 0, 0), happy=(1, .008, .012, .07, -.065, 0, 0), worry=(1.12, .026, .012, .05, .040, 0, 0), shock=(1.28, .02, .03, .032, 0, .042, 1),
            shout=(1.05, -.016, .004, .064, 0, .050, 0), smirk=(1, -.010, .004, .055, -.022, 0, 0), strain=(.86, -.024, -.010, .056, 0, .016, 0), awe=(1.2, .008, .026, .036, 0, .022, 1),
            scream=(1.30, .034, .026, .056, 0, .066, .45), terror=(1.36, .040, .034, .046, 0, .050, .7))
def sm(t, a, d):
    """Smooth 0..1 starting at a and lasting d seconds, no velocity jump at either end."""
    u = min(1, max(0, (t-a)/d)); return u*u*u*(u*(6*u-15)+10)
def swing(t, a, d, wind=.10, over=.07):
    """A gesture with weight: small wind-up, travel, slight overshoot, settle."""
    u = (t-a)/d
    if u <= 0: return 0.
    return sm(t, a, d)-wind*math.sin(math.pi*min(1, u/.45))**2*(u < .45)+(over*math.exp(-(u-.8)*3.2)*math.sin((u-.8)*5.2)*sm(u, .8, .35) if u > .8 else 0)
def keys(t, K, d=.28):
    """Blend tuples through [(time, value), ...]; every change takes d seconds."""
    v = tuple(K[0][1])
    for a, w in K[1:]:
        k = sm(t, a, d); v = tuple(p+(q-p)*k for p, q in zip(v, w))
    return v
def talk(t, spans, rate=3.6):
    """Jaw opening 0..1 while a line is spoken; becomes real lip timing once the voice is recorded."""
    k = max([sm(t, a, .10)*(1-sm(t, b-.14, .14)) for a, b in spans] or [0]); return k*(.50+.34*math.sin(t*2*math.pi*rate)+.16*math.sin(t*2*math.pi*rate*.57+1))
LIPS = {n: [] for n in ()}; CHG = [False]; MOUTHS = []      # CHG: some mouth in this frame is not what it was before the voices were recorded
def _lips():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lips.json'); L = json.load(open(p)).get(sys.argv[1] if len(sys.argv) > 1 else '', []) if os.path.exists(p) else []
    for who, f0, r in L: LIPS.setdefault('sailor_ben' if who == 'sailor' else who, []).append((f0, r))
_lips()
def lip(s, t):
    """The mouth this person makes at time t in the recording: (open, wide, round), or None when they are not speaking."""
    for f0, r in LIPS.get(s.name, ()):
        x = t*30-f0; i = int(math.floor(x+1e-4))
        if 0 <= i < len(r)-1 or i == len(r)-1: a = r[i]; b = r[min(i+1, len(r)-1)]; k = x-i; return [u+(v-u)*k for u, v in zip(a, b)]
def lids(t, at):
    """Eyelid closure 0..1: 3 frames down, 1 shut, 4 up."""
    return max([sm(t, a, .09)*(1-sm(t, a+.12, .15)) for a in at] or [0])
def act(s, t, K, look=((0, (0, 0)),), blink=(), say=(), d=.28, shut=0.):
    """K = [(time, expression), ...]. Same features and sizes as Person.expr, but every value is continuous."""
    size, tilt, lift, mw, mc, mo, rd = keys(t, [(a, FACE[e]) for a, e in K], d); lx, lz = keys(t, list(look), .16); lid = max(lids(t, blink), shut); jaw = 0; lp = lip(s, t); ch = bool(lp) or talk(t, say) > 0; CHG[0] |= ch; ch and MOUTHS.append(s)      # only people whose voice is heard move their lips
    if lp: j, wd, ro = lp; mo = .0045+.062*j+.10*mo*min(1, j*4); mw = (.050+.012*j)*(1+.30*wd-.42*ro)*(1 if j > .03 else 1.05); rd = max(ro, .25*rd); mc *= .6
    if jaw: mo = mo*.45+.046*jaw; mw = max(mw, .050)+.010*jaw
    for o in s.face: bpy.data.objects.remove(o)
    s.face = []; H = s.head; S = s.hs; add = s.face.append; k = s.k; ik = mat('inkface', INK, flat=True); wh = mat('eyew', '#ffffff', flat=True); dx = k.get('eyex', .105); ez = k.get('eyez', .285); my = k.get('mouthz', .095); rx = .025*size; rz = .037*size; op = 1-lid
    for sx in (-1, 1):
        if lid > .78: add(brush(S, [(sx*dx-.035, ez), (sx*dx, ez-.018), (sx*dx+.035, ez)], .012, ik, .010, H))
        else:
            zz = ez-.012*lid
            if k.get('bigeye'): add(patch(S, ell(sx*dx, zz, .046*size, .056*size*op), wh, .008, H))
            add(patch(S, ell(sx*dx+lx*.018, zz+lz*.015*op, rx, rz*op), ik, .011, H))
            if lid < .5: add(patch(S, ell(sx*dx+lx*.018+.009, zz+(lz*.015+.013)*op, .0085, .0105*op, 12), wh, .016, H))
        if k.get('glasses'): c = [(x, S.y(x, z)-.028, z) for x, z in ell(sx*dx, ez, .066, .064, 28)]; add(tube(c+[c[0]], .0065, mat('wire', '#241a16', .1, .4), 6, H))
        bw = k.get('brow', 1); bz = ez+.075+lift-.008*lid; add(brush(S, [(sx*(dx-.045), bz+tilt), (sx*dx, bz+.022), (sx*(dx+.05), bz-tilt*.8)], [.018*bw, .026*bw, .010*bw], mat('brow_'+k.get('browcol', INK), k.get('browcol', INK), flat=True), .012, H))
    if k.get('glasses'): add(tube([(-dx+.066, S.y(.04, ez)-.03, ez), (0, S.y(0, ez)-.036, ez+.012), (dx-.066, S.y(.04, ez)-.03, ez)], .0065, mat('wire', '#241a16', .1, .4), 6, H))
    o = .064 if k.get('beard') == 'full' else .011
    if mo < .007: add(brush(S, [(-mw, my-mc*.5), (0, my+mc*.5), (mw, my-mc*.5)], .013+mo*.6, ik, o, H))
    else:
        f = .25+.75*rd; add(patch(S, [(x, my+.018*(1-rd)+(z-my)*f if z > my else z) for x, z in ell(0, my, mw, mo, 28)], ik, o, H, centre=(0, my-.004)))
        if rd < .5 and mo > .020:
            add(patch(S, ell(0, my-mo*.62, mw*.55, mo*.30, 20), mat('tongue', '#e8607a', flat=True), o+.005, H)); h = .014*min(1, (mo-.016)/.02); add(patch(S, [(-mw*.7, my+.010), (mw*.7, my+.010), (mw*.6, my+.010-h), (-mw*.6, my+.010-h)], wh, o+.005, H))
    for sx in (-1, 1):
        if k.get('freckles'):
            for a, b in ((-.02, .0), (.012, .012), (.03, -.012)): add(patch(S, ell(sx*(dx+.055)+a, ez-.085+b, .006, .006, 10), mat('freck', '#d98a63', flat=True), .009, H))
        elif k.get('blush', True): add(patch(S, ell(sx*(dx+.07), ez-.095, .036, .021), mat('blush', '#f3bdb0', flat=True), .006, H))
    if k.get('scar'): add(brush(S, [(.165, .37), (.150, .29), (.175, .215)], .009, mat('scar', '#c98f84', flat=True), .013, H))
    s.expr_now = None
def mouth_box(cam):
    """LIPS=1: only the part of the picture with the faces whose mouths changed is rendered; the rest of the frame exists already. Pixels (x0, y0, x1, y1), y down."""
    from bpy_extras.object_utils import world_to_camera_view as wv
    sc = bpy.context.scene; r = sc.render; w, h = r.resolution_x, r.resolution_y; q = [wv(sc, cam, o.matrix_world@Vector(b)) for s in MOUTHS for o in s.face for b in o.bound_box]; q = [v for v in q if v.z > 0]
    if not q: return None
    x = [v.x*w for v in q]; y = [h-v.y*h for v in q]; m = 14+.10*(max(y)-min(y)); B = [int(max(0, min(x)-m)), int(max(0, min(y)-m)), int(min(w, max(x)+m)), int(min(h, max(y)+m))]
    if B[2]-B[0] < 8 or B[3]-B[1] < 8: return None
    r.use_border = True; r.use_crop_to_border = False; r.border_min_x = B[0]/w; r.border_max_x = B[2]/w; r.border_min_y = 1-B[3]/h; r.border_max_y = 1-B[1]/h; return B
def _snap(): return {o: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in bpy.data.objects if o.rotation_mode not in ('QUATERNION', 'AXIS_ANGLE')}
KEYED = {}      # object -> (action, slot, its nine curves); made once, then only the numbers change
def _curves(o, f):
    for c in ('location', 'rotation_euler', 'scale'):
        o.keyframe_insert(c, frame=f); o.keyframe_insert(c, frame=f+1)
    ad = o.animation_data; bag = ad.action.layers[0].strips[0].channelbag(ad.action_slot); C = {(c.data_path, c.array_index): c for c in bag.fcurves}
    for c in C.values():
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
    return ad.action, ad.action_slot, [C[p, i] for p in ('location', 'rotation_euler', 'scale') for i in range(3)]
def blur_pose(shot, f, shutter=.5, fps=30):
    """Evaluate the shot either side of the frame and key the difference, so Cycles blurs real motion."""
    for o in KEYED: o.animation_data.action = None
    junk = [m for m in bpy.data.meshes if m.users == 0]      # last frame's faces
    if junk: bpy.data.batch_remove(junk)
    h = shutter/2; shot((f-h)/fps); A = _snap(); shot((f+h)/fps); B = _snap(); shot(f/fps); fc = {o for p in PERSONS for o in p.face}
    cam = bpy.context.scene.camera; cp = cam.matrix_world.translation; px = cam.data.lens/36*bpy.context.scene.render.resolution_y; n = 0
    for o, (l0, r0, s0) in A.items():
        if o not in B or o in fc: continue
        l1, r1, s1 = B[o]; r1.make_compatible(r0); dl = (l1-l0).length; dr = max(abs(x-y) for x, y in zip(r0, r1)); ds = (s1-s0).length
        if o.hide_render or dr > .9 or dl > 20: continue
        if o.parent and o is not cam and o.type == 'MESH':      # a part whose own movement is under half a pixel is carried by its parent's blur
            d = max(.3, (o.matrix_world.translation-cp).length)
            if (dl*2+dr*.8+ds)*px/d < .5: continue
        elif dl < 1e-5 and dr < 1e-5 and ds < 1e-5: continue
        if o not in KEYED: KEYED[o] = _curves(o, f)
        a, sl, C = KEYED[o]; ad = o.animation_data; ad.action = a; ad.action_slot = sl; n += 1
        for c, u, v in zip(C, (*l0, *r0, *s0), (*l1, *r1, *s1)): k = c.keyframe_points; k[0].co = (f-h, u); k[1].co = (f+h, v)
    return n
PERSONS = []
_i = PP.Person.__init__
def _init(s, *a, **k): _i(s, *a, **k); PERSONS.append(s)
PP.Person.__init__ = _init
