"""Everything that stands in the film: metro train, tunnel, Howrah Bridge, city blocks, boats, tunnel boring machines. Metres."""
import bpy, numpy as np, math, os
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFont
from mesh import *
from materials import M
import bigmat, kit, props, people
H = os.path.dirname(os.path.abspath(__file__)); FONT = H + '/../assets/fonts/Mukta-ExtraBold.ttf'; TMP = os.environ.get('KM_TMP', '/tmp'); D = bpy.data
def link(o): bpy.context.scene.collection.objects.link(o); return o
def dup(o, loc=(0, 0, 0), rz=0., s=1.):
    c = o.copy(); link(c); c.location = loc; c.rotation_euler = (0, 0, rz); c.scale = (s,) * 3; c.hide_render = False; return c
def hide(*o):
    for x in o: x.location = (0, 0, -3000)
def pl(n, c, r=.45, me=0., spec=.5, em=None, es=0., haze=True): s = Sh(n); M[n] = s.out(s.bsdf(c, r, me, spec=spec, emit=em, es=es), haze=haze); return M[n]
def mats():
    pl('trou', (.10, .10, .12), .8)
    bigmat.build(); people.paints()
    s = Sh('steelb'); p = s.objco(); n = s.noise(s.scale(p, (.35, .35, 26)), 3., 3, .6); g = s.noise(p, .7, 4, .6); M['steelb'] = s.out(s.bsdf(s.mix(g, (.52, .54, .56), (.72, .73, .74)), s.math('ADD', .20, s.math('MULTIPLY', n, .18)), .92))
    pl('m_white', (.80, .81, .82), .22); pl('m_blue', (.010, .085, .36), .22); pl('m_red', (.62, .03, .03), .3); pl('m_cab', (.022, .024, .028), .42); pl('m_black', (.008, .010, .012), .05, spec=.9); pl('m_under', (.035, .034, .033), .7); pl('m_floor', (.20, .22, .24), .5); pl('m_in', (.80, .80, .77), .5); pl('m_seat', (.02, .20, .50), .45); pl('m_led', (1, 1, 1), .4, em=(1., .93, .80), es=7.); pl('m_head', (1, 1, 1), .3, em=(1., .97, .90), es=22.); pl('m_tail', (1, .1, .05), .3, em=(1, .05, .03), es=8.)
    pl('rail', (.42, .40, .38), .25, 1.); pl('tun_led', (1, 1, 1), .4, em=(.10, .40, 1.), es=13.); pl('tun_led_w', (1, 1, 1), .4, em=(1., .86, .66), es=9.); pl('cable', (.02, .02, .022), .6); pl('yellow_l', (1, .8, .05), .5, em=(1., .74, .05), es=2.6, haze=False)
    s = Sh('mglass'); lw = s.n('ShaderNodeFresnel', {'IOR': 1.45}).outputs[0]; M['mglass'] = s.out(s.n('ShaderNodeMixShader', {0: lw, 1: s.n('ShaderNodeBsdfTransparent', {0: (.78, .86, .88, 1)}).outputs[0], 2: s.n('ShaderNodeBsdfGlossy', {0: (1, 1, 1, 1), 'Roughness': .03}).outputs[0]}).outputs[0], haze=False)
    # precast lining: rings 1.5 m wide along object x, staggered segment joints, bolt pockets, damp streaks
    s = Sh('lining'); p = s.objco(); x = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs; k = s.math('DIVIDE', x[0], 1.5); i = s.math('FLOOR', k); f = s.math('FRACT', k); an = s.math('ADD', s.math('DIVIDE', s.math('ARCTAN2', x[1], x[2]), 2 * math.pi / 6), s.math('MULTIPLY', s.math('MODULO', i, 2.), .5)); fa = s.math('FRACT', s.math('ADD', an, 20.))
    e1 = s.math('MINIMUM', f, s.math('SUBTRACT', 1., f)); e2 = s.math('MULTIPLY', s.math('MINIMUM', fa, s.math('SUBTRACT', 1., fa)), 1.9); j = s.smooth(s.math('MINIMUM', e1, e2), .006, .022)
    raw = s.mix(.5, s.img('concrete_wall_006', s.scale(p, .30), box=True), s.img('concrete_wall_003', s.scale(p, .85), box=True)); c = s.tint(raw, (1.35, 1.37, 1.40), .9); rn = s.n('ShaderNodeTexWhiteNoise', {'Vector': s.n('ShaderNodeCombineXYZ', {0: i, 1: s.math('FLOOR', an)}).outputs[0]}).outputs[0]; c = s.mix(1., c, s.mix(rn, (.78, .79, .80), (1.08, 1.07, 1.05)), 'MULTIPLY')
    c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(s.scale(p, (.9, .9, .16)), 1.3, 5, .65), .5, .74), .55), c, (.13, .125, .115))
    bx = s.math('ABSOLUTE', s.math('SUBTRACT', s.math('ABSOLUTE', s.math('SUBTRACT', f, .5)), .36)); by = s.math('ABSOLUTE', s.math('SUBTRACT', s.math('ABSOLUTE', s.math('SUBTRACT', fa, .5)), .25)); bo = s.smooth(s.math('MAXIMUM', bx, s.math('MULTIPLY', by, 1.9)), .045, .06); m = s.math('MINIMUM', j, bo); c = s.mix(m, (.045, .044, .042), c)
    M['lining'] = s.out(s.bsdf(c, .62, nrm=s.bump(s.math('ADD', s.math('MULTIPLY', m, 1.), s.math('MULTIPLY', s.n('ShaderNodeRGBToBW', {0: raw}).outputs[0], .5)), .9, .05), spec=.4))
    pl('lincut', (.50, .49, .46), .8)
    # layered river silt, clay and sand seen in section
    s = Sh('soil'); p = s.pos(); z = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]; w = s.math('ADD', z, s.math('MULTIPLY', s.math('SUBTRACT', s.noise(s.scale(p, (.05, .05, .1)), 1., 4, .55), .5), 9.)); r = s.n('ShaderNodeValToRGB', {0: s.n('ShaderNodeMapRange', {0: w, 1: -62., 2: -6., 3: 0., 4: 1.}).outputs[0]}); e = r.color_ramp.elements; e[0].color = (.060, .042, .030, 1); e[1].color = (.100, .085, .060, 1)
    for q, cc in ((.22, (.115, .070, .038, 1)), (.38, (.085, .058, .040, 1)), (.47, (.190, .125, .066, 1)), (.60, (.105, .074, .050, 1)), (.72, (.165, .120, .075, 1)), (.86, (.075, .064, .050, 1))): e.new(q).color = cc
    t = s.mix(.5, s.img('brown_mud_rocks_01', s.scale(p, .11), box=True), s.img('brown_mud_dry', s.scale(p, .33), box=True)); l = s.n('ShaderNodeRGBToBW', {0: t}).outputs[0]; c = s.mix(1., r.outputs[0], s.n('ShaderNodeVectorMath', {0: s.n('ShaderNodeCombineColor', {0: l, 1: l, 2: l}).outputs[0], 1: (26., 23., 20.)}, operation='MULTIPLY').outputs[0], 'MULTIPLY'); th = s.noise(s.scale(p, (.10, .10, 2.3)), 1., 4, .6, dist=.5); c = s.mix(s.math('MULTIPLY', s.smooth(th, .5, .68), .5), c, (.10, .070, .045))
    vo = s.n('ShaderNodeTexVoronoi', {'Vector': s.scale(p, .55)}); peb = s.math('MULTIPLY', s.smooth(vo.outputs['Distance'], .30, .22), s.smooth(s.noise(s.scale(p, (.06, .06, .22)), 1., 3), .52, .6)); c = s.mix(s.math('MULTIPLY', peb, .8), c, (.25, .215, .17))
    M['soil'] = s.out(s.bsdf(c, .93, nrm=s.bump(s.math('ADD', s.math('ADD', s.math('MULTIPLY', l, 3.), th), peb), .9, .35), spec=.2), haze=False)
    # river surface and the glassy cut through the water
    s = Sh('river'); p = s.pos(); fl = s.n('ShaderNodeVectorMath', {0: p, 1: s.n('ShaderNodeCombineXYZ', {0: s.val('T1'), 1: s.val('T2'), 2: s.val('T3')}).outputs[0]}, operation='ADD').outputs[0]
    a = s.noise(s.scale(fl, (.10, .055, .1)), 1., 4, .62, dist=.4); b = s.noise(s.scale(fl, (.62, .34, .3)), 1., 4, .6); d = s.noise(s.scale(fl, (2.4, 1.5, 1)), 1., 2, .6); nb = s.bump(s.math('ADD', s.math('ADD', s.math('MULTIPLY', a, 1.5), s.math('MULTIPLY', b, .55)), s.math('MULTIPLY', d, .14)), .42, 1.)
    c = s.mix(s.smooth(a, .35, .7), (.010, .075, .085), (.030, .135, .130)); M['river'] = s.out(s.n('ShaderNodeMixShader', {0: s.math('MULTIPLY', s.n('ShaderNodeFresnel', {'IOR': 1.33, 'Normal': nb}).outputs[0], 1.), 1: s.n('ShaderNodeBsdfDiffuse', {0: c, 'Normal': nb}).outputs[0], 2: s.n('ShaderNodeBsdfGlossy', {0: (1, 1, 1, 1), 'Roughness': .10, 'Normal': nb}).outputs[0]}).outputs[0])
    s = Sh('wcut'); p = s.pos(); z = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs; h = s.val('HORIZ', 0.); u = s.n('ShaderNodeMix', {0: h, 2: z[0], 3: z[1]}, data_type='FLOAT').outputs[0]; dp = s.math('DIVIDE', s.math('MULTIPLY', z[2], -1.), 12.); r = s.n('ShaderNodeValToRGB', {0: dp}); e = r.color_ramp.elements; e[0].color = (.20, .62, .60, 1); e[1].color = (.004, .065, .105, 1)
    for q, cc in ((.10, (.075, .40, .44, 1)), (.45, (.018, .20, .265, 1))): e.new(q).color = cc
    sk = s.math('ADD', u, s.math('MULTIPLY', z[2], .42)); ry = s.noise(s.n('ShaderNodeCombineXYZ', {0: s.math('MULTIPLY', sk, .34), 1: s.val('T4'), 2: 0.}).outputs[0], 1., 3, .6); rays = s.math('MULTIPLY', s.smooth(ry, .47, .72), s.math('SUBTRACT', 1., s.math('MULTIPLY', dp, .78), clamp=True)); c = s.mix(s.math('MULTIPLY', rays, .62), r.outputs[0], (.34, .80, .74))
    sp = s.n('ShaderNodeTexVoronoi', {'Vector': s.n('ShaderNodeVectorMath', {0: p, 1: s.n('ShaderNodeCombineXYZ', {0: s.val('T5'), 1: s.val('T5'), 2: s.val('T6')}).outputs[0]}, operation='ADD').outputs[0], 'Scale': 1.15}).outputs['Distance']; c = s.mix(s.math('MULTIPLY', s.smooth(sp, .085, .03), .45), c, (.55, .9, .86)); line = s.smooth(z[2], -.28, -.04); c = s.mix(s.math('MULTIPLY', line, .75), c, (.72, .95, .92))
    M['wcut'] = s.out(s.n('ShaderNodeMixShader', {0: .07, 1: s.n('ShaderNodeEmission', {0: c, 1: 1.}).outputs[0], 2: s.n('ShaderNodeBsdfGlossy', {0: (1, 1, 1, 1), 'Roughness': .15}).outputs[0]}).outputs[0], haze=False)
    # plaster: each instance gets its own faded Kolkata colour
    s = Sh('plaster'); p = s.objco(); rn = s.n('ShaderNodeObjectInfo').outputs['Random']; r = s.n('ShaderNodeValToRGB', {0: rn}); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements; C = ((.56, .30, .12), (.62, .46, .26), (.50, .14, .08), (.60, .54, .44), (.55, .33, .24), (.34, .42, .44), (.66, .50, .20), (.58, .56, .52), (.42, .40, .36)); e[0].color = (*C[0], 1); e[1].position = .92; e[1].color = (*C[-1], 1)
    for i, cc in enumerate(C[1:-1]): e.new((i + 1) / 9).color = (*cc, 1)
    st = s.noise(s.scale(p, (.8, .8, .12)), 1., 5, .65); t = s.n('ShaderNodeRGBToBW', {0: s.img('white_plaster_rough_01', s.scale(p, .25), box=True)}).outputs[0]; c = s.mix(s.math('MULTIPLY', s.smooth(st, .48, .72), .6), r.outputs[0], (.11, .10, .085)); M['plaster'] = s.out(s.bsdf(c, .88, nrm=s.bump(t, .4, .03), spec=.2), simple=(.42, .33, .24))
    pl('trim', (.66, .62, .54), .8); pl('shut', (.035, .13, .085), .6); pl('wglass', (.018, .026, .034), .07, spec=.9); pl('wlit', (.4, .3, .15), .4, em=(1., .62, .26), es=2.2); pl('roofc', (.26, .235, .21), .9); pl('tank', (.015, .015, .017), .5)
    s = Sh('brick'); p = s.objco(); c = s.mix(s.noise(p, 1.2, 5, .7), (.34, .075, .038), (.46, .13, .065)); M['brick'] = s.out(s.bsdf(c, .85))
    s = Sh('ground'); p = s.pos(); g = s.noise(p, .018, 4, .6); c = s.mix(s.smooth(g, .44, .54), s.tint(s.img('concrete_wall_003', s.scale(p, .05)), (.95, .88, .78), .9), s.mix(1., s.img('grass_ground', s.scale(p, .12)), (1.1, 1.05, .7), 'MULTIPLY')); M['ground'] = s.out(s.bsdf(c, .92, spec=.2))
    s = Sh('paving'); p = s.pos(); t = s.img('stone_block_wall', s.scale(p, .16)); M['paving'] = s.out(s.bsdf(s.tint(t, (1.35, 1.24, 1.08), .85), .7, nrm=s.bump(s.n('ShaderNodeRGBToBW', {0: t}).outputs[0], .5, .03)))
    s = Sh('asphalt'); p = s.pos(); M['asphalt'] = s.out(s.bsdf(s.mix(s.noise(p, .6, 5, .7), (.045, .044, .043), (.085, .082, .078)), .75))
    s = Sh('truss'); p = s.objco(); M['truss'] = s.out(s.bsdf(s.mix(s.smooth(s.noise(s.scale(p, (.2, .2, .1)), 1., 5, .65), .42, .7), (.50, .52, .53), (.27, .25, .23)), .5, .25), simple=(.34, .34, .34))
    pl('taxi', (.90, .55, .02), .2, spec=.7); pl('ferryw', (.82, .83, .80), .35); pl('ferryb', (.02, .20, .42), .35); pl('tire', (.02, .02, .02), .8); pl('chrome', (.7, .7, .7), .15, 1.)
    s = Sh('tbm'); p = s.objco(); w = s.noise(p, .9, 6, .7); M['tbm'] = s.out(s.bsdf(s.mix(s.smooth(w, .46, .62), (.55, .57, .58), (.15, .095, .060)), s.math('ADD', .28, s.math('MULTIPLY', w, .4)), .75, nrm=s.bump(w, .5, .04)))
    for n, a in (('tbm_a', (.78, .20, .02)), ('tbm_b', (.02, .20, .55))): s = Sh(n); p = s.objco(); w = s.noise(p, 1.1, 6, .7); M[n] = s.out(s.bsdf(s.mix(s.smooth(w, .50, .64), a, (.16, .10, .062)), .42, .2, nrm=s.bump(w, .4, .03)))
    s = Sh('spark'); M['spark'] = s.out(s.n('ShaderNodeEmission', {0: (1., .48, .12, 1), 1: 38.}).outputs[0], haze=False)
    s = Sh('dust'); p = s.objco(); q = s.n('ShaderNodeVectorMath', {0: p, 1: s.n('ShaderNodeCombineXYZ', {0: s.val('D1'), 1: s.val('D2'), 2: s.val('D3')}).outputs[0]}, operation='ADD').outputs[0]; uv = s.n('ShaderNodeTexCoord').outputs['Generated']; r = s.n('ShaderNodeVectorMath', {0: uv, 1: (.5, .5, .5)}, operation='DISTANCE').outputs['Value']; a = s.math('MULTIPLY', s.math('MULTIPLY', s.smooth(s.noise(q, .16, 5, .6, dist=.8), .44, .75), s.smooth(r, .5, .2)), .42); M['dust'] = s.out(s.n('ShaderNodeMixShader', {0: a, 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: s.n('ShaderNodeEmission', {0: (.40, .25, .14, 1), 1: .6}).outputs[0]}).outputs[0], haze=False)
    pl('granite', (.20, .195, .19), .12, spec=.6); pl('wallw', (.66, .67, .66), .35); pl('wallb', (.02, .16, .42), .3); pl('slabc', (.42, .41, .39), .8); pl('esc', (.12, .125, .13), .35, .8); pl('escr', (.02, .02, .022), .4); pl('stepy', (.85, .62, .03), .5); pl('ceil_l', (1, 1, 1), .4, em=(1., .90, .76), es=6.); pl('ceil_b', (1, 1, 1), .4, em=(.40, .70, 1.), es=6.)
    s = Sh('tile'); p = s.pos(); z = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs; f = lambda v, w: s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', s.math('DIVIDE', v, w)), .5)); g = s.smooth(s.math('MAXIMUM', f(z[0], 1.2), f(z[1], 1.2)), .485, .492); M['tile'] = s.out(s.bsdf(s.mix(g, s.mix(s.noise(p, 3., 4), (.44, .42, .39), (.56, .54, .50)), (.2, .19, .18)), .34, spec=.4))
