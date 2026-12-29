"""What makes it an Indian kitchen."""
from fridge import *
import mats
ART = HERE + '/../assets/art/'; _p = {}
def pic(n, em=0., rough=.7):
    if n not in _p: s = Sh('pic_' + n); t = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap', uv_map='uv').outputs[0]}); t.image = image(ART + n + '.png'); _p[n] = s.out(s.bsdf(t.outputs[0], rough, **(dict(emit=t.outputs[0], es=em) if em else {})), haze=False)
    return _p[n]
def card(n, c, w, h, right=(1, 0, 0), up=(0, 0, 1), em=0.):
    c, r, u = np.array(c, float), np.array(right, float) * w / 2, np.array(up, float) * h / 2; o = raw_mesh(n, [c - r - u, c + r - u, c + r + u, c - r + u], [(0, 1, 2, 3)], pic(n, em), False); o.data.uv_layers.new(name='uv').data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); return o
def garland(P, r=.013):
    mb = MB(); [mb.lathe((x, y, z - r), (x, y, z + r), [(0, .002), (r, r), (2 * r, .002)], M['mari' if i % 4 else 'mari2'], 10) for i, (x, y, z) in enumerate(P)]; return mb.obj('garland')
def desi(cal=True):
    s = Sh('flame'); M['flame'] = s.out(s.n('ShaderNodeEmission', {0: (1, .42, .08, 1), 1: 30}).outputs[0], haze=False)
    mats.simple('lpg', (.62, .015, .02), .35, coat=.5); mats.simple('orange', (.85, .20, .02), .3, coat=.5)
    plates()
    # puja shelf between window and fridge
    x, z = -.585, 1.62; box('mandir', (x, -.10, z), (.32, .20, .022), 'wood', .004); [box('mpost', (x + a, -.17, z + .15), (.02, .02, .28), 'wood', .004) for a in (-.14, .14)]; box('mroof', (x, -.10, z + .30), (.36, .22, .022), 'wood', .004); mb = MB(); mb.lathe((x, -.10, z + .31), (x, -.10, z + .46), [(0, .085), (.03, .075), (.08, .035), (.11, .012), (.12, .018), (.135, .010), (.15, .001)], M['brass'], 32)
    mb.lathe((x - .085, -.13, z + .011), (x - .085, -.13, z + .05), [(0, .018), (.006, .010), (.018, .012), (.030, .030), (.034, .028)], M['brass'], 28); mb.lathe((x - .085, -.13, z + .045), (x - .085, -.13, z + .078), [(0, .002), (.008, .007), (.02, .004), (.033, .0005)], M['flame'], 14); mb.lathe((x + .085, -.12, z + .011), (x + .085, -.12, z + .10), [(0, .018), (.02, .034), (.045, .034), (.06, .018), (.068, .026)], M['brass'], 28); mb.lathe((x + .085, -.12, z + .075), (x + .085, -.12, z + .13), [(0, .012), (.02, .024), (.045, .010), (.055, .002)], M['clay'], 20); mb.obj('puja'); card('om', (x, -.035, z + .13), .15, .18, em=.15); garland([(x - .15 + .30 * i / 25, -.185, z + .285 - .06 * math.sin(math.pi * (i / 25 * 2 % 1))) for i in range(26)] + [(x + a, -.187, z + .27 - .024 * k) for a in (-.15, .15) for k in range(5)])
    l = bpy.data.lights.new('diya', 'POINT'); l.energy = 1.6; l.color = (1, .5, .15); l.shadow_soft_size = .012; o = bpy.data.objects.new('diya', l); bpy.context.scene.collection.objects.link(o); o.location = (x - .085, -.14, z + .10)
    # red gas cylinder
    c = (-.68, -.80); mb = MB(); mb.lathe((*c, 0), (*c, .58), [(0, .125), (.03, .13), (.04, .15), (.10, .158), (.40, .158), (.49, .125), (.53, .06), (.55, .03)], M['lpg'], 48); mb.torus((*c, .635), (0, 0, 1), .085, .009, M['lpg']); [mb.cyl((c[0] + .085 * math.cos(t), c[1] + .085 * math.sin(t), .51), (c[0] + .085 * math.cos(t), c[1] + .085 * math.sin(t), .635), .009, M['lpg']) for t in np.arange(3) * math.tau / 3 + .4]; mb.lathe((*c, .55), (*c, .62), [(0, .016), (.03, .016), (.03, .026), (.07, .024)], M['brass'], 20); mb.tube([(*c, .60), (c[0] + .1, c[1] + .05, .62), (c[0] + .20, c[1] + .16, .5), (c[0] + .24, c[1] + .22, .32)], .008, M['orange'], 10); mb.obj('lpg')
    # masala dabba, open, seven spices
    c = (-1.02, -.44, .895); mb = MB(); mb.lathe(c, (c[0], c[1], c[2] + .06), [(0, .125), (.004, .13), (.055, .13), (.058, .126), (.055, .124), (.008, .122), (.006, .002)], M['steel'], 48, caps=False); sp = [('haldi', (.95, .55, .02)), ('mirch', (.65, .03, .01)), ('jeera', (.28, .16, .06)), ('dhania', (.42, .36, .12)), ('rai', (.06, .04, .03)), ('hing', (.75, .62, .40)), ('namak', (.92, .92, .90))]
    for i, (n, k) in enumerate(sp): mats.simple(n, k, .9, bump=(400, .8, .002)); a = i * math.tau / 6; q = (c[0] + (.078 * math.cos(a) if i < 6 else 0), c[1] + (.078 * math.sin(a) if i < 6 else 0), c[2] + .006); mb.lathe(q, (q[0], q[1], q[2] + .05), [(0, .030), (.034, .037), (.036, .035), (.02, .033)], M['steel'], 28, caps=False); mb.lathe((q[0], q[1], q[2] + .02), (q[0], q[1], q[2] + .04), [(0, .034), (.006, .025), (.013, .002)], M[n], 24)
    mb.obj('masala')
    # chakla-belan with rotis
    c = (-1.42, -.42, .895); mb = MB(); mb.lathe(c, (c[0], c[1], c[2] + .035), [(0, .115), (.012, .12), (.032, .12), (.035, .117)], M['wood'], 48); mats.simple('roti', (.80, .62, .38), .8, bump=(30, .4, .004)); mb.lathe((c[0], c[1], c[2] + .035), (c[0], c[1], c[2] + .039), [(0, .088), (.003, .086)], M['roti'], 40); a, b = Vector((c[0] - .17, c[1] - .05, c[2] + .054)), Vector((c[0] + .17, c[1] + .06, c[2] + .054)); d = (b - a); mb.lathe(a, b, [(0, .006), (.05, .009), (.06, .017), (d.length - .06, .017), (d.length - .05, .009), (d.length, .006)], M['wood'], 20); mb.obj('belan')
    # mixer grinder
    c = (1.40, -.26, .895); mb = MB(); mb.lathe(c, (c[0], c[1], c[2] + .17), [(0, .10), (.02, .105), (.10, .095), (.15, .075), (.17, .072)], M['white'], 40); mb.torus((c[0], c[1], c[2] + .055), (0, 0, 1), .1025, .007, M['orange']); mb.cyl((c[0], c[1] - .09, c[2] + .10), (c[0], c[1] - .12, c[2] + .095), .02, M['orange'], 24); mb.lathe((c[0], c[1], c[2] + .17), (c[0], c[1], c[2] + .34), [(0, .055), (.03, .058), (.16, .075), (.17, .074)], M['steel'], 40); mb.lathe((c[0], c[1], c[2] + .335), (c[0], c[1], c[2] + .375), [(0, .077), (.012, .077), (.02, .05), (.04, .02)], M['black'], 32); mb.tube([(c[0] + .07, c[1], c[2] + .31), (c[0] + .12, c[1], c[2] + .30), (c[0] + .12, c[1], c[2] + .22), (c[0] + .066, c[1], c[2] + .20)], .009, M['black'], 10); mb.obj('mixer')
    # ladles on a rail
    mb = MB(); mb.cyl((1.22, -.05, 1.60), (2.0, -.05, 1.60), .006, M['steel'], 12)
    for i in range(6): lx = 1.30 + .13 * i; r = (.034, .042, .038)[i % 3]; mb.tube([(lx, -.05, 1.61), (lx, -.062, 1.60), (lx, -.062, 1.32 - .02 * (i % 2))], .0045, M['steel'], 8); mb.lathe((lx, -.055, 1.30 - .02 * (i % 2)), (lx, -.105, 1.30 - .02 * (i % 2)), [(0, .004), (.012, r * .8), (.03, r)] if i % 3 else [(0, r), (.004, r)], M['steel'], 24, caps=bool(i % 3 == 0))
    mb.obj('ladles')
    if cal: card('calendar', (.66, -.006, 1.62), .24, .36); mb = MB(); mb.cyl((.54, -.008, 1.80), (.78, -.008, 1.80), .006, M['wood'], 10); mb.obj('calrod'); model('wall_clock', (.66, -.03, 2.02), .28)
