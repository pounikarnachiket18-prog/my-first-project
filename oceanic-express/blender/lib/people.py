"""Passenger library built with MakeHuman's CC0 body, skins and clothing (MPFB add-on).
Run directly to (re)build assets/characters/passengers.blend; scenes append from it."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
from mathutils import Matrix, Vector, Euler
LIB = os.path.join(ROOT, "assets", "characters", "passengers.blend")
# name: (gender, age, weight, height, (african, asian, caucasian), skin, hair, outfit, shoes, hat, coat tint)
CAST = [
 ("clerk", 1, .55, .5, .55, (0,0,1), "middleage_caucasian_male", "short02", "toigo_male_suit_3", "shoes04", "fedora01", (.10,.12,.16)),
 ("reader", 0, .45, .45, .5, (0,1,0), "young_asian_female", "bob01", "toigo_female_suit", "shoes03", None, (.05,.10,.22)),
 ("nurse", 0, .5, .55, .5, (1,0,0), "middleage_african_female", "afro01", "toigo_female_double-breasted_suit", "shoes03", None, (.22,.05,.10)),
 ("boss", 1, .7, .75, .6, (1,0,0), "old_african_male", "short04", "toigo_male_double-breasted_suit", "shoes04", "fedora_cocked", (.16,.13,.10)),
 ("student", 1, .38, .4, .6, (0,1,0), "young_asian_male", "short01", "toigo_fisherman_sweater+toigo_wool_pants", "shoes05", None, (.05,.16,.17)),
 ("typist", 0, .42, .4, .45, (0,0,1), "young_caucasian_female", "ponytail01", "toigo_female_suit_2", "shoes03", "aethelraed_unraed_cloche_hat", (.24,.20,.08)),
 ("docker", 1, .6, .7, .65, (0,0,1), "old_caucasian_male", "short03", "male_worksuit01", "shoes05", "jujube_newsboy_cap", None),
 ("teacher", 0, .68, .6, .45, (0,0,1), "old_caucasian_female", "bob02", "toigo_female_suit", "shoes03", None, (.10,.20,.14)),
 ("young", 1, .4, .45, .7, (1,0,0), "young_african_male", "short04", "toigo_fisherman_sweater+toigo_wool_pants", "shoes05", "jujube_newsboy_cap", (.26,.16,.05)),
 ("lawyer", 1, .5, .5, .6, (0,1,0), "middleage_asian_male", "short02", "toigo_male_suit_tie_and_jacket", "shoes04", None, (.06,.07,.09)),
 ("shopper", 0, .5, .6, .5, (.3,0,.7), "middleage_caucasian_female", "long01", "toigo_fisherman_sweater+toigo_wool_pants", "shoes03", None, (.30,.24,.16)),
 ("dancer", 0, .4, .4, .6, (1,0,0), "young_african_female", "braid01", "toigo_female_double-breasted_suit", "shoes03", None, (.03,.17,.18))]
# arm = which hand reaches the strap; read = both forearms up holding a paper
POSE = ["R", "read", "L", "none", "R", "none", "L", "read", "R", "L", "none", "R"]

def build():
    import addon_utils; reset(); addon_utils.enable('bl_ext.user_default.mpfb', default_set=True, persistent=True)
    from bl_ext.user_default.mpfb.services.locationservice import LocationService as L
    from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
    D = L.get_user_data(); cl = lambda n, k="clothes": next(os.path.join(D, k, n, f) for f in sorted(os.listdir(os.path.join(D, k, n))) if f.endswith(".mhclo"))
    only = sys.argv[1].split(",") if len(sys.argv) > 1 else None; out = []
    for i, (name, g, age, w, h, (af, asi, cau), skin, hair, suit, shoes, hat, tint) in enumerate(CAST):
        if only and name not in only: continue
        m = dict(gender=g, age=age, muscle=.5, weight=w, proportions=.6, height=h, cupsize=.45, firmness=.5, race=dict(asian=asi, caucasian=cau, african=af))
        b = H.create_human(scale=.1, macro_detail_dict=m); rig = H.add_builtin_rig(b, "default_no_toes")
        H.set_character_skin(os.path.join(D, "skins", skin, skin+".mhmat"), b, skin_type="MAKESKIN")
        for f, k in (*[(cl(x), "Clothes") for x in suit.split("+")], (cl(shoes), "Clothes"), (cl(hair, "hair"), "Hair"), (cl("low-poly", "eyes"), "Eyes"), (cl("eyebrow%03d" % (i % 12+1), "eyebrows"), "Eyebrows")) + (((cl(hat), "Clothes"),) if hat else ()):
            H.add_mhclo_asset(f, b, k, subdiv_levels=0)
        if i == 0: print("BONES", [x.name for x in rig.data.bones][:200])
        parts = [o for o in bpy.data.objects if o.type == 'MESH' and (o == b or o.parent in (rig, b)) and not o.get("done")]
        pb = rig.pose.bones
        def aim(bone, d):
            """Point a bone along a rig-space direction."""
            bpy.context.view_layer.update(); p = pb[bone]; cur = (p.tail-p.head).normalized(); q = cur.rotation_difference(Vector(d).normalized())
            M = p.matrix.copy(); p.matrix = Matrix.Translation(M.translation) @ q.to_matrix().to_4x4() @ M.to_3x3().to_4x4(); bpy.context.view_layer.update()
        def pose(kind, k):                              # character faces -Y; .L is +X
            for x in pb: x.matrix_basis = Matrix()
            for s, sx in (("L", 1), ("R", -1)):
                up = kind == s
                if up: aim(f"upperarm01.{s}", (sx*.42, -.45+.05*k, .80)); aim(f"upperarm02.{s}", (sx*.42, -.45, .80)); aim(f"lowerarm01.{s}", (-sx*.12, -.10, 1)); aim(f"lowerarm02.{s}", (-sx*.12, -.10, 1)); aim(f"wrist.{s}", (-sx*.05, -.05, 1))
                elif kind == "read": aim(f"upperarm01.{s}", (sx*.22, -.30, -.92)); aim(f"upperarm02.{s}", (sx*.22, -.30, -.92)); aim(f"lowerarm01.{s}", (-sx*.05, -.93, .42+.03*k)); aim(f"lowerarm02.{s}", (-sx*.05, -.93, .42)); aim(f"wrist.{s}", (-sx*.1, -.8, .6))
                else: aim(f"upperarm01.{s}", (sx*.20, .03, -.97)); aim(f"upperarm02.{s}", (sx*.20, .03, -.97)); aim(f"lowerarm01.{s}", (sx*.10, -.22, -.96)); aim(f"lowerarm02.{s}", (sx*.10, -.22, -.96)); aim(f"wrist.{s}", (sx*.02, -.2, -.98))
                if up or kind == "read":
                    for f in range(2, 6):
                        for j in (1, 2, 3):
                            n = f"finger{f}-{j}.{s}"
                            if n in pb: pb[n].rotation_mode = 'XYZ'; pb[n].rotation_euler = (math.radians(48 if j > 1 else 35), 0, 0)
            t = (k*.16-.08)*(1 if i % 2 else -1) + (i % 5-2)*.10
            for n, a in (("neck01", .4), ("head", .6)):
                if n in pb: bpy.context.view_layer.update(); p = pb[n]; M = p.matrix.copy(); p.matrix = Matrix.Translation(M.translation) @ Matrix.Rotation(t*a, 4, 'Z') @ Matrix.Rotation((.28 if kind == "read" else .05)*a, 4, 'X') @ M.to_3x3().to_4x4()
            bpy.context.view_layer.update()
        def bake():
            dg = bpy.context.evaluated_depsgraph_get(); r = []
            for o in parts: e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e); me.transform(o.matrix_world); r.append(me)
            return r
        pose(POSE[i], 0); A = bake(); pose(POSE[i], 1); B = bake(); obs = []
        for o, a, c in zip(parts, A, B):
            q = bpy.data.objects.new(f"{name}_{o.name}", a); bpy.context.scene.collection.objects.link(q); q.shape_key_add(name="Basis"); sk = q.shape_key_add(name="alt"); co = np.empty(len(c.vertices)*3); c.vertices.foreach_get("co", co); sk.data.foreach_set("co", co); obs.append(q)
            if tint and any(k in o.name.lower() for k in ("suit", "sweater", "pants")):
                for mt in a.materials:
                    nt = NT(mt.node_tree); bs = next((n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                    if bs and bs.inputs[0].links: src = bs.inputs[0].links[0].from_socket; gm = nt.n('ShaderNodeRGBToBW', {0: src}).outputs[0]; nt.set(bs.inputs[0], nt.mix(.62, src, nt.mix(gm, [k*.25 for k in tint], [min(1, k*3.2) for k in tint])))
        bpy.ops.object.select_all(action='DESELECT')
        for q in obs: q.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); obs[0].name = "P_"+name; obs[0]["done"] = 1; obs[0].data.polygons.foreach_set("use_smooth", [True]*len(obs[0].data.polygons)); out.append(obs[0])
        for o in list(bpy.data.objects):
            if o not in out: bpy.data.objects.remove(o)
        print("built", name, len(obs[0].data.vertices), [round(v, 2) for v in obs[0].dimensions])
    os.makedirs(os.path.dirname(LIB), exist_ok=True); return out

def append(names=None):
    with bpy.data.libraries.load(LIB) as (a, b): b.objects = [n for n in a.objects if n.startswith("P_") and (not names or n[2:] in names)]
    return {o.name[2:]: o for o in b.objects}
if __name__ == "__main__":
    P = build()
    if len(sys.argv) < 2:
        for o in list(bpy.data.objects):
            if o not in P: bpy.data.objects.remove(o)
        for im in bpy.data.images:
            if im.size[0] > 1024: im.scale(1024, int(1024*im.size[1]/im.size[0]))
        bpy.ops.file.pack_all(); bpy.data.libraries.write(LIB, set(P), compress=True); print("saved", os.path.getsize(LIB)/1e6)
    sc = bpy.context.scene
    for k, o in enumerate(P): o.location.x = (k-(len(P)-1)/2)*.72
    w = bpy.data.worlds.new("w"); sc.world = w
    if not w.node_tree: w.use_nodes = True
    [n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0].inputs[0].default_value = (.5, .5, .5, 1)
    l = bpy.data.lights.new("a", 'AREA'); l.energy = 250; l.size = 3; q = bpy.data.objects.new("a", l); q.location = (2, -4, 4); q.rotation_euler = (.8, 0, .4); sc.collection.objects.link(q)
    n = len(P); camera((0, -9, 1.3), (0, 0, 1.0), 92 if n > 4 else 90); cycles(1600 if n > 4 else 900, 460 if n > 4 else 700, 100, 16); sc.render.filepath = "/tmp/claude-0/s/074940700603/scratchpad/people.png"; bpy.ops.render.render(write_still=True)
