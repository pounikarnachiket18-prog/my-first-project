"""Key frames shot like a film: long lenses, foreground, shallow focus. usage: stills.py <outdir> <keys> [w h spp]"""
from base import *
import time, world, yellow, smoke, detail, show
from world import height, street, Kit, scatter, inst
z = lambda x, y: float(height(x, y))
class Crowd:
    def __init__(s):
        s.o = {}
        for p in (0, 1, 2):
            with bpy.data.libraries.load(OUT + f"crowd{p}.blend") as (a, b): b.objects = a.objects
            for o in b.objects: s.o[o.name.split(".")[0]] = o
        s.n = 0
    def stage(s, x, y, h):
        import wedding; return h + .02 if abs(x) < 3.4 and abs(y - wedding.Y0) < 2.6 else 0.
    def keys(s, poses, kids=None): return [k for k in s.o if k.split("_")[1] in poses and (kids is None or (k[0] == "C") == kids) and k.split("_")[0][1:].isdigit() and not k.startswith("P1")]
    def put(s, items, C, lift=None):
        """items: (key, x, y, heading, scale); heading 0 looks towards -Y."""
        by = {}; [by.setdefault(i[0], []).append(i[1:]) for i in items]; s.n += 1
        for k, v in by.items(): a = np.array(v, float); scatter(f"CR{s.n}_{k}", s.o[k], np.stack([a[:, 0], a[:, 1], height(a[:, 0], a[:, 1]) - .02 + (0 if lift is None else np.array([s.stage(q[0], q[1], lift) for q in a]))], 1), a[:, 2], a[:, 3], C)
def audience(cr, C, cam, n=1500, seed=3):
    g = np.random.default_rng(seed); P = []; it = []; K = cr.keys("film film1 shade point clap pockets cheer".split()); t = 0; cell = {}
    while len(P) < n and t < 90000:
        t += 1; y = -16 - 32 * g.random(); x = g.normal(0, 13)
        if math.hypot(x - cam[0], y - cam[1]) < .75 or (abs(x - cam[0]) < .34 * abs(y - cam[1]) and abs(y - cam[1]) < 1.7): continue
        q = (int(x / .55), int(y / .55))
        if any((x - a) ** 2 + (y - b) ** 2 < .27 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in cell.get((q[0] + i, q[1] + j), ())): continue
        P.append((x, y)); cell.setdefault(q, []).append((x, y)); k = K[int(g.integers(len(K)))]; k = k if g.random() > .5 or "cheer" not in k else "M1_film"; it.append((k, x, y, math.pi - x * .006 + g.normal(0, .22), g.uniform(.95, 1.06)))
    cr.put(it, C)
def spray(C, ox, oy, z0, g, L=15, up=1.5, n=230, width=.95):
    """Snow thrown up by wheels: soft lit puffs that swell and thin with distance behind, plus flying clods."""
    k = M("spray", (.93, .95, .98), 1., Specular_IOR_Level=0.); k.set("Emission Color", (.80, .88, 1, 1)); k.set("Emission Strength", .10); lw = k.node("LayerWeight", {"Blend": .5}).outputs["Facing"]; q = k.noise(1.7, 6, k.pos(), .62); k.link(k.math('MULTIPLY', mapr(k, k.math('ADD', lw, k.math('MULTIPLY', k.math('SUBTRACT', q, .5), 1.3)), .85, .30), .30), k.b.inputs["Alpha"])
    B = Batch("puff", k.m, C); B.ball((0, 0, 0), .5, 18, 12); b = B.done(); C.objects.unlink(b); t = g.random(n) ** 1.3; s_ = g.choice((-1, 1), n)
    P = np.stack([ox + s_ * (width + t * 1.5 * g.random(n)) + g.normal(0, .12, n), oy - .3 - t * L, z0 + (.10 + up * np.sqrt(t) * g.random(n) * (1 - .35 * t))], 1); scatter("SPRAY", b, P, g.uniform(0, 6.3, n), .35 + 1.9 * t ** .7, C)
    m = n * 14; t = g.random(m) ** 1.5; s_ = g.choice((-1, 1), m); B = Batch("clod", mt_snow(), C); B.ball((0, 0, 0), .5, 6, 4); b = B.done(); C.objects.unlink(b); P = np.stack([ox + s_ * (width + t * 2.6 * g.random(m)), oy + .5 - t * L * .7, z0 + np.abs(g.normal(0, .55, m)) * up * (.25 + np.sin(np.pi * t))], 1); scatter("CLODS", b, P, g.uniform(0, 6.3, m), g.uniform(.008, .055, m), C)
def mt_snow(): return world.mt("snow")
def cam(pos, tgt, fov, focus=None, f=2.8):
    look_cam(pos, tgt, fov); c = bpy.context.scene.camera.data
    if focus: c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = f
    return c
def fly(root, p, h, pitch, bank):
    import choreo; m = Matrix([list(map(float, r)) for r in choreo.rotm(h, pitch, bank)]); root.location = p; root.rotation_mode = 'QUATERNION'; root.rotation_quaternion = m.to_quaternion()
