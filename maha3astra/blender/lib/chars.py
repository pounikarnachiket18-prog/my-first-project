"""Stylised Indian 3D characters: parametric build, joint rig, pose + animation helpers.

Character faces -Y.  Character's LEFT side is +X.  Joint rotations (degrees):
  shoulder/hip  X- = swing forward, Y (L: -, R: +) = raise sideways
  elbow X- = bend forward, knee X+ = bend back.
"""
import math
import random

from mathutils import Vector

from . import core as C

H_HIPS = 0.95


class Rig:
    def __init__(self, name, spec):
        self.name = name
        self.spec = spec
        self.j = {}
        self.mouth = None
        self.eyes = []
        self.brows = []
        self.props = {}
        self.rest = {}

    # --------------------------------------------------------------- pose --
    def set(self, frame, **rots):
        for k, v in rots.items():
            ob = self.j[k]
            ob.rotation_euler = tuple(math.radians(a) for a in v)
            ob.keyframe_insert("rotation_euler", frame=frame)

    def place(self, frame, loc, face_deg=None):
        r = self.j["root"]
        r.location = (loc[0], loc[1], loc[2] if len(loc) > 2 else 0.0)
        r.keyframe_insert("location", frame=frame)
        if face_deg is not None:
            r.rotation_euler = (0, 0, math.radians(face_deg))
            r.keyframe_insert("rotation_euler", frame=frame)

    def mouth_open(self, frame, amount):
        m = self.mouth
        base = self.spec.get("mouth_w", 1.0)
        m.scale = (base * (1.0 - 0.25 * amount), 1.0, 0.22 + 0.95 * amount)
        m.keyframe_insert("scale", frame=frame)

    def blink(self, frame):
        for e in self.eyes:
            sx, sy, sz = e.scale
            e.keyframe_insert("scale", frame=frame - 2)
            e.scale = (sx, sy, sz * 0.1)
            e.keyframe_insert("scale", frame=frame)
            e.scale = (sx, sy, sz)
            e.keyframe_insert("scale", frame=frame + 3)

    def eyes_size(self, frame, k):
        for e in self.eyes:
            b = e["base"]
            e.scale = (b[0] * k, b[1], b[2] * k)
            e.keyframe_insert("scale", frame=frame)

    def brow(self, frame, kind):
        """kind: neutral | angry | up | worried"""
        for i, b in enumerate(self.brows):
            side = 1 if i == 0 else -1  # 0 = left (+X)
            z0 = b["z0"]
            if kind == "angry":
                ang, dz = -22 * side, -0.008
            elif kind == "up":
                ang, dz = 6 * side, 0.022
            elif kind == "worried":
                ang, dz = 18 * side, 0.01
            else:
                ang, dz = 0, 0
            b.rotation_euler = (0, math.radians(ang), 0)
            b.location.z = z0 + dz
            b.keyframe_insert("rotation_euler", frame=frame)
            b.keyframe_insert("location", frame=frame)


# ------------------------------------------------------------------ build --
def _surf(R, x, z, sx=1.0, sy=1.0, sz=1.0, push=0.0):
    """point on the front (-Y) of an ellipsoid head of radius R and scale."""
    rx, ry, rz = R * sx, R * sy, R * sz
    v = 1.0 - (x / rx) ** 2 - (z / rz) ** 2
    y = -ry * math.sqrt(max(v, 0.0)) - push
    return (x, y, z)


