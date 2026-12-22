"""Builds the cast with MPFB / MakeHuman CC0 assets into assets/gen/people.blend. usage: people_build.py <mh_assets_dir>"""
import sys
from kit import *
import addon_utils
MH = sys.argv[-1] + "/"
reset(); addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import HumanService
def cloth_mat(name, folder, remap):
    k = M(name, rough=.85, Sheen_Weight=.15); uv = k.coord("UV"); b = MH + f"clothes/{folder}/{folder}"
    k.base(remap(k, k.tex(b + "_diffuse.png", vec=uv).outputs[0]))
    if os.path.exists(b + "_normal.png"):
        nm = k.node("NormalMap", {"Color": k.tex(b + "_normal.png", True, uv).outputs[0]}); w = k.noise(260, 2, uv)
        k.bump(w, .12, .002, nm.outputs[0])
    return k.m
def two_tone(shirt, trouser, shirt_is_white=True, gain=1.):
    """Recolours a MakeHuman suit: denim -> trouser colour, top -> shirt colour, keeping the shading."""
    def f(k, t):
        hs = k.node("SeparateColor", {0: t}, mode='HSV'); v = hs.outputs[2]; s = hs.outputs[1]
        den = k.math('GREATER_THAN', s, .22) if shirt_is_white else k.math('LESS_THAN', s, .72)
        def sh(c, g): return k.mix(1., (*c, 1), k.node("CombineColor", {0: k.math('MULTIPLY', v, g, clamp=False), 1: k.math('MULTIPLY', v, g), 2: k.math('MULTIPLY', v, g)}).outputs[0], 'MULTIPLY')
        return k.mix(den, sh(shirt, gain), sh(trouser, 1.7))
    return f
def skin(name, tex, tint):
    k = M(name, rough=.5, Subsurface_Weight=.08); uv = k.coord("UV")
    k.base(k.mix(1., k.tex(tex, vec=uv).outputs[0], (*tint, 1), 'MULTIPLY')); k.bump(k.noise(300, 2, k.coord()), .06, .001); return k.m
def person(name, suit, remap, hair="short02", shoes="shoes03", age=.55, muscle=.6, weight=.5, height=.5, sub=0, tint=(.62, .43, .33), skintex="young_caucasian_male"):
    d = dict(gender=1., age=age, muscle=muscle, weight=weight, proportions=.6, height=height, cupsize=.5, firmness=.5, race=dict(asian=.3, caucasian=.5, african=.2))
    b = HumanService.create_human(macro_detail_dict=d); rig = HumanService.add_builtin_rig(b, "game_engine"); rig.name = name + "_rig"; b.name = name + "_body"
    import glob
    sk = [f for f in glob.glob(MH + f"skins/{skintex}/*.png") if "norm" not in f and "spec" not in f][0]
    objs = [b]; b.data.materials.clear(); b.data.materials.append(skin(name + "_skin", sk, tint))
    for t, n in (("clothes", suit), ("clothes", shoes), ("hair", hair)):
        if not n: continue
        o = HumanService.add_mhclo_asset(MH + f"{t}/{n}/{n}.mhclo", b, asset_type="Clothes" if t == "clothes" else "Hair", subdiv_levels=sub); o.name = f"{name}_{n}"; objs.append(o)
        o.data.materials.clear()
        if n == suit: o.data.materials.append(cloth_mat(name + "_cloth", n, remap))
        elif t == "hair":
            k = M(name + "_hair", (.018, .013, .010), .45); uv = k.coord("UV"); im = [f for f in glob.glob(MH + f"hair/{n}/*.png") if "diff" in f or "Diff" in f]
            if im: k.link(k.tex(im[0], vec=uv).outputs[1], k.b.inputs["Alpha"])
            o.data.materials.append(k.m)
        else: o.data.materials.append(M(name + "_shoe", (.09, .018, .012), .35).m)
    c = coll(name)
    for o in [rig] + objs + [q for q in bpy.data.objects if q.parent in (b, rig)]:
        if name not in o.name: o.name = name + "_" + o.name
        for cc in list(o.users_collection): cc.objects.unlink(o)
        c.objects.link(o)
    return rig
person("OWNER", "male_casualsuit06", two_tone((.80, .80, .78), (.62, .43, .25), True, 1.05), sub=1, height=.55)
person("GUNNER", "male_casualsuit02", two_tone((.10, .19, .27), (.03, .045, .09), False, 1.5), hair=None, sub=1, height=.5)
person("PILOT", "male_casualsuit02", two_tone((.12, .14, .10), (.05, .055, .05), False, 1.5), hair=None, sub=0)
person("CREW1", "male_worksuit01", two_tone((.75, .73, .68), (.10, .16, .30), True), sub=0)
person("CREW2", "male_casualsuit01", two_tone((.55, .30, .10), (.22, .18, .14), True), sub=0, hair="short04")
r = bpy.data.objects["OWNER_rig"]; print([b.name for b in r.data.bones])
for n in ("upperarm_l", "lowerarm_l", "hand_l", "thigh_l", "foot_l", "head", "spine_03"): b = r.data.bones[n]; print(n, [round(x, 2) for x in b.head_local], [round(x, 2) for x in b.tail_local])
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=GEN + "people.blend", compress=True)
for i, n in enumerate(("OWNER", "GUNNER", "PILOT", "CREW1", "CREW2")): bpy.data.objects[n + "_rig"].location.x = i * 1.2
setup_render(1100, 500, 16); sky(0, 1, 45, 160); look_cam((2.4, -6.5, 1.5), (2.4, 0, .9), 22); still(sys.argv[1] + "/p0.png")
look_cam((2.4, 6.5, 1.5), (2.4, 0, .9), 22); still(sys.argv[1] + "/p1.png")