def main():
    out, keys = sys.argv[1:3]; W, H, N = [int(v) for v in sys.argv[3:6]] if len(sys.argv) > 5 else (450, 800, 16); t0 = time.time(); reset(); C = world.build(); cr = Crowd(); F = coll("FOLK"); T = coll("TRAILS"); planes = {}
    for nm, off, c, tint in show.TRIO:
        if nm == "YELLOW" or "a" in keys: planes[nm] = yellow.build(nm)[1]; bpy.data.objects[nm + "_blades"].hide_render = True
    EX = dict(w=.85, v=.85, b=1.45, d=1.0, a=.75, c=.7, e=.65); y = planes["YELLOW"]; setup_render(W, H, N, .8, cpu=4); sky(0, 1, 33, 203, 5.0, hdr="kloofendal_48d_partly_cloudy_puresky_8k.hdr"); bpy.context.scene.cycles.transparent_max_bounces = 90; g = np.random.default_rng(7); print("built", time.time() - t0, flush=True)
    for k in keys:
        t1 = time.time(); bpy.context.scene.view_settings.exposure = EX[k]
        if k == "a":
            c = (1.2, -41.5); audience(cr, F, c); show.ground_props(F); mats = {q: smoke.mat(q) for q in smoke.COL}; t = 1.12
            for nm, off, cc, tint in show.TRIO: f = show.member(off); p, v = show.frame(f, t); a = show.lead(t)[1]; show.orient(planes[nm], p, v, (0, -math.sin(a), math.cos(a))); smoke.tube("tr_" + nm, lambda q, f=f: f(q) - show.frame(f, q)[1] * 4.6 - np.array([0, 0, .3]), t, 7.5, cc, T, mats[cc], .04, .30, 3.0)
            cam((*c, z(*c) + 1.52), (.5, 0, z(0, 0) + 9.5), 50, 5.5, 4.)
        if k == "b":
            it = []; R = cr.keys("run1 run2 run3 cover".split()); D = cr.keys(["duck"]); cy = 2640
            for i in range(64): yy = cy - 3.4 - 46 * g.random() ** 1.25; it.append((R[int(g.integers(len(R)))], float(street(yy)) + g.uniform(-3.1, 3.1), yy, math.pi + g.normal(0, .25), g.uniform(.95, 1.05)))
            for i in range(16): sd = 1 if i % 2 else -1; yy = cy - 5 - i * 2.6; it.append((D[i % len(D)], float(street(yy)) + sd * g.uniform(3.4, 4.2), yy, g.uniform(0, 6), 1))
            cr.put(it, F); x = float(street(cy)); px = float(street(cy - 27)); fly(y, (px + .3, cy - 27, z(px, cy - 27) + 8.6), 90, 2, -8) if False else fly(y, (px + .2, cy - 27, z(px, cy - 27) + 8.8), 2, 2, -8); cam((x + .4, cy, z(x, cy) + .95), (px, cy - 27, z(px, cy - 27) + 4.6), 48, 5., 3.2)
        if k == "c": fly(y, (13.4, 2871, z(20, 2878) + 14.8), 4, 3, -40); cam((6.5, 2838, z(6, 2838) + 9.5), (18.5, 2878, z(20, 2878) + 14.2), 42, 36, 2.)
        if k in "wv":                                   # varmala interrupted
            import wedding; wedding.build(F, Kit) if not bpy.data.objects.get("WEDSET") else None; Y = wedding.Y0; it = wedding.party(cr, g); cr.put(it, F, .62); wedding.petals(F, Kit, g)
            fly(y, (.6, Y + 1.5, z(0, Y) + 9.3), 3, 2, -9) if k == "w" else fly(y, (.4, Y + 13, z(0, Y) + 9.0), 2, 2, 8)
            if k == "w": cam((.15, Y - 3.35, z(0, Y) + 1.05), (.05, Y + .4, z(0, Y) + 3.35), 66, 3.4, 3.2)
            else: cam((.25, Y - 3.1, z(0, Y) + 1.75), (-.02, Y + .3, z(0, Y) + 2.42), 45, 3.05, 4.)
        if k == "d":
            it = []; ks = cr.keys("duck cover run1 run2".split(), True); 
            for i in range(24): it.append((ks[int(g.integers(len(ks)))], 25 + g.uniform(-6, 5), 4000 + g.uniform(-9, 11), g.uniform(0, 6.3), g.uniform(.9, 1.08)))
            it.append(("F1_mouth", 22.0, 3993.5, 2.6, 1.)); cr.put(it, F); fly(y, (23.5, 4001, z(24, 4001) + 9.5), 6, 2, 10); cam((19, 3986.5, z(19, 3986) + .95), (27.0, 4001, z(27, 4000) + 4.3), 56, 9, 2.8)
        if k == "e": fly(y, (.9, 4895, z(1, 4895) + 1.22), 4, 1., 2.5); spray(F, .9, 4896.4, z(1, 4895), g); cam((-2.9, 4905.5, z(-3, 4905) + .42), (1.0, 4895, z(1, 4895) + 2.0), 52, 10, 2.)
        still(f"{out}/f_{k}.png"); print(k, round(time.time() - t1, 1), flush=True)
if __name__ == "__main__": main()
