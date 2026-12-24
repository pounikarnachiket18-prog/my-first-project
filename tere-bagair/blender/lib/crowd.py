"""Townspeople. Six original extras are built with the same tools as the leads, baked to pose libraries and instanced along the streets.
python -m lib.crowd NAME   -> assets/build/crowd_<NAME>.blend  with collections CR_<NAME>_w00-35 (walk, 1.2 s loop), t00-23 (talking), pray, sit, stand
Nobody here wears red: that colour belongs to Meher."""
import bpy, math, os, sys, numpy as np
from mathutils import Vector, Matrix
B = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "build")); NAMES = ("Arun", "Dev", "Bala", "Tara", "Leela", "Gauri"); MEN = NAMES[:3]; T = .6; STEP = dict(Arun=.60, Dev=.44, Bala=.54, Tara=.50, Leela=.42, Gauri=.48)
def specs():
    from . import cast as c, drape; from .groom import hide_under, bone, tube, _rco, bun_hair, short_hair, facial_hair, brows, metal, head_frame; bindi, studs = c.bindi, c.studs; from . import materials as M
    drape.NA, drape.NR, drape.NL, drape.NW = 120, 22, 44, 8
    def man(col, trim, leg, shoe, turban=None):
        def w(ctx):
            c.kurta(ctx, col, trim, "#c9a35a", None, leg_=leg, vneck=.05, cuffback=-.06, shoe=shoe)
            if turban:
                v, top, cen = head_frame(ctx); e = ctx["eyeL"]; hs = ctx["sp"]["head"]; m = M.cloth(ctx["N"]+"_turban", turban, "plain", rough=.8)
                for i in range(9):
                    f = i/8; z = e[2]+(.050+.075*f)*hs; r = 1-.62*f**2.2; tilt = .012*math.sin(i*2.1); tube(ctx, f"turb{i}", [(math.sin(a)*.088*hs*r, cen[1]-math.cos(a)*.104*hs*r, z+tilt*math.cos(a+i)+.012*math.cos(a)) for a in np.linspace(0, math.tau, 40, endpoint=False)], .0175*hs, m, "head", True)
            _rco(ctx)
        return w
    def woman(col, trim, leg):
        def w(ctx):
            c.kurta(ctx, col, trim, "#e0b45a", None, leg_=leg, vneck=.06, cuffback=-.10, shoe="#8a6a3a"); d = next(o for o in ctx["parts"] if o.name.endswith("_panel")); ctx["parts"].remove(d); bpy.data.objects.remove(d); drape.make_skirt(ctx); drape.make_dupatta(ctx); _rco(ctx)
        return w
    def groom_m(must, grey):
        def g(ctx):
            sp = ctx["sp"]; short_hair(ctx, n=7000, part=.02, length=.05, side=.012, back=.9, seed=4, rad=.0005, wave=.15); hm = M.hairmat(ctx["N"]+"_brow", sp["hair"], sp["hair"], grey); brows(ctx, hm, n=260, thick=.0055, length=.010, arch=.35, rad=.0003)
            if must: facial_hair(ctx, must, hm, n=2600, length=.007, rad=.0003)
        return g
    def groom_w(ctx): bun_hair(ctx, n=9000, rad=.00045); sp = ctx["sp"]; brows(ctx, M.hairmat(ctx["N"]+"_brow", sp["hair"], sp["hair"], sp["grey"]), n=300, thick=.0036, length=.008, arch=.55, rad=.00024); bindi(ctx, "#5a1030", .0024); studs(ctx, metal(ctx["N"]+"_gold", "#e0b04e"))
    SK = c.SK; mh = lambda C, J, a: hide_under(-.085, -.10)(C, J, a); wh = lambda C, J, a: hide_under(-.095, -.13)(C, J, a)
    def base(n, g, age, wt, h, skin, hair, grey, face, **k): return dict(c.BASE, name=n, macro=dict(gender=g, age=age, muscle=.45, weight=wt, proportions=.6, height=h), face=face, head=1.07, eye=1.10, skin=skin, blush="#9c4a36", blush_amt=.22, lip="#8a4a40", lip_amt=.45, iris="#3a2212", scalp="#2a1a14", hair=hair, hair_tip=hair, grey=grey, hide=mh if g > .5 else wh, skinmap=SK+("young_caucasian_male/young_lightskinned_male_diffuse.png" if g > .5 else "young_caucasian_female/young_lightskinned_female_diffuse.png"), stubble=.25 if g > .5 else 0, **k)
    return dict(
        Arun=base("Arun", 1, .42, .40, .56, "#96674a", "#0b0807", 0, {"head/head-rectangular": .4, "nose/nose-scale-vert-incr": .2}, wardrobe=man("#6d8fb5", "#40618a", "#e6ddc8", "#5a3a22"), groom=groom_m(None, 0)),
        Dev=base("Dev", 1, .80, .50, .48, "#8f6246", "#8a8580", .8, {"head/head-oval": .3, "nose/nose-width1-incr": .3}, wardrobe=man("#d98a2b", "#a65f14", "#efe6d2", "#6b4a30"), groom=groom_m("moustache", .8)),
        Bala=base("Bala", 1, .60, .66, .52, "#855a40", "#15100d", .1, {"head/head-round": .5, "chin/chin-width-incr": .3}, wardrobe=man("#efe7d4", "#c9a35a", "#d8cdb4", "#5a3a22", "#e0a32e"), groom=groom_m("moustache", .1)),
        Tara=base("Tara", 0, .42, .38, .48, "#b07f5c", "#0d0807", 0, {"head/head-oval": .4}, silk=("#0f6a70", "#084548", "#e0b45a"), veil=("#e0a13a", "#c07f20", "#f3d58a"), wardrobe=woman("#0f6a70", "#084548", "#d9a441"), groom=groom_w),
        Leela=base("Leela", 0, .78, .55, .42, "#9c6d4e", "#9a948e", .8, {"head/head-round": .4}, silk=("#5b3a86", "#3a2260", "#d9b25a"), veil=("#efe6d0", "#d9ceb4", "#d9b25a"), wardrobe=woman("#5b3a86", "#3a2260", "#efe6d0"), groom=groom_w),
        Gauri=base("Gauri", 0, .55, .48, .46, "#a87553", "#120b09", 0, {"head/head-heart": .4} if False else {"head/head-oval": .2}, silk=("#3f7a35", "#25521f", "#e8c25a"), veil=("#e8c25a", "#cfa03a", "#fff0c0"), wardrobe=woman("#3f7a35", "#25521f", "#e8c25a"), groom=groom_w))
