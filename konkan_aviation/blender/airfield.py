"""Fictional Konkan coastal airfield: hangars, tower, apron, vehicles, grass, trees."""
from kit import *
import random
from yellow import smooth_poly

def corr(name, col, rough=.55, scale=26., axis=0, metal=.1, dirt=.5):
    k = M(name, col, rough, metal); p = k.coord(); s = k.node("SeparateXYZ", {0: p}); a = s.outputs[axis]
    w = k.math('SINE', k.math('MULTIPLY', a, scale), 0.); n = k.noise(.35, 6, p, .6); st = k.noise(1.4, 4, k.scale(p, (1, 1, .12)))
    m = k.math('MULTIPLY', k.math('SUBTRACT', k.math('ADD', k.math('MULTIPLY', n, .6), k.math('MULTIPLY', st, .5)), .48), 3.2 * dirt, clamp=True)
    k.base(k.mix(m, (*col, 1), (col[0] * .55 + .05, col[1] * .45 + .02, col[2] * .38 + .01, 1))); k.bump(w, .5, .02); return k.m
def plain(name, col, rough=.75, metal=0., var=.25, scale=.8):
    k = M(name, col, rough, metal); n = k.noise(scale, 6, k.coord(), .6); k.base(k.mix(k.math('MULTIPLY', k.math('SUBTRACT', n, .35), var * 3.2, clamp=True), (*col, 1), tuple(c * .55 for c in col) + (1,))); return k.m
def signmat(n):
    k = M("sign_" + n, rough=.45); k.base(k.tex(GEN + f"sign_{n}.png", vec=k.coord("UV"), ext='EXTEND').outputs[0]); return k.m
def board(name, sign, c, w, h, col, face='-Y'):
    x, y, z = c
    if face == '-Y': v = [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)]
    else: v = [(x, y + w / 2, z - h / 2), (x, y - w / 2, z - h / 2), (x, y - w / 2, z + h / 2), (x, y + w / 2, z + h / 2)]       # faces -X (west)
    return mesh(name, v, [(0, 1, 2, 3)], signmat(sign), col, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False)

class Mats: pass
def mats():
    m = Mats()
    m.cream = corr("w_cream", (.62, .57, .44)); m.green = corr("w_green", (.27, .36, .25)); m.grey = corr("w_grey", (.40, .42, .41)); m.blue = corr("w_blue", (.22, .32, .38))
    m.roof = corr("r_zinc", (.46, .48, .50), .4, 22, 0, .45, .35); m.rroof = corr("r_red", (.36, .085, .05), .55, 22, 0, .1, .6); m.troof = corr("r_teal", (.08, .27, .25), .5, 22, 0, .1, .4)
    m.red = plain("t_red", (.52, .07, .035), .5); m.dk = plain("t_dark", (.035, .042, .045), .6); m.int = plain("t_int", (.10, .10, .095), .9); m.steel = plain("steel", (.32, .33, .34), .45, .6); m.white = plain("white", (.72, .70, .64), .8, var=.16)
    m.green2 = plain("t_teal", (.035, .13, .12), .5); m.conc = plain("concw", (.44, .42, .38), .9); m.yel = plain("ylw", (.72, .42, .02), .5); m.blk = plain("rub", (.02, .02, .02), .9); m.saf = plain("saf", (.75, .16, .02), .5)
    k = M("winglass", (.03, .05, .06), .08, 0., Coat_Weight=.5); m.glass = k.m
    k = M("lampwarm"); e = k.node("Emission", {"Color": (1, .88, .7, 1), "Strength": 7.}); k.link(e.outputs[0], k.out.inputs[0]); m.lamp = k.m
    return m

