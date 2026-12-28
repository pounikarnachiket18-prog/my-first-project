"""Nazca people of two thousand years ago: woven tunics with patterned hems, sashes and headbands, bare feet; clips of carrying, laying and pointing.
usage: ancients.py <mh_assets_dir> [preview.png]  -> nazca_lines/assets/gen/ancients.blend / .npz"""
import sys, os
_A = sys.argv[1:]; _H = os.path.dirname(os.path.abspath(__file__)); _K = os.path.dirname(os.path.dirname(_H)) + "/khaali_jet/blender"; sys.path[:0] = [_K]
sys.argv = ["cast.py", _A[0], "0"]; src = open(_K + "/cast.py").read().split("BR = (.60")[0]
def sub(a, b): global src; assert src.count(a) == 1, (a, src.count(a)); src = src.replace(a, b)
sub('(.97 if kind != "shawl" else .86)', '.44'); sub("def hid", "def hid") if "def hid" in src else None
sub("hid = lambda co, lim=.92:", "hid = lambda co, lim=.36:"); sub('dict(puffer=puff, coat=coat, shawl=shawl)[kind]', 'dict(tunic=lambda co, w, v: .020 + .022 * (float(fbm(co.x * 6 + 40, co.z * 4 + 40 + co.y * 3, 1., 4, 8)) - .5) + .016 * max(0, (nk.z - co.z)))[kind]')
sub("    # neck wrap (muffler) from the neck skin", """    n = 72; rows = [(zhip + .09, 1.00), (zhip + .02, 1.03), (zhip - .07, 1.10), (zhip - .16, 1.16), (zhip - .25, 1.21), (zhip - .335, 1.25), (zhip - .34, 1.22)]; tv = [v.co for v in me.vertices if abs(v.co.z - zhip - .06) < .04 and abs(v.co.x) < .3]; hx_ = max(abs(v.x) for v in tv) + .004; y0_, y1_ = min(v.y for v in tv) - .004, max(v.y for v in tv) + .004; V = []; F = []
    for j, (z, q) in enumerate(rows):
        for i in range(n): a = 2 * math.pi * i / n; f_ = 1 + .035 * math.sin(a * 9 + j * .3) * j / 6; V.append((hx_ * q * f_ * math.cos(a), (y0_ + y1_) / 2 + (y1_ - y0_) / 2 * q * f_ * math.sin(a), z))
    for j in range(len(rows) - 1): F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)[::-1] for i in range(n)]
    sk_ = bpy.data.meshes.new("skirt"); sk_.from_pydata(V, [], F); so = add(name + "_skirt", sk_, [m_weave(name + "_skirt", col, extra, zhip - .34)], C, b, rig); objs.append(so)
    for i, v in enumerate(V): d_ = min(1, max(0, (zhip + .04 - v[2]) / .20)) * .82; s_ = min(1, max(0, .5 + v[0] / .16)); so.vertex_groups["pelvis"].add([i], 1 - d_, 'REPLACE'); so.vertex_groups["thigh_l"].add([i], d_ * s_, 'REPLACE'); so.vertex_groups["thigh_r"].add([i], d_ * (1 - s_), 'REPLACE')
    V = []; F = []
    for j, (z, q) in enumerate(((zhip + .055, 1.045), (zhip + .060, 1.075), (zhip + .105, 1.075), (zhip + .110, 1.045))):
        for i in range(n): a = 2 * math.pi * i / n; V.append((hx_ * q * math.cos(a), (y0_ + y1_) / 2 + (y1_ - y0_) / 2 * q * math.sin(a), z))
    for j in range(3): F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    ss_ = bpy.data.meshes.new("sash"); ss_.from_pydata(V, [], F); so = add(name + "_sash", ss_, [m_wool(name + "_sash", extra)], C, b, rig); so.vertex_groups["pelvis"].add(range(len(V)), 1., 'REPLACE'); objs.append(so); extra0 = extra; extra = None
    # neck wrap (muffler) from the neck skin""")
sub('if cap and cap[0] == "beanie":', """if cap and cap[0] == "band":
        S = Shell(b, lambda co, w: w.get("head", 0) > .5 and co.z > line(co.y) + .012, 2, 18, [((0, y0, float(line(y0)) + .026), (0, float(line(y1) - line(y0)) / (y1 - y0), -1)), ((0, y0, float(line(y0)) + .058), (0, -float(line(y1) - line(y0)) / (y1 - y0), 1))]); me = S.push(lambda co, w, v: .017); objs.append(add(name + "_cap", me, [m_wool(name + "_cap", cap[1])], C, b, rig))
    elif cap and cap[0] == "beanie":""")
