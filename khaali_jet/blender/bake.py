"""Poses the winter cast and bakes every (person, pose) to one mesh. usage: bake.py <part> [preview_dir]  -> assets/gen/crowd<part>.blend"""
from base import *
import time, actors
from actors import fwd, spine, run_dirs, Rig, curl
PART = int(sys.argv[1])
def stand(D, sh=0.):
    for s, g in (("l", 1), ("r", -1)): D[f"thigh_{s}"] = fwd(3 * g + sh, 5, g); D[f"calf_{s}"] = fwd(3 * g - 5, 2, g); D[f"foot_{s}"] = fwd(66, 10, g)
def arms(D, s, ua, uo, la, lo, ha=None, ho=None): g = 1 if s == "l" else -1; D[f"upperarm_{s}"] = fwd(ua, uo, g); D[f"lowerarm_{s}"] = fwd(la, lo, g); D[f"hand_{s}"] = fwd(la + 6 if ha is None else ha, lo if ho is None else ho, g)
def look(D, up): D["neck_01"] = fwd(180 + up * .45 - 8); D["head"] = fwd(180 + up)
POSES = {}
def P(f): POSES[f.__name__] = f; return f
@P
def film(D, r): stand(D); D.update(spine(-3)); look(D, 14); arms(D, "l", 62, 18, 138, -20, 150, -14); arms(D, "r", 62, 18, 138, -20, 150, -14); return "both"
@P
def film1(D, r): stand(D, 3); D.update(spine(-4, 3)); look(D, 20); arms(D, "r", 112, 12, 152, -6, 160, -4); arms(D, "l", 6, 9, 34, -22, 30, -10); return "r"
@P
def shade(D, r): stand(D); D.update(spine(-5)); look(D, 24); arms(D, "r", 78, 46, 150, -62, 140, -88); arms(D, "l", -4, 12, 12, 2); return None
@P
def point(D, r): stand(D, 4); D.update(spine(-4, -3)); look(D, 20); arms(D, "r", 118, 14, 128, 6, 128, 4); arms(D, "l", 0, 10, 20, -4); return None
@P
def clap(D, r): stand(D); D.update(spine(-2)); look(D, 18); arms(D, "l", 38, 14, 112, -34, 120, -20); arms(D, "r", 38, 14, 112, -34, 120, -20); return None
@P
def pockets(D, r): stand(D, 2); D.update(spine(-3)); look(D, 16); arms(D, "l", -16, 17, 34, -8, 20, -20); arms(D, "r", -16, 17, 34, -8, 20, -20); return None
@P
def cheer(D, r): stand(D, 3); D.update(spine(-5)); look(D, 20); arms(D, "l", 146, 22, 168, 4); arms(D, "r", 128, 30, 160, 8); return None
@P
def shock(D, r): stand(D, -2); D.update(spine(2)); look(D, 17); arms(D, "l", 88, 52, 158, -52, 150, -84); arms(D, "r", 88, 52, 158, -52, 150, -84); return None
@P
def mouth(D, r): stand(D, -2); D.update(spine(5)); look(D, 14); arms(D, "l", 46, 10, 146, -32, 150, -30); arms(D, "r", 46, 10, 146, -32, 150, -30); return None
@P
def run1(D, r): D.update(run_dirs(.08, 1.)); return None
@P
def run2(D, r): D.update(run_dirs(.58, 1.)); return None
@P
def run3(D, r): D.update(run_dirs(.33, .9)); D["head"] = fwd(178); return None
@P
def cover(D, r):      # running bent over with forearms above the head
    D.update(run_dirs(.10, .8)); D.update(spine(34)); D["neck_01"] = fwd(180 - 46); D["head"] = fwd(180 - 34)
    for s, g in (("l", 1), ("r", -1)): D[f"upperarm_{s}"] = fwd(112, 26, g); D[f"lowerarm_{s}"] = Vector((-.45 * g, .25, .80)); D[f"hand_{s}"] = Vector((-.7 * g, .5, .2))
@P
def duck(D, r):
    for s, g in (("l", 1), ("r", -1)): D[f"thigh_{s}"] = fwd(92 + 10 * g, 16, g); D[f"calf_{s}"] = fwd(-40 + 8 * g, 4, g); D[f"foot_{s}"] = fwd(66, 8, g); D[f"upperarm_{s}"] = fwd(108, 30, g); D[f"lowerarm_{s}"] = Vector((-.55 * g, .35, .75)); D[f"hand_{s}"] = Vector((-.7 * g, .5, .2))
    D.update(spine(48)); D["neck_01"] = fwd(180 - 66); D["head"] = fwd(180 - 58)
