"""Motion clips for the cast: every clip is a list of poses baked to vertex positions on one mesh per character.
usage: banim.py <part 0|1>   (wedcast.py calls clips() for the wedding party)  -> assets/gen/anim<part>.blend/.npz"""
import sys
if __name__ == "__main__": _p = sys.argv[1]
from base import *
import time, bake
from bake import stand, arms, look, spine, POSES
from actors import fwd, run_dirs, Rig
S_ = lambda a: math.sin(2 * math.pi * a)
def mix(a, b, u):
    u = u * u * (3 - 2 * u); K = set(a) | set(b); g = {}
    for k in K: p = Vector(a.get(k, b.get(k))).normalized(); q = Vector(b.get(k, a.get(k))).normalized(); g[k] = p.slerp(q, u) if p.dot(q) > -.98 else p.lerp(q + Vector((0, -.1, 0)), u)
    return g
def pose(n, D=None): D = {}; POSES[n](D, None); return D
def run(p): D = run_dirs(p, 1.); D["head"] = fwd(180 - 2 + 5 * S_(p), 6 * S_(p * 1.)); return D
def panic(p):
    D = run_dirs(p, .92); D.update(spine(26 + 3 * S_(2 * p), 4 * S_(p))); D["neck_01"] = fwd(180 - 34); D["head"] = fwd(180 - 24)
    for s, g in (("l", 1), ("r", -1)): D[f"upperarm_{s}"] = fwd(114 + 7 * S_(2 * p), 26, g); D[f"lowerarm_{s}"] = Vector((-.45 * g, .25, .80)); D[f"hand_{s}"] = Vector((-.7 * g, .5, .2))
    return D
def cheer(p):
    D = {}; stand(D, 3 + 2 * S_(p)); D.update(spine(-5 + 2 * S_(p), 3 * S_(p + .25))); look(D, 20); a = 10 * S_(p); arms(D, "l", 146 + a, 22 - a * .6, 168 + a * .6, 4 + a); a = 12 * S_(p + .38); arms(D, "r", 134 + a, 28 - a * .5, 162 + a * .5, 8 + a); return D
def clap(p):
    D = {}; stand(D); D.update(spine(-2 + S_(p))); look(D, 18); o = 12 * (1 - math.cos(2 * math.pi * p)); [arms(D, s, 40, 14 + o * .9, 114, -34 + o * 1.25, 122, -20 + o) for s in "lr"]; return D
def idle(p):
    D = pose("point"); D.update(spine(-4 + 1.5 * S_(p), -3 + 3 * S_(p + .2))); look(D, 20 + 3 * S_(p)); a = 9 * S_(p); arms(D, "r", 118 + a * .5, 14 + a, 128 + a, 6 + a, 128 + a, 4 + a); return D
def chute(p):
    a = 5 * S_(p); D = {}; D.update(spine(-4 + a * .4, a * .8)); look(D, 12 + a)
    for s, g in (("l", 1), ("r", -1)): arms(D, s, 150, 26, 172, 2, 172, 0); D[f"thigh_{s}"] = fwd(24 + 5 * g + a * g, 9, g); D[f"calf_{s}"] = fwd(-14 + 4 * g + a, 5, g); D[f"foot_{s}"] = fwd(34, 6, g)
    return D
def awe(p=0):                                        # leaning back, open hands thrown up in front of the chest
    D = {}; stand(D, -3); D.update(spine(-8, 3)); look(D, 24); arms(D, 'l', 56, 26, 128, 8, 150, 20); arms(D, 'r', 64, 30, 136, 12, 156, 24); return D
PA = awe
def seat(p):                                         # hands on stick and throttle, eyes on the leader
    D = spine(-4); look(D, 3 + 2 * S_(p)); a = 2.5 * S_(p)
    for s, g in (("l", 1), ("r", -1)): D[f"thigh_{s}"] = fwd(80, 8, g); D[f"calf_{s}"] = fwd(28, 0, g); arms(D, s, 28 + a * g, 10, 70 + a, -14, 74, -10)
    return D
def fight(p):                                        # both fists on the stick, body thrown about, head snapping round
    a = 7 * S_(p) + 4 * S_(2 * p + .3); D = spine(6 + a * .6, 9 * S_(p + .15)); look(D, -4 + 9 * S_(p + .4)); D["head"] = Vector((.28 * S_(p + .1), D["head"][1], D["head"][2])).normalized()
    for s, g in (("l", 1), ("r", -1)): D[f"thigh_{s}"] = fwd(80 + a * .3 * g, 8, g); D[f"calf_{s}"] = fwd(28 + a * .5 * g, 0, g); arms(D, s, 34 + a, 6, 66 - a * .8, -24, 72, -16)
    return D