def plates():      # steel thali rack on the far left wall
    mb = MB()
    for z in (1.45, 1.80):
        mb.box((-3.05, -1.5, z), (.20, 1.5, .012), M['wood']); [mb.lathe((-3.13, -2.1 + .27 * i, z + .13), (-3.11, -2.1 + .27 * i, z + .133), [(0, .002), (.004, .10), (.016, .122)], M['steel' if (i + (z > 1.6)) % 4 else 'brass'], 32) for i in range(5)]
    mb.obj('rack')
def fridge_top():
    b4 = set(bpy.data.objects); q = .56; V = []; n = 28      # block-print cloth hanging over the front edge a little
    for j in range(n):
        for i in range(n): x = (i / (n - 1) - .5) * .60; t = j / (n - 1) * .60; y = -.03 - min(t, .575); V.append((x, y, H + .0015 + .0006 * math.sin(x * 40 + y * 30)))
    o = raw_mesh('cloth', V, grid_faces(n, n), pic('cloth', rough=.9)); li = np.zeros(len(o.data.loops), int); o.data.loops.foreach_get('vertex_index', li); g = np.stack([np.tile(np.linspace(0, 1, n), n), np.repeat(np.linspace(0, 1, n), n)], 1); o.data.uv_layers.new(name='uv').data.foreach_set('uv', g[li].astype(np.float32).ravel())
    model('potted_plant_01', (-.17, -.27, H + .003), .30, 1.); model('brass_pot_01', (.13, -.30, H + .003), .15, .4); return [o for o in bpy.data.objects if o not in b4]