USE = dict(M1="film shade shock run1 cover", F1="film1 mouth pockets run2 duck", M2="point shade shock run3 duck", M3="shade pockets mouth cover", F2="clap film1 shock run1 duck", M4="film point cheer run2 cover", F3="film mouth clap run3 cover", F4="shade pockets mouth duck", M5="film1 cheer shock run2 duck", C1="cheer point clap run1 duck cover", C2="cheer shade mouth run2 duck cover", P1="pockets shock run1")
def bake(nm, pose, C, dg_):
    r = Rig(nm); D = {}; ph = POSES[pose](D, r); Pm, Q = r.solve(D)
    for s, g in (("l", 1), ("r", -1)):
        if f"hand_{s}" in D: h = D[f"hand_{s}"]; curl(Pm, r, s, 16 if pose in ("point",) and s == "r" else 24, D, h, Vector((-g, 0, 0)) + Vector((0, -.5, 0)))
    Pm, Q = r.solve(D)
    for n in r.order: r.o.pose.bones[n].rotation_mode = 'QUATERNION'; r.o.pose.bones[n].rotation_quaternion = Q[n]
    bpy.context.view_layer.update(); d = bpy.context.evaluated_depsgraph_get(); obs = []; inv = r.o.matrix_world.inverted()
    for o in [o for o in bpy.data.collections[nm].all_objects if o.type == 'MESH']:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(d), depsgraph=d); me.transform(inv @ o.matrix_world); q = bpy.data.objects.new("b", me); C.objects.link(q); q.data.shade_smooth(); obs.append(q)
    if ph:
        a = Pm["hand_l"].translation; b = Pm["hand_r"].translation; hd = Pm["head"].translation; c = (a + b) / 2 + Vector((0, -.055, .075)) if ph == "both" else b + D["hand_r"].normalized() * .10 + Vector((0, -.03, .03)); y = (c - hd - Vector((0, 0, .08))).normalized(); x = y.cross(Vector((0, 0, 1))).normalized(); z = x.cross(y); R = Matrix((x, y, z)).transposed(); sz = (.155, .0085, .074) if ph == "both" else (.074, .0085, .155)
        k = M("phone_body", (.02, .02, .022), .25); e = M("phone_screen", (.02, .02, .03), .1); e.set("Emission Color", (.30, .45, .75, 1)); e.set("Emission Strength", .8)
        for m_, dy, sc in ((k.m, 0, 1), (e.m, -.0047, .92)): B = Batch("ph", m_, C); B.box(c + y * dy, (sz[0] * sc, sz[1] if sc == 1 else .0006, sz[2] * sc), R); obs.append(B.done())
    with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs, object=obs[0]): bpy.ops.object.join()
    o = obs[0]; co = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", co); zm = np.percentile(co[2::3], .02); globals()['ZM'] = float(zm); o.data.transform(Matrix.Translation((0, 0, -zm))); o.name = f"{nm}_{pose}"; C.objects.unlink(o); cl = bpy.data.collections.new(f"B_{nm}_{pose}"); cl.objects.link(o); cl.use_fake_user = True; return cl
if __name__ == "__main__":
    t0 = time.time(); reset()
    with bpy.data.libraries.load(OUT + f"cast{PART}.blend") as (a, b): b.collections = [n for n in a.collections if n in USE]
    names = [c.name for c in b.collections]; S = coll("CASTSRC"); [S.children.link(c) for c in b.collections]; C = coll("TMPB"); out = []
    for nm in names: out += [bake(nm, p, C, None) for p in USE[nm].split()]
    print("baked", len(out), round(time.time() - t0, 1), sum(len(c.objects[0].data.polygons) for c in out), flush=True); bpy.data.libraries.write(OUT + f"crowd{PART}.blend", set(out), fake_user=True, compress=False)
    if len(sys.argv) > 2:
        S.hide_render = True
        V = coll("SHOW")
        for i, c in enumerate(out): e = bpy.data.objects.new("e", None); V.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.location = ((i % 10) * .95, (i // 10) * -.01, -(i // 10) * 2.15); e.rotation_euler.z = .35
        setup_render(1500, 1000, 14, .8, cpu=2); sky(0, 1, 32, 200, 4.); look_cam((4.3, -14.5, -1.1), (4.3, 0, -1.25), 28); still(f"{sys.argv[2]}/bake{PART}.png"); print("done", time.time() - t0)
