import bpy, numpy as np
from mesh import *
M = {}

def P3(s): return s.pos()

def build_materials():
    # -------- terrain -------------------------------------------------
    # large-scale variation is precomputed on the vertices (see World.terrain); the shader only adds texture
    s = Sh('terrain'); p = s.pos()
    m = s.n('ShaderNodeSeparateColor', {0: s.attr('mask', 'Color')}); bedm, rk0, pathm = m.outputs[0], m.outputs[1], m.outputs[2]
    aux = s.n('ShaderNodeSeparateColor', {0: s.attr('aux', 'Color')}); shade, latm, wetm = aux.outputs[0], aux.outputs[1], aux.outputs[2]
    n2 = s.noise(p, 2.2, 2, .6); nn = s.math('SUBTRACT', n2, .5)
    gc = s.img('grass_ground', s.scale(p, .28)); grass = s.mix(1., s.attr('gcol', 'Color'), s.n('ShaderNodeVectorMath', {0: gc, 1: (6.2, 5.2, 7.5)}, operation='MULTIPLY').outputs[0], 'MULTIPLY')
    r = s.img('aerial_rocks_02', s.scale(p, (.12, .12, .15)), box=True); ro = s.tint(r, (1.05, .96, .88), .72); ro = s.mix(shade, ro, (.125, .115, .10)); ro = s.mix(1., ro, s.attr('rcol', 'Color'), 'MULTIPLY')
    la = s.n('ShaderNodeVectorMath', {0: s.img('red_laterite_soil_stones', s.scale(p, .22)), 1: (1.75, 1.6, 1.4)}, operation='MULTIPLY').outputs[0]
    pb = s.img('ganges_river_pebbles', s.scale(p, .27)); pb = s.mix(1., pb, s.mix(s.smooth(n2, .35, .65), (.95, .82, .66), (1.05, 1., .95)), 'MULTIPLY')
    c = s.mix(s.smooth(s.math('ADD', latm, s.math('MULTIPLY', nn, .7)), .38, .62), grass, la)
    c = s.mix(s.smooth(s.math('ADD', rk0, s.math('MULTIPLY', nn, .8)), .40, .60), c, ro)
    c = s.mix(s.smooth(s.math('ADD', pathm, s.math('MULTIPLY', nn, .7)), .4, .6), c, la)
    c = s.mix(s.smooth(s.math('ADD', bedm, s.math('MULTIPLY', nn, .7)), .4, .6), c, pb)
    c = s.mix(s.math('MULTIPLY', wetm, .5), c, (.02, .018, .015))
    h = s.math('ADD', s.math('MULTIPLY', s.n('ShaderNodeRGBToBW', {0: pb}).outputs[0], 1.1), s.math('MULTIPLY', n2, .7))
    M['terrain'] = s.out(s.bsdf(c, .88, nrm=s.bump(h, .8, .16), spec=.25), simple=(.085, .11, .04))
    # -------- generic textured --------------------------------------
    def tx(name, tex, sc, col=None, k=1., rough=.8, val=1., sat=1., bump=.5, dist=.03, box=True, obj=True, spec=.35, rnd=0., var=None):
        s = Sh(name); p = s.objco() if obj else s.pos()
        c = raw = s.img(tex, s.scale(p, sc), box=box)
        if col: c = s.tint(c, col, k)
        c = s.hsv(c, .5, sat, val)
        if rnd:
            o = s.n('ShaderNodeObjectInfo').outputs['Random']; c = s.mix(1., c, s.mix(o, (1 - rnd,) * 3, (1 + rnd * .6, 1 + rnd * .5, 1 + rnd * .35)), 'MULTIPLY')
        if var: c = s.mix(s.smooth(s.noise(s.pos(), var[1], 2, .65), .45, .68), c, var[0])
        M[name] = s.out(s.bsdf(c, rough, nrm=s.bump(s.n('ShaderNodeRGBToBW', {0: raw}).outputs[0], bump, dist), spec=spec), simple=tuple(min(.8, v * .22 * val) for v in (col or (1.3, .75, .5)))); return s
    # block masonry: dressed basalt + laterite mix
    s = Sh('masonry'); p = s.pos(); o = s.n('ShaderNodeObjectInfo').outputs['Random']
    c = s.img('worn_rock_natural_01', s.scale(p, .55), box=True); l = s.n('ShaderNodeRGBToBW', {0: c}).outputs[0]
    ram = s.n('ShaderNodeValToRGB', {0: o}); e = ram.color_ramp.elements
    e[0].position = 0; e[0].color = (.50, .42, .34, 1); e[1].position = 1; e[1].color = (.66, .53, .38, 1)
    for q, cc in ((.25, (.58, .48, .38, 1)), (.5, (.40, .35, .31, 1)), (.75, (.70, .52, .36, 1))): e.new(q).color = cc
    c = s.mix(1., s.n('ShaderNodeCombineColor', {0: s.math('MULTIPLY', l, 1.75), 1: s.math('MULTIPLY', l, 1.75), 2: s.math('MULTIPLY', l, 1.75)}).outputs[0], ram.outputs[0], 'MULTIPLY')
    c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(p, .8, 3, .65), .52, .75), .5), c, (.17, .15, .12))
    M['masonry'] = s.out(s.bsdf(c, .85, nrm=s.bump(l, .8, .04)), simple=(.38, .33, .27))
    # concrete with lift joints, board marks and weather streaks
    s = Sh('concrete'); p = s.pos()
    raw = s.img('concrete_wall_006', s.scale(p, .3), box=True); c = s.tint(raw, (3.6, 3.55, 3.4), 1.)
    st = s.noise(s.scale(p, (1.1, 1.1, .12)), 1.3, 4, .6); c = s.mix(s.math('MULTIPLY', s.smooth(st, .52, .74), .42), c, (.17, .165, .15))
    c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(p, .5, 3), .4, .65), .35), c, (.52, .50, .46))
    sx = s.n('ShaderNodeSeparateXYZ', {0: p}); j = s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', s.math('DIVIDE', s.math('ADD', sx.outputs[0], 60.2), 3.7)), .5))
    jl = s.smooth(j, .010, .003); c = s.mix(s.math('MULTIPLY', jl, .7), c, (.10, .10, .095))
    M['concrete'] = s.out(s.bsdf(c, .82, nrm=s.bump(s.n('ShaderNodeRGBToBW', {0: raw}).outputs[0], .7, .03)), simple=(.42, .41, .38))
    s = Sh('concrete_cut'); p = s.pos(); v = s.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 5.5}); 
    c = s.mix(s.smooth(v.outputs['Distance'], .42, .30), (.36, .345, .315), s.mix(s.n('ShaderNodeRGBToBW', {0: v.outputs['Color']}).outputs[0], (.15, .135, .12), (.42, .38, .33))); c = s.mix(.45, c, (.36, .345, .315))
    z = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]; f = s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', s.math('ADD', z, .5)), .5)); c = s.mix(s.math('MULTIPLY', s.smooth(f, .03, .012), .6), c, (.2, .19, .17))
    M['concrete_cut'] = s.out(s.bsdf(c, .85))
    tx('stone', 'worn_rock_natural_01', .5, (1.5, 1.35, 1.2), .8, rnd=.35)
    tx('bedrock', 'lichen_rock', .16, (1.45, 1.4, 1.38), .85, val=1.25, obj=False, bump=.8, dist=.12)
    s = Sh('earth'); p = s.pos(); c = raw = s.img('brown_mud_rocks_01', s.scale(p, .16), box=True); c = s.tint(c, (1.75, 1.15, .80), .75)
    z = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]; w = s.math('ADD', z, s.math('MULTIPLY', s.noise(s.scale(p, (.2, .2, .2)), 1., 3), 5.))
    rockc = s.tint(s.img('aerial_rocks_02', s.scale(p, .11), box=True), (.62, .54, .50), .9)
    ly = s.noise(s.scale(p, (.05, .05, .75)), 1., 4, .6, dist=.4); rockc = s.mix(s.math('MULTIPLY', s.smooth(ly, .42, .6), .6), rockc, (.055, .046, .042))
    c = s.mix(s.smooth(w, 1.2, -.6), c, rockc); c = s.mix(s.smooth(w, 1.7, 2.3), c, s.img('ganges_river_pebbles', s.scale(p, .3), box=True))
    M['earth'] = s.out(s.bsdf(c, .92, nrm=s.bump(s.n('ShaderNodeRGBToBW', {0: raw}).outputs[0], .9, .15), spec=.2), simple=(.09, .06, .045))
    s = Sh('clay'); p = s.pos(); c = s.mix(s.noise(p, 3., 4), (.30, .075, .022), (.46, .15, .055)); M['clay'] = s.out(s.bsdf(c, .55, nrm=s.bump(s.noise(p, 6, 3), .6, .05), spec=.5))
    # house materials
    tx('roof', 'clay_roof_tiles_02', .42, box=False, val=.95, sat=.95, rnd=.28, bump=1., dist=.09, var=((.10, .075, .05), .9))
    tx('laterite', 'stone_block_wall', .5, (9.5, 3.6, 2.0), 1., rnd=.15, bump=1.0, dist=.03)
    for nm, col in (('plaster_white', (2.9, 2.75, 2.4)), ('plaster_ochre', (2.9, 1.75, .62)), ('plaster_blue', (1.05, 1.75, 2.15)), ('plaster_pink', (2.7, 1.55, 1.2))): tx(nm, 'white_plaster_rough_01', .3, col, 1., bump=.25, rnd=.08)
    tx('wood', 'brown_planks_05', .6, (.42, .24, .13), 1., bump=.6); tx('wood_dark', 'brown_planks_05', .6, (.19, .105, .06), 1., bump=.5)
    tx('bark', 'bark_brown_02', .5, (.62, .50, .38), .7, bump=1., dist=.05); tx('palmbark', 'palm_bark', .5, (1.3, 1.15, .95), .8, bump=1., dist=.04)
    # metals / paint
    def pl(name, col, rough, metal=0., spec=.5, nz=0.):
        s = Sh(name); c = col
        if nz: p = s.pos(); c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(p, 3.5, 5, .65), .5, .72), nz), col, tuple(x * .45 for x in col))
        M[name] = s.out(s.bsdf(c, rough, metal, spec=spec))
    pl('steel', (.56, .57, .58), .34, 1., nz=.45); pl('steel_dark', (.16, .165, .17), .42, .9); pl('bright', (.78, .78, .76), .22, 1.)
    pl('paint_blue', (.018, .16, .24), .36, .0, .5, .35); pl('paint_green', (.03, .19, .12), .38, .0, .5, .3); pl('paint_red', (.55, .035, .018), .35); pl('paint_yellow', (.75, .40, .03), .38)
    pl('bronze', (.62, .38, .17), .32, 1., nz=.3); pl('rubber', (.02, .02, .02), .6); pl('black', (.012, .012, .012), .5); pl('white', (.8, .8, .78), .5); pl('saffron', (.85, .24, .02), .6)
    pl('skin', (.27, .125, .065), .6, spec=.3); pl('boat_blue', (.02, .20, .36), .5, spec=.35); pl('net', (.72, .74, .62), .7, spec=.2); pl('fish', (.62, .68, .72), .22, .55); pl('cane_dry', (.46, .30, .12), .8, spec=.2)
    pl('bore', (.004, .004, .005), .9); pl('ceramic', (.32, .09, .05), .25); pl('crackm', (.012, .010, .009), .9)
    for nm, c in (('marigold_o', (.90, .22, .008)), ('marigold_y', (.95, .52, .02)), ('rang_w', (.85, .85, .82)), ('rang_r', (.70, .03, .03)), ('rang_y', (.95, .55, .02)), ('rang_m', (.65, .03, .28)), ('rang_g', (.03, .40, .10)), ('cow_w', (.66, .60, .52)), ('cow_b', (.20, .10, .05)), ('cane', (.24, .33, .06)), ('terracotta', (.42, .13, .05))): pl(nm, c, .7, spec=.25)
    tx('yard', 'brown_mud_dry', .3, (1.25, .78, .50), .8, obj=False, bump=.3)
    tx('basalt', 'worn_rock_natural_01', .5, (.52, .49, .48), .9, bump=.8, dist=.03, rnd=.1)
    # tricolour with the Ashoka Chakra drawn from the cloth's own uv
    s = Sh('tricolour'); u = s.n('ShaderNodeSeparateXYZ', {0: s.attr('uvw', 'Vector')}); X_, Y_ = u.outputs[0], u.outputs[1]
    c = s.mix(s.math('GREATER_THAN', Y_, 1 / 3), (.01, .20, .025), (.85, .85, .83)); c = s.mix(s.math('GREATER_THAN', Y_, 2 / 3), c, (.90, .22, .012))
    dx = s.math('MULTIPLY', s.math('SUBTRACT', X_, .5), 1.5); dy = s.math('SUBTRACT', Y_, .5); rr = s.math('SQRT', s.math('ADD', s.math('MULTIPLY', dx, dx), s.math('MULTIPLY', dy, dy))); an = s.math('ARCTAN2', dy, dx)
    ring = s.math('LESS_THAN', s.math('ABSOLUTE', s.math('SUBTRACT', rr, .135)), .012); hub = s.math('LESS_THAN', rr, .024); sp = s.math('MULTIPLY', s.math('LESS_THAN', rr, .13), s.math('GREATER_THAN', s.math('COSINE', s.math('MULTIPLY', an, 24.)), .80))
    c = s.mix(s.math('MAXIMUM', s.math('MAXIMUM', ring, hub), sp), c, (.008, .014, .16)); M['tricolour'] = s.out(s.n('ShaderNodeMixShader', {0: .3, 1: s.bsdf(c, .7, spec=.2), 2: s.n('ShaderNodeBsdfTranslucent', {0: c}).outputs[0]}).outputs[0])
    # emissive things controlled by object colour (r = on)
    for nm, col, off, k in (('window', (1., .40, .085), (.05, .045, .04), 6.5), ('flame', (1., .42, .08), (.6, .35, .1), 7.), ('bulb', (1., .62, .28), (.6, .6, .55), 14.), ('pilot', (.12, 1., .25), (.03, .10, .03), 4.)):
        s = Sh(nm); on = s.n('ShaderNodeSeparateColor', {0: s.n('ShaderNodeObjectInfo').outputs['Color']}).outputs[0]
        em = s.math('MULTIPLY', on, k)
        if nm == 'window': em = s.math('MULTIPLY', em, s.math('ADD', .55, s.math('MULTIPLY', s.noise(s.objco(), 1.7, 1), .9)))
        M[nm] = s.out(s.bsdf(off, .3, emit=col, es=em))
    # arrows
    s = Sh('arrow'); on = s.n('ShaderNodeObjectInfo').outputs['Color']; M['arrow'] = s.out(s.bsdf((.02, .02, .02), .5, emit=on, es=.9), haze=False)
    # foliage
    def leaf(name, a, b, tr=.35, z0=1.5, z1=9., grass=False):
        # no mesh attributes here on purpose: Cycles re-uploads those for every changed frame
        s = Sh(name); oi = s.n('ShaderNodeObjectInfo'); o = oi.outputs['Random']
        if grass: f = s.math('ADD', s.math('MULTIPLY', s.noise(s.pos(), 1.1, 0), .8), .1)
        else:
            z = s.n('ShaderNodeSeparateXYZ', {0: s.objco()}).outputs[2]; f = s.math('ADD', s.math('MULTIPLY', s.smooth(z, z0, z1), .72), s.math('MULTIPLY', s.noise(s.objco(), 2.6, 0), .55)); f = s.math('SUBTRACT', f, .12, clamp=True)
        c = s.mix(f, a, b)
        if not grass: c = s.hsv(c, s.math('ADD', .462, s.math('MULTIPLY', s.math('FRACT', s.math('MULTIPLY', o, 7.31)), .062)), s.math('ADD', .72, s.math('MULTIPLY', s.math('FRACT', s.math('MULTIPLY', o, 13.7)), .42)), s.math('ADD', .62, s.math('MULTIPLY', o, .85)))
        d = s.n('ShaderNodeBsdfDiffuse', {0: c}).outputs[0]; t = s.n('ShaderNodeBsdfTranslucent', {0: s.n('ShaderNodeVectorMath', {0: c, 1: (1.5, 1.25, .7)}, operation='MULTIPLY').outputs[0]}).outputs[0]
        M[name] = s.out(s.n('ShaderNodeMixShader', {0: tr, 1: d, 2: t}).outputs[0], simple=tuple((x + y) * .5 for x, y in zip(a, b)))
    leaf('leaf', (.008, .019, .005), (.050, .083, .019), .28); leaf('leaf2', (.011, .022, .005), (.074, .098, .022), .28); leaf('bushleaf', (.010, .021, .005), (.060, .088, .021), .28, -.1, 1.7); leaf('palmleaf', (.018, .036, .008), (.085, .115, .028), .3, 4, 11); s = Sh('leafcore'); M['leafcore'] = s.out(s.bsdf((.007, .014, .004), .95, spec=.05)); leaf('banleaf', (.035, .095, .012), (.17, .29, .035), .35, 0, 4); leaf('grassblade', (.030, .060, .010), (.12, .165, .036), .3, grass=True)
    pl('flower_y', (.85, .55, .03), .6); pl('flower_m', (.65, .08, .30), .6)
    # -------- water ---------------------------------------------------
    s = Sh('water'); lp = s.n('ShaderNodeLightPath')
    wd = s.n('ShaderNodeSeparateColor', {0: s.attr('wd', 'Color')}); foam, dep, spd = wd.outputs[0], wd.outputs[1], wd.outputs[2]
    A_, B_ = s.attr('fa', 'Vector'), s.attr('fb', 'Vector'); wa = s.attr('fw'); wb = s.math('SUBTRACT', 1., wa)
    def fl(sc, d, r, st=(1, 1, 1)):
        return s.math('ADD', s.math('MULTIPLY', s.noise(s.scale(A_, st), sc, d, r), wa), s.math('MULTIPLY', s.noise(s.scale(B_, st), sc, d, r), wb))
    w1 = fl(.75, 2, .62); w2 = fl(2.9, 2, .65, (1, .55, 1))
    amp = s.math('ADD', .75, s.math('MULTIPLY', spd, .75))
    nb = s.bump(s.math('ADD', w1, s.math('MULTIPLY', w2, .42)), s.math('MULTIPLY', amp, .8), .32)
    col = s.n('ShaderNodeValToRGB', {0: dep}); e = col.color_ramp.elements
    e[0].position = 0.; e[0].color = (.075, .30, .26, 1); e[1].position = 1.; e[1].color = (.003, .040, .075, 1)
    for q, cc in ((.10, (.020, .20, .21, 1)), (.24, (.008, .125, .155, 1)), (.5, (.004, .070, .110, 1))): e.new(q).color = cc
    c = s.mix(s.math('MULTIPLY', s.smooth(w1, .46, .66), .22), col.outputs[0], (.030, .27, .28))
    al = s.math('SUBTRACT', 1., s.math('EXPONENT', s.math('MULTIPLY', dep, -5.5)), clamp=True); al = s.math('ADD', .20, s.math('MULTIPLY', al, .80))
    body = s.n('ShaderNodeMixShader', {0: al, 1: s.n('ShaderNodeBsdfTransparent', {0: (.62, .93, .90, 1)}).outputs[0], 2: s.n('ShaderNodeBsdfDiffuse', {0: c, 'Normal': nb}).outputs[0]}).outputs[0]
    fr = s.n('ShaderNodeFresnel', {'IOR': 1.33, 'Normal': nb}).outputs[0]
    gl = s.n('ShaderNodeBsdfGlossy', {0: (1, 1, 1, 1), 'Roughness': .075, 'Normal': nb}).outputs[0]
    sh = s.n('ShaderNodeMixShader', {0: s.math('MULTIPLY', fr, .92), 1: body, 2: gl}).outputs[0]
    tm = s.attr('tm'); wn = s.noise(s.n('ShaderNodeVectorMath', {0: s.scale(s.pos(), (1.25, .42, .34)), 1: s.n('ShaderNodeCombineXYZ', {1: s.math('MULTIPLY', tm, 1.5), 2: s.math('MULTIPLY', tm, 1.3)}).outputs[0]}, operation='ADD').outputs[0], 4.2, 3, .68)
    w2 = s.math('ADD', s.math('MULTIPLY', w2, .45), s.math('MULTIPLY', wn, .55))
    f1 = s.math('ADD', s.math('MULTIPLY', w2, .72), s.math('MULTIPLY', fl(6.5, 2, .6, (1, .6, 1)), .28))
    fk = s.smooth(s.math('ADD', f1, s.math('MULTIPLY', foam, .185)), .565, .745); fk = s.math('MULTIPLY', fk, s.smooth(foam, .02, .2))
    fc = s.n('ShaderNodeBsdfDiffuse', {0: s.mix(s.smooth(f1, .40, .62), (.40, .66, .72), (.88, .94, .95)), 'Normal': nb}).outputs[0]
    sh = s.n('ShaderNodeMixShader', {0: s.math('MULTIPLY', fk, .93), 1: sh, 2: fc}).outputs[0]
    sd = s.n('ShaderNodeMixShader', {0: lp.outputs['Is Shadow Ray'], 1: s.n('ShaderNodeBsdfDiffuse', {0: (.02, .16, .18, 1)}).outputs[0], 2: s.n('ShaderNodeBsdfTransparent', {0: (.55, .78, .78, 1)}).outputs[0]}).outputs[0]
    sh = s.n('ShaderNodeMixShader', {0: lp.outputs['Is Camera Ray'], 1: sd, 2: sh}).outputs[0]
    M['water'] = s.out(sh)
    # rushing white water (spillway, jet, falls): attr st = (across, along - moving, foaminess)
    s = Sh('rush'); st = s.attr('st', 'Vector'); sp = s.n('ShaderNodeSeparateXYZ', {0: st})
    v2 = s.n('ShaderNodeCombineXYZ', {0: s.math('MULTIPLY', sp.outputs[0], 5.5), 1: s.math('MULTIPLY', sp.outputs[1], .42)}).outputs[0]
    a = s.noise(v2, 1., 4, .62, dist=.6); b = s.noise(s.scale(v2, (3, 2.2, 1)), 1.3, 3, .6)
    k = s.math('ADD', s.math('MULTIPLY', a, .65), s.math('MULTIPLY', b, .35)); fk = s.smooth(s.math('ADD', k, s.math('MULTIPLY', s.math('SUBTRACT', sp.outputs[2], .5), .55)), .43, .62)
    nb = s.bump(k, .8, .16); c = s.mix(fk, (.055, .36, .43), (.86, .94, .96))
    d = s.n('ShaderNodeBsdfDiffuse', {0: c, 'Normal': nb}).outputs[0]; gl = s.n('ShaderNodeBsdfGlossy', {0: (1, 1, 1, 1), 'Roughness': .16, 'Normal': nb}).outputs[0]
    M['rush'] = s.out(s.n('ShaderNodeMixShader', {0: .13, 1: d, 2: gl}).outputs[0])
    s = Sh('drops'); M['drops'] = s.out(s.n('ShaderNodeMixShader', {0: .25, 1: s.n('ShaderNodeBsdfDiffuse', {0: (.82, .92, .95, 1)}).outputs[0], 2: s.n('ShaderNodeBsdfGlossy', {0: (1, 1, 1, 1), 'Roughness': .15}).outputs[0]}).outputs[0])
    # cut face of the reservoir water
    s = Sh('sec_water'); p = s.pos(); dep = s.attr('dep'); r = s.n('ShaderNodeValToRGB', {0: dep}); e = r.color_ramp.elements
    e[0].position = 0; e[0].color = (.09, .60, .66, 1); e[1].position = 1; e[1].color = (.006, .085, .19, 1); e.new(.18).color = (.035, .44, .56, 1); e.new(.55).color = (.012, .22, .37, 1)
    tm = s.attr('tm'); ray = s.noise(s.n('ShaderNodeVectorMath', {0: s.scale(p, (0, 1.1, .16)), 1: s.n('ShaderNodeCombineXYZ', {0: s.math('MULTIPLY', tm, .35)}).outputs[0]}, operation='ADD').outputs[0], 1., 2)
    c = s.mix(s.math('MULTIPLY', s.smooth(ray, .5, .7), s.math('MULTIPLY', s.smooth(dep, .8, 0.), .45)), r.outputs[0], (.18, .72, .78))
    c = s.mix(s.smooth(dep, .012, .004), c, (.75, .95, .97))
    M['sec_water'] = s.out(s.n('ShaderNodeEmission', {0: c, 1: .95}).outputs[0], haze=False)
    return M
