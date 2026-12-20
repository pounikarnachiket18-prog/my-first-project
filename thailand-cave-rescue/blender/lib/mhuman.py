"""Realistic characters from MakeHuman CC0 data, on the same rig and API as human.Character.

The body comes from the MakeHuman base mesh with age/gender/ethnicity/face targets, MakeHuman skin,
eye, brow, lash, hair, clothes and shoe assets fitted with their .mhclo data. Arms and legs are
rotated from MakeHuman's A-pose to the film rig's rest pose so every animation in anim.py works.
Blink / mouth come from MakeHuman expression targets as shape keys, driven by the same 'lids' and
'mouth' handles the old characters exposed.
"""
import bpy, math, os
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from . import mhcore as MC, materials as M, human as Hm
C = Hm.C

SY = MC.SYS
BMAP = {"root": "hips", "spine05": "hips", "spine04": "hips", "pelvis.L": "hips", "pelvis.R": "hips",
        "spine03": "spine", "spine02": "spine", "spine01": "chest", "breast.L": "chest", "breast.R": "chest",
        "neck01": "neck", "neck02": "neck", "neck03": "neck", "head": "head"}
for s in ("L", "R"):
    BMAP.update({f"clavicle.{s}": f"clavicle.{s}", f"shoulder01.{s}": f"clavicle.{s}",
                 f"upperarm01.{s}": f"upperarm.{s}", f"upperarm02.{s}": f"upperarm.{s}",
                 f"lowerarm01.{s}": f"forearm.{s}", f"lowerarm02.{s}": f"forearm.{s}", f"wrist.{s}": f"hand.{s}",
                 f"upperleg01.{s}": f"thigh.{s}", f"upperleg02.{s}": f"thigh.{s}",
                 f"lowerleg01.{s}": f"shin.{s}", f"lowerleg02.{s}": f"shin.{s}", f"foot.{s}": f"foot.{s}"})
MYB = [b[0] for b in Hm.BONES]

_WCACHE = None
def my_weights():
    """(Nbase, len(MYB)) weights of the base mesh on the film rig's bones."""
    global _WCACHE
    if _WCACHE is None:
        par = MC.rig_parents(); W = np.zeros((len(MC.base()["v"]), len(MYB)))
        for b, (ix, w) in MC.rig_weights().items():
            p = b
            while p is not None and p not in BMAP: p = par.get(p)
            W[ix, MYB.index(BMAP.get(p, "hips"))] += w
        s = W.sum(1); z = s < 1e-6
        W[z, MYB.index("hips")] = 1.0; W /= W.sum(1, keepdims=True)
        _WCACHE = W
    return _WCACHE

# ---------------------------------------------------------------- per-character recipe
def recipe(spec):
    k = spec["kind"]; h = spec["height"]; b = spec.get("build", 1.0)
    if k == "boy": years = 11 + 5 * (h - 1.33) / (1.62 - 1.33)
    elif k == "coach": years = 25
    elif spec["id"] == "HARRIS": years = 53
    else: years = 38
    eth = {"caucasian": 1.0} if spec.get("skin") == "pale" else {"asian": 0.85, "caucasian": 0.15}
    r = dict(gender=1.0, age=MC.age_value(years), muscle=0.5 + (0.12 if k in ("diver", "adult") else 0.0),
             weight=float(np.clip(0.5 + (b - 1.0) * 2.5, 0.2, 0.8)), ethnic=eth, years=years)
    return r

def face_targets(spec, seed):
    hw, jaw, chin, nose, eyegap, eyesz, brow, ear, lipw, cheek = spec["face"]
    rnd = np.random.RandomState(seed)
    out = {}
    def two(base, v, k=7.0):
        v = float(np.clip((v - 1.0) * k, -1, 1))
        if abs(v) > 1e-3: out[f"{base}-{'incr' if v > 0 else 'decr'}"] = abs(v)
    two("head/head-scale-horiz", hw); two("chin/chin-width", jaw); two("chin/chin-prominent", chin)
    two("nose/nose-scale-horiz", nose); two("nose/nose-scale-vert", nose, 4)
    for s in ("l", "r"):
        two(f"eyes/{s}-eye-scale", eyesz); two(f"ears/{s}-ear-scale", ear); two(f"cheek/{s}-cheek-bones", cheek)
    two("mouth/mouth-scale-horiz", lipw)
    # small seeded variety so no two faces share a silhouette
    for t, a in (("nose/nose-point-width", 0.5), ("nose/nose-flaring", 0.5), ("head/head-round", 0.4),
                 ("chin/chin-height", 0.4), ("mouth/mouth-scale-vert", 0.4), ("eyebrows/eyebrows-trans", 0.0)):
        v = rnd.uniform(-a, a)
        if t.endswith("head-round"):
            if v > 0: out[t] = v
        elif a > 0: out[f"{t}-{'incr' if v > 0 else 'decr'}"] = abs(v)
    return out