def tumble(p):                                       # clear of the cockpit: arms and legs flung wide
    a = 12 * S_(p); D = {}; D.update(spine(-14 + a * .5, a)); look(D, 14)
    for s, g in (("l", 1), ("r", -1)): arms(D, s, 96 + a * g, 74 + a, 118 - a * g, 60, 118, 50); D[f"thigh_{s}"] = fwd(38 + 26 * g * S_(p + .2), 26, g); D[f"calf_{s}"] = fwd(-38 - a * g, 12, g); D[f"foot_{s}"] = fwd(-20, 6, g)
    return D
def walk(p):
    D = {}; D.update(spine(3, 2 * S_(p))); look(D, 4); a = S_(p)
    for s, g in (("l", 1), ("r", -1)):
        q = a * g; lift = max(0., math.cos(2 * math.pi * p) * g); D[f"thigh_{s}"] = fwd(21 * q + 9 * lift, 3, g); D[f"calf_{s}"] = fwd(21 * q - 30 * lift - 3, 2, g); D[f"foot_{s}"] = fwd(74 + 10 * q - 14 * lift, 6, g); arms(D, s, -17 * q + 2, 11, -9 * q + 16, 4, -8 * q + 18, 2)
    return D
def two(a, b): return lambda p: mix(pose(a), awe() if b == 'awe' else pose(b), p)
CL = dict(run=(run, 12, 1), panic=(panic, 12, 1), cheer=(cheer, 10, 1), clap=(clap, 8, 1), wave=(idle, 8, 1), chute=(chute, 8, 1), seat=(seat, 6, 1), fight=(fight, 10, 1), tumble=(tumble, 8, 1), walk=(walk, 12, 1), still=(two('pockets', 'pockets'), 2, 0), ducks=(lambda p: mix(pose("point"), pose("duck"), p), 9, 0), gasp=(two("pockets", "awe"), 9, 0), gaspm=(two("clap", "mouth"), 9, 0), gaspc=(two("clap", "awe"), 9, 0), pray=(two("namaste", "awe"), 9, 0) if "namaste" in POSES else None)
def clips(use, out, extra=None):
    """use: name -> clip names. extra(name, clip, rig, D) may add temporary meshes (garlands) and returns them."""
    t0 = time.time(); C = coll("TMPA"); keep = []; arr = {}
    if "namaste" in POSES: CL["pray"] = (two("namaste", "awe"), 9, 0); CL["varm"] = (lambda p: (lambda D: (D.update({}), D)[1])(mix(pose("varmala"), pose("frozen"), p)), 10, 0); CL["give"] = (give, 10, 0)
    for nm, cs in use.items():
        base = None
        for c in cs.split():
            f, n, loop = CL[c]; A_ = []
            for i in range(n):
                p = i / n if loop else i / (n - 1); D = f(p); POSES["_t"] = lambda E, r, D=D: (E.update(D), None)[1]; tmp = extra(nm, c, Rig(nm), D) if extra else []
                k = bake.bake(nm, "_t", C, None); o = k.objects[0]; co = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", co); A_.append(co); [bpy.data.objects.remove(q) for q in tmp]
                if base is None: base = o; o.name = "A_" + nm; k.name = "A_" + nm; keep.append(k)
                else: me = o.data; bpy.data.collections.remove(k); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
            assert all(len(q) == len(base.data.vertices) * 3 for q in A_), (nm, c); arr[f"{nm}_{c}"] = np.array(A_, np.float32)
    bpy.data.libraries.write(OUT + out + ".blend", set(keep), fake_user=True, compress=False); np.savez(OUT + out + ".npz", **arr); print("clips", len(arr), round(time.time() - t0, 1), flush=True)
def give(p):
    D = {}; q = 1 - p; stand(D, 1); D.update(spine(3 + 4 * p)); look(D, -2); [arms(D, s, 58 + 24 * p, 12, 84 + 28 * p, -7, 84 + 24 * p, -5) for s in "lr"]; return D
USE = dict(M1="run clap cheer walk gaspc", F1="run gaspm clap walk", M2="run cheer wave ducks walk", M3="panic clap walk gaspm", F2="run clap gaspm walk", M4="run cheer panic gasp", F3="run panic gaspm walk", F4="panic clap gaspm walk", M5="run cheer gasp", C1="run cheer ducks gaspm", C2="run cheer ducks panic", P1="chute")
if __name__ == "__main__":
    reset()
    with bpy.data.libraries.load(OUT + f"cast{_p}.blend") as (a, b): b.collections = [n for n in a.collections if n in USE]
    S = coll("CASTSRC"); [S.children.link(c) for c in b.collections]; bpy.ops.file.pack_all(); clips({c.name: USE[c.name] for c in b.collections}, f"anim{_p}")