def bake(name):
    from . import characters as ch, act, anim as an, drape; bpy.ops.wm.read_factory_settings(use_empty=True); R = ch.build(specs()[name]); sc = bpy.context.scene; A = act.Actor(name); parts = [o for o in bpy.data.objects if o.name.startswith(name+"_") and o.type in ('MESH', 'CURVES', 'CURVE')]; eyes = [o for o in parts if "_eye_" in o.name]
    for o in parts:
        for m in o.modifiers:
            if m.type in ('SUBSURF', 'SOLIDIFY'): m.show_viewport = m.show_render = False
    curv = [o for o in parts if o.type == 'CURVES']; meshes = [o for o in parts if o.type in ('MESH', 'CURVE') and o not in eyes]; st = STEP[name]; out = []; hair = {}
    for o in curv:
        d = o.data.copy(); d.surface = None; hair[o.name] = d
    def snap(tag, dy=0., vel=0.):
        A.apply(1); sc.frame_set(1); drape.update(A, 1., vel=(0, -vel, 0)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); c = bpy.data.collections.new(f"CR_{name}_{tag}"); O = []; bpy.context.scene.collection.children.link(c); S = Matrix.Translation((0, dy, 0))
        for o in meshes:
            e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg); me.transform(S@e.matrix_world); q = bpy.data.objects.new("m", me); c.objects.link(q); O.append(q); ul = me.uv_layers      # one shared UV map name, or the join drops the woven patterns
            r_ = next((u.name for u in ul if u.active_render), None); [ul.remove(ul[n]) for n in [u.name for u in ul] if n != r_]
            if r_: ul[0].name = "UV"
            else: ul.new(name="UV")
        for q in O:      # one mesh per pose
            for a in [a.name for a in q.data.attributes if a.name.startswith((".select", ".hide", "rest_position"))]: q.data.attributes.remove(q.data.attributes[a])
        with bpy.context.temp_override(active_object=O[0], object=O[0], selected_objects=O, selected_editable_objects=O): bpy.ops.object.join()
        for o in eyes: q = bpy.data.objects.new("e", o.data); q.matrix_world = S@o.evaluated_get(dg).matrix_world; c.objects.link(q)
        H = S@A.P.M("head")@A.P.inv["head"]
        for n, d in hair.items(): q = bpy.data.objects.new("h", d); q.matrix_world = H; c.objects.link(q)
        out.append(c)
    def basepose(): A.__init__(name, (0, 0, 0), 0); A.stand()
    for k in range(36):
        A.__init__(name, (0, 0, 0), 0); t = k/30; w = an.Walk(A.P, st, T, 10 if name in ("Dev", "Leela") else 3, .055, .16); w.pose(t, (4*math.sin(k/36*math.tau), 0)); A.face("soft"); snap(f"w{k:02d}", (t/T-.62)*st, st/T)
    for k in range(24):
        q = k/24*math.tau; basepose(); A.P.rot("spine02", z=3*math.sin(q), x=2); A.look(Vector((.25*math.sin(q), -2, 1.5+.06*math.sin(2*q))), .7); h = A.w("spine02"); A.hand("R", h+Vector((-.20+.05*math.sin(q), -.32-.05*math.cos(q), .02+.10*max(0, math.sin(q)))), (.2, -1, .4), (0, .3, 1) if False else (-.6, .2, .6), 22); A.mix({"soft": 1, "joy": .4+.4*math.sin(q)}); snap(f"t{k:02d}")
    basepose(); h = A.w("spine02"); A.P.rot("spine02", x=5); [A.hand(S, h+Vector((sg*.030, -.24, -.01)), (0, -.25, 1), (sg, 0, .1), 4, elbow=(sg*.9, .2, -.5)) for S, sg in (("L", 1), ("R", -1))]; A.look(Vector((0, -2, .9)), .8); A.mix({"soft": .6}, None, 1); snap("pray")
    A.__init__(name, (0, 0, 0), 0); A.sit(.45, 6); [an.rest_arm(A.P, S, fwd=.14, out=.10, bend=.9, curl=24) for S in "LR"]; A.look(Vector((.5, -3, 1.2)), .8); A.mix({"smile": .7}); snap("sit"); basepose(); A.look(Vector((0, -4, 3.)), .8); A.mix({"wonder": .6}); snap("stand")
    p = f"{B}/crowd_{name}.blend"; bpy.data.libraries.write(p, set(out), fake_user=True, compress=False); print("CROWD", name, len(out), len(out[0].objects[0].data.vertices), os.path.getsize(p)//1048576, "MB", flush=True)
class Crowd:
    """loads each person once, all poses together (opening the file per pose is slow) and drives one instancer per person"""
    def __init__(s): s.C = {}; s.O = []
    def col(s, name, tag):
        k = f"CR_{name}_{tag}"
        if k not in s.C:
            with bpy.data.libraries.load(f"{B}/crowd_{name}.blend", link=True) as (x, y): y.collections = list(x.collections)
            s.C.update({c.name: c for c in y.collections})
        return s.C[k]
    def show(s, L):
        """L: (name, tag, location, heading in degrees with 0 = -Y, scale)"""
        while len(s.O) < len(L): o = bpy.data.objects.new("person", None); bpy.context.scene.collection.objects.link(o); o.instance_type = 'COLLECTION'; s.O.append(o)
        for i, o in enumerate(s.O):
            if i >= len(L): o.instance_collection = None; continue
            n, tag, p, a, k = L[i]; o.instance_collection = s.col(n, tag); o.location = p; o.rotation_euler = (0, 0, math.radians(a)); o.scale = (k,)*3
if __name__ == "__main__": bake(sys.argv[1])