def build(name, spec, loc=(0, 0, 0), face=0.0):
    """spec keys: skin, shirt, pants, shoes, hair, hair_style, stache, beard,
    glasses, outfit, sleeves, height, width, head(sx,sy,sz), nose, brow_w,
    scarf, muffler, cap, belly, eye_k"""
    s = dict(spec)
    rig = Rig(name, s)
    H = s.get("height", 1.0)
    W = s.get("width", 1.0)
    skin = C.mat(f"skin_{s['skin']}", s["skin"], rough=0.55, spec=0.3)
    shirt = C.mat(f"cloth_{s['shirt']}", s["shirt"], rough=0.8, spec=0.2)
    pants = C.mat(f"cloth_{s['pants']}", s["pants"], rough=0.8, spec=0.2)
    shoes = C.mat(f"shoe_{s.get('shoes', '2a2420')}", s.get("shoes", "2a2420"), rough=0.4)
    hairm = C.mat(f"hair_{s.get('hair', '1a1410')}", s.get("hair", "1a1410"), rough=0.7)
    white = C.mat("eye_white", "f6f6f2", rough=0.3)
    black = C.mat("pupil", "101010", rough=0.2)
    lipm = C.mat("mouth_dark", "5a1c1c", rough=0.5)
    outfit = s.get("outfit", "shirt")

    root = C.empty(name, loc, (0, 0, math.radians(face)))
    root.scale = (H, H, H)
    rig.j["root"] = root
    hips = C.empty(name + "_hips", (0, 0, H_HIPS), parent=root)
    rig.j["hips"] = hips
    spine = C.empty(name + "_spine", (0, 0, 0), parent=hips)
    rig.j["spine"] = spine

    # torso ---------------------------------------------------------------
    belly = s.get("belly", 0.0)
    tw = 0.19 * W
    torso_m = shirt if outfit != "vest" else C.mat(f"cloth_{s.get('vest', 'f2f0e8')}", s.get("vest", "f2f0e8"), rough=0.85)
    t = C.cyl(name + "_torso", (0.165 + belly) * W, tw, 0.52, (0, 0, 0.26), torso_m, parent=spine, segs=20,
              scale=(1, 0.64 + belly, 1))
    t.modifiers.new("bev", "BEVEL").width = 0.05
    t.modifiers["bev"].segments = 3
    for side in (1, -1):  # shoulder caps
        C.sphere(name + f"_shcap{side}", 0.072 * W, (side * 0.205 * W, 0, 0.465),
                 torso_m if outfit != "vest" else skin, parent=spine, scale=(1, 0.9, 0.85))
    # pelvis / hip block
    C.cyl(name + "_pelvis", 0.15 * W, 0.165 * W, 0.16, (0, 0, -0.03), pants, parent=hips,
          scale=(1, 0.66, 1))
    belt = s.get("belt")
    if belt:
        C.cyl(name + "_belt", 0.17 * W, 0.17 * W, 0.045, (0, 0, 0.035), C.mat("belt_" + belt, belt, rough=0.4),
              parent=spine, scale=(1, 0.68 + belly, 1))
        C.box(name + "_buckle", (0.06, 0.02, 0.04), (0, -0.118 - belly * 0.7, 0.035),
              C.mat("buckle", "c9a447", rough=0.3, metal=0.8), parent=spine)
    if outfit in ("shirt", "uniform", "jacket", "kurta") and not s.get("no_buttons"):
        btn = C.mat("button", s.get("button", "f0ece0"), rough=0.3)
        for i in range(4):
            z = 0.12 + i * 0.1
            C.sphere(name + f"_btn{i}", 0.011, (0, -0.122 - belly * 0.5 * (1 - i / 4), z), btn, parent=spine,
                     segs=8, rings=4)
        C.box(name + "_placket", (0.03, 0.01, 0.46), (0, -0.118 - belly * 0.4, 0.26),
              C.mat("placket_" + s["shirt"], s.get("placket", s["shirt"]), rough=0.8), parent=spine)
    if outfit == "jacket":
        jm = C.mat("jacket_" + s["jacket"], s["jacket"], rough=0.75)
        for side in (1, -1):
            C.box(name + f"_jk{side}", (0.13 * W, 0.03, 0.5), (side * 0.085 * W, -0.118, 0.26), jm,
                  parent=spine, bevel=0.01)
    if outfit == "saree":
        sm_ = C.mat("saree_" + s["saree"], s["saree"], rough=0.85)
        bd = C.mat("sborder_" + s.get("border", "b8862a"), s.get("border", "b8862a"), rough=0.7)
        C.cyl(name + "_saree", 0.27 * W, 0.17 * W, 0.93, (0, 0, -0.45), sm_, parent=hips, scale=(1, 0.85, 1))
        C.cyl(name + "_sborder", 0.275 * W, 0.272 * W, 0.06, (0, 0, -0.88), bd, parent=hips, scale=(1, 0.86, 1))
        C.box(name + "_pleats", (0.12, 0.03, 0.8), (0.05, -0.16, -0.48), sm_, parent=hips, bevel=0.01)
        C.box(name + "_pallu", (0.15, 0.03, 0.66), (0.03, -0.128, 0.27), sm_, parent=spine,
              rot=(0, math.radians(28), 0), bevel=0.01)
        C.box(name + "_pallub", (0.03, 0.032, 0.66), (0.1, -0.13, 0.26), bd, parent=spine, rot=(0, math.radians(28), 0))
    if outfit == "kurta":
        C.cyl(name + "_kurta_skirt", 0.235 * W, 0.17 * W, 0.42, (0, 0, -0.19), shirt, parent=hips,
              scale=(1, 0.7, 1))
    if outfit == "uniform":
        # pockets, epaulettes, nameplate, shoulder titles
        pm = C.mat("pocket_" + s["shirt"], s.get("pocket", s["shirt"]), rough=0.8)
        for side in (1, -1):
            C.box(name + f"_pk{side}", (0.085, 0.015, 0.075), (side * 0.085, -0.125, 0.36), pm, parent=spine,
                  bevel=0.006)
            C.box(name + f"_ep{side}", (0.13, 0.05, 0.018), (side * 0.17, 0, 0.53),
                  C.mat("epaulette", s.get("epaulette", "8a7044"), rough=0.6), parent=spine, bevel=0.008)
        if s.get("nameplate"):
            C.decal(name + "_np", "nameplate.png", 0.07, 0.018, (-0.09, -0.135, 0.43), parent=spine, alpha=False)
    # collar
    C.cyl(name + "_collar", 0.075, 0.085, 0.05, (0, -0.005, 0.53), C.mat("collar_" + s["shirt"],
          s.get("collar", s["shirt"]), rough=0.8), parent=spine, segs=16, scale=(1, 0.9, 1))
    if s.get("scarf"):
        sm = C.mat("scarf_" + s["scarf"], s["scarf"], rough=0.9)
        C.cyl(name + "_scarf", 0.095, 0.1, 0.07, (0, -0.005, 0.53), sm, parent=spine, segs=16,
              scale=(1.05, 0.95, 1))
        C.box(name + "_scarf_end", (0.06, 0.025, 0.34), (0.075, -0.13, 0.36), sm, parent=spine, bevel=0.01,
              rot=(0, math.radians(-4), 0))
        if s.get("scarf_both"):
            C.box(name + "_scarf_end2", (0.06, 0.025, 0.34), (-0.075, -0.13, 0.36), sm, parent=spine,
                  bevel=0.01)
    if s.get("muffler"):
        mm = C.mat("muffler_" + s["muffler"], s["muffler"], rough=0.95)
        C.cyl(name + "_muff", 0.1, 0.105, 0.1, (0, -0.005, 0.55), mm, parent=spine, segs=16)
        C.box(name + "_muff_end", (0.07, 0.035, 0.28), (-0.07, -0.13, 0.4), mm, parent=spine, bevel=0.015)

    # neck + head -------------------------------------------------------------
    neck = C.empty(name + "_neck", (0, 0, 0.53), parent=spine)
    rig.j["neck"] = neck
    C.cyl(name + "_neckm", 0.05, 0.052, 0.1, (0, 0, 0.03), skin, parent=neck, segs=12)
    head = C.empty(name + "_head", (0, 0, 0.0), parent=neck)
    hk = s.get("head_scale", 1.22)
    head.scale = (hk, hk, hk)
    rig.j["head"] = head
    R = 0.165 * s.get("head_size", 1.0)
    hx, hy, hz = s.get("head", (1.0, 0.95, 1.08))
    hc = 0.19  # head centre z
    C.sphere(name + "_skull", R, (0, 0, hc), skin, parent=head, scale=(hx, hy, hz), segs=28, rings=16)
    jaw = s.get("jaw", 1.0)
    if jaw != 1.0:  # broader / narrower lower face
        C.sphere(name + "_jaw", R * 0.82, (0, -0.012, hc - 0.06), skin, parent=head,
                 scale=(hx * jaw, hy * 0.92, 0.8))
    for side in (1, -1):  # ears
        C.sphere(name + f"_ear{side}", 0.034, (side * R * hx * 0.98, 0.005, hc + 0.0), skin, parent=head,
                 scale=(0.45, 0.8, 1.15))

    def sp(x, z, push=0.0):
        return _surf(R, x, z - hc, hx, hy, hz, push)

    ek = s.get("eye_k", 1.0)
    ex = s.get("eye_x", 0.058)
    ez = hc + s.get("eye_z", 0.035)
    for side in (1, -1):
        p = sp(side * ex, ez, -0.012)
        e = C.sphere(name + f"_eye{side}", 0.036 * ek, (p[0], p[1], ez), white, parent=head,
                     scale=(0.95, 0.55, 1.2), segs=16, rings=10)
        e["base"] = (0.95, 0.55, 1.2)
        C.sphere(name + f"_pupil{side}", 0.017 * ek, (0, -0.031 * ek, -0.002), black, parent=e,
                 scale=(1 / 0.95, 0.55 / 0.55 * 0.6 / 0.55, 1 / 1.2), segs=12, rings=6)
        rig.eyes.append(e)
    bw = s.get("brow_w", 1.0)
    for side in (1, -1):
        bz = ez + 0.06 * s.get("brow_h", 1.0)
        p = sp(side * ex, bz, 0.002)
        b = C.box(name + f"_brow{side}", (0.062 * bw, 0.018, 0.016 * bw), (p[0], p[1], bz), hairm,
                  parent=head, bevel=0.006)
        b["z0"] = bz
        rig.brows.append(b)
    # nose
    nose = s.get("nose", "long")
    nz = hc - 0.025
    p = sp(0, nz, -0.02)
    if nose == "long":
        C.sphere(name + "_nose", 0.03, (0, p[1] - 0.005, nz), skin, parent=head, scale=(0.75, 1.0, 1.5))
    elif nose == "round":
        C.sphere(name + "_nose", 0.036, (0, p[1] - 0.008, nz - 0.01), skin, parent=head, scale=(1.0, 1.0, 1.0))
    elif nose == "broad":
        C.sphere(name + "_nose", 0.034, (0, p[1] - 0.004, nz - 0.005), skin, parent=head, scale=(1.35, 0.9, 1.1))
    else:  # hooked
        C.sphere(name + "_nose", 0.03, (0, p[1] - 0.012, nz + 0.005), skin, parent=head, scale=(0.7, 1.3, 1.6),
                 rot=(math.radians(-15), 0, 0))
    # mouth
    mz = hc - 0.085
    p = sp(0, mz, -0.012)
    rig.mouth = C.sphere(name + "_mouth", 0.042, (0, p[1], mz), lipm, parent=head, scale=(1.0, 0.5, 0.22),
                         segs=16, rings=8)
    rig.mouth_open(1, 0.0)
    # moustache
    stache = s.get("stache")
    if stache:
        sz_ = hc - 0.058
        p = sp(0, sz_, -0.004)
        if stache == "thin":
            C.box(name + "_stache", (0.08, 0.02, 0.014), (0, p[1], sz_), hairm, parent=head, bevel=0.006)
        elif stache == "thick":
            C.sphere(name + "_stache", 0.05, (0, p[1] + 0.004, sz_), hairm, parent=head, scale=(1.3, 0.45, 0.42))
        elif stache == "handlebar":
            for side in (1, -1):
                C.cyl(name + f"_st{side}", 0.016, 0.006, 0.07, (side * 0.032, p[1], sz_ - 0.004), hairm,
                      rot=(0, math.radians(side * 70), 0), parent=head, segs=8)
        elif stache == "walrus":
            C.sphere(name + "_stache", 0.055, (0, p[1] + 0.002, sz_ - 0.008), hairm, parent=head,
                     scale=(1.35, 0.45, 0.55))
    beard = s.get("beard")
    if beard:
        bm_ = hairm if beard != "stubble" else C.mat("stubble_" + s["skin"], _mix(s["skin"], s.get("hair", "1a1410"), 0.45),
                                                       rough=0.9)
        if beard == "goatee":
            p = sp(0, hc - 0.135, 0.0)
            C.sphere(name + "_beard", 0.034, (0, p[1] + 0.012, hc - 0.135), bm_, parent=head, scale=(1, 0.7, 1.1))
        else:
            C.sphere(name + "_beard", R * 0.9, (0, -0.028, hc - 0.06), bm_, parent=head,
                     scale=(hx * 1.04, hy * 0.97, 0.78 if beard == "full" else 0.66))
            # keep the mouth in front of the beard
            rig.mouth.location.y -= 0.012
    # hair / headwear
    style = s.get("hair_style", "side")
    _hair(name, style, R, hx, hy, hz, hc, head, hairm, s)
    if s.get("glasses"):
        gm = C.mat("glasses", s.get("glasses_col", "151515"), rough=0.3, metal=0.4)
        for side in (1, -1):
            p = sp(side * ex, ez, 0.0)
            y = p[1] - 0.03
            for k, (dx, dz, sx, sz) in enumerate(((0, 0.027, 0.08, 0.007), (0, -0.027, 0.08, 0.007),
                                                   (0.037, 0, 0.007, 0.054), (-0.037, 0, 0.007, 0.054))):
                C.box(name + f"_gl{side}_{k}", (sx, 0.007, sz), (p[0] + dx, y, ez + dz), gm, parent=head)
        C.box(name + "_glbr", (0.04, 0.008, 0.008), (0, sp(0, ez)[1] - 0.03, ez + 0.01), gm, parent=head)
    if s.get("tilak"):
        p = sp(0, ez + 0.07, 0.0)
        C.box(name + "_tilak", (0.012, 0.006, 0.03), p, C.mat("tilak", "d0201a", rough=0.6), parent=head)

    # arms --------------------------------------------------------------------
    sleeves = s.get("sleeves", "full")
    for side, tag in ((1, "L"), (-1, "R")):
        sh = C.empty(name + "_sh" + tag, (side * 0.215 * W, 0, 0.46), parent=spine)
        rig.j["sh" + tag] = sh
        upper_m = skin if outfit == "vest" else shirt
        C.limb(name + "_ua" + tag, 0.058, 0.05, 0.29, upper_m, sh)
        if outfit == "uniform" and s.get("flash", True):
            C.decal(name + "_fl" + tag, "police_flash.png", 0.06, 0.02, (side * 0.058, 0, -0.06), parent=sh,
                    rot=(0, 0, math.radians(90 * side)), alpha=False)
        el = C.empty(name + "_el" + tag, (0, 0, -0.29), parent=sh)
        rig.j["el" + tag] = el
        fore_m = shirt if (sleeves == "full" and outfit != "vest") else skin
        C.limb(name + "_fa" + tag, 0.05, 0.043, 0.26, fore_m, el)
        C.sphere(name + "_elb" + tag, 0.05, (0, 0, 0), fore_m if sleeves != "full" or outfit == "vest" else upper_m,
                 parent=el, segs=12, rings=8)
        if sleeves == "full" and outfit != "vest":
            C.cyl(name + "_cuff" + tag, 0.047, 0.047, 0.03, (0, 0, -0.245), C.mat("cuff_" + s["shirt"],
                  s.get("cuff", s["shirt"]), rough=0.8), parent=el, segs=12)
        if side == 1 and s.get("watch"):
            C.cyl(name + "_watch", 0.046, 0.046, 0.025, (0, 0, -0.24), C.mat("watch", "202020", rough=0.3),
                  parent=el, segs=12)
        wr = C.empty(name + "_wr" + tag, (0, 0, -0.26), parent=el)
        rig.j["wr" + tag] = wr
        C.sphere(name + "_hand" + tag, 0.052, (0, -0.005, -0.055), skin, parent=wr, scale=(0.7, 0.55, 1.15))
        C.sphere(name + "_thumb" + tag, 0.02, (-side * 0.03, -0.03, -0.035), skin, parent=wr,
                 scale=(0.8, 0.8, 1.4))
    # legs --------------------------------------------------------------------
    for side, tag in ((1, "L"), (-1, "R")):
        hp = C.empty(name + "_hip" + tag, (side * 0.088 * W, 0, -0.02), parent=hips)
        rig.j["hip" + tag] = hp
        leg_m = pants if outfit != "dhoti" else shirt
        C.limb(name + "_th" + tag, 0.082 * W, 0.064, 0.45, leg_m, hp)
        kn = C.empty(name + "_kn" + tag, (0, 0, -0.45), parent=hp)
        rig.j["kn" + tag] = kn
        C.limb(name + "_sh_" + tag, 0.064, 0.05, 0.42, leg_m, kn)
        C.sphere(name + "_knee" + tag, 0.066, (0, 0, 0), leg_m, parent=kn, segs=12, rings=8)
        an = C.empty(name + "_an" + tag, (0, 0, -0.42), parent=kn)
        rig.j["an" + tag] = an
        if s.get("chappal"):
            C.box(name + "_foot" + tag, (0.085, 0.2, 0.05), (0, -0.04, -0.04), skin, parent=an, bevel=0.02)
            C.box(name + "_sole" + tag, (0.095, 0.22, 0.02), (0, -0.04, -0.07), shoes, parent=an, bevel=0.005)
        else:
            C.box(name + "_foot" + tag, (0.1, 0.23, 0.085), (0, -0.045, -0.035), shoes, parent=an, bevel=0.03)
    rig.rest = dict(
        shL=(0, -5, 0), shR=(0, 5, 0), elL=(-8, 0, 0), elR=(-8, 0, 0), wrL=(0, 0, 0), wrR=(0, 0, 0),
        hipL=(0, 0, 0), hipR=(0, 0, 0), knL=(0, 0, 0), knR=(0, 0, 0), anL=(0, 0, 0), anR=(0, 0, 0),
        spine=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0))
    rig.set(1, **rig.rest)
    for e in rig.eyes:
        e.keyframe_insert("scale", frame=1)
    rig.brow(1, s.get("brow_default", "neutral"))
    return rig


