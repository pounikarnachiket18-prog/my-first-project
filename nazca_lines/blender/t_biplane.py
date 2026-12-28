"""look test. usage: t_biplane.py out w h spp view..."""
import sys
from biplane import *
from craft import softdisc
out = sys.argv[1]; w, h, spp = [int(v) for v in sys.argv[2:5]]; T0 = time.time(); reset(); setup_render(w, h, spp, .62, 4); sky(110, 1.0, 40, float(os.environ.get("AZ", "55")), 6); C, root = build(); O = bpy.data.objects; softdisc(O["BI_disc"]); fly = os.environ.get("FLY", "1") == "1"; O["BI_blades"].hide_render = fly; O["BI_disc"].hide_render = not fly
with bpy.data.libraries.load(REPO + f"/{os.environ.get('MAN', 'amazon_anaconda')}/assets/gen/aviator.blend") as (a, b): b.collections = a.collections
col = b.collections[0]; C.children.link(col); man = next(o for o in col.objects if o.type == 'MESH' and o.name.startswith("AVIATOR")); man.parent = root; man.location = SEAT; man.rotation_euler = (0, 0, math.pi / 2)
for o in col.objects:
    if o.type == 'MESH' and o is not man: o.hide_render = True
Z = 0 if fly else 0.; root.rotation_quaternion = (Matrix.Rotation(-.04, 3, 'Y') @ Matrix.Rotation(-.22, 3, 'X')).to_quaternion() if fly else Matrix.Rotation(0, 3, 'Z').to_quaternion()
g = M("sand", (.42, .27, .16), .95); p = g.pos(); n1, n2 = g.noise(.012, 8, p, .62), g.noise(.35, 6, p, .7); g.base(g.mix(mapr(g, n1, .35, .65), (.30, .175, .10, 1), (.52, .36, .22, 1))); g.bump(g.math('ADD', g.math('MULTIPLY', n1, 6.), n2), .8, 1.); g.haze(9000, .9, (.70, .74, .80)); q = np.linspace(-1, 1, 160); xs = np.sign(q) * np.abs(q) ** 2.2 * 14000; X, Y = np.meshgrid(xs, xs, indexing='ij'); d = np.hypot(X, Y); z = -260 + np.clip((d - 2200) / 5000, 0, 1) ** 1.3 * 1500 * np.abs(fbm(X, Y, .00035, 6, 4) * 2 - 1) * 2.2 + 6 * fbm(X, Y, .004, 4); fmesh("ground", np.stack([X, Y, z], -1).reshape(-1, 3), grid(xs, xs), g.m, C)
VW = dict(three=((-.36, 1.25, .66), (-.93, .02, .46), 33), gear=((4.5, 4.6, -.7), (.6, .3, -.75), 32), badge=((-.35, 1.6, .75), (-.95, 0, .42), 28), front=((.45, .25, .72), (-.90, 0, .60), 22), face=((.12, .62, .78), (-.90, 0, .60), 24), hero=((7.2, 5.6, 1.5), (-.7, 0, .05), 44), side=((-3.4, -9.0, 1.7), (-1.2, 0, .15), 48), top=((-6.5, 5.0, 5.2), (-.6, 0, 0), 52), nose=((4.6, 1.7, .5), (.9, 0, .1), 40), pit=((.75, 1.25, .62), (-.85, 0, .50), 40), under=((3.5, -5.5, -5.), (-.8, 0, 0), 56))
for n in sys.argv[5:]: look_cam(*VW[n]); still(f"{out}/bi_{n}.png"); print(n, round(time.time() - T0, 1), flush=True)
