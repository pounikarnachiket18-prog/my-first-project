"""The time machine of the reported story: an imagined heavy laboratory gateway (nobody described its real look).
Steel housing with copper windings, two gimbal rings, an energy field in the middle, cables, pipes and control racks.
m = Machine(coll, y); m.set(t, power, tilt): power 0..1.5"""
import bpy, math, random
from mathutils import Matrix, Vector
import town as T

Z0 = 1.50                                                                  # centre height; the lowest part sits in a floor slot
RY = lambda a: Matrix.Rotation(a, 4, 'Y')


def metal(name, col, rough, wear=(.55, .53, .50), sc=3., amt=.5, m=.9, stain=.6):
    t = T.NT(name); t.pos = t.n('ShaderNodeTexCoord').outputs['Object']; t.b.inputs['Metallic'].default_value = m
    g = t.noise(sc, 9, .52, .74, rough=.7); s = t.noise(26, 5, .56, .70, st=(1, 1, 5)); d = t.noise(1.3, 7, .35, .75); c = t.mix(t.ma('MULTIPLY', t.ma('MAXIMUM', t.ma('MULTIPLY', g, s), t.ma('MULTIPLY', g, .25)), amt), col, wear); c = t.mix(t.ma('MULTIPLY', d, stain), c, tuple(x * .28 for x in col))
    t.bump(t.noise(34, 6, .3, .7), .16, .004); return t.done(c, t.ma('ADD', t.ma('MULTIPLY', d, .28), rough), .5)


def glow(name, col, k):
    m = bpy.data.materials.new(name); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.01, .01, .01, 1); q.inputs['Emission Color'].default_value = (*col, 1); q.inputs['Emission Strength'].default_value = k; return m, q.inputs['Emission Strength']


def ring(b, m, prof, n=96, a0=0., a1=2 * math.pi):
    """Closed (radius, y) profile swept about the y axis."""
    p = [[(r * math.sin(a0 + (a1 - a0) * i / n), y, r * math.cos(a0 + (a1 - a0) * i / n)) for r, y in prof] for i in range(n + 1)]; k = len(prof)
    for i in range(n):
        for j in range(k): q = (j + 1) % k; b.quad(m, p[i][j], p[i][q], p[i + 1][q], p[i + 1][j])
    if a1 - a0 < 6.28: b.quad(m, *p[0][::-1]); b.quad(m, *p[-1])


def rect(r0, r1, y0, y1, c=.02): return [(r0 + c, y0), (r1 - c, y0), (r1, y0 + c), (r1, y1 - c), (r1 - c, y1), (r0 + c, y1), (r0, y1 - c), (r0, y0 + c)]