# ------------------------------------------------------------------ signs
def sign(txt, c, right, w, h, bg=(6, 46, 120), fg=(255, 255, 255), glow=.5, size=None, up=(0, 0, 1)):
    """lit sign board; right = reading direction"""
    k = f'{TMP}/sign_{abs(hash((tuple(txt), w, h, bg)))}.png'; W = 900; Hh = int(W * h / w); im = Image.new('RGB', (W, Hh), bg); d = ImageDraw.Draw(im); n = len(txt); ls = size or int(Hh / n * .72)
    for i, t in enumerate(txt):
        z = ls
        while ImageFont.truetype(FONT, z).getlength(t) > W * .92: z -= 2
        d.text((W / 2, Hh * (i + .5) / n), t, font=ImageFont.truetype(FONT, z), fill=fg, anchor='mm')
    im.save(k); s = Sh('sign'); t = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap', uv_map='uv').outputs[0]}, extension='EXTEND'); t.image = D.images.load(k); m = s.out(s.bsdf(t.outputs[0], .35, emit=t.outputs[0], es=glow))
    c, r, u = np.array(c, float), np.array(right, float) * w / 2, np.array(up, float) * h / 2; o = raw_mesh('sign', [c - r - u, c + r - u, c + r + u, c - r + u], [(0, 1, 2, 3)], m, False); o.data.uv_layers.new(name='uv').data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); return o
