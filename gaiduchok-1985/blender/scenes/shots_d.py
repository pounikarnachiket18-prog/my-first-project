"""Added for the 1:20 cut: the hook (H0), pupils on the street (2D) and the tear-off year calendars (Y1-Y4).
The calendar prints a year only: no day or month is claimed."""
import bpy, math, os, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from mathutils import Vector
import s05_street as S, people as P, town as T, shots_b
from shots_a import E, L, area, world, hide
from shots_c import fresh, emit

PW, PH, TOP = .30, .38, 1.69                                                       # page size and hinge height, metres
#        years on the pages, time the last one is in place, True = time runs backwards
YEARS = {'Y1': ((2026, 2020, 2012, 2004, 1999, 1994, 1990, 1987, 1985), 1.80, True), 'Y2': ((1941, 1950, 1961, 1972, 1979), .66, False), 'Y3': ((1979, 1981, 1983, 1984, 1985), .98, False), 'Y4': ((1985, 1986, 1987, 1988, 1989, 1990, 1991), 1.55, False)}


def page_tex(y):
    p = os.path.abspath(f'renders/tmp/cal_{y}.png'); W, H = 720, 912
    if not os.path.exists(p):
        n = np.random.default_rng(y); low = np.asarray(Image.fromarray((n.random((9, 7)) * 255).astype('u1')).resize((W, H), 3)).astype('f4') / 255; im = Image.new('RGB', (W, H), (222, 210, 182)); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', s); ink, red = (38, 32, 28), (158, 26, 20)
        d.rectangle((34, 34, W - 34, H - 34), outline=ink, width=5); d.rectangle((48, 48, W - 48, H - 48), outline=ink, width=2)
        t = Image.new('L', (900, 420), 0); ImageDraw.Draw(t).text((450, 210), str(y), font=f(360), fill=255, anchor='mm'); t = t.crop(t.getbbox()).resize((590, 470), 3); im.paste(red, (65, 190), t)
        d.text((W / 2, 118), 'КАЛЕНДАРЬ', font=f(58), fill=ink, anchor='mm'); d.line((110, 166, W - 110, 166), fill=ink, width=3); d.line((110, 690, W - 110, 690), fill=ink, width=3); d.text((W / 2, 775), 'ГОД', font=f(110), fill=ink, anchor='mm')
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(.8))).astype('f4') * (.86 + .17 * low + n.normal(0, .018, (H, W)))[..., None]; q = f'{p}.{os.getpid()}.png'; Image.fromarray(a.clip(0, 255).astype('u1')).save(q); os.replace(q, p)
    return p


def page_mat(y):
    m = bpy.data.materials.new(f'cal{y}'); m.use_nodes = True; N = m.node_tree.nodes; k = m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .85; i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(page_tex(y)); g = N.new('ShaderNodeNewGeometry'); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[7].default_value = (.60, .53, .39, 1)
    k.new(g.outputs['Backfacing'], x.inputs[0]); k.new(i.outputs[0], x.inputs[6]); k.new(x.outputs[2], b.inputs['Base Color']); return m


class Page:
    """A sheet hinged at its top edge. q 0 = flat on the block, 1 = lifted, torn off and gone."""
    NX, NY = 6, 18
    def __init__(s, c, y, i, r):
        X, Y = s.NX, s.NY; F = [(j * (X + 1) + k, (j + 1) * (X + 1) + k, (j + 1) * (X + 1) + k + 1, j * (X + 1) + k + 1) for j in range(Y) for k in range(X)]; me = s.me = bpy.data.meshes.new('pg'); me.from_pydata([(0, 0, 0)] * ((X + 1) * (Y + 1)), [], F); uv = me.uv_layers.new()
        for l in me.loops: j, k = divmod(l.vertex_index, X + 1); uv.data[l.index].uv = (k / X, 1 - j / Y)
        me.materials.append(page_mat(y)); me.polygons.foreach_set('use_smooth', [True] * len(F)); s.o = bpy.data.objects.new('pg', me); c.objects.link(s.o); s.d = -.0165 - .0009 * i; s.side = r.uniform(-1, 1); s.set(0)
    def set(s, q):
        hide(s.o, q >= 1); X, Y = s.NX, s.NY; y, z = s.d, TOP; V = []; f = max(0, (q - .5) / .5); tw = s.side * .5 * f; off = (s.side * .16 * f * f, -.42 * f * f, .62 * f ** 1.6)
        for j in range(Y + 1):
            v = j / Y; a = 2.75 * E(q * 1.55 - .45 * (1 - v))         # the free end leads
            if j: y -= math.sin(a) * PH / Y; z -= math.cos(a) * PH / Y
            for k in range(X + 1): x = (k / X - .5) * PW; V += [x * math.cos(tw) + off[0], y + x * math.sin(tw) + off[1] - .03 * math.sin(math.pi * q) * (2 * x / PW) ** 2 * v, z + off[2]]
        s.me.vertices.foreach_set('co', V); s.me.update()


