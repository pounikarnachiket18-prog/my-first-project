"""The whole ship under way: old hull lines, every surface rebuilt; simulated ocean with foam and wake."""
from .deck import *
from .base import _new, _obj, _bump
import iclib.ship as OS
def _noink(o, w=0): o.modifiers.new('ink', 'TRIANGULATE'); return o      # placeholder for the old outline, removed after the build
OS.ink = _noink
def timber(name, tint, row=.30, length=5.5, size=1.3, val=1., sat=1., rough=.8, wet=False, seam=.9):
    """Planked skin: UV (along, up) in metres; every board has its own grain, tone and a tarred seam."""
    if name in M: return M[name]
    m, t, b = _new(name); uv = t.node('ShaderNodeTexCoord').outputs['UV']; br = t.node('ShaderNodeTexBrick'); t.set(br.inputs['Vector'], uv); br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = length; br.inputs['Row Height'].default_value = row; br.inputs['Mortar Size'].default_value = .011; br.inputs['Mortar Smooth'].default_value = .4; br.offset = .37
    br.inputs['Color1'].default_value = (0, 0, 0, 1); br.inputs['Color2'].default_value = (1, 1, 1, 1); br.inputs['Mortar'].default_value = (.5, .5, .5, 1); rid = t.node('ShaderNodeRGBToBW'); t.set(rid.inputs[0], br.outputs['Color']); gap = br.outputs['Fac']
    sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], uv); cv = t.node('ShaderNodeCombineXYZ'); t.set(cv.inputs[0], t.math('ADD', t.math('DIVIDE', sp.outputs[1], size), t.math('MULTIPLY', rid.outputs[0], 7.3))); t.set(cv.inputs[1], t.math('ADD', t.math('DIVIDE', sp.outputs[0], size), t.math('MULTIPLY', rid.outputs[0], 3.1)))
    def im(k, data): n = t.node('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{TEX}rough_wood_{k}.jpg', check_existing=True); t.l.new(cv.outputs[0], n.inputs[0]); (setattr(n.image.colorspace_settings, 'name', 'Non-Color') if data else None); return n.outputs[0]
    h = t.node('ShaderNodeHueSaturation'); t.set(h.inputs['Color'], im('col', 0)); h.inputs['Saturation'].default_value = sat; t.set(h.inputs['Value'], t.math('MULTIPLY', val, t.math('ADD', .72, t.math('MULTIPLY', rid.outputs[0], .55)))); st = t.noise(t.mapping(uv, (.35, .06, 1)), 3, 5, .8); g = t.node('ShaderNodeCombineColor'); k = t.math('ADD', .55, t.math('MULTIPLY', st, .85)); [t.set(g.inputs[i], k) for i in range(3)]
    c = t.mix(1, t.mix(1, h.outputs[0], hx(tint), 'MULTIPLY'), g.outputs[0], 'MULTIPLY'); t.set(b.inputs['Base Color'], t.mix(t.math('MULTIPLY', gap, seam), c, (.012, .009, .007, 1))); r = t.math('MULTIPLY', im('rough', 1), rough)
    if wet: r = t.math('MULTIPLY', r, t.ramp(t.noise(uv, .5, 4, .6), [(.42, (.30,)*3), (.60, (.9,)*3)]))
    t.set(b.inputs['Roughness'], r); d = t.node('ShaderNodeRGBToBW'); t.set(d.inputs[0], im('disp', 1)); _bump(t, b, t.math('SUBTRACT', t.math('MULTIPLY', d.outputs[0], .35), t.math('MULTIPLY', gap, 1.)), .02, .8); return m