# ------------------------------------------------------------------ train
CL, PITCH = 20.8, 21.5
ROOF = [(1.44, 3.02), (1.40, 3.22), (1.27, 3.46), (1.02, 3.64), (.62, 3.75), (0, 3.79)]
def coach(head=0, seed=0):
    """one coach, faces +x, rail top z 0; head=1 puts a cab on the +x end"""
    mb = MB(); L = CL / 2; Z0, Z1, Z2 = .78, 1.93, 2.86; doors = (-7.8, -2.6, 2.6, 7.8); ops = []
    for i, d in enumerate(doors):
        ops.append((d - .62, d - .06, 1)); ops.append((d + .06, d + .62, 1))
        if i < 3: ops.append((d + 1.15, d + 4.05, 0))
    ops += [(-L + .5, -L + 1.55, 0)] + ([] if head else [(L - 1.55, L - .5, 0)]); ops.sort(); ed = [-L] + [v for o in ops for v in o[:2]] + [L]
    for s in (-1, 1):
        Y = s * 1.44; q = lambda x0, x1, z0, z1, m, y=Y: mb.add([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], M[m])
        q(-L, L, Z0, Z1, 'steelb'); q(-L, L, Z2, 3.02, 'steelb'); [q(a, b, Z1, Z2, 'steelb') for a, b in zip(ed[::2], ed[1::2])]; [q(a - .01, b + .01, Z1 - .01, Z2 + .01, 'mglass', Y - s * .03) for a, b, _ in ops]
        mb.box((0, Y, 1.44), (CL, .012, .34), M['m_blue']); mb.box((0, Y, 1.70), (CL, .012, .07), M['m_red']); mb.box((0, Y, 2.95), (CL, .012, .12), M['m_blue'])
        for d in doors:
            for x in (d - .70, d, d + .70): mb.box((x, Y, 1.98), (.035, .03, 2.1), M['m_black'])
            mb.box((d, Y, 3.04), (1.5, .04, .05), M['m_black']); mb.box((d, Y + s * .01, .80), (1.44, .06, .06), M['chrome'])
        for a, b, dd in ops:
            if not dd: [mb.box((x, Y, 2.395), (.05, .02, .99), M['m_black']) for x in (a, b)]; [mb.box(((a + b) / 2, Y, z), (b - a, .02, .05), M['m_black']) for z in (Z1, Z2)]
        mb.box((0, s * 1.22, 1.35), (CL - 1, .36, .42), M['m_seat']); mb.box((0, s * 1.38, 1.72), (CL - 1, .06, .5), M['m_seat'])
        mb.box((0, s * .55, 3.04), (CL - .8, .16, .03), M['m_led'])
        for d in doors: mb.box((d, s * 1.2, 1.5), (1.5, .5, .9), M['m_floor'])
    P = ROOF + [(-y, z) for y, z in ROOF[-2::-1]]; n = len(P); mb.add([(-L, y, z) for y, z in P] + [(L, y, z) for y, z in P], [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], M['m_white'], True)
    mb.box((0, 0, 1.06), (CL, 2.84, .10), M['m_floor']); mb.box((0, 0, 3.10), (CL, 2.7, .05), M['m_in']); [mb.box((x, 0, 3.90), (4.2, 1.9, .30), M['m_white']) for x in (-5, 5)]
    [mb.cyl((x, 0, 1.1), (x, 0, 3.1), .025, M['chrome'], 6) for x in np.arange(-9, 9.1, 2.6)]
    for x in ((-L, ) if head else (-L, L)):
        for s in (-1, 1): mb.box((x, s * 1.0, 1.98), (.08, .84, 2.4), M['m_white'])
        mb.box((x, 0, 3.3), (.08, 2.4, .8), M['m_white']); mb.box((x + .35 * np.sign(x), 0, 1.95), (.7, 1.5, 2.2), M['m_under'])
    mb.box((0, 0, .72), (CL - 6.4, 2.3, .55), M['m_under'])
    for bx in (-7.4, 7.4):
        mb.box((bx, 0, .55), (3.2, 2.0, .3), M['m_under'])
        for a in (-1.1, 1.1): mb.cyl((bx + a, -.9, .43), (bx + a, .9, .43), .08, M['m_under'], 8); [mb.lathe((bx + a, s * .72, .43), (bx + a, s * .86, .43), [(0, .40), (.11, .43), (.14, .36)], M['chrome'], 20) for s in (-1, 1)]
        for s in (-1, 1): mb.box((bx, s * 1.05, .52), (3.3, .16, .26), M['m_under'])
    if head:
        S = np.linspace(0, 1, 15); R = [(y, z) for y, z in ROOF[::-1]]; prof = R + [(1.44, z) for z in (2.7, 2.35, 2.0, 1.75, 1.5, 1.25, 1.0, .72)] + [(1.25, .48)]; V = []; m = len(prof)
        for u in S:
            k = (1 - math.sqrt(max(1 - u * u, 0))); wk = 1 - .30 * k
            for sg in (1, -1):
                for y, z in prof: f = (z - .5) / 3.3; V.append((L + 2.05 * u - .95 * u * max(f - .30, 0)**1.25 - .10 * u * (1 - min(f * 4, 1)), sg * y * wk, z - .30 * k * max(f - .55, 0)))
        V = np.array(V).reshape(len(S), 2, m, 3)
        def mt(z, u):
            return 'm_black' if 1.98 < z < 3.30 and u > .30 else 'm_blue' if 1.25 < z < 1.75 else 'm_white'
        for i in range(len(S) - 1):
            for g in (0, 1):
                for j in range(m - 1): q = [V[i, g, j], V[i + 1, g, j], V[i + 1, g, j + 1], V[i, g, j + 1]]; z = np.mean([v[2] for v in q]); mb.add(q if g else q[::-1], [(0, 1, 2, 3)], M[mt(z, S[i])], False)
        for j in range(m - 1): q = [V[-1, 0, j], V[-1, 0, j + 1], V[-1, 1, j + 1], V[-1, 1, j]]; z = np.mean([v[2] for v in q]); mb.add(q, [(0, 1, 2, 3)], M[mt(z, 1)])
        X = L + 1.98
        for s in (-1, 1): mb.box((X - .05, s * .68, 1.50), (.16, .36, .13), M['m_head']); mb.box((X - .05, s * .68, 1.34), (.15, .36, .05), M['m_tail'])
        mb.box((X - .15, 0, .62), (.7, .34, .24), M['m_under']); mb.box((X - .08, 0, 1.02), (.12, 1.7, .10), M['m_red'])
        mb.box((L - .4, 0, 2), (.06, 2.7, 2.1), M['m_floor'])
    o = mb.obj('coach'); return o
