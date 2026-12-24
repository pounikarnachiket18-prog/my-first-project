"""Look-development stills: the yellow plane in its new story. usage: look.py <outdir> <keys> [w h spp]"""
from base import *
import time, world, folk, yellow, choreo
from world import height, street, inst
def put(root, p, h, pitch, bank): m = Matrix([list(map(float, r)) for r in choreo.rotm(h, pitch, bank)]).to_4x4(); root.location = p; root.rotation_quaternion = m.to_quaternion()
z = lambda x, y: float(height(x, y))
if __name__ == "__main__":
    out, keys = sys.argv[1:3]; W, H, N = [int(v) for v in sys.argv[3:6]] if len(sys.argv) > 5 else (450, 800, 24); t0 = time.time(); reset(); C = world.build(); _, y = yellow.build(); bpy.data.objects["YELLOW_blades"].hide_render = True
    F = coll("FOLK"); P = folk.build(F, dict(panic=(.05, .3, .55, .8), run=(.0, .2, .45, .7, .9), duck=(0, 0, 0), point=(0, 0))); print("built", time.time() - t0, flush=True); s = setup_render(W, H, N, .8, cpu=2); sky(0, 1, 40, 198, 5.2, hdr="kloofendal_48d_partly_cloudy_puresky_8k.hdr"); g = np.random.default_rng(4)
    for i in range(46):                               # the bazaar scatters away from the plane, towards +Y
        yy = 2572 + g.uniform(0, 72); x = float(street(yy)) + g.uniform(-3.0, 3.0); kd = "panic" if i % 2 else "run"; q = P[kd][int(g.integers(len(P[kd])))]; inst(q, (x, yy, z(x, yy)), math.pi + g.uniform(-.35, .35), g.uniform(.86, 1.02), F)
    for i in range(9): sd = 1 if i % 2 else -1; yy = 2590 + i * 7; x = float(street(yy)) + sd * 3.9; inst(P["duck"][i % 3], (x, yy, z(x, yy)), g.uniform(0, 6.2), 1, F)
    for k in keys:
        t = time.time()
        if k == "a": x = float(street(2596)); put(y, (x - .3, 2603, z(x, 2596) + 7.4), 2, 3, -9); x = float(street(2625)); look_cam((x - 1.1, 2626, z(x, 2625) + 1.15), (x - .1, 2603, z(x, 2600) + 5.2), 72)
        if k == "b": x = float(street(2690)); put(y, (x, 2690, z(x, 2690) + 13.5), 0, -2, 9); look_cam((x - 13, 2668, z(x, 2670) + 21), (x + 3, 2700, z(x, 2700) + 9), 58)
        if k == "c": put(y, (13.6, 2873, z(20, 2878) + 14.6), 4, 2, -42); look_cam((8, 2846, z(8, 2846) + 13.0), (19.5, 2878, z(20, 2878) + 14.5), 50)
        if k == "d": put(y, (0, 5000, z(0, 5000) + 1.25), 6, 1, 3); look_cam((-9, 5015, z(-9, 5015) + 1.0), (0, 5001, z(0, 5000) + 2.2), 60)
        still(f"{out}/l_{k}.png"); print(k, time.time() - t, flush=True)