def field(name):
    """Turbulent energy: filaments streaming out of a white core, thin at the rim so the room shows through."""
    t = T.NT(name); t.pos = t.n('ShaderNodeTexCoord').outputs['Object']; x, _, z = [t.z()[i] for i in range(3)]; r = t.ma('SQRT', t.ma('ADD', t.ma('MULTIPLY', x, x), t.ma('MULTIPLY', z, z))); a = t.ma('ARCTAN2', x, z); tm = t.n('ShaderNodeValue'); k = t.n('ShaderNodeValue'); tw = t.ma('ADD', a, t.ma('ADD', t.ma('MULTIPLY', r, 1.6), t.ma('MULTIPLY', tm.outputs[0], .9)))
    v = t.n('ShaderNodeCombineXYZ'); t.ln(t.ma('MULTIPLY', t.ma('SINE', tw), 2.6), v.inputs[0]); t.ln(t.ma('MULTIPLY', t.ma('COSINE', tw), 2.6), v.inputs[1]); t.ln(t.ma('SUBTRACT', t.ma('MULTIPLY', r, 1.5), t.ma('MULTIPLY', tm.outputs[0], 1.5)), v.inputs[2])
    f = t.ma('POWER', t.noise(1.5, 9, .40, .78, vec=v.outputs[0], rough=.66), 2.2); f2 = t.ma('POWER', t.noise(4.2, 7, .46, .74, vec=v.outputs[0], rough=.6), 2.6); fall = t.ma('MAXIMUM', t.ma('SUBTRACT', 1., t.ma('POWER', t.ma('DIVIDE', r, 1.24), 3.)), 0.); core = t.ma('EXPONENT', t.ma('MULTIPLY', t.ma('MULTIPLY', r, r), -9.))
    e = t.ma('ADD', t.ma('MULTIPLY', t.ma('ADD', t.ma('MULTIPLY', f, 3.2), t.ma('MULTIPLY', f2, 5.)), fall), t.ma('MULTIPLY', core, 9.)); e = t.ma('MULTIPLY', e, k.outputs[0]); q = t.b
    q.inputs['Base Color'].default_value = (0, 0, 0, 1); q.inputs['Specular IOR Level'].default_value = 0; t.ln(t.mix(t.ma('MINIMUM', t.ma('MULTIPLY', e, .28), 1.), (.10, .38, 1.), (.88, .96, 1.)), q.inputs['Emission Color']); t.ln(e, q.inputs['Emission Strength']); t.ln(t.ma('MINIMUM', t.ma('MULTIPLY', e, 1.4), 1.), q.inputs['Alpha']); return t.m, tm.outputs[0], k.outputs[0]