def riders(n=9):
    V = []
    for i in range(n): b, a = people.villager(i * 3 + 1 if i % 2 else i * 3 + 2); V.append((b, a)); hide(b)
    return V
class Train:
    """n coaches behind one cab, led along +x from .e; nose tip at local x = 0"""
    def __init__(s, n=3, s_=1., crowd=True, sign_='HOWRAH MAIDAN'):
        s.e = link(D.objects.new('train', None)); s.e.scale = (s_,) * 3; h = coach(1); c = coach(0) if n > 1 else None; V = riders() if crowd else []; q = np.random.RandomState(3); kids = []
        for i in range(n):
            x = -CL / 2 - 2.05 - i * PITCH; o = h if i == 0 else dup(c); o.location = (x, 0, 0); o.parent = s.e; kids.append(o)
            if crowd:
                for k in range(22):
                    b, _ = V[q.randint(len(V))]; seat = k < 14; p = dup(b, (x + q.uniform(-9.3, 8.6), (1 if k % 2 else -1) * (.92 if seat else q.uniform(.1, .45)), .78 if seat else 1.11), (-1 if k % 2 else 1) * math.pi / 2 + q.uniform(-.3, .3)); p.scale = b.scale; p.parent = s.e
        if c: hide(c)
        b = sign([sign_], (-.72, 0, 3.02), (0, 1, 0), 1.25, .22, (4, 4, 4), (255, 150, 20), 4., up=(-.35, 0, .94)); b.parent = s.e