def flips(k):
    """[(start time, length)] of every page turn; also used by the sound build."""
    Y, end, back = YEARS[k]; n = len(Y) - 1; ln = .34; return [(.02 + (end - ln - .02) * (i / max(1, n - 1)) ** .9, ln) for i in range(n)]


def cal(k):
    def make():
        Y, end, back = YEARS[k]; sc, c = fresh('cal'); r = random.Random(k); b = T.Batch(c, 'w'); b.quad(T.plaster((.30, .34, .31), .7), (-3, 0, .2), (3, 0, .2), (3, 0, 3.2), (-3, 0, 3.2)); wd = T.flat((.20, .09, .045), .4); br = T.flat((.55, .36, .12), .3, 1.); b.box(wd, -.185, .185, -.012, -.001, TOP - PH - .06, TOP + .09); b.box(T.flat((.30, .035, .025), .5), -.165, .165, -.014, -.012, TOP - PH - .04, TOP + .07); b.box(br, -.155, .155, -.032, -.012, TOP - .004, TOP + .014); [b.tube(br, (x, -.032, TOP + .005), (x, -.037, TOP + .005), .006, n=12) for x in (-.11, .11)]; b.tube(br, (0, -.001, TOP + .13), (0, -.02, TOP + .13), .005, n=10); b.flush()
        G = [Page(c, y, i if back else len(Y) - 1 - i, r) for i, y in enumerate(Y)]; F = flips(k); world(sc, (.25, .38, .6), .07); key = area(c, (-.85, -1.0, 2.35), (0, 0, 1.48), 13, (1, .68, .38), .18, .18); area(c, (1.4, -1.2, 1.2), (0, 0, 1.5), 3.2, (.45, .65, 1), .7, .7)
        S.camera(sc, (0, -1, 1.5), (0, 0, 1.5), 40, 1, 5.6)
        def pose(u, t):
            key.data.energy = 13 * (1 + .10 * math.sin(t * 23) * math.sin(t * 7.3))
            for i, (a, d) in enumerate(F):
                q = max(0, min(1, (t - a) / d)); G[i + 1 if back else i].set(1 - q if back else q)
        return sc, pose, 'room'
    return make


def sH0():
    """The hook: a man in a hat walks out of a tear of light. A picture of the claim, not of an event."""
    sc, c = fresh('hook'); p = P.person(c, 'g', kind='coat', top='dgrey', bottom='dgrey', hat='fedora', hatc='grey', old=.85, hairt=(9, 9, 9.3), bag=('R', 'case', 'dbrown')); q = T.Batch(c, 'sl'); q.quad(emit('slit', (.86, .95, 1), 5), (-.5, 3.4, -1), (.5, 3.4, -1), (.5, 3.4, 5), (-.5, 3.4, 5)); sl = q.flush()[0]; f = T.Batch(c, 'fl'); f.quad(T.flat((.05, .055, .065), .16), (-9, -9, 0), (9, -9, 0), (9, 6, 0), (-9, 6, 0)); f.flush()
    world(sc, (.45, .65, 1), .04); bk = area(c, (0, 3.2, 2.0), (0, 0, 1.2), 90, (.82, .93, 1), .7, 3); fc = area(c, (-1.2, -4.6, 2.2), (0, -1.2, 1.55), 24, (.75, .85, 1), .5, .5); rnd = random.Random(8); PT = []; pm = emit('pt', (.9, .97, 1), 8)
    for i in range(110): z = T.Batch(c, f'p{i}'); s = rnd.uniform(.002, .005); z.box(pm, -s, s, -s, s, -s, s); PT.append((z.flush()[0], rnd.uniform(-1.7, 1.7), rnd.uniform(.4, 3.2), rnd.uniform(.1, 2.6), rnd.uniform(.3, 1.4)))
    S.camera(sc, (0, -5, 1), (0, 0, 1), 35, 5, 5.6)
    def pose(u, t):
        p.walk(.1 + t / 1.12, 1., hold='R'); y = 2.0 - p.stride() * t / 1.12; p.arm.location = (0, y, 0); p.arm.rotation_euler.z = 0
        w = E((u - .74) / .24); sl.scale.x = .22 + 1.0 * E(u / .45) + 4.5 * w; bk.data.energy = 120 + 160 * w; fc.location = (-1.1, y - 2.2, 2.1); fc.rotation_euler = (Vector(fc.location) - Vector((0, y, 1.6))).to_track_quat('Z', 'Y').to_euler(); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .04 + .5 * w
        for o, x, yy, z, v in PT: o.location = (x * (1 + 1.6 * w), yy - v * t * .12, z + .1 * math.sin(t * v * 3))
    return sc, pose, 'glow'


SHOTS = {'H0': sH0, '2D': shots_b.s2A, **{k: cal(k) for k in YEARS}}