def _mix(a, b, t):
    ca = C.srgb(a)
    cb = C.srgb(b)
    # back to 0..1 sRGB-ish approx (good enough for a tint)
    out = [x + (y - x) * t for x, y in zip(ca[:3], cb[:3])]
    return tuple(min(1.0, v ** (1 / 2.2)) for v in out)


def _hair(name, style, R, hx, hy, hz, hc, head, hairm, s):
    if style in ("side", "short", "spiky", "curly", "wavy"):
        lift = {"short": 0.018, "side": 0.03, "spiky": 0.04, "curly": 0.04, "wavy": 0.035}[style]
        C.sphere(name + "_hair", R * 1.06, (0, 0.022, hc + 0.045 + lift * 0.3), hairm, parent=head,
                 scale=(hx * 1.0, hy * 1.02, hz * 0.8))
        if style == "side":
            C.sphere(name + "_fringe", R * 0.62, (0.045, -0.06, hc + 0.12), hairm, parent=head,
                     scale=(1.45, 0.8, 0.5), rot=(0, math.radians(-12), 0))
        if style == "wavy":
            C.sphere(name + "_puff", R * 0.75, (-0.02, -0.035, hc + 0.13), hairm, parent=head,
                     scale=(1.5, 1.0, 0.55))
        if style == "curly":
            rnd = random.Random(hash(name) & 0xFFFF)
            for i in range(14):
                a = rnd.uniform(0, 2 * math.pi)
                r = rnd.uniform(0.02, 0.12)
                C.sphere(name + f"_curl{i}", 0.045, (math.cos(a) * r * hx, math.sin(a) * r + 0.01, hc + 0.135 +
                         rnd.uniform(-0.01, 0.02)), hairm, parent=head, segs=10, rings=6)
        if style == "spiky":
            for i in range(7):
                x = -0.09 + i * 0.03
                C.cyl(name + f"_spk{i}", 0.03, 0.0, 0.07, (x, -0.02, hc + 0.17), hairm, parent=head,
                      rot=(math.radians(-25), math.radians(x * 200), 0), segs=6, smooth=False)
    elif style == "bald":  # side + back fringe only
        C.sphere(name + "_hairring", R * 1.03, (0, 0.03, hc - 0.01), hairm, parent=head,
                 scale=(hx * 1.0, hy * 0.95, hz * 0.55))
    if style == "topi" or s.get("cap") == "topi":  # Gandhi topi, white
        tm = C.mat("topi", "f4f2ea", rough=0.85)
        C.box(name + "_topi", (0.26 * hx, 0.13, 0.085), (0, 0.01, hc + 0.135), tm, parent=head, bevel=0.03,
              bevel_segs=3)
        C.box(name + "_topi_top", (0.24 * hx, 0.03, 0.05), (0, 0.01, hc + 0.185), tm, parent=head, bevel=0.012)
    cap = s.get("cap")
    if cap == "pheta":  # Maharashtrian turban
        pm = C.mat("pheta_" + s.get("pheta", "f08a1c"), s.get("pheta", "f08a1c"), rough=0.85)
        for i in range(3):
            C.cyl(name + f"_pheta{i}", R * hx * (1.08 - i * 0.05), R * hx * (1.05 - i * 0.06), 0.05,
                  (0, 0.012, hc + 0.1 + i * 0.045), pm, parent=head, segs=24, scale=(1, 1.0, 1),
                  rot=(math.radians(-8 + i * 4), 0, 0))
        C.sphere(name + "_pheta_top", R * 0.7, (0, 0.02, hc + 0.2), pm, parent=head, scale=(1.3, 1.25, 0.5))
        C.box(name + "_pheta_tail", (0.07, 0.02, 0.22), (0, 0.17, hc - 0.02), pm, parent=head, bevel=0.01)
    elif cap == "police":  # peaked officer cap, generic (no emblem)
        km = C.mat("cap_khaki", s.get("cap_col", "8c7448"), rough=0.7)
        C.cyl(name + "_capband", R * hx * 1.04, R * hx * 1.05, 0.07, (0, 0.01, hc + 0.12), C.mat("cap_band",
              "3a2e1e", rough=0.6), parent=head, segs=24)
        C.cyl(name + "_capcrown", R * hx * 1.02, R * hx * 1.22, 0.075, (0, 0.012, hc + 0.19), km, parent=head,
              segs=24, scale=(1, 1.06, 1), rot=(math.radians(-6), 0, 0))
        C.cyl(name + "_capvisor", R * 0.95, R * 0.95, 0.012, (0, -R * hy * 0.85, hc + 0.095),
              C.mat("visor_black", "101010", rough=0.15), parent=head, segs=20, scale=(1.05, 0.55, 1),
              rot=(math.radians(16), 0, 0))
        C.sphere(name + "_capbadge", 0.024, (0, -R * hy * 1.02, hc + 0.17), C.mat("brass", "caa349", rough=0.3,
                 metal=0.9), parent=head, scale=(1, 0.3, 1.1))
    elif cap == "patrol":  # constable khaki side cap
        km = C.mat("cap_khaki2", s.get("cap_col", "8c7448"), rough=0.75)
        C.box(name + "_pcap", (0.25 * hx, 0.29, 0.09), (0, 0.01, hc + 0.15), km, parent=head, bevel=0.035,
              bevel_segs=3)
    elif cap == "skullcap":
        cm = C.mat("scap_" + s.get("cap_col", "e07a1f"), s.get("cap_col", "e07a1f"), rough=0.8)
        C.sphere(name + "_scap", R * 1.07, (0, 0.01, hc + 0.06), cm, parent=head, scale=(hx, hy, hz * 0.72))
    elif cap == "pallu":  # saree end drawn over the head
        cm = C.mat("saree_" + s["saree"], s["saree"], rough=0.85)
        C.sphere(name + "_pallu_head", R * 1.1, (0, 0.035, hc + 0.035), cm, parent=head,
                 scale=(hx * 1.04, hy * 1.02, hz * 1.02))
        C.box(name + "_pallu_back", (0.3, 0.05, 0.3), (0, 0.13, hc - 0.12), cm, parent=head, bevel=0.03)
    elif cap == "bun":
        C.sphere(name + "_bun", 0.06, (0, 0.17, hc + 0.02), hairm, parent=head)
    elif cap == "hood":
        cm = C.mat("hood_" + s.get("cap_col", "202428"), s.get("cap_col", "202428"), rough=0.9)
        C.sphere(name + "_hood", R * 1.2, (0, 0.03, hc + 0.02), cm, parent=head, scale=(hx, hy * 1.05, hz * 1.05))