# ------------------------------------------------------------------ tunnel (axis along x, centre at z 0 of the object)
RI, RO = 2.80, 3.08
def tunnel(x0, x1, half=False, at=(0, 0, 0), s=1., led='tun_led', shell=True, arc=None, mat='lining'):
    mb = MB(); n = 40; A = np.linspace(-math.pi / 2, math.pi / 2, n) if half else np.linspace(-math.pi, math.pi, 2 * n)
    if arc is not None: A = np.linspace(-math.pi - arc, arc, 60)      # open at the top
    c, z = np.cos(A), np.sin(A)
    X = np.arange(x0, x1 + 1, 30.); X = np.append(X[X < x1], x1); k = len(A)
    for r, fl in ((RI, 1), (RO, 0)):
        if r == RO and not shell: continue
        V = np.concatenate([np.stack([np.full(k, x), r * c, r * z], 1) for x in X]); F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(X) - 1) for j in range(k - 1)]; mb.add(V, [f if fl else f[::-1] for f in F], M[mat], True)
    if half:
        for g in (1, -1): mb.box(((x0 + x1) / 2, .02, g * (RI + RO) / 2), (x1 - x0, .06, RO - RI), M['lincut'])
    for x in (x0, x1): mb.add(np.concatenate([np.stack([np.full(k, x), r * c, r * z], 1) for r in (RI, RO)]), [(j, j + 1, k + j + 1, k + j) for j in range(k - 1)], M['lincut'])
    L = x1 - x0; cx = (x0 + x1) / 2; y0 = 0 if half else -1.9; w = 1.95 if half else 3.8; mb.box((cx, y0 + w / 2, -2.16), (L, w, .62), M['slabc'])
    for g in ((1,) if half else (-1, 1)):
        mb.box((cx, g * .72, -1.80), (L, .07, .15), M['rail']); mb.box((cx, g * 2.05, -1.25), (L, .75, .12), M['slabc']); mb.tube([(x0, g * 2.2, -.2), (x1, g * 2.2, -.2)], .025, M['chrome'], 5)
        for i, zz in enumerate((.35, .55, .75, .95)): mb.tube([(x0, g * (2.62 - .10 * i), zz), (x1, g * (2.62 - .10 * i), zz)], .05, M['cable'], 6)
        mb.box((cx, g * 2.10, 1.62), (L, .10, .09), M[led])
    for x in np.arange(x0 + .5, x1, 3.): mb.box((x, 0 if not half else .5, -1.86), (.3, 2.3 if not half else 1.2, .1), M['lincut'])
    if half: mb.box((cx, -.72, -1.80), (L, .07, .15), M['rail']); mb.box((cx, -.75, -2.16), (L, 1.5, .62), M['slabc'])
    o = mb.obj('tunnel'); o.location = at; o.scale = (s,) * 3; return o
