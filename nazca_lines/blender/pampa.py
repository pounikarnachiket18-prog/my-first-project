"""The Nazca pampa: real plain and hills, dark varnished stones over pale ground, and the figures scraped into them."""
from land import *
import glyphs
OY = -1500.; SIZE = 2400.; Z0 = 0.
def wash(x, y): return np.clip(1 - np.abs(fbm(x * .55 + y * .35, y * .8 - x * .3,   .0062, 5, 17) * 2 - 1) * 8, 0, 1)          # dry washes crossing the plain
def away(x, y): return np.prod([ss(70, 135, np.hypot(x - c[0], y - OY - c[1])) for c in (glyphs.centre(L) for L, w in glyphs.FIG.values())], 0)
def shape(x, y, z): return z + 2.6 * (fbm(x, y, .011, 5, 3) - .5) - wash(x, y) * (3.6 * away(x, y) + .35) - Z_
Z_ = 0.; LAND = Land("nazca", 0., 2.5); Z_ = float(LAND([0.], [OY])[0]); LAND.shape = shape
ONLY = None
def ground(only=None):
    k = M("pampa", rough=.97, Specular_IOR_Level=.10); p = k.pos(); m = k.math; view = k.node("CameraData").outputs["View Distance"]; near = m('SUBTRACT', 1., mapr(k, view, 350, 1500)); n0, n1, n2, n3 = k.noise(.006, 6, p, .6), k.noise(.03, 7, p, .65), k.noise(.5, 6, p, .75), k.noise(3.2, 5, p, .75)
    sat = k.node("HueSaturation", {"Color": satcolour(k, "nazca", .95, .62, 1.2), "Saturation": 1.}).outputs[0]; tone = k.mix(mapr(k, n1, .38, .62), (.105, .080, .064, 1), (.300, .236, .180, 1)); c = k.mix(.55, sat, tone); c = k.mix(mapr(k, n0, .44, .70, 0, .45), c, (.40, .32, .24, 1)); c = k.mix(k.math('MULTIPLY', k.node("Attribute", attribute_name="wash").outputs[2], .7), c, k.mix(n2, (.30, .245, .195, 1), (.45, .375, .30, 1)))
    # the stones: two sizes, each stone its own shade, dark varnish on top of pale dust
    H = 0.
    for sc, a, hh in ((1.15, .75, .24), (3.1, .60, .10)): v = k.node("TexVoronoi", {"Vector": p, "Scale": sc}); u = k.node("SeparateColor", {0: v.outputs[1]}).outputs; r_ = m('MULTIPLY', u[0], .42); on = m('MULTIPLY', mapr(k, m('SUBTRACT', r_, v.outputs[0]), 0, .10), near); c = k.mix(m('MULTIPLY', on, a), c, k.mix(u[1], (.055, .042, .036, 1), (.23, .185, .155, 1))); H = m('ADD', H, m('MULTIPLY', on, hh))
    c = k.mix(m('MULTIPLY', mapr(k, n3, .42, .62), .35), c, (.080, .064, .054, 1)); nz = k.node("TexNoise", {"Vector": p, "Scale": 1.4, "Detail": 4.}); of = k.node("VectorMath", {0: nz.outputs[1]}, operation='MULTIPLY_ADD'); of.inputs[1].default_value = (.35, .35, 0); of.inputs[2].default_value = (-.175, -.175, 0); q = k.node("VectorMath", {0: p}, operation='ADD'); k.link(of.outputs[0], q.inputs[1])
    def uv(cx_, cy_, size): v = k.node("VectorMath", {0: q.outputs[0]}, operation='MULTIPLY_ADD'); v.inputs[1].default_value = (1 / size, 1 / size, 0); v.inputs[2].default_value = (.5 - cx_ / size, .5 - cy_ / size, 0); return v.outputs[0]
    ln = m('MULTIPLY', k.tex(TN + "lines.png", True, uv(0, OY, SIZE), ext='CLIP', interp='Cubic').outputs[0], mapr(k, n2, .30, .60, .55, 1.)); rise = m('MULTIPLY', ln, -.25)
    for n, (L, w_) in glyphs.FIG.items():
        if only and n not in only: continue
        c0 = glyphs.centre(L); t = k.node("SeparateColor", {0: k.tex(TN + f"fig_{n}.png", True, uv(c0[0], c0[1] + OY, glyphs.BOX), ext='CLIP', interp='Linear').outputs[0]}).outputs; ln = m('MAXIMUM', ln, t[0]); g_ = m('MULTIPLY', m('SUBTRACT', t[1], .5), m('MULTIPLY', m('GREATER_THAN', t[1], .02), 1.)); rise = m('ADD', rise, m('MULTIPLY', g_, 1.05)); bank = mapr(k, t[1], .56, .85); c = k.mix(m('MULTIPLY', bank, .55), c, k.mix(n3, (.075, .058, .048, 1), (.30, .245, .20, 1)))
    c = k.mix(m('MULTIPLY', ln, .92), c, k.mix(n3, (.60, .48, .36, 1), (.86, .72, .56, 1))); k.base(c); k.bump(m('ADD', m('ADD', m('MULTIPLY', n1, 4.2), m('MULTIPLY', n2, .75)), m('ADD', m('ADD', m('MULTIPLY', n3, .10), m('MULTIPLY', H, m('SUBTRACT', 1., m('MULTIPLY', ln, .85)))), rise)), mapr(k, view, 8, 55, .28, 1.), 1.); return fog(k).m