# ------------------------------------------------------------- animation --
def idle(rig, f0, f1, seed=0, breathe=1.0, blink=True, sway=1.0, base=None, skip=()):
    """subtle breathing / weight shift / blinks (adds keys every 20 frames).
    base: {'spine': (x,y,z), 'neck': ...} held pose the motion is added to; skip: joints left alone."""
    rnd = random.Random(seed)
    base = base or {}
    for f in range(f0, f1 + 1, 20):
        ph = f / 45.0 + seed
        sp = base.get("spine", (0, 0, 0))
        nk = base.get("neck", (0, 0, 0))
        pose = {"spine": (sp[0] + 1.5 * breathe * math.sin(ph * 2.1), sp[1], sp[2] + 1.2 * sway * math.sin(ph * 0.7)),
                "neck": (nk[0], nk[1], nk[2] + 2.0 * sway * math.sin(ph * 0.9 + 1))}
        rig.set(f, **{k: v for k, v in pose.items() if k not in skip})
    if blink:
        f = f0 + rnd.randint(8, 40)
        while f < f1 - 4:
            rig.blink(f)
            f += rnd.randint(55, 110)


def talk(rig, f0, f1, env, gain=1.0, gest=0.0, seed=1, nod=1.0, arms=("L", "R"), base=None):
    """mouth from the audio envelope (env[frame] 0..1), optional hand gestures + nods."""
    rnd = random.Random(seed)
    for f in range(f0, f1 + 1, 2):
        a = env[f] if f < len(env) else 0.0
        rig.mouth_open(f, max(0.0, min(1.0, a * gain)))
    rig.mouth_open(f1 + 2, 0.0)
    for f in range(f0, f1 + 1, 12):
        rig.set(f, head=(nod * rnd.uniform(-5, 4), 0, nod * rnd.uniform(-4, 4)))
    if gest > 0:
        f = f0
        while f < f1:
            pose = {}
            for tag in arms:
                sg = 1 if tag == "L" else -1
                up = rnd.uniform(25, 55) * gest
                pose["sh" + tag] = (-up, -sg * rnd.uniform(8, 24) * gest, sg * rnd.uniform(-10, 10))
                pose["el" + tag] = (-rnd.uniform(40, 85) * gest, 0, sg * rnd.uniform(-20, 20))
                pose["wr" + tag] = (rnd.uniform(-20, 10), sg * rnd.uniform(-30, 30), 0)
            rig.set(f, **pose)
            f += rnd.randint(16, 28)
        rest = {k: rig.rest[k] for k in rig.rest if k[:2] in ("sh", "el", "wr")}
        if base:
            rest.update(base)
        rig.set(f1 + 6, **rest)