# ------------------------------------------------------------------ Howrah Bridge: spans x, centred on 0, deck at z 13
def bridge():
    mb = MB(); T = 228.6; E = 327.; seg = lambda a, b, w, m='truss': mb.cyl(a, b, w * .62, M[m], 4, smooth=False, caps=False)
    def top(x):
        x = abs(x); return 36 + 4 * (x / 86)**2 if x < 86 else 40 + 47 * ((x - 86) / (T - 86))**1.75 if x < T else 87 - 57 * ((x - T) / (E - T))**.62
    bot = lambda x: 16.; X = np.concatenate([np.linspace(-E, -T, 9), np.linspace(-T, T, 39)[1:-1], np.linspace(T, E, 9)])
    for y in (-11., 11.):
        for a, b in zip(X, X[1:]): seg((a, y, top(a)), (b, y, top(b)), 2.2); seg((a, y, bot(a)), (b, y, bot(b)), 1.9)
        for i, x in enumerate(X):
            big = abs(abs(x) - T) < 1; seg((x, y, bot(x)), (x, y, top(x)), 4.2 if big else 1.2)
        for a, b in zip(X, X[1:]):
            lo = a if abs(a) < abs(b) else b; hi = b if lo == a else a
            if abs((a + b) / 2) > T: lo, hi = hi, lo
            h = top(hi) - 16; mid = 16 + h * .5
            seg((lo, y, (top(lo) + 16) / 2 if h > 30 else 16), (hi, y, top(hi)), 1.0)
            if h > 30: seg((lo, y, (top(lo) + 16) / 2), (hi, y, 16), 1.0); seg((a, y, (top(a) + 16) / 2), (b, y, (top(b) + 16) / 2), .6)
    for a, b in zip(X, X[1:]):
        for z in (top, ): seg((a, -11, z(a)), (b, 11, z(b)), .6); seg((a, 11, z(a)), (b, -11, z(b)), .6); seg((a, -11, z(a)), (a, 11, z(a)), .9)
    for t in (-T, T):
        for z in np.arange(30, 88, 9.5): seg((t, -11, z), (t, 11, z), 1.4); seg((t, -11, z), (t, 11, min(z + 9.5, 87)), .8); seg((t, 11, z), (t, -11, min(z + 9.5, 87)), .8)
        for y in (-11, 11): mb.box((t, y, 6), (14, 12, 20), M['bigcon'])
    mb.box((0, 0, 13), (2 * E, 31, 1.1), M['truss']); mb.box((0, 0, 13.62), (2 * E, 21, .12), M['asphalt']); [mb.box((0, y, 14.6), (2 * E, .15, 1.2), M['truss']) for y in (-15.3, 15.3)]
    q = np.random.RandomState(5)
    for i in range(110): x = q.uniform(-E, E); y = q.choice([-8, -4.6, 4.6, 8]); big = q.rand() < .25; mb.box((x, y, 15.2 if big else 14.4), (9 if big else 4, 2.4 if big else 1.7, 3 if big else 1.4), M[['m_red', 'm_blue', 'ferryw'][q.randint(3)] if big else ['taxi', 'taxi', 'ferryw', 'tank'][q.randint(4)]])
    for x in (-E - 60, E + 60): mb.box((x, 0, 12), (125, 31, 2.4), M['bigcon']); [mb.box((x + d, 0, 5), (3, 24, 14), M['bigcon']) for d in (-45, -15, 15, 45)]
    return mb.obj('howrah')