def build(C, cam, tr=True):
    FOG.update(col=(.66, .73, .82), low=(.90, .86, .80), dist=36000., h=60., dens=.000015, maxi=.90); g = ground(ONLY); at = lambda X, Y, Z: dict(wash=wash(X, Y) * (.25 + .75 * away(X, Y))); LAND.patch("pp_fine", -900, 900, OY - 700, OY + 1500, 2.5, g, C, attrs=at); LAND.patch("pp_near", -5900, 5900, -5900, 5900, 12., g, C, holes=((-888, 888, OY - 688, OY + 1488),), attrs=at, sink=.3); LAND.patch("pp_far", -27900, 27900, -27900, 27900, 62., g, C, holes=((-5830, 5830, -5830, 5830),), sink=5.)
def ray(pos, target, fov, u, v, d):
    """the point d metres out through picture position u, v (-1..1, right and up) of a 9:16 frame."""
    f = (Vector(target) - Vector(pos)).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); t = math.tan(math.radians(fov) / 2); return Vector(pos) + (f + r * u * t * 9 / 16 + r.cross(f) * v * t).normalized() * d
def over(n, back, up, aim=(0, 0), plane=(.25, .55, 38, 1.05, .04, .35), fov=50, side=0., sun=(17, 235, 11.), expo=.45):
    c = glyphs.centre(glyphs.FIG[n][0]) + [0, OY]; a, b = (c[0] + side + aim[0], c[1] - back, up), (c[0] + aim[0], c[1] + aim[1], 0); return dict(cam=(a, b, fov), sun=sun, expo=expo, rot=40, plane=(ray(a, b, fov, *plane[:3]), *plane[3:]))
VIEWS = dict(bird=over("bird", 140, 140, (4, 20), (.30, .66, 40, 1.05, .04, .38), 46), monkey=over("monkey", 125, 205, (0, 22), (.2, .70, 42, 2.5, .03, .34), 57), spider=over("spider", 85, 128, (-19, 14), (.15, .78, 44, 2.5, .03, .32), 42), condor=over("condor", 95, 175, (0, 12), (-.35, .76, 42, .7, .04, .36), 60), dog=over("dog", 70, 105, (0, 14), (.2, .66, 38, 2.6, .04, .35), 58), astronaut=over("astronaut", 55, 82, (0, 11), (-.2, .74, 40, .5, .04, .35), 52), mark=over("mark", 120, 185, (0, 10), (.42, .52, 60, 2.75, .02, .55), 58), low=over("mark", 190, 95, (0, 10), (-.30, .42, 62, .35, .02, .5), 52, 40))