EXPR = {"blink": ("eye-left-closure", "eye-right-closure"), "open": ("mouth-open",), "smile": ("mouth-corner-puller", "mouth-elevation"),
        "frown": ("mouth-depression",), "wide": ("mouth-retraction",), "worry": ("eyebrows-left-inner-up", "eyebrows-right-inner-up")}

HAIR = {"crop": "short01", "spiky": "short01", "buzz": "short01", "fringe": "short04", "side": "short02", "bald": None, "hood": None}
SHOES = {"boy": "shoes05", "coach": "shoes06", "adult": "shoes03", "raincoat": "shoes03"}

# ---------------------------------------------------------------- materials
_IMG = {}
def img(path, non_color=False):
    im = bpy.data.images.load(path, check_existing=True)
    if non_color:
        try: im.colorspace_settings.name = 'Non-Color'
        except Exception: pass
    return im

def tex_mean(path):
    if path in _IMG: return _IMG[path]
    im = img(path); n = im.size[0] * im.size[1]
    px = np.empty(n * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(-1, 4)
    a = px[:, 3] > 0.5
    m = px[a, :3].mean(0) if a.any() else np.array([0.5, 0.5, 0.5])
    _IMG[path] = m; return m

def mat_from_mhmat(mhmat_path, name, tint=None, recolor=None, alpha=False, rough=0.6, sheen=0.0, dirt=0.0, normal_k=1.0,
                   sss=0.0, ao=True, bump_noise=0.0, spec=0.5):
    if name in bpy.data.materials: return bpy.data.materials[name]
    d = MC.read_mhmat(mhmat_path); D = d["dir"]
    g = M.G(name, blend='DITHERED' if alpha else None)
    b = g.bsdf(Roughness=rough, Specular_IOR_Level=spec)
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    col_out = None
    if "diffuseTexture" in d:
        tp = os.path.join(D, d["diffuseTexture"])
        t = g.n("ShaderNodeTexImage"); t.image = img(tp); t.interpolation = 'Cubic'
        col_out = t.outputs['Color']
        if recolor is not None:   # plain dyed fabric: drop the printed texture (logos), keep AO/normal detail
            nz = g.noise(9, 4, 0.6, g.coord("Object"))
            r = g.ramp(nz.outputs['Fac'], [(0.3, tuple(c * 0.88 for c in recolor)), (0.7, tuple(min(1.0, c * 1.1) for c in recolor))])
            col_out = r.outputs[0]
        elif tint is not None:
            m = tex_mean(tp); k = [tint[i] / max(1e-4, m[i]) for i in range(3)]
            mx = g.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1.0
            g.l(col_out, mx.inputs[6]); mx.inputs[7].default_value = (*k, 1); col_out = mx.outputs[2]
        if ao and "aomapTexture" in d:
            at = g.n("ShaderNodeTexImage"); at.image = img(os.path.join(D, d["aomapTexture"]), True)
            mx = g.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 0.85
            g.l(col_out, mx.inputs[6]); g.l(at.outputs['Color'], mx.inputs[7]); col_out = mx.outputs[2]
        if dirt > 0:
            co = g.coord("Object"); nz = g.noise(2.5, 6, 0.65, co)
            r = g.ramp(nz.outputs['Fac'], [(0.42, (0, 0, 0)), (0.68, (1, 1, 1))])
            k = g.n("ShaderNodeMath", operation='MULTIPLY'); g.l(r.outputs[0], k.inputs[0]); k.inputs[1].default_value = min(1.0, dirt)
            mx = g.n("ShaderNodeMix", data_type='RGBA', blend_type='MIX'); g.l(k.outputs[0], mx.inputs[0])
            g.l(col_out, mx.inputs[6]); mx.inputs[7].default_value = (0.11, 0.075, 0.045, 1); col_out = mx.outputs[2]
            rr = g.n("ShaderNodeMath", operation='MULTIPLY_ADD'); g.l(k.outputs[0], rr.inputs[0]); rr.inputs[1].default_value = -0.25
            rr.inputs[2].default_value = rough; g.l(rr.outputs[0], b.inputs['Roughness'])
        g.l(col_out, b.inputs['Base Color'])
        if alpha: g.l(t.outputs['Alpha'], b.inputs['Alpha'])
    else:
        dc = [float(x) for x in d.get("diffuseColor", "0.8 0.8 0.8").split()]
        b.inputs['Base Color'].default_value = (*(recolor or tint or dc), 1)
    nrm = None
    if "normalmapTexture" in d and normal_k > 0:
        nt = g.n("ShaderNodeTexImage"); nt.image = img(os.path.join(D, d["normalmapTexture"]), True)
        nm = g.n("ShaderNodeNormalMap", i_Strength=normal_k); g.l(nt.outputs['Color'], nm.inputs['Color']); nrm = nm.outputs[0]
    if bump_noise > 0:
        bp = g.n("ShaderNodeBump", i_Strength=bump_noise, i_Distance=0.0006)
        g.l(g.noise(320, 3, 0.55, g.coord("Object")).outputs['Fac'], bp.inputs['Height'])
        if nrm is not None: g.l(nrm, bp.inputs['Normal'])
        nrm = bp.outputs[0]
    if nrm is not None: g.l(nrm, b.inputs['Normal'])
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Scale'].default_value = 0.012
        try: b.inputs['Subsurface Radius'].default_value = (1.0, 0.4, 0.22)
        except Exception: pass
    m = g.done(b)
    if alpha:
        try: m.use_backface_culling = False
        except Exception: pass
    return m

# ---------------------------------------------------------------- the character
class MHCharacter(Hm.Character):
    def __init__(self, spec, name=None, dirt=0.0, pale=0.0, lod=1, outfit=None, col=None):
        self.spec = spec; self.name = name or spec["id"]; self.H = spec["height"]
        self.dirt = dirt; self.pale = pale; self.lod = lod
        self.kind = spec["kind"]; self.outfit = outfit or {"boy": "kit", "coach": "coach", "adult": "adult", "diver": "wetsuit"}[self.kind]
        self.col = col or bpy.context.collection
        import random
        self.rnd = random.Random(hash(self.name) & 0xffff)
        self.parts = {}; self.brows = []
        self._mats()
        self._build()
        old_v = Hm._v
        Hm._v = lambda j, H: self.JP[j].copy()
        try:
            self._extras()
        finally:
            Hm._v = old_v
        bpy.context.view_layer.update()

    # -- geometry pipeline: MH space -> film space
    def _xf(self, V, W=None):
        """MH-space verts -> Blender metres with arm/leg retarget; W: per-vertex film-rig weights."""
        P = MC.to_bl(V) * self.s + self.shift
        if W is None: return P
        out = P.copy()
        for bi, (A, t) in self.mats.items():
            w = W[:, bi]
            nz = w > 1e-6
            if not nz.any(): continue
            out[nz] += w[nz, None] * ((P[nz] @ A.T + t) - P[nz])
        return out

    def _build(self):
        B = MC.base(); spec = self.spec
        r = recipe(spec); self.recipe = r
        w = MC.macro_weights(gender=r["gender"], age=r["age"], muscle=r["muscle"], weight=r["weight"], ethnic=r["ethnic"])
        w.update(face_targets(spec, hash(self.name) & 0xffff))
        V0 = MC.apply_targets(B["v"], w); self.V0 = V0
        body = B["groups"]["body"]
        P = MC.to_bl(V0)
        h = P[body, 2].max() - P[body, 2].min()
        self.s = s = self.H / h
        Jm = MC.joints(V0)
        pel = MC.to_bl(Jm["pelvis"]) * s
        self.shift = np.array([0.0, -pel[1], -P[body, 2].min() * s])
        JB = {k: MC.to_bl(v) * s + self.shift for k, v in Jm.items()}
        W = my_weights(); self.W = W
        # ---- retarget limbs (rotations only, lengths kept)
        H = self.H; self.mats = {}
        def rot(a, b):
            q = Vector(a).normalized().rotation_difference(Vector(b).normalized())
            return np.array(q.to_matrix())
        def about(R, c):
            return R, c - R @ c
        JP = {}
        for s_, l in (("L", "l"), ("R", "r")):
            sh, el, wr, kn = JB[f"{l}-shoulder"], JB[f"{l}-elbow"], JB[f"{l}-hand"], JB[f"{l}-finger-3-1"]
            dua = Hm._v(f"elbow.{s_}", 1) - Hm._v(f"shoulder.{s_}", 1); dfa = Hm._v(f"wrist.{s_}", 1) - Hm._v(f"elbow.{s_}", 1)
            R1 = rot(el - sh, dua); A1, t1 = about(R1, sh)
            el2 = A1 @ el + t1; wr1 = A1 @ wr + t1
            R2 = rot(wr1 - el2, dfa); A2 = R2 @ A1; t2 = R2 @ t1 + (el2 - R2 @ el2)
            self.mats[MYB.index(f"upperarm.{s_}")] = (A1, t1)
            self.mats[MYB.index(f"forearm.{s_}")] = (A2, t2)
            self.mats[MYB.index(f"hand.{s_}")] = (A2, t2)
            JP[f"shoulder.{s_}"] = sh; JP[f"elbow.{s_}"] = el2; JP[f"wrist.{s_}"] = A2 @ wr + t2; JP[f"hand.{s_}"] = A2 @ kn + t2
            JP[f"fingers.{s_}"] = A2 @ JB[f"{l}-finger-3-4"] + t2; JP[f"thumb.{s_}"] = A2 @ JB[f"{l}-finger-1-3"] + t2
            hp, kn_, an, to = JB[f"{l}-upper-leg"], JB[f"{l}-knee"], JB[f"{l}-ankle"], JB[f"{l}-toe-3-1"]
            dth = Hm._v(f"knee.{s_}", 1) - Hm._v(f"hip.{s_}", 1); dsh = Hm._v(f"ankle.{s_}", 1) - Hm._v(f"knee.{s_}", 1)
            R1 = rot(kn_ - hp, dth); A1, t1 = about(R1, hp)
            kn2 = A1 @ kn_ + t1; an1 = A1 @ an + t1
            R2 = rot(an1 - kn2, dsh); A2 = R2 @ A1; t2 = R2 @ t1 + (kn2 - R2 @ kn2)
            self.mats[MYB.index(f"thigh.{s_}")] = (A1, t1)
            self.mats[MYB.index(f"shin.{s_}")] = (A2, t2)
            self.mats[MYB.index(f"foot.{s_}")] = (A2, t2)
            JP[f"hip.{s_}"] = hp; JP[f"knee.{s_}"] = kn2; JP[f"ankle.{s_}"] = A2 @ an + t2; JP[f"toe.{s_}"] = A2 @ to + t2
        JP.update(pelvis=JB["pelvis"], spine=JB["spine-3"], chest=JB["spine-1"], neck_b=JB["neck"], neck_t=JB["head"], belly=JB["spine-4"])
        for s_, l in (("L", "l"), ("R", "r")):
            JP[f"trap.{s_}"] = JB[f"{l}-clavicle"]; JP[f"thighm.{s_}"] = (JP[f"hip.{s_}"] + JP[f"knee.{s_}"]) / 2
            JP[f"calf.{s_}"] = (JP[f"knee.{s_}"] + JP[f"ankle.{s_}"]) / 2
        self.Pbase = self._xf(V0, W)
        # ---- shoes decide the ground: lift so the lowest sole point sits on z=0
        self.assets = {}
        shoe = None if self.outfit == "wetsuit" else SHOES.get(self.kind if self.outfit != "raincoat" else "raincoat")
        lift = 0.0
        if shoe:
            clo = MC.read_mhclo(os.path.join(SY, "clothes", shoe, shoe + ".mhclo"))
            Va, I, Wt = MC.fit_mhclo(clo, V0); Wa = (W[I] * Wt[..., None]).sum(1)
            lift = -self._xf(Va, Wa)[:, 2].min()
        else:
            lift = -self.Pbase[body, 2].min()
        self.shift[2] += lift; self.Pbase[:, 2] += lift
        self.JP = {k: Vector(v + np.array([0, 0, lift])) for k, v in JP.items()}
        self.drop_k = self.JP["hip.L"].z / (0.472 * self.H)
        self._armature_mh()
        self._body_mh()
        self._head_mh()
        self._dress()

    # -- armature at this body's joints (same bones / rolls as human.Character)
    def _armature_mh(self):
        ad = bpy.data.armatures.new(self.name + "_rig")
        arm = bpy.data.objects.new(self.name, ad); self.col.objects.link(arm); self.arm = arm
        bpy.context.view_layer.objects.active = arm
        for o in bpy.context.selected_objects: o.select_set(False)
        arm.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        eb = ad.edit_bones
        for name, h, t, p in Hm.BONES:
            b = eb.new(name); b.head = self.JP[h]
            b.tail = self.JP[t] if t else self.JP[h] + Vector((0, 0, 0.14 * self.H))
            if p: b.parent = eb[p]
            fwd = Vector((0, -1, 0))
            if abs(b.vector.normalized().dot(fwd)) > 0.9: b.align_roll(Vector((0, 0, 1)))
            else: b.align_roll(fwd)
        bpy.ops.object.mode_set(mode='OBJECT')
        for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
        ad.display_type = 'STICK'
        self.bone_segs = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in ad.bones}

    def _skin(self, ob, W, vidx=None):
        Wv = W if vidx is None else W[vidx]
        for bi, bn in enumerate(MYB):
            col = Wv[:, bi]; nz = np.nonzero(col > 2e-3)[0]
            if not len(nz): continue
            vg = ob.vertex_groups.new(name=bn)
            for i in nz: vg.add([int(i)], float(col[i]), 'REPLACE')
        mod = ob.modifiers.new("arm", 'ARMATURE'); mod.object = self.arm
        ob.parent = self.arm

    def _mesh(self, name, P, faces, uvs=None, fuv=None, mat=None, smooth=True):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in P], [], faces)
        if uvs is not None and fuv is not None and len(uvs):
            ul = me.uv_layers.new(name="UV")
            flat = np.array([uvs[i] if i >= 0 else (0, 0) for f in fuv for i in f], dtype=np.float32)
            if len(flat) == len(ul.data): ul.data.foreach_set("uv", flat.ravel())
        for p in me.polygons: p.use_smooth = smooth
        if mat: me.materials.append(mat)
        ob = bpy.data.objects.new(name, me); self.col.objects.link(ob)
        return ob

    def _body_mh(self):
        B = MC.base()
        fi = [i for i, g in enumerate(B["g"]) if g == "body"]
        used = sorted({v for i in fi for v in B["f"][i]})
        remap = {v: k for k, v in enumerate(used)}; self.body_used = np.array(used); self.body_remap = remap
        faces = [[remap[v] for v in B["f"][i]] for i in fi]; fuv = [B["fu"][i] for i in fi]
        self.body_faces_idx = fi
        skin_dir = os.path.join(SY, "skins", self._skin_name())
        tone = C.SKIN[self.spec["skin"]]
        if self.pale > 0:
            gy = sum(tone) / 3; tone = tuple(c * (1 - 0.35 * self.pale) + gy * 1.15 * 0.35 * self.pale for c in tone)
        gy = sum(tone) / 3; tone = tuple(c * 0.72 + gy * 0.28 for c in tone)   # a little less saturated than the old flat shader needed
        mname = f"MHSkin_{self.spec['skin']}_{self._skin_name()}_{self.pale:.1f}_{self.dirt:.1f}"
        self.m_skin = mat_from_mhmat(os.path.join(skin_dir, self._skin_name() + ".mhmat"), mname,
                                     tint=tuple(c * 1.0 for c in tone), rough=0.48, sss=0.15, bump_noise=0.05, dirt=self.dirt * 0.5, spec=0.45)
        ob = self._mesh(self.name + "_body", self.Pbase[used], faces, B["vt"], fuv, self.m_skin)
        self.body = ob
        self._skin(ob, self.W, self.body_used)
        # expression shape keys
        ob.shape_key_add(name="Basis")
        eth = "caucasian" if "caucasian" in self.recipe["ethnic"] and self.recipe["ethnic"].get("caucasian", 0) > 0.5 else "asian"
        self.expr_delta = {}
        for k, ts in EXPR.items():
            d = np.zeros_like(self.V0)
            for t in ts:
                tt = MC.target(f"expression/units/{eth}/{t}")
                if tt is not None: d[tt[0]] += tt[1]
            self.expr_delta[k] = d
            kb = ob.shape_key_add(name=k, from_mix=False)
            P = self.Pbase + MC.to_bl(d) * self.s
            kb.data.foreach_set("co", P[used].astype(np.float32).ravel())
            kb.slider_min = -0.3; kb.value = 0.0
        if self.lod >= 1:
            ss = ob.modifiers.new("ss", 'SUBSURF'); ss.levels = 0; ss.render_levels = 1
        self.mouth = ob
        # 'lids' handles drive the blink key (old API: rotation x, -16 deg open .. 58 deg closed)
        self.lids = []
        for sx in (-1, 1):
            e = bpy.data.objects.new(f"{self.name}_lid{sx}", None); self.col.objects.link(e)
            e.parent = self.arm; e.rotation_mode = 'XYZ'; e.rotation_euler.x = math.radians(-16); e.hide_render = True
            self.lids.append(e)
        e = self.lids[0]
        fc = ob.data.shape_keys.key_blocks["blink"].driver_add("value")
        dv = fc.driver; dv.type = 'SCRIPTED'
        var = dv.variables.new(); var.name = "a"; var.type = 'TRANSFORMS'
        var.targets[0].id = e; var.targets[0].transform_type = 'ROT_X'; var.targets[0].transform_space = 'LOCAL_SPACE'
        dv.expression = "(a + 0.2793) / 1.2915"

    def _skin_name(self):
        k = self.kind; age = self.recipe["years"]
        race = "caucasian" if self.spec.get("skin") == "pale" else "asian"
        band = "young" if age < 35 else ("middleage" if age < 60 else "old")
        return f"{band}_{race}_male"

    def _asset(self, rel, mat, name, expr_keys=False, extra_offset=0.0):
        """Fit a .mhclo asset (path relative to sysassets) onto this body; returns the object."""
        p = os.path.join(SY, rel)
        clo = MC.read_mhclo(p)
        v, vt, f, fu, g = MC.read_obj(os.path.join(clo["dir"], clo["obj_file"]))
        Va, I, Wt = MC.fit_mhclo(clo, self.V0)
        Wa = (self.W[I] * Wt[..., None]).sum(1)
        P = self._xf(Va, Wa)
        if extra_offset:
            # push outward from the body centreline (tiny, avoids skin poke-through in tight spots)
            c = np.zeros_like(P); c[:, 2] = P[:, 2]
            d = P - c; n = np.linalg.norm(d[:, :2], axis=1, keepdims=True) + 1e-6
            P[:, :2] += d[:, :2] / n * extra_offset
        ob = self._mesh(f"{self.name}_{name}", P, f, vt, fu, mat)
        self._skin(ob, Wa)
        if expr_keys:
            ob.shape_key_add(name="Basis")
            for k, d in self.expr_delta.items():
                Vk, _, _ = MC.fit_mhclo(clo, self.V0 + d)
                kb = ob.shape_key_add(name=k, from_mix=False)
                kb.data.foreach_set("co", self._xf(Vk, Wa).astype(np.float32).ravel())
            for k in self.expr_delta:
                src = self.body.data.shape_keys.key_blocks[k]; dst = ob.data.shape_keys.key_blocks[k]
                fc = dst.driver_add("value"); dv = fc.driver; dv.type = 'AVERAGE'
                var = dv.variables.new(); var.type = 'SINGLE_PROP'
                var.targets[0].id_type = 'KEY'; var.targets[0].id = self.body.data.shape_keys
                var.targets[0].data_path = f'key_blocks["{k}"].value'
        self.assets[name] = ob
        return ob

    def _head_mh(self):
        H = self.H
        hc = (self.JP["neck_t"] + Vector((0, 0, 0.0))).copy()
        eyes = [self.JP_eye(l) for l in ("l", "r")]
        self.head_center = (eyes[0] + eyes[1]) / 2 + Vector((0, 0.03 * H / 1.5, -0.01))
        self.head_r = (0.075 * H / 1.5, 0.095 * H / 1.5, 0.11 * H / 1.5)
        self.head = self.body
        # eyes (two objects so gaze can rotate them)
        em = mat_from_mhmat(os.path.join(SY, "eyes", "materials", "brown.mhmat"), "MHEye_brown", rough=0.08, spec=0.6, alpha=True)
        try:
            b = [n for n in em.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
            b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = 0.02
        except Exception: pass
        eo = self._asset("eyes/high-poly/high-poly.mhclo", em, "eyes")
        self.eyes = []
        for sx, l in ((1, "l"), (-1, "r")):
            c = self.JP_eye(l)
            o = eo.copy(); o.data = eo.data.copy(); o.name = f"{self.name}_eye_{l}"; self.col.objects.link(o)
            import bmesh
            bm = bmesh.new(); bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x * sx < 0], context='VERTS')
            bm.to_mesh(o.data); bm.free()
            for m in list(o.modifiers): o.modifiers.remove(m)
            o.vertex_groups.clear()
            for v in o.data.vertices: v.co -= c
            piv = bpy.data.objects.new(f"{self.name}_eyepiv_{l}", None); self.col.objects.link(piv)
            piv.parent = self.arm; piv.parent_type = 'BONE'; piv.parent_bone = "head"
            bpy.context.view_layer.update()
            piv.matrix_world = self.arm.matrix_world @ Matrix.Translation(c)   # axis-aligned pivot: gaze rotates in character space
            o.parent = piv; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)
            o.rotation_mode = 'XYZ'
            self.eyes.append(o)
        bpy.data.objects.remove(eo); self.assets.pop("eyes", None)
        hc_ = C.HAIR[self.spec.get("hair_color", "black")]
        bm_ = mat_from_mhmat(os.path.join(SY, "eyebrows", "eyebrow001", "eyebrow001.mhmat"), f"MHBrow_{hc_}", tint=tuple(c * 3 for c in hc_), alpha=True, rough=0.7)
        self._asset("eyebrows/eyebrow00%d/eyebrow00%d.mhclo" % ((2, 2) if self.kind == "boy" else (6, 6)), bm_, "brows", expr_keys=True)
        lm = mat_from_mhmat(os.path.join(SY, "eyelashes", "eyelashes01", "eyelashes01.mhmat"), "MHLash", alpha=True, rough=0.6)
        self._asset("eyelashes/eyelashes01/eyelashes01.mhclo", lm, "lashes", expr_keys=True)
        style = self.spec.get("hair", "crop")
        hn = HAIR.get(style)
        if hn and self.outfit != "wetsuit":
            hm = mat_from_mhmat(os.path.join(SY, "hair", hn, hn + ".mhmat"), f"MHHair_{hn}_{hc_}", tint=tuple(max(c, 0.004) * 1.6 for c in hc_),
                                alpha=True, rough=0.55, spec=0.35, ao=False)
            ho = self._asset(f"hair/{hn}/{hn}.mhclo", hm, "hair")
            if style == "buzz":
                # close crop: pull the cards toward the scalp
                c = self.head_center
                for v in ho.data.vertices:
                    d = v.co - c; v.co = c + d * 0.965
            self.hair = ho

    def JP_eye(self, l):
        B = MC.base(); ix = B["groups"][f"joint-{l}-eye"]
        return Vector(self._xf(self.V0[ix], self.W[ix]).mean(0))

    def _dress(self):
        o = self.outfit; d = round(self.dirt, 2); H = self.H
        if o in ("kit", "coach", "adult", "raincoat"):
            suit = {"kit": "male_casualsuit06", "coach": "male_casualsuit02", "adult": "male_casualsuit05", "raincoat": "male_casualsuit05"}[o]
            sdir = os.path.join(SY, "clothes", suit, suit + ".mhmat")
            top_c = {"kit": C.KIT["shirt"], "coach": self.spec.get("jacket", (0.07, 0.08, 0.09))}.get(o, self.spec.get("outfit", {}).get("top", (0.2, 0.2, 0.22)))
            if o == "raincoat": top_c = self.spec.get("coat", (0.85, 0.45, 0.05))
            bot_c = {"kit": C.KIT["shorts"], "coach": (0.03, 0.03, 0.035)}.get(o, self.spec.get("outfit", {}).get("legs", (0.08, 0.08, 0.09)))
            mt = mat_from_mhmat(sdir, f"MHTop_{suit}_{top_c}_{d}", recolor=top_c, rough=0.85, sheen=0.0, dirt=d)
            mb = mat_from_mhmat(sdir, f"MHBot_{suit}_{bot_c}_{d}", recolor=bot_c, rough=0.88, sheen=0.0, dirt=d)
            ob = self._asset(f"clothes/{suit}/{suit}.mhclo", mt, "clothes")
            ob.data.materials.append(mb)
            waist = (self.JP["pelvis"].z * 0.55 + self.JP["spine"].z * 0.45)
            kneeZ = self.JP["knee.L"].z
            import bmesh
            bm = bmesh.new(); bm.from_mesh(ob.data)
            parts = []; seen = set()
            for f0 in bm.faces:
                if f0.index in seen: continue
                stack = [f0]; part = []
                seen.add(f0.index)
                while stack:
                    f = stack.pop(); part.append(f)
                    for e in f.edges:
                        for f2 in e.link_faces:
                            if f2.index not in seen: seen.add(f2.index); stack.append(f2)
                parts.append(part)
            for part in parts:
                zc = sum(f.calc_center_median().z for f in part) / len(part)
                mi = 0 if zc > waist else 1
                for f in part: f.material_index = mi
            if o == "kit":   # football shorts: cut the trousers above the knee
                cut = kneeZ + 0.33 * (self.JP["hip.L"].z - kneeZ)
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 1 and f.calc_center_median().z < cut], context='FACES')
                # gold trim band at sleeve ends and collar via material 2
            bm.to_mesh(ob.data); bm.free()
            sol = ob.modifiers.new("sol", 'SOLIDIFY'); sol.thickness = 0.003; sol.offset = 1.0
            ob.modifiers.move(len(ob.modifiers) - 1, 0)
            self.garment = ob
            self._hide_under(ob)
        elif o == "wetsuit":
            ws = M.wetsuit(pz=round(self.JP["chest"].z + 0.03 * H, 3), kz=round(self.JP["knee.L"].z, 3), mud=round(0.7 * self.dirt, 2))
            g = self.body.copy(); g.data = self.body.data.copy(); g.name = self.name + "_suit"; self.col.objects.link(g)
            g.data.materials.clear(); g.data.materials.append(ws)
            import bmesh
            bm = bmesh.new(); bm.from_mesh(g.data)
            hz = self.JP["neck_t"].z - 0.01; hc = self.head_center
            def face_hole(c):   # hood: keep the head, open only the face (brow to chin)
                return c.z > hz and c.y < hc.y - 0.02 * H / 1.8 and abs(c.x) < 0.068 * H / 1.8 and hc.z - 0.1 * H / 1.8 < c.z < hc.z + 0.055 * H / 1.8
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if face_hole(f.calc_center_median())], context='FACES')
            bm.to_mesh(g.data); bm.free()
            try: g.shape_key_clear()
            except Exception: pass
            sol = g.modifiers.new("sol", 'SOLIDIFY'); sol.thickness = 0.004; sol.offset = 1.0
            g.modifiers.move(len(g.modifiers) - 1, 0)
            self.garment = g
        shoe = None if o == "wetsuit" else SHOES.get(self.kind if o != "raincoat" else "raincoat")
        if shoe:
            sc = tuple(self.spec.get("shoes", (0.2, 0.2, 0.2)))
            ms = mat_from_mhmat(os.path.join(SY, "clothes", shoe, shoe + ".mhmat"), f"MHShoe_{shoe}_{sc}_{d}",
                                tint=None if self.kind != "boy" else None, rough=0.55, dirt=d * 1.4)
            self._asset(f"clothes/{shoe}/{shoe}.mhclo", ms, "shoes")

    def _hide_under(self, garment):
        """Delete body faces that sit fully inside the garment (no poke-through, less to render)."""
        import bmesh
        from mathutils.bvhtree import BVHTree
        dg = bpy.context.evaluated_depsgraph_get()
        gm = garment.data
        bvh = BVHTree.FromPolygons([v.co for v in gm.vertices], [p.vertices for p in gm.polygons])
        me = self.body.data
        hide = set()
        for v in me.vertices:
            loc, nrm, idx, dist = bvh.find_nearest(v.co, 0.03)
            if loc is not None:
                # inside if the body vertex is behind the garment surface
                if (v.co - loc).dot(nrm) < 0.002: hide.add(v.index)
        neck_z = self.JP["neck_b"].z
        bm = bmesh.new(); bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        kill = [f for f in bm.faces if all(v.index in hide for v in f.verts) and f.calc_center_median().z < neck_z - 0.02]
        bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
        # shape keys survive bmesh round-trip only via from_mesh(use_shape_key) -> keep simple: rebuild keys
        bm.to_mesh(me); bm.free()

    # numbers on the back of the jersey / diver kit need a surface probe on the new head & body
    def _surface_y(self, x, z):
        hc = self.head_center; best = None
        for v in self.body.data.vertices:
            co = v.co - hc
            if co.y < 0 and abs(co.x - x) < 0.008 and abs(co.z - z) < 0.008:
                if best is None or co.y < best: best = co.y
        return best if best is not None else -self.head_r[1]

    def _extras(self):
        H = self.H
        if self.outfit == "kit" and self.spec.get("num") and self.lod >= 1:
            cu = bpy.data.curves.new("num", 'FONT'); cu.body = str(self.spec["num"]); cu.size = 0.11 * H
            cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.0006 * H
            fp = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
            if os.path.exists(fp): cu.font = bpy.data.fonts.load(fp, check_existing=True)
            no = bpy.data.objects.new(self.name + "_num", cu); self.col.objects.link(no)
            cu.materials.append(M.plain(C.KIT["number"], rough=0.6, name="NumberWhite"))
            chest = self.JP["chest"]; gz = chest.z + 0.005 * H
            g = self.garment.data
            yb = max((v.co.y for v in g.vertices if abs(v.co.x) < 0.02 * H and abs(v.co.z - gz) < 0.02 * H), default=chest.y + 0.08 * H)
            mw = Matrix.Translation((0, yb + 0.0045, gz)) @ Euler((math.radians(90), 0, math.radians(180))).to_matrix().to_4x4()
            self._attach(no, "chest", mw)
        if self.outfit == "wetsuit":
            self._diver_kit()
            self._diver_upgrade()

    def _diver_upgrade(self):
        """Sidemount harness (belt + shoulder straps fitted on the suit), helmet rim."""
        import bmesh
        H = self.H; JP = self.JP; g = self.garment
        st = g.copy(); st.data = g.data.copy(); st.name = self.name + "_harness"; self.col.objects.link(st)
        for m in list(st.modifiers):
            if m.type == 'SOLIDIFY': st.modifiers.remove(m)
        st.data.materials.clear(); st.data.materials.append(M.webbing())
        vg = {i: gr.name for i, gr in enumerate(st.vertex_groups)}
        armish = ("upperarm", "forearm", "hand", "thigh", "shin", "foot", "head", "neck")
        me = st.data
        bad = set()
        for v in me.vertices:
            for ge in v.groups:
                if ge.weight > 0.3 and vg.get(ge.group, "").startswith(armish): bad.add(v.index); break
        waist = JP["pelvis"].z * 0.4 + JP["spine"].z * 0.6
        shx = abs(JP["shoulder.L"].x); top = JP["neck_b"].z + 0.01 * H
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        def keep(f):
            if any(v.index in bad for v in f.verts): return False
            c = f.calc_center_median()
            if abs(c.z - waist) < 0.017 * H: return True
            if waist < c.z < top and any(abs(c.x - sx * 0.42 * shx) < 0.017 * H for sx in (-1, 1)): return True
            return False
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f)], context='FACES')
        bm.normal_update()
        for v in bm.verts: v.co += v.normal * 0.008
        bm.to_mesh(me); bm.free()
        sol = st.modifiers.new("sol", 'SOLIDIFY'); sol.thickness = 0.003; sol.offset = 1.0
        st.modifiers.move(len(st.modifiers) - 1, 0)
        hm = bpy.data.objects.get(self.name + "_helmet")
        if hm:
            bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.06, major_segments=40, minor_segments=8)
            r = bpy.context.object; r.name = self.name + "_helmetrim"
            for c in r.users_collection: c.objects.unlink(r)
            self.col.objects.link(r)
            r.data.materials.append(M.plain((0.03, 0.03, 0.03), rough=0.6, name="HelmetRim"))
            r.parent = hm; r.location = (0, 0, -0.1); r.scale = (1.03, 1.03, 1.0)
            bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.035, major_segments=40, minor_segments=6)
            rb = bpy.context.object; rb.name = self.name + "_helmetrib"
            for c in rb.users_collection: c.objects.unlink(rb)
            self.col.objects.link(rb)
            rb.data.materials.append(hm.data.materials[0])
            rb.parent = hm; rb.rotation_euler = (0, math.radians(90), 0); rb.scale = (1.0, 0.99, 1.0)


def cast(ids, dirt=0.0, pale=0.0, lod=1, outfit_override=None):
    out = {}
    for i in ids:
        base = i.split("#")[0]
        if base.startswith("B"): spec = next(b for b in C.BOYS if b["id"] == base)
        elif base == "EK": spec = C.COACH
        else: spec = C.ADULTS[base]
        out[i] = MHCharacter(spec, name=i.replace("#", "_"), dirt=dirt, pale=pale, lod=lod, outfit=outfit_override)
    return out