# ------------------------------------------------------------------ city
def house(seed):
    q = np.random.RandomState(seed); mb = MB(); nx, ny = q.randint(3, 7), q.randint(3, 6); fl = q.randint(3, 7) if seed % 5 else q.randint(8, 13); bw, fh = 3.1, 3.4; W, L, Hh = nx * bw, ny * bw, fl * fh + .6; old = q.rand() < .6; mb.box((0, 0, Hh / 2), (W, L, Hh), M['plaster'])
    for f in range(1, fl + 1): mb.box((0, 0, f * fh + .6 if f == fl else f * fh + .5), (W + (.9 if f == fl else .35), L + (.9 if f == fl else .35), .28 if f == fl else .16), M['trim'])
    for s in (-1, 1): mb.box((0, s * L / 2, Hh + .55), (W, .2, 1.1), M['plaster']); mb.box((s * W / 2, 0, Hh + .55), (.2, L, 1.1), M['plaster'])
    mb.box((0, 0, Hh + .05), (W - .2, L - .2, .1), M['roofc']); mb.box((W * .2, L * .15, Hh + 1.5), (3.2, 3.6, 3), M['plaster'])
    for i in range(q.randint(1, 4)): x, y = q.uniform(-W * .35, W * .35), q.uniform(-L * .4, 0); mb.cyl((x, y, Hh + .6), (x, y, Hh + 2), .65, M['tank'], 10)
    for f in range(fl):
        z = f * fh + 2.2
        for side in range(4):
            n = nx if side < 2 else ny; off = (L if side < 2 else W) / 2; sg = 1 if side % 2 else -1
            for i in range(n):
                u = (i - (n - 1) / 2) * bw; gl = 'wlit' if q.rand() < .10 else 'wglass'
                def b(du, out, zz, a, t, h, m): mb.box((u + du, sg * (off + out), zz) if side < 2 else (sg * (off + out), u + du, zz), (a, t, h) if side < 2 else (t, a, h), M[m])
                b(0, .0, z, 1.5, .10, 1.9, 'trim'); b(0, .02, z, 1.22, .12, 1.65, gl)
                if old: [b(d, .08, z, .58, .07, 1.7, 'shut') for d in (-.92, .92)]
                else: b(0, .10, z, .06, .06, 1.65, 'trim'); b(0, .30, z + 1.12, 1.9, .6, .10, 'trim')
                if f and (i + seed) % 3 == 0: b(0, .55, z - 1.3, 2.5, 1.1, .14, 'trim'); b(0, 1.05, z - .80, 2.5, .05, .9, 'shut' if old else 'trim')
                if q.rand() < .12: b(.95, .30, z - 1.15, .8, .5, .55, 'ferryw')
    return mb.obj('house'), max(W, L)
def trees(): return [props.tree(f'tree{i}', i, h, w, M[m], M['bark'], 1900, 11, .62) for i, (h, w, m) in enumerate(((11, 10, 'leaf'), (13, 11, 'leaf2'), (9, 9, 'leaf')))] + [props.palm(f'palm{i}', i + 3, M, h) for i, h in enumerate((11., 13.))]
def taxi():
    mb = MB()
    P = [(-2.1, .42), (-2.15, .85), (-1.95, 1.0), (-1.25, 1.05), (-.95, 1.48), (.35, 1.52), (.85, 1.05), (1.85, .98), (2.15, .78), (2.15, .42)]; kit.prism(mb, P, -.82, .82, M['taxi']); kit.prism(mb, [(-1.10, 1.07), (-.88, 1.43), (.30, 1.46), (.68, 1.07)], -.835, .835, M['m_black']); kit.prism(mb, [(.86, 1.06), (.42, 1.48), (.38, 1.46), (.80, 1.05)], -.7, .7, M['m_black']); mb.box((-.2, 0, 1.19), (.07, 1.69, .5), M['taxi']); mb.box((0, 0, .72), (4.1, 1.68, .12), M['m_blue'])
    for x in (-1.3, 1.35):
        for y in (-.74, .74): mb.cyl((x, y - .1, .32), (x, y + .1, .32), .32, M['tire'], 16); mb.cyl((x, y * 1.1 - .04, .32), (x, y * 1.1 + .04, .32), .17, M['chrome'], 12)
    for y in (-.6, .6): mb.cyl((2.1, y, .78), (2.19, y, .78), .11, M['m_led'], 10); mb.box((-2.15, y, .8), (.05, .2, .14), M['m_red'])
    for x in (-2.2, 2.2): mb.box((x, 0, .48), (.08, 1.7, .12), M['chrome'])
    mb.box((-.2, 0, 1.58), (.25, .5, .13), M['m_led']); return mb.obj('taxi', .03)