def hangar(name, loc, w, d, h, rise, wall, roof, trim, C, m, rot=0., door=.42, lit=False, band=True):
    c = coll(name, C); r = empty(name + "_root", c); hw = w / 2
    zr = lambda x: h + rise * (1 - abs(x) / hw)
    b = Batch(name + "_wall", wall, c, False)
    dh = h * .82; dw = w * door
    b.box((-(hw + dw / 2) / 2, 0, h / 2), (hw - dw / 2, .3, h)); b.box(((hw + dw / 2) / 2, 0, h / 2), (hw - dw / 2, .3, h)); b.box((0, 0, (h + dh) / 2), (dw, .3, h - dh))
    n = 12
    for i in range(n):
        x0 = -hw + w * i / n; x1 = x0 + w / n; q = len(b.v); b.add([(x0, -.15, h), (x1, -.15, h), (x1, -.15, zr(x1)), (x0, -.15, zr(x0)), (x0, .15, h), (x1, .15, h), (x1, .15, zr(x1)), (x0, .15, zr(x0))], [(0, 1, 2, 3), (7, 6, 5, 4)])
    for s in (1, -1): b.box((s * hw, d / 2, h / 2), (.3, d, h))
    b.box((0, d, h / 2), (w, .3, h)); b.done()
    b = Batch(name + "_roof", roof, c, False); t = .18; o = 1.0
    for s in (1, -1): b.add([(0, -o, zr(0) + t), (s * (hw + o), -o, h - o * rise / hw + t), (s * (hw + o), d + o, h - o * rise / hw + t), (0, d + o, zr(0) + t), (0, -o, zr(0)), (s * (hw + o), -o, h - o * rise / hw), (s * (hw + o), d + o, h - o * rise / hw), (0, d + o, zr(0))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)])
    for i in range(1, 5): b.box((0, d * i / 5, zr(0) + .45), (1.2, 1.6, .7))
    b.done()
    b = Batch(name + "_trim", trim, c, False)      # barge boards, columns, door frame
    for s in (1, -1):
        a = Vector((0, -o - .02, zr(0) + .05)); e = Vector((s * (hw + o), -o - .02, h - o * rise / hw + .05)); dd = e - a; b.box((a + e) / 2, (dd.length, .12, .5), Matrix.Rotation(-math.atan2(dd.z, dd.x) if s > 0 else -math.atan2(dd.z, dd.x), 3, 'Y'))
        b.box((s * (hw), -.2, h / 2), (.45, .35, h)); b.box((s * (dw / 2 + .15), -.22, dh / 2), (.3, .3, dh))
    b.box((0, -.25, dh + .2), (w, .35, .4)); b.box((-(hw + dw / 2) / 2, -.2, .6), (hw - dw / 2, .2, 1.2)); b.box(((hw + dw / 2) / 2, -.2, .6), (hw - dw / 2, .2, 1.2)); b.done()
    b = Batch(name + "_win", m.glass, c, False)
    if band:
        for s in (1, -1):
            L = hw - dw / 2 - 1.2; k = max(2, int(L / 1.5))
            for i in range(k): b.box((s * (dw / 2 + .8 + L * (i + .5) / k), -.17, h * .60), (L / k * .82, .1, h * .16))
        for i in range(int(d / 4)):
            for s in (1, -1): b.box((s * (hw + .16), 2 + i * 4, h * .62), (.08, 2.6, h * .2))
    b.done()
    b = Batch(name + "_steel", m.steel, c, False)
    for i in range(1, 5):
        y = d * i / 5
        for s in (1, -1): b.tube((s * (hw - .3), y, 0), (s * (hw - .3), y, h), .14, n=6); b.tube((s * (hw - .3), y, h - .2), (0, y, zr(0) - .3), .1, n=6)
        b.tube((-hw + .3, y, h - .2), (hw - .3, y, h - .2), .1, n=6)
        for j in range(-3, 4): b.tube((j * hw / 4, y, h - .2), (j * hw / 4 + hw / 8, y, zr(j * hw / 4 + hw / 8) - .3), .06, n=5)
    for s in (1, -1): # stacked sliding door leaves
        for q in range(2): b.box((s * (dw / 2 + 1.6 + q * .4), -.36 - q * .14, dh / 2), (dw * .24, .1, dh * .98))
    b.done()
    mesh(name + "_floor", [(-hw, 0, .03), (hw, 0, .03), (hw, d, .03), (-hw, d, .03)], [(0, 1, 2, 3)], m.conc, c)
    if lit:
        b = Batch(name + "_lamps", m.lamp, c, False)
        for i in range(3):
            for j in (-1, 0, 1): b.box((j * dw * .33, 3 + i * 6, h * .84), (2.2, .3, .1))
        b.done(); la = bpy.data.lights.new(name + '_area', 'AREA'); la.energy = 900; la.shape = 'RECTANGLE'; la.size = w * .5; la.size_y = d * .6; la.color = (1, .95, .85); lo = bpy.data.objects.new(name + '_area', la); c.objects.link(lo); lo.location = (0, d * .45, h * .8)
    parent_all(c, r); r.location = loc; r.rotation_mode = 'XYZ'; r.rotation_euler = (0, 0, rot); return c, r