def canvas():
    if 'canvas' in M: return M['canvas']
    m, t, b = _new('canvas'); uv = t.node('ShaderNodeTexCoord').outputs['UV']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], uv); u = t.math('ABSOLUTE', t.math('SUBTRACT', t.math('FRACT', t.math('DIVIDE', sp.outputs[0], .62)), .5)); seam = t.ramp(u, [(.44, (0,)*3), (.47, (1,)*3)]); v = _obj(t); n = t.noise(v, .8, 6, .7, .6); f = t.noise(v, 14, 4)
    c = t.mix(t.math('MULTIPLY', seam, .5), t.ramp(n, [(.3, hx('#a8977a')), (.62, hx('#e2d6ba'))]), hx('#7d6a4c')); t.set(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .9; b.inputs['Sheen Weight'].default_value = .2; _bump(t, b, t.math('ADD', t.math('MULTIPLY', n, 1.6), t.math('ADD', t.math('MULTIPLY', seam, .3), t.math('MULTIPLY', f, .15))), .10, .6)
    tr = t.node('ShaderNodeBsdfTranslucent'); t.set(tr.inputs[0], c); mx = t.node('ShaderNodeMixShader'); mx.inputs[0].default_value = .45; t.l.new(b.outputs[0], mx.inputs[1]); t.l.new(tr.outputs[0], mx.inputs[2]); o = [q for q in m.node_tree.nodes if q.type == 'OUTPUT_MATERIAL'][0]; t.l.new(mx.outputs[0], o.inputs[0]); return m
def brand_flag():
    p = TEX+'flag_justknowit.png'
    if not os.path.exists(p):
        from PIL import Image
        lg = Image.open(os.path.join(os.path.dirname(ROOT), 'impossible-camouflage', 'textures', 'logo_crop.png')).convert('RGB'); bg = lg.getpixel((3, 3)); im = Image.new('RGB', (1140, 600), bg); s = min(980/lg.width, 520/lg.height); lg = lg.resize((int(lg.width*s), int(lg.height*s)), Image.LANCZOS); im.paste(lg, ((1140-lg.width)//2, (600-lg.height)//2)); im.save(p)
    if 'bflag' in M: return M['bflag']
    m, t, b = _new('bflag'); n = t.node('ShaderNodeTexImage'); n.image = bpy.data.images.load(p, check_existing=True); t.l.new(n.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8; b.inputs['Sheen Weight'].default_value = .4; return m
class Vessel:
    def __init__(s, sails=True):
        K = s.K = OS.build(sails=sails); s.root = K['root']; [o.modifiers.remove(o.modifiers['ink']) for o in bpy.data.objects if 'ink' in o.modifiers]; iron = metal('iron', '#3b3836', .5, .6); brass = metal('brass', '#b9852f', .3, .6); ropem = cloth('hemp', '#a88452', rough=.95, sheen=.25, vary=.35, twill=False)
        hull = {'oak': timber('t_oak', '#a87048', val=1.15), 'darkoak': timber('t_dark', '#5b3a26'), 'ivory': timber('t_ivory', '#d9c9a0', val=1.5, sat=.45, seam=.5), 'copper': timber('t_cop', '#6b3a30', .5, 1.4), 'decking': timber('t_deck', '#b98a5c', .19, 4.2, 1.1, wet=True, val=1.1)}
        solid = {'oak': wood('spar'), 'darkoak': wood('dark'), 'ivory': pbr('w_ivory', 'rough_wood', .9, '#d9c9a0', uv=False, sat=.4, val=1.6), 'decking': pbr('w_deckb', 'rough_wood', 1.1, '#b98a5c', uv=False), 'trimred': pbr('w_trim', 'rough_wood', .8, '#9a2a20', uv=False, rough=.6, val=1.1), 'trimblue': pbr('w_blue', 'rough_wood', .8, '#28467e', uv=False, rough=.6), 'spar': pbr('w_sparb', 'rough_wood', .8, '#a8713f', uv=False, rough=.7), 'gold': metal('gilt', '#d79a30', .25, .4), 'iron': iron, 'rope': ropem, 'ropel': ropem, 'void': plain('void', '#ff8a2c', .9, emit=1.6), 'winglass': plain('window', '#ff9d3a', .3, emit=5.), 'lamp': plain('lampg', '#ffab45', emit=30.), 'sail': canvas(), 'flag': brand_flag()}
        solid['darkoak'] = pbr('w_darkb', 'rough_wood', .9, '#6b4129', uv=False, rough=.75); solid['oak'] = pbr('w_oakb', 'rough_wood', .9, '#a87048', uv=False)
        for o in list(bpy.data.objects):
            if o.type == 'FONT':
                b = 'SEA QUEEN'; o.data.body = b; o.data.materials.clear(); o.data.materials.append(solid['gold']); continue
            if o.type != 'MESH': continue
            uv = bool(o.data.uv_layers) and o.name.split('.')[0] in ('hull', 'deck', 'box')
            for i, m in enumerate(o.data.materials): 
                if m: o.data.materials[i] = (hull if uv and m.name in hull else solid).get(m.name, m)
            if o.name.startswith('box'):
                d = o.dimensions; b = o.modifiers.new('bv', 'BEVEL'); b.width = min(.025, max(.004, min(d)*.18)); b.segments = 2; b.limit_method = 'ANGLE'
            if o.name.split('.')[0] in ('sail', 'jib', 'spanker', 'flag'):
                if not o.data.uv_layers or o.name.startswith('jib') or o.name.startswith('spanker'):
                    l = o.data.uv_layers.new() if not o.data.uv_layers else o.data.uv_layers[0]; [setattr(l.data[q.index], 'uv', (o.data.vertices[q.vertex_index].co.x, o.data.vertices[q.vertex_index].co.z)) for q in o.data.loops]
                ss = o.modifiers.new('s', 'SUBSURF'); ss.render_levels = 1; ss.levels = 1
        s.lights = []
        for loc, pw in (((-23.6, 0, 6.4), 900), ((-8.0, 0, OS.deckz(-8.4)+1.7), 260), ((-13, 0, OS.deckz(-13)+1.9), 260), ((9.5, 0, OS.deckz(9)+2.3), 260), ((-1.0, -1.1, OS.deckz(-1)+2.3), 160)): l = bpy.data.lights.new('l', 'POINT'); l.energy = pw; l.color = hx('#ff9a3c')[:3]; l.shadow_soft_size = .12; o = link(bpy.data.objects.new('l', l), s.root); o.location = loc; s.lights.append((l, pw))
        for x, y, z in ((-8.0, 0, OS.deckz(-8.4)+1.7), (-13, 0, OS.deckz(-13)+1.9), (9.5, 0, OS.deckz(9)+2.3), (-1.0, -1.1, OS.deckz(-1)+2.3)): lantern((x, y, z-.2), 0, s.root, True, s=1.7)
        tx = bpy.data.textures.new('gust', 'CLOUDS'); tx.noise_scale = 2.6; s.wind = empty('wind')
        for o in list(bpy.data.objects):
            k = o.name.split('.')[0]
            if k not in ('sail', 'jib', 'spanker', 'flag'): continue
            vg = o.vertex_groups.new(name='free'); xs = [v.co.x for v in o.data.vertices]; x0, x1 = min(xs), max(xs)
            for v in o.data.vertices: vg.add([v.index], ((v.co.x-x0)/(x1-x0))**.8 if k == 'flag' else .25+.75*(v.co.x-x0)/(x1-x0+1e-6), 'REPLACE')
            d = o.modifiers.new('wind', 'DISPLACE'); d.texture = tx; d.texture_coords = 'OBJECT'; d.texture_coords_object = s.wind; d.strength = 1.1 if k == 'flag' else .40; d.mid_level = .5; d.vertex_group = 'free'
    def at(s, pos, t, amp=1.):
        s.root.location = (pos[0], pos[1], .35*amp*math.sin(t*1.05)); s.root.rotation_euler = (R(2.6*amp*math.sin(t*.85+.6)), R(1.3*amp*math.sin(t*1.05+1.2)), 0); s.wind.location = (t*3.2, t*.7, t*.5); s.K['wheel'].rotation_euler = (R(18*math.sin(t*.8)), 0, 0)
        for i, (l, p) in enumerate(s.lights): l.energy = p*(1+.10*math.sin(t*11+i*2)+.07*math.sin(t*17.3+i))
class Ocean:
    def __init__(s, ship=None, size=150, rep=4, res=14, scale=1.5, night=True, centre=(0, 0)):
        o = s.o = mesh('ocean', [(0, 0, 0), (1, 0, 0), (0, 1, 0)], [(0, 1, 2)]); m = s.m = o.modifiers.new('o', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x = rep; m.repeat_y = rep; m.resolution = res; m.viewport_resolution = res; m.spatial_size = size; m.wave_scale = scale; m.choppiness = 1.25; m.wind_velocity = 11; m.wave_alignment = .35; m.wave_direction = R(200); m.random_seed = 4; m.use_foam = True; m.foam_layer_name = 'foam'; m.foam_coverage = 0
        o.location = (centre[0]-size*(rep-1)/2, centre[1]-size*(rep-1)/2, 0)
        mt, t, b = _new('oceanm'); g = t.node('ShaderNodeNewGeometry'); P = g.outputs['Position']; fo = t.node('ShaderNodeAttribute', attribute_name='foam'); f = t.node('ShaderNodeRGBToBW'); t.set(f.inputs[0], fo.outputs['Color']); fine = t.noise(P, 1.1, 9, .8, .68); lace = t.noise(P, .33, 7, 1.4, .62)
        k = t.math('MULTIPLY', t.ramp(f.outputs[0], [(.30, (0,)*3), (1., (.8,)*3)]), t.ramp(fine, [(.44, (0,)*3), (.62, (1,)*3)]))
        if ship:
            tc = t.node('ShaderNodeTexCoord', object=ship.root); sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], tc.outputs['Object']); x, y = sp.outputs[0], t.math('ABSOLUTE', sp.outputs[1])
            def sm(v, a, c_): return t.ramp(t.math('DIVIDE', t.math('SUBTRACT', v, a), c_-a, True), [(0, (0,)*3), (1, (1,)*3)])
            aft = t.math('MAXIMUM', t.math('SUBTRACT', 18, x), 0); wid = t.math('ADD', 1.2, t.math('MULTIPLY', t.math('POWER', aft, .62), .82)); q = t.math('DIVIDE', y, wid); arm = t.math('MULTIPLY', sm(q, .62, .98), sm(q, 1.28, 1.0)); core_ = t.math('MULTIPLY', sm(q, .75, .30), sm(x, -19, -24)); fade = t.math('EXPONENT', t.math('MULTIPLY', aft, -.020)); w = t.math('MULTIPLY', t.math('MULTIPLY', t.math('MAXIMUM', arm, t.math('MULTIPLY', core_, .9)), fade), sm(x, 20.5, 17.5)); w = t.math('MULTIPLY', w, t.ramp(t.math('ADD', t.math('MULTIPLY', lace, .5), t.math('MULTIPLY', fine, .5)), [(.40, (0,)*3), (.56, (1,)*3)])); k = t.math('MAXIMUM', k, t.math('MULTIPLY', w, 1.4), True)
        t.set(b.inputs['Base Color'], t.mix(k, hx('#0a2f42' if night else '#0a3f55'), hx('#9fb6c2'))); t.set(b.inputs['Roughness'], t.math('ADD', .13, t.math('MULTIPLY', k, .70))); b.inputs['IOR'].default_value = 1.33; _bump(t, b, t.math('ADD', t.math('ADD', t.noise(P, .8, 8, .5, .62), t.math('MULTIPLY', k, .35)), t.math('MULTIPLY', t.noise(P, 4.5, 4), .10)), .32, .75); o.data.materials.append(mt)
        far = plain('farsea', '#03131d', .22); [box((2400, 1100, .1), (centre[0], centre[1]+sg*(size*rep/2+548), -.35), far) for sg in (-1, 1)]
    def at(s, t): s.m.time = t*1.0+3
