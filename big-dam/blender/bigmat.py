import bpy, numpy as np
from mesh import *
from materials import M, build_materials
def build():
    build_materials()
    s = Sh('bterrain'); p = s.pos(); m = s.n('ShaderNodeSeparateColor', {0: s.attr('mask', 'Color')}); bed, rk, dirt = m.outputs[0], m.outputs[1], m.outputs[2]; wet = s.attr('wet'); n = s.noise(p, .35, 5, .62); nn = s.math('SUBTRACT', n, .5); n2 = s.noise(p, 1.6, 3, .6)
    def two(t, a, b, box=True): return s.mix(.5, s.img(t, s.scale(p, a), box=box), s.img(t, s.scale(p, b), box=box))
    gr = s.mix(1., s.attr('gcol', 'Color'), s.mix(n2, (.6, .6, .6), (1.4, 1.35, 1.2)), 'MULTIPLY')
    ro = s.tint(two('aerial_rocks_02', .035, .11), (1.25, 1.08, .95), .75); st = s.noise(s.scale(p, (.012, .012, .16)), 1., 4, .6, dist=.5); ro = s.mix(s.math('MULTIPLY', s.smooth(st, .45, .62), .6), ro, (.075, .062, .052)); ro = s.mix(s.math('MULTIPLY', s.smooth(n, .55, .7), .55), ro, (.07, .12, .025))
    di = s.tint(two('brown_mud_rocks_01', .06, .19), (1.95, 1.32, .88), .8); pb = s.mix(1., two('ganges_river_pebbles', .09, .27), (1.25, 1.1, .92), 'MULTIPLY')
    bl = lambda a, k=.7: s.smooth(s.math('ADD', a, s.math('MULTIPLY', nn, k)), .40, .60)
    c = s.mix(bl(rk, .9), gr, ro); c = s.mix(bl(dirt), c, di); c = s.mix(bl(bed), c, pb); c = s.mix(s.math('MULTIPLY', wet, .55), c, (.03, .024, .018))
    h = s.math('ADD', s.math('MULTIPLY', s.n('ShaderNodeRGBToBW', {0: c}).outputs[0], 2.), n2); M['bterrain'] = s.out(s.bsdf(c, .9, nrm=s.bump(h, .7, .5), spec=.22), simple=(.12, .12, .07))
    s = Sh('bigcon'); p = s.pos(); raw = s.mix(.5, s.img('concrete_wall_006', s.scale(p, .045), box=True), s.img('concrete_wall_006', s.scale(p, .16), box=True)); c = s.tint(raw, (3.7, 3.6, 3.4), 1.); sx = s.n('ShaderNodeSeparateXYZ', {0: p})
    o = s.n('ShaderNodeObjectInfo').outputs['Random']; c = s.mix(1., c, s.mix(o, (.86, .86, .86), (1.08, 1.06, 1.02)), 'MULTIPLY')
    st = s.noise(s.scale(p, (.45, .3, .03)), 1., 5, .62); c = s.mix(s.math('MULTIPLY', s.smooth(st, .5, .72), .5), c, (.17, .16, .14))
    j = s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', s.math('DIVIDE', s.math('ADD', sx.outputs[2], 60), 3.)), .5)); c = s.mix(s.math('MULTIPLY', s.smooth(j, .035, .015), .55), c, (.13, .125, .115)); M['bigcon'] = s.out(s.bsdf(c, .84, nrm=s.bump(s.n('ShaderNodeRGBToBW', {0: raw}).outputs[0], .7, .15)), simple=(.42, .41, .38))
    s = Sh('bigcut'); p = s.pos(); v = s.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 1.1}); c = s.mix(s.smooth(v.outputs['Distance'], .42, .30), (.42, .405, .37), s.mix(s.n('ShaderNodeRGBToBW', {0: v.outputs['Color']}).outputs[0], (.24, .22, .20), (.48, .44, .39)))
    z = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]; f = s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', s.math('DIVIDE', s.math('ADD', z, 60), 3.)), .5)); c = s.mix(s.math('MULTIPLY', s.smooth(f, .035, .015), .8), c, (.2, .19, .17)); M['bigcut'] = s.out(s.bsdf(c, .85))
    s = Sh('fresh'); c = s.mix(s.noise(s.pos(), .9, 4), (.30, .295, .28), (.45, .44, .415)); M['fresh'] = s.out(s.bsdf(c, .35, nrm=s.bump(s.noise(s.pos(), 1.8, 4), .6, .2), spec=.6))
    s = Sh('tunrock'); p = s.pos(); raw = s.mix(.5, s.img('worn_rock_natural_01', s.scale(p, .16), box=True), s.img('lichen_rock', s.scale(p, .07), box=True)); c = s.tint(raw, (1.25, 1.05, .9), .8); c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(p, .4, 4), .5, .7), .5), c, (.07, .055, .045)); M['tunrock'] = s.out(s.bsdf(c, .7, nrm=s.bump(s.math('ADD', s.n('ShaderNodeRGBToBW', {0: raw}).outputs[0], s.noise(p, .9, 5)), 1., .5), spec=.45), haze=False)
    s = Sh('bearth'); p = s.pos(); a = s.mix(s.smooth(s.noise(p, .06, 3), .4, .6), s.img('aerial_rocks_02', s.scale(p, .021), box=True), s.img('cliff_side', s.scale(p, .013), box=True)); c = s.tint(a, (1.0, .82, .68), .8); ly = s.noise(s.scale(p, (.01, .012, .13)), 1., 5, .6, dist=.6); c = s.mix(s.math('MULTIPLY', s.smooth(ly, .42, .6), .65), c, (.045, .036, .032)); M['bearth'] = s.out(s.bsdf(c, .92, nrm=s.bump(s.n('ShaderNodeRGBToBW', {0: a}).outputs[0], .8, .6), spec=.2))
    # river: fa = flow-aligned coordinates, wd = (foam, depth, speed), mud = suspended cement / silt
    s = Sh('bwater'); lp = s.n('ShaderNodeLightPath'); wd = s.n('ShaderNodeSeparateColor', {0: s.attr('wd', 'Color')}); foam, dep, spd = wd.outputs; A_ = s.attr('fa', 'Vector'); p = s.pos(); mud = s.attr('mud')
    w1 = s.noise(A_, .75, 3, .62, dist=.3); w2 = s.noise(s.scale(A_, (1, .6, 1)), 3.1, 3, .65); w3 = s.noise(p, .9, 3, .6); nb = s.bump(s.math('ADD', s.math('ADD', w1, s.math('MULTIPLY', w2, .5)), s.math('MULTIPLY', w3, .35)), s.math('ADD', .55, s.math('MULTIPLY', spd, .45)), 1.1)
    r = s.n('ShaderNodeValToRGB', {0: dep}); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.16, .46, .38, 1); e[1].position = 1; e[1].color = (.006, .135, .170, 1)
    for q, cc in ((.12, (.05, .34, .33, 1)), (.4, (.014, .215, .240, 1))): e.new(q).color = cc
    c = s.mix(s.math('MULTIPLY', s.smooth(w1, .40, .75), .16), r.outputs[0], (.05, .38, .37)); mk = s.math('MULTIPLY', s.smooth(s.math('ADD', mud, s.math('MULTIPLY', s.math('SUBTRACT', s.noise(s.scale(p, (.22, .06, 1)), 1., 5, .62, dist=1.6), .5), 1.7)), .22, .85), s.smooth(mud, .02, .3)); c = s.mix(mk, c, s.mix(w2, (.10, .13, .13), (.25, .265, .255)))
    al = s.math('SUBTRACT', 1., s.math('EXPONENT', s.math('MULTIPLY', dep, -7.)), clamp=True); al = s.math('MAXIMUM', s.math('ADD', .25, s.math('MULTIPLY', al, .75)), mk)
    body = s.n('ShaderNodeMixShader', {0: al, 1: s.n('ShaderNodeBsdfTransparent', {0: (.62, .93, .90, 1)}).outputs[0], 2: s.n('ShaderNodeBsdfDiffuse', {0: c, 'Normal': nb}).outputs[0]}).outputs[0]
    sh = s.n('ShaderNodeMixShader', {0: s.math('MULTIPLY', s.n('ShaderNodeFresnel', {'IOR': 1.33, 'Normal': nb}).outputs[0], .9), 1: body, 2: s.n('ShaderNodeBsdfGlossy', {0: (1, 1, 1, 1), 'Roughness': .09, 'Normal': nb}).outputs[0]}).outputs[0]
    f1 = s.math('ADD', s.math('ADD', s.math('MULTIPLY', w2, .45), s.math('MULTIPLY', s.noise(p, .55, 5, .7), .35)), s.math('MULTIPLY', w1, .2)); fk = s.math('MULTIPLY', s.smooth(s.math('ADD', f1, s.math('MULTIPLY', foam, .24)), .56, .70), s.smooth(foam, .02, .2))
    sh = s.n('ShaderNodeMixShader', {0: s.math('MULTIPLY', fk, .93), 1: sh, 2: s.n('ShaderNodeBsdfDiffuse', {0: s.mix(s.smooth(f1, .40, .62), (.42, .64, .68), (.88, .93, .94)), 'Normal': nb}).outputs[0]}).outputs[0]
    sd = s.n('ShaderNodeMixShader', {0: lp.outputs['Is Shadow Ray'], 1: s.n('ShaderNodeBsdfDiffuse', {0: (.02, .16, .18, 1)}).outputs[0], 2: s.n('ShaderNodeBsdfTransparent', {0: (.55, .78, .78, 1)}).outputs[0]}).outputs[0]
    M['bwater'] = s.out(s.n('ShaderNodeMixShader', {0: lp.outputs['Is Camera Ray'], 1: sd, 2: sh}).outputs[0])
    def pl(n, c, r=.45, me=0., spec=.5, em=None, es=0.): s = Sh(n); M[n] = s.out(s.bsdf(c, r, me, spec=spec, emit=em, es=es))
    s = Sh('cab_y'); c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(s.objco(), 1.5, 5, .65), .5, .75), .5), (.80, .36, .02), (.30, .19, .09)); M['cab_y'] = s.out(s.bsdf(c, .42))
    for n_, a_, b_ in (('palash', (.55, .09, .008), (.95, .26, .015)), ('gulmohar', (.45, .02, .01), (.85, .07, .02)), ('cassia', (.60, .13, .22), (.90, .34, .42))):
        s = Sh(n_); c = s.mix(s.noise(s.objco(), 2.6, 1), a_, b_); M[n_] = s.out(s.n('ShaderNodeMixShader', {0: .35, 1: s.n('ShaderNodeBsdfDiffuse', {0: c}).outputs[0], 2: s.n('ShaderNodeBsdfTranslucent', {0: c}).outputs[0]}).outputs[0], simple=b_)
    pl('egret', (.9, .9, .88), .6, em=(1, .97, .92), es=.45)
    pl('redl', (1, .1, .05), .4, em=(1, .04, .02), es=18.)
    pl('crane_y', (.85, .45, .02), .45); pl('glass', (.02, .035, .045), .06, 0, .9); pl('tyre', (.022, .021, .020), .85); pl('vest', (.95, .25, .02), .7); pl('helmet', (.95, .75, .03), .35); pl('jeans', (.05, .07, .13), .8); pl('hose', (.03, .16, .45), .45); pl('gate_red', (.55, .05, .025), .4); pl('lampw', (1, 1, 1), .3, em=(1., .72, .38), es=22.); pl('head', (1, 1, 1), .3, em=(1., .92, .75), es=9.); pl('load', (.26, .20, .15), .95)
    for i, cc in enumerate(((.62, .56, .48), (.52, .40, .30), (.45, .48, .50), (.68, .60, .42))):
        s = Sh(f'bld{i}'); p = s.pos(); fl = s.n('ShaderNodeVectorMath', {0: s.scale(p, (1 / 3.2, 1 / 3.2, 1 / 3.3))}, operation='FLOOR').outputs[0]; fr = s.n('ShaderNodeSeparateXYZ', {0: s.n('ShaderNodeVectorMath', {0: s.scale(p, (1 / 3.2, 1 / 3.2, 1 / 3.3))}, operation='FRACTION').outputs[0]}); rn = s.n('ShaderNodeTexWhiteNoise', {'Vector': fl}); nz = s.n('ShaderNodeSeparateXYZ', {0: s.n('ShaderNodeNewGeometry').outputs['Normal']})
        def band(v, a, b): return s.math('MULTIPLY', s.math('GREATER_THAN', v, a), s.math('LESS_THAN', v, b))
        u = s.n('ShaderNodeMix', {0: s.math('GREATER_THAN', s.math('ABSOLUTE', nz.outputs[0]), .5), 2: fr.outputs[0], 3: fr.outputs[1]}, data_type='FLOAT').outputs[0]; win = s.math('MULTIPLY', s.math('MULTIPLY', band(u, .30, .70), band(fr.outputs[2], .34, .76)), s.math('LESS_THAN', s.math('ABSOLUTE', nz.outputs[2]), .5)); lit = s.math('MULTIPLY', win, s.math('GREATER_THAN', rn.outputs[0], .36)); wc = s.mix(s.smooth(s.n('ShaderNodeSeparateColor', {0: rn.outputs[1]}).outputs[1], .75, .8), (1., .50, .17), (1., .80, .55))
        M[f'bld{i}'] = s.out(s.bsdf(s.mix(win, cc, (.03, .035, .04)), .7, emit=wc, es=s.math('MULTIPLY', lit, 2.8)))
    return M