def hut(name, loc, w, d, h, wall, roof, C, m, rot=0., sign=None, flat=False):
    c = coll(name, C); r = empty(name + "_root", c); b = Batch(name + "_w", wall, c, False); b.box((0, d / 2, h / 2), (w, d, h)); b.done()
    b = Batch(name + "_r", roof, c, False); o = .6
    if flat: b.box((0, d / 2, h + .12), (w + .7, d + .7, .24))
    else:
        rz = h + d * .24
        b.add([(-w / 2 - o, -o, h - .1), (w / 2 + o, -o, h - .1), (w / 2 + o, d / 2, rz), (-w / 2 - o, d / 2, rz), (w / 2 + o, d + o, h - .1), (-w / 2 - o, d + o, h - .1)], [(0, 1, 2, 3), (3, 2, 4, 5), (0, 3, 5), (1, 4, 2)])
    b.done()
    b = Batch(name + "_g", m.glass, c, False); k = max(2, int(w / 2.2))
    for i in range(k):
        if i != k // 2: b.box((-w / 2 + w * (i + .5) / k, -.03, h * .56), (w / k * .55, .1, h * .34))
    for i in range(max(1, int(d / 2.6))): 
        for s in (1, -1): b.box((s * (w / 2 + .02), d * (i + .5) / max(1, int(d / 2.6)), h * .56), (.1, 1.2, h * .34))
    b.done()
    b = Batch(name + "_d", m.green2, c, False); b.box((-w / 2 + w * (k // 2 + .5) / k, -.05, 1.05), (1.0, .1, 2.1)); b.box((0, -.04, h - .25), (w, .08, .2)); b.box((0, -.04, .2), (w, .08, .4))
    b.done()
    if sign: board(name + "_s", sign, (0, -.75, h + .35), min(w * .7, 4.2), 1.1, c)
    parent_all(c, r); r.location = loc; r.rotation_mode = 'XYZ'; r.rotation_euler = (0, 0, rot); return c, r

def tower(C, m, X=205., Y=70.8):
    c = coll("TOWER", C); hx = 2.1
    k = M("checker", rough=.7); p = k.pos(); s = k.node("SeparateXYZ", {0: p}); n = k.noise(1.2, 5, p)
    f = lambda a, o: k.math('FLOOR', k.math('DIVIDE', k.math('SUBTRACT', a, o), 1.05), 0.)
    par = k.math('MODULO', k.math('ADD', k.math('ADD', k.math('ADD', f(s.outputs[0], X - hx - .001), f(s.outputs[1], Y - hx - .001)), f(s.outputs[2], 0.)), 40.), 2.)
    k.base(k.mix(k.math('GREATER_THAN', par, .5), k.mix(n, (.76, .73, .66, 1), (.55, .52, .45, 1)), k.mix(n, (.02, .022, .026, 1), (.055, .055, .055, 1))))
    b = Batch("tw_shaft", k.m, c, False); b.box((X, Y, 5.4), (hx * 2, hx * 2, 10.8)); b.done()
    b = Batch("tw_cab", m.white, c, False); b.box((X, Y, 10.95), (5.6, 5.6, .35)); b.box((X, Y, 14.05), (6.2, 6.2, .3)); b.box((X, Y, 11.4), (4.9, 4.9, .7)); b.box((X, Y, 14.3), (5.2, 5.2, .25)); b.done()
    b = Batch("tw_glass", glass("towerglass", (.45, .58, .60), .9), c, False)
    a, q = 2.4, 2.75; z0, z1 = 11.75, 13.9
    for (d0, d1) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): b.add([(X + d0[0] * a, Y + d0[1] * a, z0), (X + d1[0] * a, Y + d1[1] * a, z0), (X + d1[0] * q, Y + d1[1] * q, z1), (X + d0[0] * q, Y + d0[1] * q, z1)], [(0, 1, 2, 3)])
    b.done()
    b = Batch("tw_mull", m.green2, c, False)
    for (d0, d1) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        for t in (0, .25, .5, .75): x0 = d0[0] + (d1[0] - d0[0]) * t; y0 = d0[1] + (d1[1] - d0[1]) * t; b.tube((X + x0 * a, Y + y0 * a, z0), (X + x0 * q, Y + y0 * q, z1), .07, n=6)
    for zz, e in ((11.95, 2.95), (11.5, 2.95)):      # balcony rail
        for (d0, d1) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): b.tube((X + d0[0] * e, Y + d0[1] * e, zz), (X + d1[0] * e, Y + d1[1] * e, zz), .035, n=6)
    b.tube((X, Y, 14.3), (X, Y, 18.2), .05, n=6); b.tube((X - .9, Y, 17.2), (X + .9, Y, 17.2), .03, n=5); b.tube((X, Y - .7, 16.6), (X, Y + .7, 16.6), .03, n=5); b.done()
    b = Batch("tw_in", m.int, c, False); b.box((X, Y, 11.9), (2.8, 2.8, .9)); b.box((X - .6, Y - .8, 12.6), (.45, .35, 1.0)); b.box((X + .9, Y + .4, 12.6), (.45, .35, 1.0)); b.done()
    b = Batch("tw_lamps", m.saf, c); [b.ball((X + sx * 2.6, Y + sy * 2.6, 14.5), .28) for sx in (1, -1) for sy in (1, -1)]; b.done()
    # two-storey operations block in front of and beside the shaft
    bx, by, bw, bd, bh = X - 9.0, Y + 5.2, 14., 11., 6.6
    b = Batch("ops_w", m.white, c, False); b.box((bx, by, bh / 2), (bw, bd, bh)); b.done()
    b = Batch("ops_r", m.roof, c, False); b.box((bx, by, bh + .15), (bw + 1.2, bd + 1.2, .3)); b.box((bx, by - bd / 2 - .7, 3.35), (bw + .6, 1.5, .18)); b.box((bx - bw / 2 - .7, by, 3.35), (1.5, bd + 1.4, .18)); b.done()
    b = Batch("ops_g", m.glass, c, False); b2 = Batch("ops_t", m.green2, c, False)
    for fl in (1.75, 5.0):
        for i in range(6): x = bx - bw / 2 + bw * (i + .5) / 6; b.box((x, by - bd / 2 - .02, fl), (1.45, .1, 1.5)); b2.box((x, by - bd / 2 - .05, fl), (.07, .1, 1.5)); b2.box((x, by - bd / 2 - .06, fl - .8), (1.7, .16, .1))
        for i in range(5): y = by - bd / 2 + bd * (i + .5) / 5; b.box((bx - bw / 2 - .02, y, fl), (.1, 1.45, 1.5)); b2.box((bx - bw / 2 - .05, y, fl), (.1, .07, 1.5)); b2.box((bx - bw / 2 - .06, y, fl - .8), (.16, 1.7, .1))
    b.done()
    # stairs and rails
    p0 = Vector((bx - bw / 2 - 1.1, by + bd / 2, .2)); p1 = Vector((bx - bw / 2 - 1.1, by - bd / 2 + 1, 3.4)); p2 = Vector((bx + 1.0, by - bd / 2 - 1.0, 6.7)); p3 = Vector((X - hx - .5, Y - .5, 10.9)); p2b = Vector((bx - bw / 2 + 1.5, by - bd / 2 - 1.0, 3.45))
    for a, e in ((p0, p1), (p2b, p2), (Vector((bx - 1, Y - 1.0, 6.9)), p3)):
        side = Vector((0, .45, 0)) if abs(e.x - a.x) > abs(e.y - a.y) else Vector((.45, 0, 0))
        for s in (1, -1): b2.tube(a + side * s, e + side * s, .06, n=6); b2.tube(a + side * s + Vector((0, 0, 1)), e + side * s + Vector((0, 0, 1)), .035, n=6)
        for i in range(12): q_ = a.lerp(e, (i + .5) / 12); b2.box(q_, (.9 if side.x else .28, .9 if side.y else .28, .05)); b2.tube(q_ + side, q_ + side + Vector((0, 0, 1)), .02, n=4) if i % 3 == 0 else 0
    for i in range(12): b2.tube((bx - bw / 2 - 1.35, by - bd / 2 - 1.3 + i * 1.15, 3.4), (bx - bw / 2 - 1.35, by - bd / 2 - 1.3 + i * 1.15, 4.4), .025, n=5)
    b2.tube((bx - bw / 2 - 1.35, by - bd / 2 - 1.3, 4.4), (bx - bw / 2 - 1.35, by + bd / 2, 4.4), .035, n=6); b2.tube((bx - bw / 2 - 1.35, by - bd / 2 - 1.35, 4.4), (bx + bw / 2, by - bd / 2 - 1.35, 4.4), .035, n=6)
    for i in range(13): b2.tube((bx - bw / 2 - 1.35 + i * 1.25, by - bd / 2 - 1.35, 3.4), (bx - bw / 2 - 1.35 + i * 1.25, by - bd / 2 - 1.35, 4.4), .025, n=5)
    b2.done(); board("tw_sign", "tower", (bx - bw / 2 - .12, by, 7.6), 5.2, 1.5, c, '-X'); b = Batch("tw_signp", m.steel, c); [b.tube((bx - bw / 2, by + q, 6.6), (bx - bw / 2, by + q, 8.2), .05) for q in (-2, 2)]; b.done()
    return c

def truck(name, C, m, body, loc, rot, tank=True):
    c = coll(name, C); r = empty(name + "_root", c); b = Batch(name + "_b", body, c, True, 30)
    b.box((2.6, 0, 1.55), (1.7, 2.1, 1.5)); b.box((2.5, 0, 2.45), (1.3, 1.95, .5)); b.box((3.75, 0, 1.25), (.8, 1.7, .9))
    if tank: 
        for i in range(10): t0 = -2.9 + i * .43; b.tube((t0, 0, 1.95), (t0 + .43, 0, 1.95), .95 if 0 < i < 9 else .8, .95 if i < 8 else .8, n=24)
    else: b.box((-.7, 0, 1.3), (4.6, 2.2, .2)); b.box((-.7, 1.05, 1.7), (4.6, .08, .7)); b.box((-.7, -1.05, 1.7), (4.6, .08, .7))
    b.done(); b = Batch(name + "_c", m.dk, c, False); b.box((.4, 0, .85), (7.4, .9, .3)); b.box((4.2, 0, .85), (.2, 2.1, .3)); b.done()
    b = Batch(name + "_g", m.glass, c, False); b.box((3.44, 0, 2.02), (.06, 1.75, .62)); b.box((2.7, 1.05, 1.98), (.9, .06, .55)); b.box((2.7, -1.05, 1.98), (.9, .06, .55)); b.done()
    b = Batch(name + "_t", m.blk, c); [b.wheel((x, y, .5), .5, .3, 20) for x in (3.3, -.9, -2.1) for y in (.95, -.95)]; b.done()
    parent_all(c, r); r.location = loc; r.rotation_mode = 'XYZ'; r.rotation_euler = (0, 0, rot); return c
def jeep(name, C, m, body, loc, rot):
    c = coll(name, C); r = empty(name + "_root", c); b = Batch(name + "_b", body, c, False); b.box((0, 0, .75), (3.3, 1.5, .5)); b.box((1.1, 0, 1.05), (1.1, 1.3, .2)); b.box((-.5, 0, 1.1), (1.6, 1.45, .25)); [b.box((x, y, .85), (.9, .3, .12)) for x in (1.05, -1.05) for y in (.78, -.78)]; b.done()
    b = Batch(name + "_t", m.blk, c); [b.wheel((x, y, .38), .38, .22, 18) for x in (1.05, -1.05) for y in (.72, -.72)]; b.box((-.3, .3, 1.35), (.4, .45, .5)); b.box((-.3, -.3, 1.35), (.4, .45, .5)); b.done()
    b = Batch(name + "_f", m.steel, c); b.path([(.45, .65, 1.1), (.35, .65, 1.75), (.35, -.65, 1.75), (.45, -.65, 1.1)], .03); b.done(); parent_all(c, r); r.location = loc; r.rotation_mode = 'XYZ'; r.rotation_euler = (0, 0, rot); return c

def palm_mesh(name, C, seed, lod=1.):
    r = random.Random(seed); H = r.uniform(9, 13); lean = r.uniform(.5, 2.0); c = coll(name, C); n = 9; V = []; F = []; pts = [(lean * (i / n) ** 2, .2 * math.sin(i * .5), H * i / n) for i in range(n + 1)]
    for i, p in enumerate(pts):
        rad = .20 - .09 * i / n + (.10 if i == 0 else 0)
        for j in range(7): t = 2 * math.pi * j / 7; V.append((p[0] + rad * math.cos(t), p[1] + rad * math.sin(t), p[2]))
    F = [(i * 7 + j, i * 7 + (j + 1) % 7, (i + 1) * 7 + (j + 1) % 7, (i + 1) * 7 + j) for i in range(n) for j in range(7)]
    k = bpy.data.materials.get("palm_bark"); k = k or plain("palm_bark", (.21, .165, .12), .9, scale=6.); t = mesh(name + "_t", V, F, k, c)
    V = []; F = []; top = Vector(pts[-1]); m = 26 if lod >= 1 else 14; seg = 12 if lod >= 1 else 7
    for f in range(m):
        az = 2 * math.pi * f * .382 + r.uniform(-.1, .1); el = 1.15 - 1.75 * (f / m) + r.uniform(-.08, .08); L = r.uniform(3.7, 4.7); d = Vector((math.cos(az), math.sin(az), 0)); s = Vector((-d.y, d.x, 0)); p = top.copy(); a = el; spine = [p.copy()]; dirs = []
        for i in range(seg): v = d * math.cos(a) + Vector((0, 0, math.sin(a))); dirs.append(v); p = p + v * L / seg; spine.append(p.copy()); a -= (1.9 + r.uniform(0, .5)) / seg * (.5 + i / seg)
        sub = 3 if lod >= 1 else 2
        for i in range(seg):
            for u in range(sub):
                q = spine[i].lerp(spine[i + 1], u / sub); fr = (i + u / sub) / seg
                if fr < .1: continue
                ll = .95 * math.sin(math.pi * min(1, .18 + fr * .82)) ** .7 + .12; w = (.055 if lod >= 1 else .13)
                for sd in (1, -1):
                    tip = q + s * sd * ll * .88 + dirs[i] * ll * .42 - Vector((0, 0, ll * (.32 + .25 * r.random()))); k0 = len(V); V += [q - dirs[i] * w, q + dirs[i] * w, tip]; F.append((k0, k0 + 1, k0 + 2))
    lm = bpy.data.materials.get("palm_leaf")
    if not lm:
        q = M("palm_leaf", (.075, .125, .025), .45, Transmission_Weight=0.); oi = q.node("ObjectInfo"); q.base(q.mix(oi.outputs["Random"], (.055, .105, .02, 1), (.13, .15, .035, 1))); lm = q.m
    mesh(name + "_l", V, F, lm, c, smooth=False)
    nb = Batch(name + "_n", plain("coco" + name, (.22, .17, .04), .6), c); [nb.ball(top + Vector((.28 * math.cos(i * 1.1), .28 * math.sin(i * 1.1), -.25 - .1 * (i % 2))), .14, 7, 5) for i in range(6)]; nb.done()
    return c

def broadleaf(name, C, seed, H, R, leaves=13000):
    """Mango/banyan-like tree: lobed crown of leaf cards on a branching trunk."""
    g = np.random.default_rng(seed); c = coll(name, C); bk = bpy.data.materials.get("bark") or plain("bark", (.12, .085, .06), .95, scale=3.); b = Batch(name + "_t", bk, c)
    th = H * .30; b.tube((0, 0, 0), (0, 0, th), .42, .30, n=9); lob = []
    for i in range(11):
        az = i * 2.4 + g.uniform(-.3, .3); rr = R * g.uniform(.35, .72) * (0 if i == 0 else 1); z = H * g.uniform(.50, .78) if i else H * .84; q = g.uniform(.30, .44) * R; p = (rr * math.cos(az), rr * math.sin(az), z); lob.append((*p, q)); b.tube((0, 0, th * g.uniform(.75, 1)), (p[0] * .8, p[1] * .8, z - q * .3), .17, .05, n=6)
    b.done(); L = np.array(lob); w = L[:, 3] ** 2; k = g.choice(len(L), leaves, p=w / w.sum()); d = g.standard_normal((leaves, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d[:, 2] = np.where(d[:, 2] < -.35, -d[:, 2], d[:, 2])
    bump = 1 + .16 * np.sin(d[:, 0] * 7 + k) * np.sin(d[:, 1] * 6 + 2 * k) + .10 * np.sin(d[:, 2] * 13 + k); pos = L[k, :3] + d * (L[k, 3] * bump * g.uniform(.72, 1.05, leaves) ** .6)[:, None] * [1, 1, .8]
    nrm = d + g.standard_normal((leaves, 3)) * .55; nrm /= np.linalg.norm(nrm, axis=1)[:, None]; t = np.cross(nrm, g.standard_normal((leaves, 3))); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(nrm, t); s = g.uniform(.16, .34, leaves)[:, None]
    V = np.stack([pos - t * s, pos - u * s * .5, pos + t * s, pos + u * s * .5], 1).reshape(-1, 3); F = np.arange(leaves * 4).reshape(-1, 4)
    m = bpy.data.materials.get("leaf_mat")
    if not m:
        q = M("leaf_mat", rough=.5); geo = q.node("NewGeometry"); oi = q.node("ObjectInfo"); n = q.ramp(geo.outputs["Random Per Island"], [(0, (.020, .045, .010)), (.55, (.045, .085, .018)), (1, (.10, .135, .03))]); q.base(q.mix(oi.outputs["Random"], q.mix(1., n, (.75, .85, .8, 1), 'MULTIPLY'), q.mix(1., n, (1.35, 1.15, .9, 1), 'MULTIPLY'))); q.set("Specular IOR Level", .3); m = q.m
    mesh(name + "_l", V, F, m, c, smooth=False); return c

def instance(name, pts, scale, rotz, src, C, pick=None):
    """Point cloud -> geometry-nodes instances of a collection's children (or whole collection)."""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in pts], [], []); n = len(pts)
    a = me.attributes.new("scl", 'FLOAT', 'POINT'); a.data.foreach_set("value", np.broadcast_to(np.asarray(scale, np.float32), (n,)).copy()); a = me.attributes.new("rot", 'FLOAT', 'POINT'); a.data.foreach_set("value", np.asarray(rotz, np.float32)); a = me.attributes.new("pick", 'INT', 'POINT'); a.data.foreach_set("value", np.asarray(pick if pick is not None else np.zeros(n), np.int32))
    o = bpy.data.objects.new(name, me); C.objects.link(o); g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = g.nodes; L = g.links; i = N.new("NodeGroupInput"); u = N.new("NodeGroupOutput"); ins = N.new("GeometryNodeInstanceOnPoints"); ci = N.new("GeometryNodeCollectionInfo"); ci.inputs[0].default_value = src; ci.inputs[1].default_value = True; ci.inputs[2].default_value = True
    def at(nm, ty):
        q = N.new("GeometryNodeInputNamedAttribute"); q.data_type = ty; q.inputs[0].default_value = nm; return [s for s in q.outputs if s.enabled][0]
    cb = N.new("ShaderNodeCombineXYZ"); L.new(at("rot", 'FLOAT'), cb.inputs[2]); e2r = N.new("FunctionNodeEulerToRotation"); L.new(cb.outputs[0], e2r.inputs[0])
    L.new(i.outputs[0], ins.inputs["Points"]); L.new(ci.outputs[0], ins.inputs["Instance"]); ins.inputs["Pick Instance"].default_value = True; L.new(at("pick", 'INT'), ins.inputs["Instance Index"]); L.new(e2r.outputs[0], ins.inputs["Rotation"]); L.new(at("scl", 'FLOAT'), ins.inputs["Scale"]); L.new(ins.outputs[0], u.inputs[0])
    md = o.modifiers.new("inst", 'NODES'); md.node_group = g; return o

def library():
    l = bpy.data.collections.new("LIB"); bpy.context.scene.collection.children.link(l); bpy.context.view_layer.layer_collection.children["LIB"].exclude = True; return l

def ph_model(name, lib, maxf=None):
    """Append a Poly Haven model; returns the list of its mesh objects."""
    with bpy.data.libraries.load(ROOT + f"/assets/models/{name}/{name}.blend") as (a, b): b.objects = a.objects
    out = []
    for o in b.objects:
        if o and o.type == 'MESH':
            if maxf and len(o.data.polygons) > maxf: d = o.modifiers.new("dec", 'DECIMATE'); d.ratio = maxf / len(o.data.polygons)
            out.append(o)
    return out

def ground_mat():
    k = M("grassfield", rough=.95); k.set("Specular IOR Level", .15); p = k.pos()
    uv = k.node("Mapping", {0: p}); uv.inputs["Location"].default_value = (.5 - 110 / 700, .5 - 40 / 700, 0); uv.inputs["Scale"].default_value = (1 / 700, 1 / 700, 1)
    mp = k.tex(GEN + "airfield_map.png", True, uv.outputs[0], ext='EXTEND'); s = k.node("SeparateColor", {0: mp.outputs[0]})
    def lay(t, sc): return k.tex(TEX + t + "_diff.jpg", vec=k.scale(p, 1 / sc)).outputs[0]
    g1 = lay("leafy_grass", 3.1); g2 = lay("aerial_grass_rock", 13.); n = k.noise(.05, 5, p)
    g = k.mix(.35, g1, g2); g = k.mix(1., g, k.mix(s.outputs[1], (.50, .74, .46, 1), (.92, .90, .66, 1)), 'MULTIPLY'); fine = k.noise(2.3, 6, p, .7); g = k.mix(1., g, k.mix(fine, (.55, .55, .55, 1), (1.45, 1.45, 1.45, 1)), 'MULTIPLY')
    so = k.mix(1., lay("red_laterite_soil_stones", 2.6), (1.45, 1.75, 1.35, 1), 'MULTIPLY'); so = k.mix(.35, so, (.30, .16, .075, 1))
    edge = k.math('MULTIPLY', k.math('SUBTRACT', k.math('ADD', s.outputs[0], k.math('MULTIPLY', k.math('SUBTRACT', fine, .5), .8)), .30), 2.4, clamp=True)
    k.base(k.mix(edge, g, so)); k.bump(k.math('ADD', k.math('MULTIPLY', fine, .5), k.noise(14, 4, p, .7)), .5, .06); return k.haze(9000).m

def apron_mat():
    k = M("apron", rough=.85); p = k.pos(); t = k.tex(TEX + "concrete_floor_worn_001_diff.jpg", vec=k.scale(p, 1 / 5.)).outputs[0]; s = k.node("SeparateXYZ", {0: p}); n = k.noise(.12, 6, p, .6)
    def joint(a, w): return k.math('LESS_THAN', k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', a, w)), .5)), .045 / w * 2)
    j = k.math('MAXIMUM', joint(s.outputs[0], 6.), joint(s.outputs[1], 6.)); c = k.mix(1., t, k.mix(n, (1.5, 1.42, 1.28, 1), (2.5, 2.4, 2.2, 1)), 'MULTIPLY'); st = k.math('GREATER_THAN', k.noise(.35, 5, p, .65), .63)
    c = k.mix(k.math('MULTIPLY', st, .45), c, (.10, .095, .09, 1)); c = k.mix(k.math('MULTIPLY', j, .75), c, (.07, .06, .05, 1)); k.base(c); k.bump(k.noise(6, 5, p), .2, .02); return k.haze(9000).m
def asph_mat():
    k = M("asphalt", rough=.9); p = k.pos(); t = k.tex(TEX + "asphalt_02_diff.jpg", vec=k.scale(p, 1 / 4.)).outputs[0]; k.base(k.mix(1., t, k.mix(k.noise(.2, 5, p), (.45, .43, .42, 1), (.95, .92, .9, 1)), 'MULTIPLY')); return k.haze(9000).m

def build(near=True):
    C = coll("AIRFIELD"); m = mats(); lib = library()
    g = ground_mat(); n = 60; xs = np.linspace(-330, 510, n); ys = np.linspace(-300, 360, n)      # flat plateau skin just above the terrain
    mesh("field", [(x, y, 0) for y in ys for x in xs], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], g, C)
    ap = apron_mat(); q = lambda nm, x0, y0, x1, y1, z, mt: mesh(nm, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mt, C)
    q("apron1", -75, 78, 178, 109, .04, ap); q("apron2", 172, 67.5, 262, 109, .045, ap); q("apron3", 262, 44, 276, 96, .04, ap)
    a = asph_mat(); q("taxi", -330, 66.5, 171.5, 73.5, .035, a); wl = plain("line", (.62, .42, .06), .8); b = Batch("taxi_l", wl, C, False); [b.box((-300 + i * 6, 70, .05), (3.4, .16, .01)) for i in range(78)]; b.done()
    # hangar line on the north side
    hangar("H0", (-46, 109, 0), 40, 26, 8.2, 3.6, m.cream, m.roof, m.green2, C, m, door=.36); hangar("H1", (-3, 110, 0), 30, 24, 7.6, 3.2, m.grey, m.roof, m.green2, C, m, door=.44); hangar("H2", (32, 108, 0), 30, 26, 8.6, 3.6, m.cream, m.rroof, m.red, C, m, door=.5)
    hangar("H3", (64, 112, 0), 25, 22, 7., 2.8, m.green, m.roof, m.white, C, m, door=.3); hangar("H4", (96, 113, 0), 32, 24, 7.8, 3.2, m.blue, m.rroof, m.red, C, m, door=.42); hangar("H5", (131, 111, 0), 28, 24, 7.6, 3.0, m.cream, m.roof, m.green2, C, m, door=.4); hangar("H6", (164, 112, 0), 30, 24, 7.4, 3., m.grey, m.troof, m.dk, C, m, door=.36)
    board("sg0", "main", (32, 107.6, 9.9), 11.5, 2.25, C); board("sg1", "maint", (96, 112.6, 8.9), 10, 1.95, C); board("sg2", "main", (-46, 108.6, 9.4), 11, 2.15, C); board("sg3", "store", (64, 111.6, 7.9), 4.2, 1.9, C)
    hut("hut1", (-30, 88, 0), 13, 6, 3.1, m.white, m.roof, C, m, sign="ops"); hut("hut2", (84, 91, 0), 11, 6, 3.0, m.white, m.troof, C, m, sign="fuel"); hut("hut3", (112, 92, 0), 15, 6, 2.9, m.cream, m.rroof, C, m, sign="store"); hut("hut4", (148, 95, 0), 9, 5, 2.8, m.white, m.rroof, C, m)
    tower(C, m); hut("shed", (232, 71, 0), 17, 7.5, 3.6, m.white, m.roof, C, m); hut("shed2", (243, 88, 0), 12, 7, 3.2, m.cream, m.rroof, C, m)
    hangar("HE1", (279, 76, 0), 44, 30, 8.4, 3.8, m.cream, m.roof, m.green2, C, m, rot=-math.pi / 2, door=.26, lit=True); hangar("HE2", (283, 26, 0), 40, 30, 8.2, 3.6, m.cream, m.roof, m.green2, C, m, rot=-math.pi / 2, door=.3); hangar("HE3", (274, 124, 0), 38, 30, 8.4, 3.6, m.grey, m.rroof, m.red, C, m, rot=-math.pi / 2, door=.3)
    b = Batch("fence", m.white, C, False)     # rail fence between apron and grass
    for i in range(34): b.box((176 + i * 2.5, 66.9, .5), (.12, .12, 1.0))
    for z in (.45, .85): b.box((217, 66.9, z), (83, .07, .13))
    b.done()
    truck("TR1", C, m, m.red, (70, 86, 0), 2.7); truck("TR2", C, m, m.yel, (100, 84, 0), .3, False); truck("TR3", C, m, m.saf, (18, 86, 0), .2); truck("TR4", C, m, m.red, (179, 90, 0), -2.2); jeep("JP1", C, m, m.green2, (52, 82, 0), .8); jeep("JP2", C, m, m.saf, (187, 85, 0), 2.4); jeep("JP3", C, m, m.green2, (-12, 84, 0), .3)
    b = Batch("drums", m.red, C, True, 30); b1 = Batch("drums2", m.green2, C, True, 30); r = random.Random(3)
    for (x, y) in ((44, 104), (22, 104), (78, 93), (90, 97), (120, 104), (225, 80), (-16, 100)):
        for i in range(6): (b if r.random() < .5 else b1).tube((x + r.uniform(-1.6, 1.6), y + r.uniform(-1, 1), 0), (x + r.uniform(-.02, .02) + 0, y, 0.001), .0001, n=3) if False else (lambda px, py: (b if r.random() < .5 else b1).tube((px, py, 0), (px, py, .9), .3, n=14))(x + (i % 3) * .68, y + (i // 3) * .68)
    b.done(); b1.done()
    b = Batch("ladders", m.yel, C, False)
    for (x, y) in ((38, 98), (105, 104), (8, 101)):
        for s in (0, .6): b.tube((x + s, y, 0), (x + s, y + 1.2, 3.2), .05, n=5); b.tube((x + s, y + 2.4, 0), (x + s, y + 1.2, 3.2), .05, n=5)
        for i in range(8): b.box((x + .3, y + 1.2 * i / 8, 3.2 * i / 8), (.6, .2, .05))
        b.box((x + .3, y + 1.2, 3.22), (.9, .9, .08))
    b.done(); b = Batch("markers", m.white, C, False)
    for i in range(30): x = -80 + i * 9; b.add([(x - .5, 62.6, 0), (x + .5, 62.6, 0), (x + .5, 63.4, 0), (x - .5, 63.4, 0), (x, 63, .38)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]) if abs(x - 205) > 60 or True else 0
    b.done()
    # windsock
    wx, wy = 17.5, 63.8; b = Batch("sockpole", m.white, C); b.tube((wx, wy, 0), (wx, wy, 7.4), .09, .06); b.done(); b = Batch("sockred", m.saf, C); b.tube((wx, wy, 1.4), (wx, wy, 2.8), .095); b.tube((wx, wy, 4.2), (wx, wy, 5.6), .085); b.done()
    ws = [Batch("sock_a", m.saf, C), Batch("sock_b", m.white, C)]
    for i in range(6): x0 = i * .5; f = lambda x: (wx - x * .93, wy + x * .15, 7.2 - .05 * x - .07 * x * x); ws[i % 2].tube(f(x0), f(x0 + .5), .42 - .04 * i, .42 - .04 * (i + 1), n=16, cap=False)
    [w.done() for w in ws]
    # vegetation: jacaranda-type broadleaf, island tree, palms, shrubs
    tl = coll("TREES", lib); sl = coll("SHRUBS", lib)
    for i in range(4): broadleaf(f"mango{i}", tl, 40 + i, [15, 13, 17, 11][i], [6.5, 7.5, 6.0, 5.5][i])
    r = np.random.default_rng(4); pts = []
    for i in range(300):
        z = r.random()
        if z < .55: x = r.uniform(-120, 260); y = 142 + 50 * r.random() ** 1.5
        else: x = 322 + 70 * r.random() ** 1.5; y = r.uniform(-90, 210)
        pts.append((x, y, 0))
    for p in ((-22, 106), (49, 139), (80, 142), (148, 140), (118, 141), (215, 118), (247, 106), (-70, 128), (-84, 104)): pts.append((*p, 0))
    pk = r.integers(0, 4, len(pts)); instance("airtrees", pts, r.uniform(.75, 1.2, len(pts)), r.uniform(0, 6.28, len(pts)), tl, C, pk)
    pl = coll("PALMS", lib); [palm_mesh(f"palm{i}", pl, i) for i in range(4)]; pp = []
    for i in range(110):
        z = r.random(); pp.append((r.uniform(-120, 265), r.uniform(136, 175), 0) if z < .6 else (r.uniform(315, 345), r.uniform(-80, 190), 0))
    pp += [(47.5, 100, 0), (50, 103, 0), (79, 104, 0), (115, 104, 0), (149, 102, 0), (222, 82, 0), (252, 84, 0), (-24, 98, 0), (13.5, 104, 0), (256, 108, 0)]
    instance("airpalms", pp, r.uniform(.85, 1.3, len(pp)), r.uniform(0, 6.28, len(pp)), pl, C, r.integers(0, 4, len(pp)))
    for o in ph_model("shrub_03", lib) + ph_model("shrub_02", lib):
        sl.objects.link(o); o.location = (0, 0, 0)
    ns = len(sl.objects); sp = [(r.uniform(-110, 260), r.uniform(134, 142), 0) for _ in range(170)] + [(r.uniform(312, 322), r.uniform(-80, 180), 0) for _ in range(120)]; instance("shrubs", sp, r.uniform(1.2, 2.6, len(sp)), r.uniform(0, 6.28, len(sp)), sl, C, r.integers(0, ns, len(sp)))
    if near: grass(C, lib)
    return C, m

def grass(C, lib):
    gl = coll("TUFTS", lib); r = random.Random(7); k = M("blade", (.11, .14, .03), .7); oi = k.node("ObjectInfo"); k.base(k.ramp(oi.outputs["Random"], [(0, (.060, .095, .022)), (.45, (.115, .140, .045)), (.8, (.23, .20, .095)), (1, (.30, .24, .13))])); k.set("Specular IOR Level", .2)
    for q in range(4):
        V = []; F = []
        for i in range(34):
            a = r.uniform(0, 6.28); d = r.uniform(0, .22) ** 1; x, y = d * math.cos(a), d * math.sin(a); h = r.uniform(.05, .13); l = r.uniform(.01, .07); b = r.uniform(0, 6.28); w = r.uniform(.003, .006); n0 = len(V); dx, dy = math.cos(b), math.sin(b)
            V += [(x - dy * w, y + dx * w, 0), (x + dy * w, y - dx * w, 0), (x + dx * l * .4 + dy * w * .7, y + dy * l * .4 - dx * w * .7, h * .6), (x + dx * l * .4 - dy * w * .7, y + dy * l * .4 + dx * w * .7, h * .6), (x + dx * l, y + dy * l, h)]; F += [(n0, n0 + 1, n0 + 2, n0 + 3), (n0 + 3, n0 + 2, n0 + 4)]
        mesh(f"tuft{q}", V, F, k.m, gl, smooth=False)
    g = np.random.default_rng(9); n = 150000; x = g.uniform(-14, 46, n); y = g.uniform(-22, 58, n)
    mp = np.asarray(bpy_img(GEN + "airfield_map.png")); ix = ((x - 110 + 350) / .25).astype(int); iy = 2799 - ((y - 40 + 350) / .25).astype(int); keep = g.random(n) > mp[iy, ix, 0] * 1.5; near = np.exp(-np.clip(np.hypot(x - 6, y + 2) - 14, 0, None) / 18) > g.random(n); keep &= near; x, y = x[keep], y[keep]; n = len(x); print("tufts", n)
    instance("grass", np.c_[x, y, np.zeros(n)], g.uniform(.45, .95, n), g.uniform(0, 6.28, n), gl, C, g.integers(0, 4, n))
def bpy_img(p):
    i = bpy.data.images.load(p, check_existing=False); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)[::-1]

def view(t):
    from choreo import camera, FOV
    p, R = camera(t); c = bpy.data.objects.get("cam") or look_cam((0, 0, 0), (1, 0, 0), FOV); M4 = Matrix([list(map(float, r_)) for r_ in R]).to_4x4(); M4.translation = Vector(p); c.rotation_mode = 'QUATERNION'; c.location, c.rotation_quaternion = M4.translation, M4.to_quaternion(); return c
if __name__ == "__main__":
    import sys, time
    reset(); build(); setup_render(450, 800, 12); sky(math.radians(0), 1., 46, 215)
    for i, t in enumerate((0., 1., 3.5, 7.6)): view(t); t0 = time.time(); still(f"{sys.argv[-1]}/f{i}.png"); print(t, time.time() - t0)
