"""All shared materials."""
import bpy, os
from mesh import *
M = {}; ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'art')
NIGHTLY = []      # (emission strength socket, day value, night value)
def lum(s, c): return s.n('ShaderNodeRGBToBW', {0: c}).outputs[0]
def tx(name, tex, sc, col=None, k=1., rough=.8, val=1., sat=1., bump=.5, dist=.01, world=False, spec=.35, rnd=0., dirt=0., rot=None, haze=True):
    s = Sh(name); p = s.pos() if world else s.objco(); q = s.scale(p, sc)
    if rot: q = s.n('ShaderNodeMapping', {'Vector': q, 'Rotation': rot}).outputs[0]
    c = raw = s.img(tex, q, box=True)
    if col: c = s.tint(c, col, k)
    c = s.hsv(c, .5, sat, val)
    if rnd: o = s.n('ShaderNodeObjectInfo').outputs['Random']; c = s.mix(1., c, s.mix(o, (1-rnd,)*3, (1+rnd*.6, 1+rnd*.5, 1+rnd*.35)), 'MULTIPLY')
    if dirt: c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(p, .9, 5, .65), .46, .72), dirt), c, (.10, .075, .05))
    M[name] = s.out(s.bsdf(c, rough, nrm=s.bump(lum(s, raw), bump, dist), spec=spec), haze, simple=tuple(min(.8, .30*x) for x in (col or (1, 1, 1)))); return M[name]
def pl(name, col, rough=.5, metal=0., spec=.5, wear=0., coat=0.):
    s = Sh(name); c = col
    if wear: p = s.objco(); c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(p, 3.2, 6, .68), .52, .72), wear), col, tuple(x*.5+y for x, y in zip(col, (.05, .03, .015))))
    M[name] = s.out(s.bsdf(c, rough, metal, spec=spec)); return M[name]
def em(name, col, day, night=None):
    s = Sh(name); e = s.n('ShaderNodeEmission', {0: (*col, 1), 1: day}); M[name] = s.out(e.outputs[0], False); M[name].cycles.emission_sampling = 'NONE'
    if night is not None: NIGHTLY.append((e.inputs[1], day, night))
    return e
def leaf(name, a, b, tr=.35, z0=1.5, z1=9., grass=False):
    s = Sh(name); o = s.n('ShaderNodeObjectInfo').outputs['Random']
    if grass: f = s.math('ADD', s.math('MULTIPLY', s.noise(s.pos(), .9, 0), .8), .1)
    else: z = s.n('ShaderNodeSeparateXYZ', {0: s.objco()}).outputs[2]; f = s.math('SUBTRACT', s.math('ADD', s.math('MULTIPLY', s.smooth(z, z0, z1), .72), s.math('MULTIPLY', s.noise(s.objco(), 2.6, 0), .55)), .12, clamp=True)
    c = s.mix(f, a, b)
    if not grass: c = s.hsv(c, s.math('ADD', .465, s.math('MULTIPLY', o, .05)), 1., s.math('ADD', .75, s.math('MULTIPLY', o, .5)))
    d = s.n('ShaderNodeBsdfDiffuse', {0: c}).outputs[0]; t = s.n('ShaderNodeBsdfTranslucent', {0: s.n('ShaderNodeVectorMath', {0: c, 1: (1.5, 1.25, .7)}, operation='MULTIPLY').outputs[0]}).outputs[0]
    M[name] = s.out(s.n('ShaderNodeMixShader', {0: tr, 1: d, 2: t}).outputs[0], simple=tuple((x+y)*.5 for x, y in zip(a, b)))
def pic_mat(png, rough=.55, glow=0., alpha=False, name=None, curve=None):
    k = name or 'pic_'+png
    if k in M: return M[k]
    s = Sh(k); i = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap').outputs[0]}); i.image = image(f'{ART}/{png}.png'); i.extension = 'EXTEND'; c = i.outputs[0]
    sh = s.bsdf(c, rough, emit=c if glow else None, es=glow)
    if alpha: sh = s.n('ShaderNodeMixShader', {0: i.outputs[1], 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: sh}).outputs[0]
    M[k] = s.out(sh); return M[k]
