"""Procedural stylised-realistic humans with rig, face controls and outfits.

Convention: characters face -Y, Z up, feet on z=0 at the armature origin.
All bone rolls are aligned so local +X rotation = flex forward for every bone.
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, Euler
from . import materials as M

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "production"))
import characters as C

# ---------------------------------------------------------------- skeleton (normalised, H=1)
J = {
    "pelvis": (0, 0, 0.50), "spine": (0, 0, 0.60), "chest": (0, 0, 0.695), "neck_b": (0, 0, 0.80), "neck_t": (0, 0, 0.845),
    "shoulder.L": (0.108, 0.0, 0.782), "elbow.L": (0.140, 0.012, 0.615), "wrist.L": (0.158, -0.008, 0.472), "hand.L": (0.163, -0.014, 0.415),
    "hip.L": (0.060, 0, 0.472), "knee.L": (0.066, -0.006, 0.268), "ankle.L": (0.066, 0.012, 0.046), "toe.L": (0.066, -0.078, 0.014),
    "trap.L": (0.058, 0.006, 0.797), "thumb.L": (0.146, -0.034, 0.452), "fingers.L": (0.166, -0.018, 0.388),
    "thighm.L": (0.063, -0.003, 0.37), "calf.L": (0.066, 0.008, 0.185), "belly": (0, -0.004, 0.548),
}
for k in list(J):
    if k.endswith(".L"):
        x, y, z = J[k]; J[k[:-2] + ".R"] = (-x, y, z)

EDGES = [("pelvis", "belly"), ("belly", "spine"), ("spine", "chest"), ("chest", "neck_b"), ("neck_b", "neck_t")]
for s in ("L", "R"):
    EDGES += [("neck_b", f"trap.{s}"), (f"trap.{s}", f"shoulder.{s}"), (f"shoulder.{s}", f"elbow.{s}"), (f"elbow.{s}", f"wrist.{s}"),
              (f"wrist.{s}", f"hand.{s}"), (f"hand.{s}", f"fingers.{s}"), (f"wrist.{s}", f"thumb.{s}"),
              ("pelvis", f"hip.{s}"), (f"hip.{s}", f"thighm.{s}"), (f"thighm.{s}", f"knee.{s}"), (f"knee.{s}", f"calf.{s}"),
              (f"calf.{s}", f"ankle.{s}"), (f"ankle.{s}", f"toe.{s}")]

RAD = {"pelvis": (0.090, 0.068), "belly": (0.078, 0.060), "spine": (0.076, 0.056), "chest": (0.096, 0.063), "neck_b": (0.037, 0.035),
       "neck_t": (0.030, 0.030), "trap": (0.040, 0.038), "shoulder": (0.042, 0.041), "elbow": (0.026, 0.027), "wrist": (0.019, 0.016),
       "hand": (0.025, 0.012), "fingers": (0.021, 0.009), "thumb": (0.0085, 0.0085),
       "hip": (0.058, 0.060), "thighm": (0.054, 0.055), "knee": (0.036, 0.037), "calf": (0.038, 0.041), "ankle": (0.023, 0.026), "toe": (0.026, 0.015)}

BONES = [  # name, head joint, tail joint, parent
    ("hips", "pelvis", "spine", None), ("spine", "spine", "chest", "hips"), ("chest", "chest", "neck_b", "spine"),
    ("neck", "neck_b", "neck_t", "chest"), ("head", "neck_t", None, "neck")]
for s in ("L", "R"):
    BONES += [(f"clavicle.{s}", "neck_b", f"shoulder.{s}", "chest"), (f"upperarm.{s}", f"shoulder.{s}", f"elbow.{s}", f"clavicle.{s}"),
              (f"forearm.{s}", f"elbow.{s}", f"wrist.{s}", f"upperarm.{s}"), (f"hand.{s}", f"wrist.{s}", f"hand.{s}", f"forearm.{s}"),
              (f"thigh.{s}", f"hip.{s}", f"knee.{s}", "hips"), (f"shin.{s}", f"knee.{s}", f"ankle.{s}", f"thigh.{s}"),
              (f"foot.{s}", f"ankle.{s}", f"toe.{s}", f"shin.{s}")]

def _v(j, H): return Vector(J[j]) * H

def _gauss(p, c, s):
    d = [(p[i] - c[i]) / s[i] for i in range(3)]
    return math.exp(-0.5 * sum(x * x for x in d))

# ---------------------------------------------------------------- Character
class Character:
    def __init__(self, spec, name=None, dirt=0.0, pale=0.0, lod=1, outfit=None, col=None):
        self.spec = spec; self.name = name or spec["id"]; self.H = spec["height"]
        self.dirt = dirt; self.pale = pale; self.lod = lod
        self.kind = spec["kind"]; self.outfit = outfit or {"boy": "kit", "coach": "coach", "adult": "adult", "diver": "wetsuit"}[self.kind]
        self.col = col or bpy.context.collection
        self.drop_k = 1.0
        self.parts = {}
        rnd = random.Random(hash(self.name) & 0xffff)
        self.rnd = rnd
        self._mats()
        self._armature()
        self._body()
        self._head()
        self._extras()
        bpy.context.view_layer.update()

    # ---------------- materials
    def _mats(self):
        s = self.spec; tone = C.SKIN[s["skin"]]
        if self.pale > 0:
            g = sum(tone) / 3
            tone = tuple(c * (1 - 0.35 * self.pale) + (g * 1.15) * 0.35 * self.pale for c in tone)
        self.m_skin = M.skin(tuple(round(c, 3) for c in tone), name=f"Skin_{s['skin']}_{self.pale:.1f}")
        d = round(self.dirt, 2)
        if self.outfit == "kit":
            self.m_shirt = M.cloth(C.KIT["shirt"], name=f"Jersey_{d}", dirt=d, weave=300)
            self.m_shorts = M.cloth(C.KIT["shorts"], name=f"Shorts_{d}", dirt=d)
            self.m_socks = M.cloth(C.KIT["socks"], name=f"Socks_{d}", dirt=d * 1.3, weave=500)
            self.m_trim = M.plain(C.KIT["trim"], rough=0.6, name="Trim")
        elif self.outfit == "coach":
            self.m_shirt = M.cloth(s.get("jacket", (0.07, 0.08, 0.09)), name=f"Jacket_{d}", dirt=d, rough=0.7)
            self.m_shorts = M.cloth((0.03, 0.03, 0.035), name=f"Track_{d}", dirt=d)
            self.m_socks = self.m_shorts; self.m_trim = M.plain((0.5, 0.5, 0.5), rough=0.5, name="TrimGrey")
        elif self.outfit == "adult":
            o = s.get("outfit", {}); self.m_shirt = M.cloth(o.get("top", (0.2, 0.2, 0.22)), name=f"Top_{s['id']}", dirt=d, rough=0.75)
            self.m_shorts = M.cloth(o.get("legs", (0.08, 0.08, 0.09)), name=f"Legs_{s['id']}", dirt=d)
            self.m_socks = self.m_shorts; self.m_trim = self.m_shirt
        elif self.outfit == "raincoat":
            o = s.get("coat", (0.85, 0.45, 0.05)); self.m_shirt = M.plain(o, rough=0.25, coat=0.4, name=f"Rain_{o}")
            self.m_shorts = M.cloth((0.08, 0.08, 0.1), name="RainLegs"); self.m_socks = self.m_shorts; self.m_trim = self.m_shirt
        else:  # wetsuit
            self.m_shirt = M.wetsuit(); self.m_shorts = self.m_shirt; self.m_socks = self.m_shirt; self.m_trim = M.plain((0.2, 0.2, 0.22), name="SuitTrim")
        sh = s.get("shoes", (0.2, 0.2, 0.2))
        self.m_shoes = M.plain(tuple(sh), rough=0.45, name=f"Shoe_{sh}") if self.outfit != "wetsuit" else M.plain((0.02, 0.02, 0.02), rough=0.3, name="Fin")
        self.m_hair = M.hair(C.HAIR[s.get("hair_color", "black")], name=f"Hair_{s.get('hair_color','black')}")

    # ---------------- armature
    def _armature(self):
        H = self.H
        ad = bpy.data.armatures.new(self.name + "_rig")
        arm = bpy.data.objects.new(self.name, ad); self.col.objects.link(arm)
        self.arm = arm
        bpy.context.view_layer.objects.active = arm
        for o in bpy.context.selected_objects: o.select_set(False)
        arm.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        eb = ad.edit_bones
        for name, h, t, p in BONES:
            b = eb.new(name); b.head = _v(h, H)
            b.tail = _v(t, H) if t else _v(h, H) + Vector((0, 0, 0.14 * H))
            if p: b.parent = eb[p]
            fwd = Vector((0, -1, 0))
            if abs(b.vector.normalized().dot(fwd)) > 0.9: b.align_roll(Vector((0, 0, 1)))
            else: b.align_roll(fwd)
        bpy.ops.object.mode_set(mode='OBJECT')
        for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
        ad.display_type = 'STICK'
        try: arm.hide_render = True
        except Exception: pass
        self.bone_segs = {}
        for b in ad.bones:
            self.bone_segs[b.name] = (b.head_local.copy(), b.tail_local.copy())

    # ---------------- body
    def _body(self):
        H, B = self.H, self.spec.get("build", 1.0)
        me = bpy.data.meshes.new(self.name + "_bodysk")
        names = list(J.keys()); idx = {n: i for i, n in enumerate(names)}
        verts = [Vector(J[n]) * H for n in names]
        me.from_pydata(verts, [(idx[a], idx[b]) for a, b in EDGES], [])
        ob = bpy.data.objects.new(self.name + "_skel", me); self.col.objects.link(ob)
        sk = ob.modifiers.new("skin", 'SKIN'); sk.use_smooth_shade = True
        sk.branch_smoothing = 0.6
        adult = self.kind != "boy"
        for i, n in enumerate(names):
            base = n.split(".")[0]
            rx, ry = RAD[base]
            if base in ("pelvis", "belly", "spine", "chest", "hip", "thighm"): rx *= B; ry *= B
            if adult and base in ("chest", "shoulder"): rx *= 1.08
            if self.kind == "adult" and base == "spine": rx *= 1.05; ry *= 1.08
            me.skin_vertices[0].data[i].radius = (rx * H, ry * H)
        me.skin_vertices[0].data[idx["pelvis"]].use_root = True
        ss = ob.modifiers.new("ss", 'SUBSURF'); ss.levels = 1 + (self.lod > 0); ss.render_levels = 1 + (self.lod > 0)
        dg = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        body = bpy.data.objects.new(self.name + "_body", mesh); self.col.objects.link(body)
        mesh.name = self.name + "_body"
        self._bisect_hems(mesh)
        for p in mesh.polygons: p.use_smooth = True
        self.body = body
        # materials per face region
        mats = [self.m_skin, self.m_shirt, self.m_shorts, self.m_socks, self.m_shoes]
        for m in mats: mesh.materials.append(m)
        o = self.outfit
        for p in mesh.polygons:
            c = p.center; bname, t = self._nearest_bone(c)
            mi = 0
            if bname in ("hips", "spine", "chest"): mi = 1 if c.z > 0.515 * H else 2
            elif bname == "neck": mi = 1 if c.z < 0.805 * H and o != "kit" else (1 if c.z < 0.795 * H else 0)
            elif bname.startswith("clavicle"): mi = 1
            elif bname.startswith("upperarm"): mi = 1 if (t < 0.55 or o in ("coach", "adult", "wetsuit", "raincoat")) else 0
            elif bname.startswith("forearm"): mi = 1 if (o in ("coach", "adult", "raincoat") and t < 0.92) or o == "wetsuit" else 0
            elif bname.startswith("hand"): mi = 0 if o != "wetsuit" else 1
            elif bname.startswith("thigh"): mi = 2 if (t < 0.5 or o != "kit") else 0
            elif bname.startswith("shin"): mi = (3 if t > 0.22 else 0) if o == "kit" else 2
            elif bname.startswith("foot"): mi = 4
            if bname.startswith("thigh") and t < 0.05 and c.z > 0.5 * H: mi = 2
            # round crew neckline: skin inside a ring around the neck, shirt outside
            if bname in ("chest", "neck", "clavicle.L", "clavicle.R") and c.z > 0.76 * H:
                nb = _v("neck_b", H); r = math.hypot(c.x - nb.x, (c.y - nb.y) * 1.1)
                ring = 0.037 * H * (1.25 if o == "kit" else 1.1)
                mi = 1 if (r > ring or c.z < (0.79 if o == "kit" else 0.80) * H) else 0
            p.material_index = mi
        # weights
        self._skin_weights(body)
        mod = body.modifiers.new("arm", 'ARMATURE'); mod.object = self.arm
        body.parent = self.arm
        self._garment(body)
        if self.lod > 1:
            pass

    def _bisect_hems(self, mesh):
        H = self.H; bm = bmesh.new(); bm.from_mesh(mesh)
        # relax skin-modifier pinches on the torso
        torso = [v for v in bm.verts if 0.45 * H < v.co.z < 0.82 * H and abs(v.co.x) < 0.09 * H]
        for _ in range(4):
            bmesh.ops.smooth_vert(bm, verts=torso, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        def group(pred):
            fs = [f for f in bm.faces if pred(self._nearest_bone(f.calc_center_median()))]
            es = list({e for f in fs for e in f.edges}); vs = list({v for f in fs for v in f.verts})
            return fs + es + vs
        planes = [((0, 0, 0.515 * H), (0, 0, 1), lambda nb: nb[0] in ("hips", "spine", "chest")),
                  ]
        for s in ("L", "R"):
            for a, b, t, bone in (("shoulder", "elbow", 0.55, "upperarm"), ("shoulder", "elbow", 0.50, "upperarm"), ("hip", "knee", 0.5, "thigh"),
                                  ("knee", "ankle", 0.22, "shin"), ("elbow", "wrist", 0.92, "forearm")):
                A, B = _v(f"{a}.{s}", H), _v(f"{b}.{s}", H)
                planes.append((A.lerp(B, t), (B - A).normalized(), (lambda nb, bn=f"{bone}.{s}": nb[0] == bn)))
        for co, no, pred in planes:
            bmesh.ops.bisect_plane(bm, geom=group(pred), plane_co=co, plane_no=no)
        bmesh.ops.dissolve_degenerate(bm, dist=0.0015 * H, edges=bm.edges[:])
        bm.to_mesh(mesh); bm.free()

    def _garment(self, body):
        """Duplicate cloth faces into a thin outward shell so hems read as real fabric edges."""
        if self.lod < 1: return
        H = self.H
        g = body.copy(); g.data = body.data.copy(); g.name = self.name + "_garment"; self.col.objects.link(g)
        for m in list(g.modifiers):
            if m.type != 'ARMATURE': g.modifiers.remove(m)
        bm = bmesh.new(); bm.from_mesh(g.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in (1, 2, 3)], context='FACES')
        bm.to_mesh(g.data); bm.free()
        # trim on the kit: collar and sleeve bands
        if self.outfit == "kit":
            g.data.materials.append(self.m_trim)
            ti = len(g.data.materials) - 1
            for p in g.data.polygons:
                c = p.center; bn, t = self._nearest_bone(c)
                if p.material_index == 1 and bn.startswith("upperarm") and 0.50 < t < 0.55:
                    p.material_index = ti
        so = g.modifiers.new("sol", 'SOLIDIFY'); so.thickness = 0.0055 * H; so.offset = 1.0; so.use_even_offset = True
        g.modifiers.move(len(g.modifiers) - 1, 0)
        g.parent = self.arm
        self.garment = g

    def _nearest_bone(self, p):
        best, bt, bd = None, 0, 1e9
        for n, (h, t) in self.bone_segs.items():
            if n == "head": continue
            if n.endswith(".L") and p.x < -0.01 * self.H: continue
            if n.endswith(".R") and p.x > 0.01 * self.H: continue
            ab = t - h; L2 = ab.length_squared
            u = max(0.0, min(1.0, (p - h).dot(ab) / L2)) if L2 > 0 else 0
            d = (p - (h + ab * u)).length
            if n.startswith("clavicle"): d *= 1.6
            if d < bd: best, bt, bd = n, u, d
        return best, bt

    def _skin_weights(self, ob):
        groups = {n: ob.vertex_groups.new(name=n) for n in self.bone_segs if n != "head"}
        groups["head"] = ob.vertex_groups.new(name="head")
        H = self.H
        for v in ob.data.vertices:
            p = v.co; ds = []
            for n, (h, t) in self.bone_segs.items():
                if n.endswith(".L") and p.x < -0.02 * H: continue
                if n.endswith(".R") and p.x > 0.02 * H: continue
                ab = t - h; L2 = ab.length_squared
                u = max(0.0, min(1.0, (p - h).dot(ab) / L2)) if L2 > 0 else 0
                d = (p - (h + ab * u)).length + 1e-4
                if n.startswith("clavicle"): d *= 1.5
                if n == "head": d *= 1.3
                ds.append((d, n))
            ds.sort(); ds = ds[:3]
            ws = [(1.0 / d ** 4, n) for d, n in ds]; s = sum(w for w, _ in ws)
            for w, n in ws:
                if w / s > 0.02: groups[n].add([v.index], w / s, 'REPLACE')

    # ---------------- head
    def _head(self):
        H = self.H; s = self.spec
        hw, jaw, chin, nose, eyegap, eyesz, brow, ear, lipw, cheek = s["face"]
        adult = self.kind != "boy"
        hh = (0.143 if not adult else 0.128) * H          # head height
        rz = hh / 2; rx = rz * (0.80 if not adult else 0.78) * hw; ry = rz * 0.92
        self.head_r = (rx, ry, rz)
        segs, rings = (56, 40) if self.lod >= 1 else (24, 16)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        for v in bm.verts:
            x, y, z = v.co
            # jaw taper and chin
            if z < 0:
                k = (-z) ** 1.25
                x *= 1 - 0.17 * jaw * k * (1.1 if adult else 1)
                y *= 1 - 0.08 * k
            if y > 0: y *= 1.07                          # cranium bulge
            if y < -0.45: y = -0.45 + (y + 0.45) * 0.78   # flatter face
            p = (x, y, z); off = Vector((0, 0, 0))
            n = Vector((x, y, z)).normalized()
            for sx in (-1, 1):
                off += n * 0.07 * cheek * _gauss(p, (0.55 * sx, -0.62, -0.18), (0.18, 0.25, 0.18))
                off -= n * 0.065 * _gauss(p, (0.33 * eyegap * sx, -0.78, 0.08), (0.12, 0.2, 0.09))
                off += n * 0.035 * _gauss(p, (0.30 * sx, -0.82, 0.24), (0.16, 0.2, 0.05))
            off += Vector((0, -1, 0)) * 0.20 * nose * _gauss(p, (0, -0.85, -0.10), (0.085, 0.3, 0.16))
            off += Vector((0, -1, 0)) * 0.07 * nose * _gauss(p, (0, -0.85, -0.25), (0.075, 0.3, 0.06))
            for sx in (-1, 1):
                off += Vector((0, -1, 0)) * 0.03 * _gauss(p, (0.07 * sx, -0.85, -0.27), (0.04, 0.3, 0.04))
            off += Vector((0, -1, 0)) * 0.06 * chin * _gauss(p, (0, -0.75, -0.78), (0.32, 0.3, 0.14))
            if z < -0.55: off += Vector((0, 0, 1)) * 0.08 * (-z - 0.55)
            off -= Vector((0, -1, 0)) * 0.018 * _gauss(p, (0, -0.85, -0.47), (0.2, 0.3, 0.03))
            off += Vector((0, -1, 0)) * 0.02 * _gauss(p, (0, -0.85, -0.53), (0.15, 0.3, 0.05))
            v.co = Vector((x * rx, y * ry, z * rz)) + Vector((off.x * rx, off.y * ry, off.z * rz))
        me = bpy.data.meshes.new(self.name + "_head"); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        head = bpy.data.objects.new(self.name + "_head", me); self.col.objects.link(head)
        me.materials.append(self.m_skin)
        if self.lod >= 1:
            sm = head.modifiers.new("ss", 'SUBSURF'); sm.levels = 1; sm.render_levels = 1
        self.head = head
        neck_t = _v("neck_t", H)
        hc = neck_t + Vector((0, 0.004 * H, rz * 0.80))
        self.head_center = hc
        self._attach(head, "head", Matrix.Translation(hc))
        self._face_parts(rx, ry, rz, eyegap, eyesz, brow, ear, lipw, adult)
        self._hair(head, rx, ry, rz)

    def _attach(self, ob, bone, world):
        ob.parent = self.arm; ob.parent_type = 'BONE'; ob.parent_bone = bone
        bpy.context.view_layer.update()
        ob.matrix_world = self.arm.matrix_world @ world

    def _surface_y(self, x, z):
        """front surface y (local head coords) at (x,z): raycast on head mesh."""
        me = self.head.data
        best = None
        for v in me.vertices:
            if v.co.y < 0 and abs(v.co.x - x) < self.head_r[0] * 0.08 and abs(v.co.z - z) < self.head_r[2] * 0.06:
                if best is None or v.co.y < best: best = v.co.y
        return best if best is not None else -self.head_r[1]

    def _face_parts(self, rx, ry, rz, eyegap, eyesz, brow, ear, lipw, adult):
        hc = self.head_center
        if self.lod < 1:
            return
        # eyes
        er = rx * 0.205 * eyesz * (0.88 if adult else 1)
        iris_c = (0.10, 0.055, 0.03) if self.spec["skin"] != "pale" else (0.15, 0.2, 0.25)
        m_eye = eye_material(iris_c)
        m_lid = self.m_skin
        self.eyes, self.lids, self.brows = [], [], []
        for sx in (-1, 1):
            ex = 0.335 * eyegap * rx * sx; ez = 0.075 * rz
            sy = self._surface_y(ex, ez)
            ey = sy + er * 0.62
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=er)
            me = bpy.data.meshes.new("eye"); bm.to_mesh(me); bm.free()
            for p in me.polygons: p.use_smooth = True
            eye = bpy.data.objects.new(f"{self.name}_eye{sx}", me); self.col.objects.link(eye); me.materials.append(m_eye)
            eye.parent = self.head; eye.location = (ex, ey, ez); eye.rotation_mode = 'XYZ'
            self.eyes.append(eye)
            for upper in (True, False):
                bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=er * 1.09)
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.z < -1e-4 if upper else v.co.z > 1e-4)], context='VERTS')
                me = bpy.data.meshes.new("lid"); bm.to_mesh(me); bm.free()
                for p in me.polygons: p.use_smooth = True
                lid = bpy.data.objects.new(f"{self.name}_lid{sx}{'u' if upper else 'l'}", me); self.col.objects.link(lid)
                me.materials.append(m_lid); lid.parent = self.head; lid.location = (ex, ey, ez); lid.rotation_mode = 'XYZ'
                lid.rotation_euler.x = math.radians(-16 if upper else 64)
                if upper:
                    self.lids.append(lid)
                    bpy.ops.mesh.primitive_torus_add(major_radius=er * 1.095, minor_radius=er * 0.07, major_segments=32, minor_segments=6)
                    la = bpy.context.object; la.name = lid.name + "_lash"
                    for c in la.users_collection: c.objects.unlink(la)
                    self.col.objects.link(la)
                    bm2 = bmesh.new(); bm2.from_mesh(la.data)
                    bmesh.ops.delete(bm2, geom=[v for v in bm2.verts if v.co.y > er * 0.15], context='VERTS')
                    bm2.to_mesh(la.data); bm2.free()
                    la.data.materials.append(M.plain((0.01, 0.008, 0.007), rough=0.6, name="Lash"))
                    la.parent = lid; la.location = (0, 0, 0); la.rotation_euler = (math.radians(90), 0, 0)
            # brow
            bw = er * 1.55; bt = er * 0.22 * brow
            cu = bpy.data.curves.new("brow", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = bt; cu.bevel_resolution = 2
            sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
            for i, (px, pz) in enumerate([(-0.5, -0.05), (0.0, 0.12), (0.5, 0.0)]):
                bp = sp.bezier_points[i]; bp.co = (px * bw * sx, 0, pz * er); bp.handle_left_type = bp.handle_right_type = 'AUTO'
            for bp in sp.bezier_points: bp.radius = 1.0
            sp.bezier_points[0].radius = 0.9 if sx > 0 else 0.6; sp.bezier_points[2].radius = 0.6 if sx > 0 else 0.9
            bob = bpy.data.objects.new(f"{self.name}_brow{sx}", cu); self.col.objects.link(bob)
            cu.materials.append(self.m_hair)
            bz = ez + er * 1.35
            bob.parent = self.head; bob.location = (ex, self._surface_y(ex, bz) - bt * 0.2, bz); bob.rotation_mode = 'XYZ'
            bob.scale = (1, 1, 1)
            self.brows.append(bob)
            # ear
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=1)
            me = bpy.data.meshes.new("ear"); bm.to_mesh(me); bm.free()
            for p in me.polygons: p.use_smooth = True
            eo = bpy.data.objects.new(f"{self.name}_ear{sx}", me); self.col.objects.link(eo); me.materials.append(self.m_skin)
            eo.parent = self.head; eo.location = (sx * rx * 0.95, ry * 0.05, -rz * 0.02)
            eo.scale = (rx * 0.07, rx * 0.17 * ear, rz * 0.26 * ear); eo.rotation_euler = (0, 0, math.radians(-12 * sx))
        # mouth (ellipse ring with shape keys)
        self.mouth = self._mouth(rx, ry, rz, lipw)

    def _mouth(self, rx, ry, rz, lipw):
        w = rx * 0.29 * lipw; h = rz * 0.030; mz = -0.44 * rz
        n = 20; verts = [(0, 0, 0)]
        for i in range(n):
            a = 2 * math.pi * i / n; verts.append((math.cos(a) * w * 0.72, 0, math.sin(a) * h * 0.4))
        for i in range(n):
            a = 2 * math.pi * i / n; verts.append((math.cos(a) * w, 0, math.sin(a) * h + (-0.25 * h if math.sin(a) < 0 else 0.15 * h)))
        faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        faces += [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
        me = bpy.data.meshes.new("mouth"); me.from_pydata(verts, [], faces)
        me.materials.append(M.plain((0.07, 0.015, 0.015), rough=0.6, name="MouthIn"))
        lip = tuple(c * 0.78 for c in self.m_skin.node_tree.nodes['Color Ramp'].color_ramp.elements[1].color[:3])
        me.materials.append(M.plain((lip[0] * 1.08, lip[1] * 0.85, lip[2] * 0.85), rough=0.35, name=f"Lip_{self.spec['skin']}"))
        for p in me.polygons:
            p.material_index = 0 if len(p.vertices) == 3 else 1; p.use_smooth = True
        mo = bpy.data.objects.new(f"{self.name}_mouth", me); self.col.objects.link(mo)
        sy = self._surface_y(0, mz)
        # bend to face curvature
        for v in me.vertices:
            v.co.y = (v.co.x / rx) ** 2 * ry * 0.55
        mo.parent = self.head; mo.location = (0, sy - 0.0015 * self.H, mz)
        mo.shape_key_add(name="Basis")
        def key(name, fn):
            k = mo.shape_key_add(name=name, from_mix=False)
            for i, v in enumerate(me.vertices):
                k.data[i].co = fn(Vector(v.co))
        key("smile", lambda c: c + Vector((0.12 * c.x, -0.003 * self.H * (abs(c.x) / w), h * 1.6 * (abs(c.x) / w) ** 2)))
        key("frown", lambda c: c + Vector((-0.05 * c.x, 0, -h * 1.4 * (abs(c.x) / w) ** 2)))
        key("open", lambda c: Vector((c.x * 0.9, c.y, c.z * 6.0 - h * 1.5 * (1 if c.z < 0 else 0))))
        key("wide", lambda c: Vector((c.x * 1.15, c.y, c.z * 2.5)))
        for kb in mo.data.shape_keys.key_blocks[1:]: kb.value = 0.0; kb.slider_min = -0.5
        return mo

    def _hair(self, head, rx, ry, rz):
        style = self.spec.get("hair", "crop")
        if self.kind == "diver" and self.outfit == "wetsuit": style = "hood"
        if style == "bald" and self.lod >= 1:
            style = "fringe_band"
        src = head.data
        th = {"crop": 0.05, "fringe": 0.07, "spiky": 0.06, "buzz": 0.018, "side": 0.065, "hood": 0.045, "fringe_band": 0.02}[style]
        bm = bmesh.new(); bm.from_mesh(src)
        def keep(co):
            x, y, z = co.x / rx, co.y / ry, co.z / rz
            front = max(0.0, min(1.0, (-y - 0.1) / 0.7))
            if style == "hood":
                face = (abs(x) < 0.62 and -0.75 < z < 0.42 and y < 0.0)
                return not face
            if style == "fringe_band":
                return (z < 0.05 and z > -0.55 and y > -0.2)
            thr = -0.42 * (1 - front) + (0.36 if style != "fringe" else 0.22) * front
            if abs(x) > 0.82 and -0.45 < z < 0.15 and y > -0.35 and y < 0.35: return False  # ears
            return z > thr
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co)], context='VERTS')
        if style not in ("hood", "fringe_band"):
            for v in bm.verts:
                if v.is_boundary:
                    y = v.co.y / ry; front = max(0.0, min(1.0, (-y - 0.1) / 0.7))
                    thr = -0.42 * (1 - front) + (0.36 if style != "fringe" else 0.22) * front
                    if not (abs(v.co.x / rx) > 0.8 and -0.45 < v.co.z / rz < 0.15):
                        v.co.z = thr * rz + 0.004 * rz
        nz = random.Random(hash(self.name) & 0xfff)
        for v in bm.verts:
            n = v.normal.copy()
            x, y, z = v.co.x / rx, v.co.y / ry, v.co.z / rz
            t = th * rz * min(1.0, max(0.15, (z - (-0.42 * (1 - max(0.0, min(1.0, (-y - 0.1) / 0.7))) + 0.3 * max(0.0, min(1.0, (-y - 0.1) / 0.7)))) / 0.18)) if style not in ("hood", "fringe_band") else th * rz
            if style == "spiky": t *= 1.0 + 0.9 * max(0, math.sin(x * 23 + nz.random()) * math.sin(y * 19) * math.sin(z * 17 + 1))
            if style == "fringe" and y < -0.3 and z > 0.15: v.co += Vector((0, -0.25 * t, -0.5 * t * (1 - z)))
            if style == "side":
                part = 0.25 * rx
                if abs(v.co.x - part) < 0.03 * rx and z > 0.4: t *= 0.4
                if v.co.x < part: t *= 1.15
            v.co += n * t
        me = bpy.data.meshes.new(self.name + "_hair"); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        ho = bpy.data.objects.new(self.name + "_hair", me); self.col.objects.link(ho)
        me.materials.append(self.m_hair if style != "hood" else M.wetsuit())
        so = ho.modifiers.new("sol", 'SOLIDIFY'); so.thickness = -0.012 * rz; so.offset = -1
        if style not in ("hood", "buzz"):
            tex = bpy.data.textures.get("HairClump") or bpy.data.textures.new("HairClump", 'CLOUDS')
            tex.noise_scale = 0.012 * self.H
            dm = ho.modifiers.new("d", 'DISPLACE'); dm.texture = tex; dm.strength = 0.006 * self.H; dm.mid_level = 0.5
        if self.lod >= 1:
            sm = ho.modifiers.new("ss", 'SUBSURF'); sm.levels = 1; sm.render_levels = 1
        ho.parent = head
        self.hair = ho
        if self.spec.get("beard"):
            bm = bmesh.new(); bm.from_mesh(src)
            def kb(co):
                x, y, z = co.x / rx, co.y / ry, co.z / rz
                return y < 0.25 and z < -0.28 and not (abs(x) < 0.32 and -0.62 < z < -0.36)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not kb(v.co)], context='VERTS')
            for v in bm.verts: v.co += v.normal * 0.025 * rz
            me = bpy.data.meshes.new("beard"); bm.to_mesh(me); bm.free()
            for p in me.polygons: p.use_smooth = True
            bo = bpy.data.objects.new(self.name + "_beard", me); self.col.objects.link(bo)
            me.materials.append(M.hair(C.HAIR["grey"], name="BeardGrey")); bo.parent = head
            so = bo.modifiers.new("sol", 'SOLIDIFY'); so.thickness = -0.01 * rz

    # ---------------- extras (number, collar, diver kit)
    def _extras(self):
        H = self.H
        if self.outfit == "kit" and self.spec.get("num") and self.lod >= 1:
            cu = bpy.data.curves.new("num", 'FONT'); cu.body = str(self.spec["num"]); cu.size = 0.10 * H
            cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.0008 * H
            try:
                fp = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
                if os.path.exists(fp): cu.font = bpy.data.fonts.load(fp, check_existing=True)
            except Exception: pass
            no = bpy.data.objects.new(self.name + "_num", cu); self.col.objects.link(no)
            cu.materials.append(M.plain(C.KIT["number"], rough=0.6, name="NumberWhite"))
            # back of chest: find surface
            chest = _v("chest", H) + Vector((0, 0, 0.012 * H))
            yb = max((v.co.y for v in self.body.data.vertices if abs(v.co.x) < 0.02 * H and abs(v.co.z - chest.z) < 0.02 * H), default=0.06 * H)
            mw = Matrix.Translation((0, yb + 0.0075 * H, chest.z)) @ Euler((math.radians(90), 0, math.radians(180))).to_matrix().to_4x4()
            self._attach(no, "chest", mw)
        if self.outfit == "wetsuit":
            self._diver_kit()
        elif self.lod >= 1:
            for s in ("L", "R"):
                bpy.ops.mesh.primitive_cube_add(size=1)
                sh = bpy.context.object; sh.name = f"{self.name}_shoe{s}"
                for c in sh.users_collection: c.objects.unlink(sh)
                self.col.objects.link(sh)
                bv = sh.modifiers.new("b", 'BEVEL'); bv.width = 0.35; bv.segments = 4; bv.limit_method = 'NONE'
                sm = sh.modifiers.new("s", 'SUBSURF'); sm.levels = 1; sm.render_levels = 2
                sh.data.materials.append(self.m_shoes)
                a, t = _v(f"ankle.{s}", H), _v(f"toe.{s}", H)
                ctr = Vector(((a.x + t.x) / 2, (a.y * 0.35 + t.y * 0.65), 0.026 * H))
                self._attach(sh, f"foot.{s}", Matrix.Translation(ctr) @ Matrix.Diagonal((0.058 * H, 0.150 * H, 0.052 * H, 1)))
                # sole
                bpy.ops.mesh.primitive_cube_add(size=1)
                so = bpy.context.object; so.name = f"{self.name}_sole{s}"
                for c in so.users_collection: c.objects.unlink(so)
                self.col.objects.link(so)
                so.modifiers.new("b", 'BEVEL').width = 0.3
                so.data.materials.append(M.plain((0.85, 0.85, 0.82) if self.kind == "boy" else (0.1, 0.1, 0.1), rough=0.6, name=f"Sole_{self.kind}"))
                self._attach(so, f"foot.{s}", Matrix.Translation(Vector((ctr.x, ctr.y, 0.006 * H))) @ Matrix.Diagonal((0.062 * H, 0.155 * H, 0.013 * H, 1)))

    def _diver_kit(self):
        H = self.H; rx, ry, rz = self.head_r
        hc = self.head_center
        col = self.spec.get("helmet", (0.8, 0.8, 0.8))
        # helmet
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.15], context='VERTS')
        me = bpy.data.meshes.new("helmet"); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        hm = bpy.data.objects.new(self.name + "_helmet", me); self.col.objects.link(hm)
        me.materials.append(M.plain(col, rough=0.35, coat=0.5, name=f"Helmet_{col}"))
        hm.modifiers.new("s", 'SOLIDIFY').thickness = 0.01 * H
        hm.scale = (rx * 1.22, ry * 1.25, rz * 0.95)
        self._attach(hm, "head", Matrix.Translation(hc + Vector((0, 0.01 * H, 0.18 * rz))) @ Matrix.Diagonal((rx * 1.22, ry * 1.25, rz * 0.95, 1)))
        self.lamps = []
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.022 * H * 0.6, depth=0.05 * H * 0.6)
            lp = bpy.context.object; lp.name = f"{self.name}_lamp{sx}"
            lp.data.materials.append(M.plain((0.1, 0.1, 0.1), rough=0.3, name="LampBody"))
            for c in lp.users_collection: c.objects.unlink(lp)
            self.col.objects.link(lp)
            mw = Matrix.Translation(hc + Vector((sx * rx * 0.75, -ry * 0.75, rz * 0.62))) @ Euler((math.radians(90), 0, 0)).to_matrix().to_4x4()
            self._attach(lp, "head", mw)
            self.lamps.append(lp)
        # mask
        bpy.ops.mesh.primitive_cube_add(size=1)
        mk = bpy.context.object; mk.name = self.name + "_mask"
        for c in mk.users_collection: c.objects.unlink(mk)
        self.col.objects.link(mk)
        bev = mk.modifiers.new("b", 'BEVEL'); bev.width = 0.3; bev.segments = 4
        mk.data.materials.append(M.plain((0.25, 0.3, 0.32), rough=0.03, coat=1.0, alpha=0.3, name="MaskGlass2"))
        sy = self._surface_y(0, 0.05 * rz)
        self._attach(mk, "head", Matrix.Translation(hc + Vector((0, sy - 0.012 * H, 0.03 * rz))) @ Matrix.Diagonal((rx * 1.25, 0.03 * H, rz * 0.62, 1)))
        # side-mount tanks
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.055 * H * 0.55, depth=0.38 * H)
            tk = bpy.context.object; tk.name = f"{self.name}_tank{sx}"
            for c in tk.users_collection: c.objects.unlink(tk)
            self.col.objects.link(tk)
            tk.data.materials.append(M.plain((0.55, 0.56, 0.55), rough=0.3, metal=0.8, name="TankAlu"))
            bv = tk.modifiers.new("b", 'BEVEL'); bv.width = 0.02 * H; bv.segments = 3
            mw = Matrix.Translation(Vector((sx * 0.135 * H, 0.035 * H, 0.52 * H))) @ Euler((math.radians(-6), math.radians(3 * sx), 0)).to_matrix().to_4x4()
            self._attach(tk, "spine", mw)
            # valve + knob, cam bands, regulator hose to the chest
            L = 0.19 * H; R = 0.055 * H * 0.55
            for nm, rad, dep, z, mat in (("valve", R * 0.32, 0.05 * H, L + 0.02 * H, M.plain((0.7, 0.7, 0.68), rough=0.2, metal=1.0, name="Chrome")),
                                         ("knob", R * 0.55, 0.012 * H, L + 0.05 * H, M.plain((0.02, 0.02, 0.02), rough=0.5, name="KnobBlack"))):
                bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=rad, depth=dep)
                o = bpy.context.object; o.name = f"{self.name}_{nm}{sx}"
                for c in o.users_collection: c.objects.unlink(o)
                self.col.objects.link(o); o.data.materials.append(mat); o.parent = tk; o.location = (0, 0, z)
            for zb in (-0.1 * H, 0.08 * H):
                bpy.ops.mesh.primitive_torus_add(major_radius=R * 1.02, minor_radius=0.004 * H, major_segments=24, minor_segments=6)
                o = bpy.context.object; o.name = f"{self.name}_band{sx}"
                for c in o.users_collection: c.objects.unlink(o)
                self.col.objects.link(o); o.data.materials.append(M.webbing()); o.parent = tk; o.location = (0, 0, zb)
            cu = bpy.data.curves.new(f"{self.name}_hose{sx}", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.006 * H; cu.bevel_resolution = 2
            sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
            pts = [(0, 0, L + 0.04 * H), (-sx * 0.02 * H, -0.055 * H, L + 0.07 * H), (-sx * 0.08 * H, -0.1 * H, L + 0.09 * H)]
            for bp, pt in zip(sp.bezier_points, pts):
                bp.co = pt; bp.handle_left_type = bp.handle_right_type = 'AUTO'
            ho = bpy.data.objects.new(cu.name, cu); self.col.objects.link(ho); cu.materials.append(M.plain((0.02, 0.02, 0.025), rough=0.45, name="HoseBlack"))
            ho.parent = tk
        # fins
        for sx, s in ((1, "L"), (-1, "R")):
            # tapered blade with a foot pocket and raised side rails (unit space: y 0 at toe, -1 at blade tip)
            bm = bmesh.new()
            prof = [(-0.42, 0.25), (0.42, 0.25), (0.62, -0.55), (0.5, -1.0), (0.0, -0.93), (-0.5, -1.0), (-0.62, -0.55)]
            top = [bm.verts.new((x, y, 0.5)) for x, y in prof]; bot = [bm.verts.new((x, y, -0.5)) for x, y in prof]
            bm.faces.new(top); bm.faces.new(list(reversed(bot)))
            for i in range(len(prof)): bm.faces.new((top[i], top[i - 1], bot[i - 1], bot[i]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0.12, 2.2)) @ Matrix.Diagonal((0.85, 0.5, 4.5, 1)))   # foot pocket
            me = bpy.data.meshes.new(f"{self.name}_fin{s}"); bm.to_mesh(me); bm.free()
            fn = bpy.data.objects.new(me.name, me); self.col.objects.link(fn)
            bv = fn.modifiers.new("b", 'BEVEL'); bv.width = 0.12; bv.segments = 2; bv.limit_method = 'ANGLE'
            fn.data.materials.append(M.plain((0.008, 0.009, 0.01), rough=0.75, name="FinBlack"))
            mw = Matrix.Translation(_v(f"toe.{s}", H) + Vector((0, 0.02 * H, -0.004 * H))) @ Matrix.Diagonal((0.1 * H, 0.3 * H, 0.006 * H, 1))
            self._attach(fn, f"foot.{s}", mw)

    # ---------------- helpers for shots
    def place(self, loc, rot_z=0.0):
        self.arm.location = loc; self.arm.rotation_euler = (0, 0, math.radians(rot_z))

    def objects(self):
        return [o for o in self.col.all_objects if o == self.arm or self._is_mine(o)]

    def _is_mine(self, o):
        p = o
        while p is not None:
            if p == self.arm: return True
            p = p.parent
        return False

    def add_lamp_lights(self, energy=60, spot=28, color=(1.0, 0.93, 0.8), beams=True, beam_len=4.0, beam_strength=0.25):
        """Spot lights (and fake beams) from the helmet lamps."""
        lights = []
        for lp in getattr(self, "lamps", []):
            ld = bpy.data.lights.new(lp.name + "_L", 'SPOT'); ld.energy = energy; ld.spot_size = math.radians(spot); ld.spot_blend = 0.85
            ld.color = color; ld.shadow_soft_size = 0.02
            lo = bpy.data.objects.new(lp.name + "_L", ld); self.col.objects.link(lo)
            lo.parent = lp; lo.location = (0, 0, 0.03); lo.rotation_euler = (0, 0, 0)
            # cylinder's local +Z points forward after the 90deg X rotation -> spot points along -Z by default; flip
            lo.rotation_euler = (math.radians(180), 0, 0)
            lights.append(lo)
            # glowing lens on the lamp's front face (local +Z)
            r_ = 0.022 * self.H * 0.6 * 0.85
            bm_ = bmesh.new(); bmesh.ops.create_circle(bm_, cap_ends=True, segments=16, radius=r_)
            lm = bpy.data.meshes.new(lp.name + "_lens"); bm_.to_mesh(lm); bm_.free()
            lm.materials.append(M.emission(color, 18.0, name="LampLens"))
            lens = bpy.data.objects.new(lp.name + "_lens", lm); self.col.objects.link(lens)
            lens.parent = lp; lens.location = (0, 0, 0.025 * self.H * 0.6 + 0.001)
            sp = bpy.data.lights.new(lp.name + "_S", 'POINT'); sp.energy = energy * 0.012; sp.color = color
            sp.shadow_soft_size = 0.3
            so = bpy.data.objects.new(lp.name + "_S", sp); self.col.objects.link(so)
            so.parent = lp; so.location = (0, 0, 0.25)                 # lamp spill/backscatter lighting the diver
            if beams and bpy.context.scene.get("has_volume", 0) > 0.004:
                beam_strength = beam_strength * 0.35        # real volumetric haze already shows the beam
            if beams:
                b = make_beam(beam_len, math.radians(spot) * 0.55, color, beam_strength, col=self.col)
                b.parent = lo; b.location = (0, 0, 0); b.rotation_euler = (0, 0, 0)
        return lights


def handheld_torch(ch, side="R", energy=400, spot=30, beam_len=5.0, beam_strength=0.18, color=(1.0, 0.9, 0.72), name=None):
    """Small flashlight in the hand, pointing along the forearm/hand direction; returns (spot light, beam)."""
    H = ch.H
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.016, depth=0.14)
    t = bpy.context.object; t.name = name or f"{ch.name}_torch"
    for c in t.users_collection: c.objects.unlink(t)
    ch.col.objects.link(t)
    t.data.materials.append(M.plain((0.05, 0.05, 0.05), rough=0.4, name="TorchBody"))
    tip = _v(f"hand.{side}", H)
    ch._attach(t, f"hand.{side}", Matrix.Translation(tip + Vector((0, -0.01, 0.0))))
    ld = bpy.data.lights.new(t.name + "_L", 'SPOT'); ld.energy = energy; ld.spot_size = math.radians(spot); ld.spot_blend = 0.6
    ld.color = color; ld.shadow_soft_size = 0.01
    lo = bpy.data.objects.new(t.name + "_L", ld); ch.col.objects.link(lo)
    lo.parent = t; lo.location = (0, 0, -0.075); lo.rotation_euler = (0, 0, 0)   # cylinder axis = bone axis (down the hand)
    b = make_beam(beam_len, math.radians(spot) * 0.5, color, beam_strength, col=ch.col) if beam_len else None
    if b: b.parent = lo
    bpy.ops.mesh.primitive_circle_add(vertices=16, radius=0.014, fill_type='NGON', location=(0, 0, -0.071))
    g = bpy.context.object; g.name = t.name + "_lens"
    for c in g.users_collection: c.objects.unlink(g)
    ch.col.objects.link(g); g.parent = t; g.location = (0, 0, -0.0705)
    g.data.materials.append(M.emission(color, 40, name="TorchLens"))
    return lo, b


def eye_material(iris=(0.1, 0.055, 0.03)):
    key = ("eye", iris)
    m = bpy.data.materials.get(f"Eye_{iris}")
    if m: return m
    g = M.G(f"Eye_{iris}")
    tc = g.n("ShaderNodeTexCoord")
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(tc.outputs['Object'], sep.inputs[0])
    # distance from the -Y pole in the XZ plane, normalised by radius (object coords of a sphere radius r)
    lx = g.n("ShaderNodeVectorMath", operation='LENGTH')
    cmb = g.n("ShaderNodeCombineXYZ"); g.l(sep.outputs['X'], cmb.inputs['X']); g.l(sep.outputs['Z'], cmb.inputs['Z'])
    g.l(cmb.outputs[0], lx.inputs[0])
    nrm = g.n("ShaderNodeVectorMath", operation='LENGTH'); g.l(tc.outputs['Object'], nrm.inputs[0])
    div = g.n("ShaderNodeMath", operation='DIVIDE'); g.l(lx.outputs['Value'], div.inputs[0]); g.l(nrm.outputs['Value'], div.inputs[1])
    front = g.n("ShaderNodeMath", operation='LESS_THAN'); g.l(sep.outputs['Y'], front.inputs[0]); front.inputs[1].default_value = 0.0
    col = g.ramp(div.outputs[0], [(0.0, (0.004, 0.003, 0.003)), (0.17, (0.004, 0.003, 0.003)), (0.19, iris),
                                  (0.36, tuple(c * 0.6 for c in iris)), (0.40, (0.02, 0.015, 0.012)), (0.44, (0.80, 0.76, 0.72))])
    white = (0.78, 0.74, 0.70)
    mx = g.n("ShaderNodeMix", data_type='RGBA'); g.l(front.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value = (*white, 1); g.l(col.outputs[0], mx.inputs[7])
    b = g.bsdf(Roughness=0.06, Coat_Weight=1.0, Coat_Roughness=0.02)
    g.l(mx.outputs[2], b.inputs['Base Color'])
    return g.done(b)


def make_beam(length, half_angle, color, strength, col=None, name="Beam"):
    r = math.tan(half_angle) * length
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r, radius2=0.01, depth=length, end_fill_type='NOTHING')
    b = bpy.context.object; b.name = name
    for c in b.users_collection: c.objects.unlink(b)
    (col or bpy.context.collection).objects.link(b)
    # move geometry so tip is at origin and cone extends along -Z
    for v in b.data.vertices: v.co.z = v.co.z - length / 2
    b.data.materials.append(M.beam(color, strength, name=f"Beam_{strength}"))
    for p in b.data.polygons: p.use_smooth = True
    try: b.visible_shadow = False
    except Exception: pass
    return b


def cast(ids, dirt=0.0, pale=0.0, lod=1, outfit_override=None):
    """Build named characters from the bible: ids like 'B01', 'EK', 'HARRIS', 'SEAL'.
    Realistic MakeHuman bodies by default (CHAR_STYLE=proc for the old procedural ones)."""
    if os.environ.get("CHAR_STYLE", "mh") == "mh":
        from . import mhuman
        return mhuman.cast(ids, dirt=dirt, pale=pale, lod=lod, outfit_override=outfit_override)
    out = {}
    for i in ids:
        base = i.split("#")[0]
        if base.startswith("B"):
            spec = next(b for b in C.BOYS if b["id"] == base)
        elif base == "EK":
            spec = C.COACH
        else:
            spec = C.ADULTS[base]
        out[i] = Character(spec, name=i.replace("#", "_"), dirt=dirt, pale=pale, lod=lod, outfit=outfit_override)
    return out