def walk(rig, f0, f1, pts, stride=0.62, arm=18, leg=26, face_offset=0.0, ease_in=True, hold=None):
    """walk along a polyline [(x, y), ...] from frame f0 to f1 (constant speed).
    hold: {joint: rot} poses that replace the walk cycle on those joints (carrying, torch...)."""
    P = [Vector((p[0], p[1], 0)) for p in pts]
    seg = [(P[i + 1] - P[i]).length for i in range(len(P) - 1)]
    total = sum(seg)
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0)
        d = total * t
        acc = 0
        for i, L in enumerate(seg):
            if acc + L >= d or i == len(seg) - 1:
                u = (d - acc) / L if L else 0
                pos = P[i].lerp(P[i + 1], u)
                dirv = P[i + 1] - P[i]
                break
            acc += L
        heading = math.degrees(math.atan2(dirv.y, dirv.x)) + 90 + face_offset
        ph = d / stride * math.pi
        sn = math.sin(ph)
        bob = abs(math.cos(ph)) * 0.025
        rig.place(f, (pos.x, pos.y, bob), heading)
        rig.set(f, hipL=(-leg * sn, 0, 0), hipR=(leg * sn, 0, 0),
                knL=(max(0, 40 * math.sin(ph - 0.9)), 0, 0), knR=(max(0, -40 * math.sin(ph - 0.9)), 0, 0),
                shL=(arm * sn, -5, 0), shR=(-arm * sn, 5, 0), elL=(-15 - 8 * max(0, sn), 0, 0),
                elR=(-15 - 8 * max(0, -sn), 0, 0), spine=(3, 0, 2 * sn))
        if hold:
            rig.set(f, **hold)
    _fix_heading_flips(rig.j["root"])


def _fix_heading_flips(ob):
    ad = ob.animation_data
    if not (ad and ad.action):
        return
    for fc in C._fcurves(ad.action):
        if fc.data_path == "rotation_euler" and fc.array_index == 2:
            prev = None
            for kp in fc.keyframe_points:
                v = kp.co[1]
                if prev is not None:
                    while v - prev > math.pi:
                        v -= 2 * math.pi
                    while v - prev < -math.pi:
                        v += 2 * math.pi
                kp.co[1] = v
                kp.handle_left[1] = v
                kp.handle_right[1] = v
                prev = v


def stand(rig, frame, extra=None):
    p = dict(rig.rest)
    if extra:
        p.update(extra)
    rig.set(frame, **p)


def attach(rig, ob, joint="wrR", loc=(0, -0.01, -0.1), rot=(0, 0, 0)):
    ob.parent = rig.j[joint]
    ob.location = loc
    ob.rotation_euler = rot
    return ob