class Machine:
    def __init__(s, c, y=3.2, hall=True, seed=5):
        rnd = random.Random(seed); s.y = y; C = Matrix.Translation((0, y, Z0)); steel = metal('m_steel', (.115, .122, .13), .30); dark = metal('m_dark', (.035, .038, .042), .42, amt=.35); bright = metal('m_bright', (.42, .42, .41), .22, amt=.2, stain=.7); cop = metal('m_cop', (.50, .20, .085), .28, (.80, .42, .22), amt=.4, stain=.75); brass = metal('m_brass', (.50, .33, .11), .26, stain=.6); rub = T.flat((.018, .018, .02), .55); warn, s.warn = glow('m_warn', (1, .20, .03), 5); lit, s.lit = glow('m_lit', (.35, .72, 1), 4)
        b = T.Batch(c, 'mh'); b.T = C; b_ = b
        # housing: two flange rings, a recessed drum between them, 24 bolted cover plates
        ring(b, dark, rect(1.66, 2.16, -.24, .24, .03)); ring(b, steel, rect(1.60, 1.76, -.33, -.20)); ring(b, steel, rect(1.60, 1.76, .20, .33)); ring(b, steel, rect(2.08, 2.26, -.31, -.20)); ring(b, steel, rect(2.08, 2.26, .20, .31)); ring(b, lit, rect(1.625, 1.637, -.336, -.325, .002)); ring(b, bright, rect(1.575, 1.61, -.06, .06, .01))
        for i in range(24):
            a = (i + .5) * math.pi / 12; b.T = C @ RY(a)
            if i % 2: b.box(steel, -.15, .15, -.30, -.22, 1.79, 2.05); b.box(dark, -.10, .10, -.315, -.30, 1.84, 2.0); [b.tube(bright, (x, -.30, z), (x, -.318, z), .013, n=6) for x in (-.128, .128) for z in (1.815, 2.025)]; [b.box(rub, -.085, .085, -.322, -.315, z, z + .012) for z in (1.86, 1.89, 1.92, 1.95)]
            else:                                                                 # copper winding on a radial core
                for j in range(9): x = -.155 + j * .0345; b.box(cop, x, x + .030, -.345, -.18, 1.80, 2.04)
                b.box(dark, -.175, -.16, -.36, -.16, 1.785, 2.055); b.box(dark, .158, .173, -.36, -.16, 1.785, 2.055); b.tube(brass, (0, -.34, 2.05), (0, -.30, 2.20), .018, n=10)
            b.box(steel, -.035, .035, -.36, .36, 2.24, 2.36); b.tube(bright, (0, -.36, 2.30), (0, -.385, 2.30), .026, n=6)
        for i in range(72): a = i * math.pi / 36; b.T = C @ RY(a); b.tube(bright, (0, -.33, 1.725), (0, -.347, 1.725), .012, n=6); b.tube(bright, (0, -.31, 2.215), (0, -.326, 2.215), .013, n=6)
        for i in range(8): a = (i + .5) * math.pi / 4; b.T = C @ RY(a); b.box(steel, -.06, .06, -.30, .30, 1.44, 1.62); b.tube(bright, (0, -.22, 1.40), (0, -.22, 1.62), .028, n=12); b.box(warn, -.02, .02, -.352, -.335, 1.66, 1.68)
        # cradle, pistons, floor slot
        b.T = Matrix.Translation((0, y, 0))
        for g in (-1, 1):
            b.box(steel, min(g * 2.02, g * 2.75), max(g * 2.02, g * 2.75), -.46, .46, 0, .55); b.box(dark, min(g * 2.18, g * 2.62), max(g * 2.18, g * 2.62), -.34, .34, .55, 1.75); b.box(steel, min(g * 2.12, g * 2.68), max(g * 2.12, g * 2.68), -.40, .40, 1.75, 1.88)
            for yy in (-.40, .40): b.tube(steel, (g * 2.95, yy, .05), (g * 2.62, yy, 1.1), .075, n=16); b.tube(bright, (g * 2.62, yy, 1.1), (g * 2.36, yy, 1.95), .042, n=16); b.tube(brass, (g * 2.64, yy, 1.04), (g * 2.60, yy, 1.16), .088, n=16)
            for i in range(5): b.box(rub, min(g * 2.24, g * 2.56), max(g * 2.24, g * 2.56), -.352, -.34, .72 + i * .09, .76 + i * .09)
            b.tube(brass, (g * 2.40, -.345, 1.50), (g * 2.40, -.375, 1.50), .10, n=24); b.tube(T.flat((.70, .68, .60), .4), (g * 2.40, -.375, 1.50), (g * 2.40, -.378, 1.50), .085, n=24); b.box(rub, g * 2.40 - .004, g * 2.40 + .004, -.382, -.378, 1.50, 1.57)
        b.flush()
        # moving rings
        s.R = []
        for j, (r, w, d, mt) in enumerate(((1.44, .10, .075, steel), (1.27, .075, .055, bright))):
            e = bpy.data.objects.new(f'gim{j}', None); e.location = (0, y, Z0); c.objects.link(e); q = T.Batch(c, f'g{j}'); ring(q, mt, rect(r - w / 2, r + w / 2, -d, d, .012)); ring(q, lit, rect(r - .008, r + .008, -d - .004, -d + .002, .001))
            for i in range(36): q.T = RY(i * math.pi / 18); q.box(dark, -.006, .006, -d - .006, -d, r - w * .42, r - w * (.05 if i % 3 else -.25))
            for i in range(4 + j * 2): q.T = RY(i * 2 * math.pi / (4 + j * 2)); q.box(dark, -.09, .09, -d - .035, d + .035, r - w * .8, r + w * .8); q.box(cop, -.055, .055, -d - .05, d + .05, r - w * .5, r + w * .5); [q.tube(brass, (x, -d - .035, r), (x, -d - .055, r), .012, n=8) for x in (-.075, .075)]
            for o in q.flush(): o.parent = e
            s.R.append(e)
        fm, s.ft, s.fk = field('field'); q = T.Batch(c, 'fd'); n = 64; q.quad(fm, *[(1.24 * math.sin(2 * math.pi * i / n), 0, 1.24 * math.cos(2 * math.pi * i / n)) for i in range(n)]); s.f = q.flush()[0]; s.f.location = (0, y + .02, Z0); s.f.visible_shadow = False
        s.L = []
        for yy, k in ((y - .25, 1.), (y + .5, .5)): l = bpy.data.lights.new('core', 'POINT'); l.color = (.55, .78, 1); l.shadow_soft_size = .28; o = bpy.data.objects.new('core', l); o.location = (0, yy, Z0); c.objects.link(o); s.L.append((l, k))
        # sagging cables and pipes
        for g in (-1, 1):
            for i in range(6):
                p0 = Vector((g * (1.5 + .16 * i), y + .28, Z0 + math.sqrt(max(.1, 2.2 ** 2 - (1.5 + .16 * i) ** 2)))); p1 = Vector((g * (2.9 + .55 * rnd.random() + .2 * i), y + rnd.uniform(.2, 1.4), 4.9)); s.cable(c, p0, p1, -.5 - .3 * rnd.random(), .028 + .016 * rnd.random(), rub)
            for i in range(4): s.cable(c, Vector((g * 2.75, y - .2 + i * .13, .30)), Vector((g * (4.4 + .3 * i), y - 1.6 - .5 * i, .03)), -.22, .03, rub if i % 2 else cop)
        if hall: s.hall(c, y, rnd, steel, dark, bright, cop, brass, rub, warn, lit)
        for loc, tg, e, col, sz in (((3.3, y - 2.6, 3.9), (1.7, y, 2.2), 210, (1, .72, .45), .5), ((-3.3, y - 2.6, 4.1), (-1.6, y, 2.2), 170, (.62, .80, 1), .5), ((0, y - 1.6, 5.2), (0, y, 3.5), 60, (.8, .88, 1), .9)):      # work lamps on the housing
            l = bpy.data.lights.new('wk', 'AREA'); l.shape = 'SQUARE'; l.size = sz; l.energy = e; l.color = col; l.spread = 1.5; o = bpy.data.objects.new('wk', l); o.location = loc; o.rotation_euler = (Vector(loc) - Vector(tg)).to_track_quat('Z', 'Y').to_euler(); c.objects.link(o)
        s.set(0, .5, 0)

    def cable(s, c, a, b, sag, r, m):
        cu = bpy.data.curves.new('cb', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; sp = cu.splines.new('POLY'); n = 14; sp.points.add(n)
        for i in range(n + 1): u = i / n; p = a.lerp(b, u); p.z = max(r, p.z + sag * 4 * u * (1 - u)); sp.points[i].co = (*p, 1)
        cu.materials.append(m); o = bpy.data.objects.new('cb', cu); c.objects.link(o)

    def hall(s, c, y, rnd, steel, dark, bright, cop, brass, rub, warn, lit):
        """Concrete vault, wet floor, ribs, pipes, two racks of instruments."""
        t = T.NT('m_conc'); g = t.noise(.8, 9, .3, .72); v = t.noise(2.2, 6, .52, .72, st=(1.6, 1.6, .16)); cc = t.mix(t.ma('MULTIPLY', v, .6), t.mix(g, (.13, .135, .14), (.21, .21, .205)), (.05, .05, .05)); t.bump(t.noise(9, 8, .3, .7), .25, .02); cm = t.done(cc, .8)
        t = T.NT('m_floor'); g = t.noise(.55, 8, .42, .60); t.bump(t.noise(14, 6, .3, .7), .10, .006); fm = t.done(t.mix(g, (.030, .032, .035), (.075, .075, .075)), t.ma('ADD', t.ma('MULTIPLY', g, .42), .07), .5)
        b = T.Batch(c, 'hl'); yb = y + 3.4; b.quad(fm, (-7, -12, 0), (7, -12, 0), (7, yb, 0), (-7, yb, 0)); b.quad(cm, (-7, yb, 0), (7, yb, 0), (7, yb, 7), (-7, yb, 7)); [b.quad(cm, (x, -12, 0), (x, yb, 0), (x, yb, 7), (x, -12, 7)) for x in (-5.2, 5.2)]; b.quad(cm, (-7, -12, 6), (7, -12, 6), (7, yb, 6), (-7, yb, 6))
        for yy in (y + 2.9, y + .9, y - 1.3, y - 3.5): [b.box(cm, min(g * 4.6, g * 5.2), max(g * 4.6, g * 5.2), yy - .22, yy + .22, 0, 6) for g in (-1, 1)]; b.box(dark, -5.2, 5.2, yy - .15, yy + .15, 5.45, 5.95)
        for g in (-1, 1):
            for i, (z, r, m) in enumerate(((3.6, .10, steel), (3.95, .07, cop), (4.2, .12, dark), (.45, .06, brass))): b.tube(m, (g * 4.45, -11, z), (g * 4.45, y + 3.3, z), r, n=14); [b.tube(steel, (g * 4.45, yy, z), (g * 4.45, yy + .08, z), r * 1.35, n=14) for yy in (y - 2.4, y - .1, y + 2)]
            for k in range(3):                                                    # instrument racks
                x0, y0 = g * 3.75, y - .55 - k * .82; b.T = Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(-g * .95, 4, 'Z'); b.box(steel, -.36, .36, -.28, .28, .05, 2.0); b.box(dark, -.32, .32, -.292, -.28, .12, 1.93)
                for r in range(3): b.tube(brass, (-.2 + .2 * r, -.292, 1.70), (-.2 + .2 * r, -.315, 1.70), .068, n=20); b.tube(T.flat((.70, .68, .60), .4), (-.2 + .2 * r, -.315, 1.70), (-.2 + .2 * r, -.318, 1.70), .056, n=20); b.box(rub, -.2 + .2 * r - .003, -.2 + .2 * r + .003, -.321, -.318, 1.70, 1.745, rnd.uniform(-1, 1))
                for q in range(18): b.box(rnd.choice((warn, lit, rub, rub, brass)), -.27 + (q % 6) * .10, -.245 + (q % 6) * .10, -.306, -.292, 1.40 + (q // 6) * .055, 1.42 + (q // 6) * .055)
                b.box(rub, -.24, .24, -.30, -.292, .95, 1.28); [b.box(lit, -.20 + i * .026, -.186 + i * .026, -.303, -.30, 1.0, 1.02 + .2 * rnd.random()) for i in range(16)]; [b.box(steel, -.28, .28, -.305, -.292, z, z + .02) for z in (.25, .33, .41, .49, .57)]
                b.T = Matrix.Identity(4)
        b.flush(); b = T.Batch(c, 'pl'); b.quad(steel, (-2.0, y - 1.05, .012), (2.0, y - 1.05, .012), (2.0, y + 1., .012), (-2.0, y + 1., .012)); [b.box(warn, -1.9 + i * .345, -1.75 + i * .345, y - 1.16, y - 1.13, .0, .012) for i in range(12)]; b.flush()

    def set(s, t, p, tilt=.3):
        """t seconds, p power, tilt how far the inner rings swing out of plane."""
        fl = 1 + .10 * math.sin(t * 37) * math.sin(t * 11.3); a = s.R; a[0].rotation_mode = a[1].rotation_mode = 'XYZ'; a[0].rotation_euler = (tilt * math.sin(t * 1.9), t * (.9 + 1.2 * p), tilt * .7 * math.cos(t * 1.5)); a[1].rotation_euler = (tilt * 1.2 * math.cos(t * 2.3), -t * (1.3 + 1.8 * p), tilt * math.sin(t * 2.7))
        s.ft.default_value = t * (.8 + .5 * p); s.fk.default_value = max(0, p) * 1.0 * fl; s.lit.default_value = .5 + 2.6 * p * fl; s.warn.default_value = 7 * (math.sin(t * 9) > 0) + .6
        for l, k in s.L: l.energy = 330 * k * p * fl