def ferry():
    mb = MB(); n = 17; V = []
    for x in np.linspace(-13, 13, n): k = max(1 - abs(x / 13.2)**3.2, .03); z = 1.7 + .9 * abs(x / 13)**3; V += [(x, -3.1 * k, z), (x, -2.4 * k, -.5), (x, 2.4 * k, -.5), (x, 3.1 * k, z)]
    mb.add(V, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(n - 1) for j in range(3)], M['ferryb'], False); mb.add(V, [(i * 4 + 3, i * 4, i * 4 + 4, i * 4 + 7) for i in range(n - 1)], M['wood']); [mb.tube([np.array(V[i * 4 + k]) + [0, 0, .05] for i in range(n)], .12, M['ferryw'], 6) for k in (0, 3)]
    mb.box((-1, 0, 4.3), (18, 5.6, .2), M['ferryw']); mb.box((3, 0, 5.5), (4, 3.4, 2.2), M['ferryw']); mb.box((3.02, 0, 5.8), (4.02, 3.45, .9), M['m_black']); mb.box((3, 0, 6.7), (4.6, 4, .15), M['ferryb'])
    for x in np.linspace(-9.5, 7.5, 9): [mb.cyl((x, y, 1.7), (x, y, 4.3), .07, M['ferryw'], 6) for y in (-2.6, 2.6)]
    for y in (-2.7, 2.7): [mb.box((-1, y, z), (18, .06, .07), M['ferryb']) for z in (2.3, 2.75)]
    return mb.obj('ferry')
# ------------------------------------------------------------------ tunnel boring machine: cutter wheel turns about x, faces -x
def tbm(col):
    R = 3.35; mb = MB(); q = np.random.RandomState(2)
    mb.lathe((0, 0, 0), (1, 0, 0), [(0, R), (.9, R), (.9, R - .5), (.55, R - .5)], M['tbm'], 64, False); mb.lathe((-.02, 0, 0), (1, 0, 0), [(0, R - .42), (0, R)], M['tbm'], 64, False); mb.cyl((.75, 0, 0), (.8, 0, 0), R - .4, M['m_under'], 48)
    for k in range(8):
        a = k * math.pi / 4; m = Matrix.Rotation(a, 4, 'X'); w = .95 if k % 2 == 0 else .55; r0 = .3; mb.box((.28, 0, (r0 + R - .2) / 2), (.56, w, R - .2 - r0), M[col] if k % 2 == 0 else M['tbm'], M=m)
        for g in (-1, 1):
            for r in np.arange(.9, R - .15, .30): mb.box((-.08, g * (w / 2 + .02), r), (.30, .15, .21), M['chrome'] if q.rand() < .5 else M['tbm'], M=m)
        if k % 2 == 0:
            for r in np.arange(.85, R - .2, .52): mb.lathe(m @ Vector((-.10, -.16, r)), m @ Vector((-.10, .16, r)), [(0, .13), (.06, .15), (.14, .225), (.18, .225), (.26, .15), (.32, .13)], M['chrome'], 18); [mb.box((.02, g * .26, r), (.2, .10, .34), M['tbm'], M=m) for g in (-1, 1)]
        for r in (1.2, 2.2): mb.cyl(m @ Vector((-.04, 0, r + .25)), m @ Vector((0, 0, r + .25)), .06, M['m_under'], 8)
    mb.lathe((-.55, 0, 0), (1, 0, 0), [(0, .05), (.1, .30), (.35, .55), (.6, .72), (.62, .1)], M[col], 28)
    for k in range(48): a = k * 2 * math.pi / 48; mb.box((.10, 0, R + .03), (.34, .16, .12), M['chrome'], M=Matrix.Rotation(a, 4, 'X'))
    w = mb.obj('wheel'); w.rotation_mode = 'XYZ'; mb = MB(); mb.lathe((.95, 0, 0), (2, 0, 0), [(0, R - .5), (0, R - .06), (4., R - .06), (4.01, R - .1), (12, R - .1)], M['tbm'], 72, False); mb.lathe((1.5, 0, 0), (2, 0, 0), [(0, R - .05), (.02, R + .01), (1.2, R + .01), (1.22, R - .05)], M[col], 72, False)
    for k in range(40): a = k * 2 * math.pi / 40; [mb.cyl(Vector((x, (R - .08) * math.cos(a), (R - .08) * math.sin(a))), Vector((x, (R + .05) * math.cos(a), (R + .05) * math.sin(a))), .06, M['chrome'], 6) for x in (1.25, 3.0)]
    return w, mb.obj('shield')