sub("def m_flat(", '''def m_weave(n, c, d, z0):
    """woven cloth with a patterned border along the hem: stepped diamonds between stripes."""
    k = M(n, c, .97, Sheen_Weight=.3); P = rest(k); s = k.node("SeparateXYZ", {0: P}).outputs; h = k.math('SUBTRACT', s[2], z0); a = k.math('MULTIPLY', k.math('ARCTAN2', s[1], s[0]), 3.2); cell = k.math('PINGPONG', a, .5); st = k.math('MULTIPLY', k.math('FLOOR', k.math('MULTIPLY', k.math('ABSOLUTE', k.math('SUBTRACT', h, .065)), 60.)), .11); dia = k.math('LESS_THAN', k.math('ADD', cell, st), .40); q = (*c, 1); band = k.math('LESS_THAN', k.math('ABSOLUTE', k.math('SUBTRACT', h, .065)), .058); q = k.mix(band, q, (*d, 1)); q = k.mix(k.math('MULTIPLY', band, dia), q, (.62, .50, .32, 1)); ln = k.math('LESS_THAN', k.math('ABSOLUTE', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', h, .065)), .060)), .006); q = k.mix(ln, q, (.05, .03, .025, 1)); f = k.noise(240, 3, P); q = k.mix(k.math('MULTIPLY', f, .35), q, k.mix(1., q, (.5, .5, .5, 1), 'MULTIPLY')); k.base(q); k.bump(f, .7, .004); return k.m
def m_flat(''')
G = dict(__name__="ancast", __file__=_K + "/cast.py"); exec(compile(src, "cast_ancient", "exec"), G); person = G["person"]
SK = (.50, .33, .23); S2 = (.56, .38, .27)
CAST = [("N1", 1, "young_asian_male", SK, .45, .42, .40, None, None, ("tunic", (.50, .39, .25), (.36, .045, .03)), ("band", (.40, .05, .03)), "bob02", None),
        ("N2", 1, "middleage_asian_male", SK, .62, .48, .38, None, None, ("tunic", (.33, .060, .035), (.07, .055, .05)), ("band", (.60, .46, .24)), "short04", None),
        ("N3", 0, "young_asian_female", S2, .42, .45, .34, None, None, ("tunic", (.58, .47, .32), (.05, .10, .13)), ("band", (.05, .11, .14)), "braid01", None),
        ("N4", 1, "young_asian_male", S2, .36, .40, .44, None, None, ("tunic", (.36, .22, .10), (.55, .40, .18)), ("band", (.34, .05, .03)), "short02", None)]
for c in CAST: person(*c)
GEN = os.path.dirname(_H) + "/assets/gen/"; bpy = G["bpy"]; np = G["np"]; sys.argv = ["bake.py", "0"]
import banim, bake, math
from banim import mix, spine, look, arms, fwd, S_, stand
def hold(D, up=0., q=1.): [arms(D, s, 34 + up, 7, 82 + up * 1.2, -13, 90, -20) for s in "lr"]
def carry(p): D = banim.walk(p); D.update(spine(-4 + 1.5 * S_(2 * p), 2 * S_(p))); look(D, -6); hold(D, 1.5 * S_(2 * p)); return D
def bend(u=1.):
    D = {}
    for s, g in (("l", 1), ("r", -1)): D[f"thigh_{s}"] = fwd(74 + 14 * g, 15, g); D[f"calf_{s}"] = fwd(-46 + 12 * g, 3, g); D[f"foot_{s}"] = fwd(66, 8, g)
    D.update(spine(56)); D["neck_01"] = fwd(180 - 62); D["head"] = fwd(180 - 54); [arms(D, s, 42, 8, 26, -6, 34, -8) for s in "lr"]; return D
def up(): D = {}; stand(D, 2); D.update(spine(-3)); look(D, -8); hold(D); return D
def lay(p): return mix(up(), bend(), p)
def point(p): D = banim.pose("point"); D.update(spine(-3 + S_(p), 2 * S_(p))); look(D, 6 + 3 * S_(p)); arms(D, "r", 92 + 6 * S_(p), 16 + 8 * S_(p + .2), 96 + 6 * S_(p), 10, 98, 8); return D
def tidy(p): D = bend(); D.update(spine(56 + 3 * S_(p))); arms(D, "l", 42 + 8 * S_(p), 10, 24 + 8 * S_(p), -8); arms(D, "r", 42 + 8 * S_(p + .5), 10, 24 + 8 * S_(p + .5), -8); return D
banim.CL.update(carry=(carry, 12, 1), lay=(lay, 10, 0), point=(point, 8, 1), tidy=(tidy, 8, 1)); banim.OUT = GEN; bpy.ops.file.pack_all(); banim.clips(dict(N1="carry lay", N2="point walk", N3="tidy carry", N4="lay carry"), "ancients")
