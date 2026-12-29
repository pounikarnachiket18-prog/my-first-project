import bpy
from mesh import *
M = {}
def simple(name, col, rough=.5, metal=0., spec=.5, coat=0., bump=None, **kw):
    s = Sh(name); nr = s.bump(s.noise(s.objco(), bump[0], 3), bump[1], bump[2]) if bump else None; b = s.n('ShaderNodeBsdfPrincipled', {'Base Color': (*col, 1), 'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec, 'Coat Weight': coat, 'Coat Roughness': .06, 'Normal': nr, **kw}); M[name] = s.out(b.outputs[0], haze=False)
def heat_col(s, f):      # 0 dull red .. 1 yellow-white
    r = s.n('ShaderNodeValToRGB', {0: f}); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.35, .008, .002, 1); e[1].position = 1; e[1].color = (1, .40, .07, 1); e.new(.35).color = (1, .06, .008, 1); e.new(.7).color = (1, .16, .012, 1); return r.outputs[0]
def build():
    simple('body', (.83, .845, .85), .26, coat=1.); simple('door', (.87, .885, .89), .17, coat=1.); simple('liner', (.86, .90, .92), .32); simple('black', (.012, .012, .014), .38); simple('rubber', (.02, .02, .022), .7)
    simple('chrome', (.85, .86, .88), .12, 1.); simple('steel', (.72, .73, .75), .22, 1., bump=(260, .05, .002)); simple('brass', (.86, .58, .22), .22, 1.); simple('copper', (.92, .42, .24), .2, 1.); simple('dark', (.035, .037, .042), .5)
    simple('teal', (.62, .54, .40), .32, coat=.4); simple('cream', (.80, .72, .58), .4); simple('clay', (.50, .20, .10), .75, bump=(40, .3, .004)); simple('mari', (1., .30, .015), .7); simple('mari2', (1., .62, .03), .7); simple('leaf', (.05, .20, .03), .5); simple('red', (.62, .02, .02), .3, coat=.6)
    simple('milk', (.93, .92, .88), .25, coat=.5); simple('juice', (.95, .36, .02), .18, coat=.6); simple('sauce', (.55, .02, .01), .2, coat=.6); simple('grn', (.10, .38, .08), .25, coat=.6); simple('paper', (.90, .89, .84), .8); simple('ink', (.05, .06, .12), .7); simple('winding', (.80, .30, .10), .28, 1.)
    simple('egg', (.72, .48, .32), .5); simple('grey', (.36, .38, .40), .45); simple('white', (.86, .86, .84), .4)
    for n, c, r in (('glass', (.92, .98, .98), .02), ('jar', (.96, .98, .98), .03)):
        s = Sh(n); g = s.n('ShaderNodeBsdfGlossy', {0: (1, 1, 1, 1), 'Roughness': r}).outputs[0]; t = s.n('ShaderNodeBsdfTransparent', {0: (*c, 1)}).outputs[0]; f = s.math('ADD', s.math('MULTIPLY', s.n('ShaderNodeLayerWeight', {0: .35}).outputs['Facing'], .55), .05); M[n] = s.out(s.n('ShaderNodeMixShader', {0: f, 1: t, 2: g}).outputs[0], haze=False)
    def tx(n, tex, sc, val=1., rough=None, bump=.4, dist=.004, sat=1., coat=0., tint=None):
        s = Sh(n); p = s.scale(s.pos(), sc); c = s.img(tex, p, box=True); c = s.tint(c, tint, .8) if tint else c; c = s.hsv(c, .5, sat, val); r = s.img(tex, p, 'rough', box=True) if rough is None else rough
        b = s.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': r, 'Coat Weight': coat, 'Coat Roughness': .08, 'Normal': s.bump(s.n('ShaderNodeRGBToBW', {0: s.img(tex, p, box=True)}).outputs[0], bump, dist)}); M[n] = s.out(b.outputs[0], haze=False)
    tx('floor', 'floor_tiles_06', .55, .9, .16, .1, coat=.6); tx('granite', 'granite_tile_04', .9, .16, .1, 0, coat=1.); tx('wood', 'oak_veneer_01', .8, .62, .35, .2); tx('wall', 'beige_wall_001', .5, .42, .8, .5, sat=1.15, tint=(1.5, 1.12, .80))
    # glazed hand-made tiles, every one slightly different
    s = Sh('tile'); p = s.pos(); x = s.n('ShaderNodeSeparateXYZ', {0: p}); v = s.n('ShaderNodeCombineXYZ', {0: x.outputs[0], 1: x.outputs[2]}).outputs[0]; b = s.n('ShaderNodeTexBrick', {'Vector': v, 'Color1': (.10, .33, .33, 1), 'Color2': (.20, .47, .43, 1), 'Mortar': (.62, .56, .46, 1), 'Scale': 1., 'Mortar Size': .0022, 'Mortar Smooth': .3, 'Brick Width': .15, 'Row Height': .075}); h = s.math('SUBTRACT', s.math('MULTIPLY', s.noise(p, 14, 2), .5), b.outputs['Fac']); M['tile'] = s.out(s.n('ShaderNodeBsdfPrincipled', {'Base Color': b.outputs[0], 'Roughness': .14, 'Coat Weight': .7, 'Normal': s.bump(h, .5, .003)}).outputs[0], haze=False)
    # condenser pipes: heat runs from the top (hot gas in) down; value HEAT sets how hot
    s = Sh('coil'); z = s.n('ShaderNodeSeparateXYZ', {0: s.objco()}).outputs[2]; H = s.val('HEAT', 1.); f = s.math('MULTIPLY', s.math('ADD', s.math('MULTIPLY', s.smooth(z, .2, 1.55), .55), s.math('MULTIPLY', s.noise(s.objco(), 6, 2), .5)), H, clamp=True); M['coil'] = s.out(s.bsdf((.02, .02, .02), .4, emit=heat_col(s, f), es=s.math('MULTIPLY', H, 3.4)), haze=False)
    s = Sh('panel'); H = s.val('HEAT', 1.); f = s.math('MULTIPLY', s.noise(s.objco(), 3.2, 3), H); M['panel'] = s.out(s.bsdf((.05, .05, .055), .5, emit=heat_col(s, s.math('MULTIPLY', f, .6)), es=s.math('MULTIPLY', H, .5)), haze=False)
    s = Sh('hotcop'); M['hotcop'] = s.out(s.bsdf((.9, .35, .15), .25, 1., emit=(1, .09, .006), es=2.2), haze=False)
    s = Sh('coldcop'); M['coldcop'] = s.out(s.bsdf((.75, .85, .95), .35, .6, emit=(.05, .35, 1), es=.9, nrm=s.bump(s.noise(s.objco(), 300, 3), .6, .002)), haze=False)
    for n, c, e in (('ember', (1, .16, .012), 9), ('frost', (.10, .50, 1), 6), ('lamp', (1, .50, .18), 14), ('cabin', (.80, .92, 1), 9), ('gasF', (.08, .30, 1), 14)):
        s = Sh(n); M[n] = s.out(s.n('ShaderNodeEmission', {0: (*c, 1), 1: e}).outputs[0], haze=False)
    # flowing air: soft streaks on ribbons (st = along, across, seed)
    for n, a, b, e in (('heat', (1, .045, .003), (1, .24, .02), 1.5), ('cool', (.01, .16, 1), (.10, .55, 1), 1.0)):
        s = Sh(n); st = s.n('ShaderNodeAttribute', attribute_name='st').outputs['Vector']; x = s.n('ShaderNodeSeparateXYZ', {0: st}); fl = s.val('AIR', 0.); P = s.n('ShaderNodeCombineXYZ', {0: s.math('MULTIPLY', s.math('SUBTRACT', x.outputs[0], fl), 1.6), 1: s.math('MULTIPLY', x.outputs[1], 1.3), 2: s.math('MULTIPLY', x.outputs[2], 17.)}).outputs[0]; k = s.smooth(s.noise(P, 1.5, 5, .62, dist=1.6), .40, .80)
        ed = s.math('MULTIPLY', s.smooth(x.outputs[1], 0, .5), s.smooth(x.outputs[1], 1, .5)); en = s.math('MULTIPLY', s.smooth(x.outputs[0], 0, .18), s.smooth(x.outputs[0], 1, .55)); al = s.math('MULTIPLY', s.math('MULTIPLY', k, ed), s.math('MULTIPLY', en, s.val('AMT_' + n, .42)))
        M[n] = s.out(s.n('ShaderNodeMixShader', {0: al, 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: s.n('ShaderNodeEmission', {0: s.mix(k, a, b), 1: e}).outputs[0]}).outputs[0], haze=False)
    s = Sh('sky'); z = s.n('ShaderNodeSeparateXYZ', {0: s.pos()}).outputs[2]; r = s.n('ShaderNodeValToRGB', {0: s.smooth(z, .6, 3.4)}); e = r.color_ramp.elements; e[0].color = (1, .30, .10, 1); e[1].color = (.05, .10, .34, 1); e.new(.35).color = (.75, .22, .26, 1); M['sky'] = s.out(s.n('ShaderNodeEmission', {0: r.outputs[0], 1: 1.6}).outputs[0], haze=False)
    s = Sh('city'); p = s.pos(); v = s.n('ShaderNodeTexVoronoi', {'Vector': s.scale(p, (1, 0, .8)), 'Scale': 5., 'Randomness': .6}); M['city'] = s.out(s.n('ShaderNodeEmission', {0: s.mix(s.smooth(v.outputs['Distance'], .16, .10), (.022, .020, .045), (1, .55, .2)), 1: 1.3}).outputs[0], haze=False)