def build():
    # ---------------- ground: monsoon green over red Deccan soil
    s = Sh('ground'); p = s.pos(); sx = s.n('ShaderNodeSeparateXYZ', {0: p}); X, Y = sx.outputs[0], sx.outputs[1]
    big = s.noise(p, .045, 4, .6); mid = s.noise(p, .35, 4, .62); g = s.img('leafy_grass', s.scale(p, .32)); g = s.tint(g, (.95, 1.50, .28), .82); g = s.mix(s.smooth(big, .35, .65), s.mix(1., g, (.80, .92, .72), 'MULTIPLY'), s.mix(1., g, (1.35, 1.22, .85), 'MULTIPLY'))
    la = s.mix(1., s.img('red_laterite_soil_stones', s.scale(p, .25)), (1.5, 1.35, 1.15), 'MULTIPLY')
    path = s.math('MULTIPLY', s.smooth(s.math('ABSOLUTE', s.math('SUBTRACT', Y, s.math('ADD', -12.2, s.math('MULTIPLY', s.noise(s.scale(p, (.08, 0, 0)), 1., 1), 1.5)))), 5.2, 3.0), 1.)
    far = s.smooth(Y, 26, 34); v = s.n('ShaderNodeTexVoronoi', {'Vector': s.scale(p, (.016, .024, 1)), 'Scale': 1.}, distance='CHEBYCHEV'); fc = s.n('ShaderNodeValToRGB', {0: lum(s, v.outputs['Color'])}); e = fc.color_ramp.elements; e[0].color = (.045, .12, .02, 1); e[1].color = (.13, .17, .035, 1); fc.color_ramp.interpolation = 'CONSTANT'
    for q, cc in ((.3, (.075, .16, .025, 1)), (.45, (.20, .11, .05, 1)), (.55, (.055, .14, .02, 1)), (.7, (.17, .19, .04, 1))): e.new(q).color = cc
    row = s.math('ADD', .8, s.math('MULTIPLY', s.math('SINE', s.math('MULTIPLY', X, 5.)), .2)); field = s.n('ShaderNodeVectorMath', {0: fc.outputs[0], 1: s.n('ShaderNodeCombineColor', {0: row, 1: row, 2: row}).outputs[0]}, operation='MULTIPLY').outputs[0]
    c = s.mix(s.math('MAXIMUM', s.math('MULTIPLY', path, s.smooth(mid, .30, .55)), s.math('MAXIMUM', s.smooth(mid, .68, .78), s.smooth(s.n('ShaderNodeVectorMath', {0: s.n('ShaderNodeVectorMath', {0: p, 1: (-9.2, 1.2, 0)}, operation='ADD').outputs[0], 1: (.161, .227, 0)}, operation='MULTIPLY').outputs[0] and s.n('ShaderNodeVectorMath', {0: s.n('ShaderNodeVectorMath', {0: s.n('ShaderNodeVectorMath', {0: p, 1: (-9.2, 1.2, 0)}, operation='ADD').outputs[0], 1: (.161, .227, 0)}, operation='MULTIPLY').outputs[0]}, operation='LENGTH').outputs['Value'], 1.12, .92))), g, la); c = s.mix(far, c, field)
    M['ground'] = s.out(s.bsdf(c, .95, nrm=s.bump(s.noise(p, 2.4, 4, .6), .6, .12), spec=.15), simple=(.07, .11, .025))
    s = Sh('asphalt'); p = s.pos(); raw = s.img('asphalt_02', s.scale(p, .22)); c = s.tint(raw, (.62, .62, .64), .9); c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(s.scale(p, (.05, 1.2, 1)), 1., 4, .6), .48, .7), .45), c, (.035, .035, .037)); c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(p, .22, 2), .60, .64), .55), c, (.03, .03, .032))
    M['asphalt'] = s.out(s.bsdf(c, .82, nrm=s.bump(lum(s, raw), .5, .01), spec=.3), simple=(.09, .09, .09))
    s = Sh('roadpaint'); p = s.pos(); M['roadpaint'] = s.out(s.bsdf(s.mix(s.smooth(s.noise(p, 5, 5, .7), .52, .66), (.72, .72, .68), (.25, .25, .24)), .7))
    s = Sh('hill'); p = s.pos(); z = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]; n = s.noise(p, .025, 5, .65); c = s.mix(s.smooth(n, .4, .62), (.055, .10, .03), (.10, .12, .045)); c = s.mix(s.smooth(s.noise(s.scale(p, (.01, .01, .11)), 1., 3, .6), .55, .66), c, (.14, .10, .075)); M['hill'] = s.out(s.bsdf(c, .95, spec=.05))
    leaf('leaf', (.022, .060, .010), (.135, .235, .038)); leaf('leaf2', (.030, .065, .010), (.19, .25, .045)); leaf('bushleaf', (.022, .060, .012), (.12, .22, .04), .3, -.1, 1.2); leaf('palmleaf', (.035, .085, .014), (.17, .25, .05), .3, 4, 11); leaf('grassblade', (.12, .23, .030), (.34, .47, .085), .35, grass=True); leaf('cane', (.07, .15, .02), (.28, .36, .08), .3, 0, 2.4); pl('leafcore', (.014, .034, .007), .95, spec=.05)
    for k, c in (('bougain', (.72, .05, .24)), ('marigold_o', (.90, .22, .008)), ('marigold_y', (.95, .52, .02))): pl(k, c, .6)
    tx('bark', 'bark_brown_02', .5, (1.1, .85, .62), .7, bump=1., dist=.05); tx('palmbark', 'bark_brown_02', .7, (1.3, 1.1, .9), .8, bump=1., dist=.03)
    # ---------------- the hoarding
    s = Sh('ply'); p = s.objco(); xz = s.n('ShaderNodeSeparateXYZ', {0: p}); u = s.n('ShaderNodeCombineXYZ', {0: s.math('MULTIPLY', xz.outputs[0], .42), 1: s.math('MULTIPLY', xz.outputs[2], .42)}).outputs[0]
    i = s.n('ShaderNodeTexImage', {'Vector': u}); i.image = image(f'{A}/tex/plywood_diff.jpg'); cell = s.n('ShaderNodeTexWhiteNoise', {'Vector': s.n('ShaderNodeCombineXYZ', {0: s.math('FLOOR', s.math('DIVIDE', xz.outputs[0], 1.2)), 1: s.math('FLOOR', s.math('DIVIDE', s.math('SUBTRACT', xz.outputs[2], 8.5), 2.7))}).outputs[0]}).outputs[0]
    c = s.tint(i.outputs[0], (2.9, 1.62, .78), .80); c = s.mix(1., c, s.mix(cell, (.86, .84, .80), (1.10, 1.06, 1.0)), 'MULTIPLY'); c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(s.scale(p, (1.4, 1, .22)), 1.1, 5, .62), .50, .75), .45), c, (.20, .09, .035))
    fx = s.math('FRACT', s.math('DIVIDE', xz.outputs[0], 1.2)); seam = s.math('GREATER_THAN', s.math('ABSOLUTE', s.math('SUBTRACT', fx, .5)), .4965); fz = s.math('FRACT', s.math('DIVIDE', s.math('SUBTRACT', xz.outputs[2], 8.5), 2.7)); seam = s.math('MAXIMUM', seam, s.math('GREATER_THAN', s.math('ABSOLUTE', s.math('SUBTRACT', fz, .5)), .4985))
    c = s.mix(s.math('MULTIPLY', seam, .8), c, (.05, .025, .01)); M['ply'] = s.out(s.bsdf(c, .72, nrm=s.bump(lum(s, i.outputs[0]), .25, .004), spec=.3), simple=(.50, .27, .12))
    def steel(n, col, rust=.5, rough=.48):
        s = Sh(n); p = s.objco(); r = s.smooth(s.noise(p, 2.4, 7, .70), .54, .70); c = s.mix(s.math('MULTIPLY', r, rust), col, (.16, .055, .018)); c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(s.scale(p, (3, 3, .35)), 1.5, 4), .5, .7), .3), c, tuple(x*.55 for x in col)); M[n] = s.out(s.bsdf(c, s.math('ADD', rough, s.math('MULTIPLY', r, .3)), .25, nrm=s.bump(s.noise(p, 30, 3), .12, .004)))
    steel('steel', (.25, .285, .31), .55); steel('beam', (.215, .25, .285), .8); steel('poleblue', (.27, .345, .375), .30); steel('brace', (.84, .165, .018), .16, .38)
    tx('concrete', 'concrete_wall_003', .5, (1.9, 1.85, 1.75), .8, bump=.6); pl('chuna', (.80, .78, .72), .9, wear=.5); pl('geru', (.36, .075, .035), .9, wear=.3)
    tx('plank', 'wood_planks', .55, (2.1, 1.02, .50), .72, rough=.62, bump=.5, dist=.006, rnd=.30)
    s = Sh('bamboo'); p = s.objco(); z = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]; f = s.math('FRACT', s.math('ADD', s.math('MULTIPLY', z, 2.7), s.math('MULTIPLY', s.n('ShaderNodeObjectInfo').outputs['Random'], 1))); nd = s.smooth(s.math('ABSOLUTE', s.math('SUBTRACT', f, .5)), .46, .49); c = s.mix(s.noise(s.scale(p, (9, 9, 1)), 2, 3), (.62, .37, .085), (.80, .56, .18)); M['bamboo'] = s.out(s.bsdf(s.mix(nd, c, (.22, .11, .03)), .42, nrm=s.bump(nd, .5, .01)))
    s = Sh('tirpal'); p = s.objco(); sx = s.n('ShaderNodeSeparateXYZ', {0: p}); w = s.math('MULTIPLY', s.math('SINE', s.math('MULTIPLY', sx.outputs[0], 240)), s.math('SINE', s.math('MULTIPLY', sx.outputs[1], 240))); cr = s.noise(p, 2.2, 5, .6); c = s.mix(s.smooth(cr, .35, .7), (.010, .105, .46), (.018, .19, .66)); nrm = s.bump(w, .12, .002, s.bump(cr, .45, .05)); d = s.bsdf(c, .42, nrm=nrm); t = s.n('ShaderNodeBsdfTranslucent', {0: (.02, .24, .85, 1)}).outputs[0]; M['tirpal'] = s.out(s.n('ShaderNodeMixShader', {0: .42, 1: d, 2: t}).outputs[0])
    pl('rope', (.52, .37, .17), .9); pl('ropewhite', (.72, .70, .64), .9); tx('rung', 'wood_planks', 1.2, (2.4, 1.45, .75), .8, rnd=.25)
    # ---------------- home
    pl('tankblack', (.018, .020, .023), .38, spec=.5, wear=.25); pl('pvc', (.62, .63, .62), .35); pl('pvcblue', (.03, .12, .42), .35); pl('brass', (.80, .52, .16), .20, 1.); pl('bstl', (.72, .72, .73), .16, 1.); pl('chrome', (.8, .8, .8), .12, 1.)
    pl('fridge', (.030, .145, .36), .22, spec=.6); pl('enamel', (.66, .030, .022), .22); pl('white', (.78, .77, .73), .5); pl('cream', (.74, .62, .42), .45); pl('black', (.012, .012, .013), .4); pl('rubber', (.02, .02, .02), .7); pl('fan', (.055, .27, .25), .3); pl('lpg', (.58, .030, .020), .35, wear=.15); pl('clay', (.42, .15, .065), .75, wear=.3); pl('plasticred', (.62, .05, .03), .3); pl('plasticgreen', (.05, .33, .14), .3); pl('orangecord', (.85, .22, .02), .5); pl('glassy', (.03, .04, .05), .06); pl('kumkum', (.62, .02, .03), .8); pl('sandook', (.045, .20, .17), .4, .2, wear=.35)
    tx('teak', 'brown_planks_05', .9, (1.0, .46, .22), .85, rough=.45, bump=.4, dist=.004); tx('cut', 'plywood', .8, (1.9, 1.35, .80), .8)
    for nm, png, sc in (('fabric', 'fabric', 1.25), ('quilt', 'quilt', 1.1)):
        s = Sh(nm); i = s.n('ShaderNodeTexImage', {'Vector': s.scale(s.objco(), sc)}); i.image = image(f'{ART}/{png}.png'); i.projection = 'BOX'; i.projection_blend = .15; M[nm] = s.out(s.bsdf(i.outputs[0], .88, nrm=s.bump(s.noise(s.objco(), 9, 4), .35, .02), spec=.2))
    # ---------------- buildings
    for nm, c in (('w_white', (1.35, 1.28, 1.12)), ('w_yellow', (1.45, .98, .38)), ('w_pink', (1.35, .72, .58)), ('w_blue', (.50, .86, 1.12)), ('w_green', (.60, .98, .62)), ('w_peach', (1.42, .92, .58))): tx(nm, 'white_plaster_rough_01', .4, c, .95, dirt=.35, bump=.4)
    tx('roof', 'clay_roof_tiles_02', .42, (1.9, .62, .32), .7, bump=1., dist=.05, rnd=.15); tx('tin', 'corrugated_iron', .5, (1.05, 1.1, 1.15), .8, rough=.5, bump=1., dist=.02, dirt=.4); pl('window', (.03, .04, .05), .12); pl('door', (.05, .16, .20), .5); pl('saffron', (.88, .24, .015), .7); pl('kerb_y', (.72, .44, .02), .6, wear=.4); pl('kerb_b', (.02, .02, .02), .6, wear=.2); pl('kerb_w', (.72, .71, .66), .6, wear=.4); pl('wire', (.015, .015, .015), .5)
    em('winlit', (1., .62, .25), .0, 2.6); em('lampbulb', (1., .80, .52), 0.); em('fairy', (1., .72, .34), 0.); em('floodface', (1., .93, .80), .25); em('head', (1., .93, .78), .35, 14.); em('taillit', (1., .03, .01), .15, 5.); em('street', (1., .78, .48), .1, 18.); em('shopglow', (1., .74, .42), .15, 7.)
    return M
