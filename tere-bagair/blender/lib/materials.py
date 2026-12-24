import bpy, os
TEX = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "textures")
def new(name):
    m = bpy.data.materials.get(name)
    if m: return m, None, None
    m = bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); return m, nt, b
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)
def N(nt, t, **k):
    n = nt.nodes.new(t)
    for a, v in k.items(): setattr(n, a, v)
    return n
def val(n, **k):
    for a, v in k.items(): n.inputs[a.replace("_", " ")].default_value = v
    return n
def mix(nt, a, b, f, mode='MIX'):
    n = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type=mode)
    for s, v in ((n.inputs[6], a), (n.inputs[7], b), (n.inputs[0], f)):
        if hasattr(v, "links"): nt.links.new(v, s)
        else: s.default_value = (*v, 1) if isinstance(v, (tuple, list)) and len(v) == 3 else v
    return n.outputs[2]
def attr(nt, name): return N(nt, 'ShaderNodeAttribute', attribute_name=name)
def noise(nt, scale, detail=3, vec=None, rough=.5):
    n = N(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    if vec: nt.links.new(vec, n.inputs['Vector'])
    return n
def ramp(nt, src, stops):
    r = N(nt, 'ShaderNodeValToRGB'); nt.links.new(src, r.inputs[0]); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1) if len(c) == 3 else c
    return r.outputs[0]
def bump(nt, h, strength, dist, prev=None):
    b = N(nt, 'ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist; nt.links.new(h, b.inputs['Height'])
    if prev: nt.links.new(prev, b.inputs['Normal'])
    return b.outputs[0]
def image(nt, file, vec, non=False, box=True):
    i = N(nt, 'ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.abspath(os.path.join(TEX, file)), check_existing=True)
    if non: i.image.colorspace_settings.name = 'Non-Color'
    if box: i.projection = 'BOX'; i.projection_blend = .3
    if vec: nt.links.new(vec, i.inputs[0])
    return i.outputs[0]
def scaled(nt, v, s):
    m = N(nt, 'ShaderNodeVectorMath', operation='SCALE'); nt.links.new(v, m.inputs[0]); m.inputs['Scale'].default_value = s; return m.outputs[0]

def simple(name, col, rough=.6, metal=0, sheen=0):
    m, nt, b = new(name)
    if nt: val(b, Base_Color=(*col, 1), Roughness=rough, Metallic=metal); b.inputs['Sheen Weight'].default_value = sheen
    return m

def skin(nm, sp):
    m, nt, b = new(nm+"_skin")
    if not nt: return m
    L = nt.links; base = srgb(sp["skin"]); pink = srgb(sp["blush"]); rc = attr(nt, "rest_position").outputs['Vector']
    n = noise(nt, 38, 4, rc); tex = None
    if sp.get("skinmap"):
        i = N(nt, 'ShaderNodeTexImage'); i.image = bpy.data.images.load(sp["skinmap"], check_existing=True); tex = i.outputs[0]
        g = N(nt, 'ShaderNodeRGBToBW'); L.new(tex, g.inputs[0]); lo, hi = sp.get("skinrange", (.12, .62))
        c = mix(nt, tex, ramp(nt, g.outputs[0], [(lo, tuple(x*.26 for x in base)), ((lo+hi)/2, tuple(x*.80 for x in base)), (hi, tuple(min(1, x*1.16) for x in base))]), sp.get("tone", .82))
    else: c = mix(nt, base, tuple(x*.86 for x in base), ramp(nt, n.outputs[0], [(.42, (0,0,0)), (.68, (1,1,1))]))
    if sp.get("freckle"):
        f = noise(nt, 420, 1, rc); f2 = noise(nt, 40, 1, rc)
        mk = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(ramp(nt, f.outputs[0], [(.60, (0,0,0)), (.68, (1,1,1))]), mk.inputs[0]); L.new(attr(nt, "blush").outputs['Fac'], mk.inputs[1])
        mk2 = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(mk.outputs[0], mk2.inputs[0]); mk2.inputs[1].default_value = sp["freckle"]
        c = mix(nt, c, srgb("#a8653c"), mk2.outputs[0])
    bl = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(attr(nt, "blush").outputs['Fac'], bl.inputs[0]); bl.inputs[1].default_value = sp.get("blush_amt", .6)
    c = mix(nt, c, pink, bl.outputs[0])
    lp = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(attr(nt, "lipmask").outputs['Fac'], lp.inputs[0]); lp.inputs[1].default_value = sp.get("lip_amt", .7)
    c = mix(nt, c, srgb(sp["lip"]), lp.outputs[0])
    if sp.get("scalp"):
        sm = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(attr(nt, "scalpmask").outputs['Fac'], sm.inputs[0]); sm.inputs[1].default_value = .75
        c = mix(nt, c, srgb(sp["scalp"]), sm.outputs[0])
    if sp.get("stubble"):
        sm = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(attr(nt, "stubble").outputs['Fac'], sm.inputs[0]); sm.inputs[1].default_value = sp["stubble"]; c = mix(nt, c, srgb("#1c1512"), sm.outputs[0])
    L.new(c, b.inputs['Base Color'])
    val(b, Roughness=sp.get('rough', .46), Subsurface_Weight=.16, Subsurface_Scale=.008); b.inputs['Subsurface Radius'].default_value = (1, .32, .18)
    b.inputs['Specular IOR Level'].default_value = .38
    pn = noise(nt, 1300, 2, rc); nor = bump(nt, pn.outputs[0], .16, .0006)
    if tex: nor = bump(nt, g.outputs[0], .28, .0016, nor)
    if sp.get("wrinkle"):
        sx = N(nt, 'ShaderNodeSeparateXYZ'); L.new(rc, sx.inputs[0]); wn = noise(nt, 14, 2, rc)
        for mask, src, fr, wob, dist in (("wrinkle", 2, 560, 5.5, .0022), ("crow", 2, 900, 4, .0014)):
            q = N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L.new(wn.outputs[0], q.inputs[0]); q.inputs[1].default_value = wob; z = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(sx.outputs[src], z.inputs[0]); z.inputs[1].default_value = fr; L.new(z.outputs[0], q.inputs[2])
            si = N(nt, 'ShaderNodeMath', operation='SINE'); L.new(q.outputs[0], si.inputs[0]); r = ramp(nt, si.outputs[0], [(.0, (0,)*3), (.22, (1,)*3)]); inv = N(nt, 'ShaderNodeMath', operation='SUBTRACT'); inv.inputs[0].default_value = 1; L.new(r, inv.inputs[1])
            k = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(inv.outputs[0], k.inputs[0]); L.new(attr(nt, mask).outputs['Fac'], k.inputs[1]); nor = bump(nt, k.outputs[0], -.7*sp["wrinkle"], dist, nor)
    L.new(nor, b.inputs['Normal'])
    return m

def eye(nm, iris):
    m, nt, b = new(nm+"_eye")
    if not nt: return m
    L = nt.links; tc = N(nt, 'ShaderNodeTexCoord'); s = N(nt, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], s.inputs[0])
    # radial distance from gaze axis (-Y), unit sphere
    r = N(nt, 'ShaderNodeCombineXYZ'); L.new(s.outputs[0], r.inputs[0]); L.new(s.outputs[2], r.inputs[1])
    ln = N(nt, 'ShaderNodeVectorMath', operation='LENGTH'); L.new(r.outputs[0], ln.inputs[0]); rad = ln.outputs['Value']
    fr = N(nt, 'ShaderNodeMath', operation='LESS_THAN'); L.new(s.outputs[1], fr.inputs[0]); fr.inputs[1].default_value = 0
    i1 = srgb(iris); dark = tuple(x*.25 for x in i1); lite = tuple(min(1, x*1.9+.03) for x in i1)
    k = .56
    ir = ramp(nt, rad, [(0, (.004,)*3), (.43*k, (.004,)*3), (.47*k, lite), (.72*k, i1), (.95*k, dark), (1.02*k, dark), (1.10*k, (.80, .775, .74))])
    st = N(nt, 'ShaderNodeTexGradient', gradient_type='RADIAL'); L.new(r.outputs[0], st.inputs[0])
    w = noise(nt, 60, 2); 
    cb = N(nt, 'ShaderNodeCombineXYZ'); L.new(st.outputs[1], cb.inputs[0]); L.new(cb.outputs[0], w.inputs['Vector'])
    fibre = mix(nt, ir, (1.0, 1.0, 1.0), .0)
    fm = N(nt, 'ShaderNodeMapRange'); L.new(w.outputs[0], fm.inputs[0]); fm.inputs[1].default_value = .3; fm.inputs[2].default_value = .7; fm.inputs[3].default_value = .72; fm.inputs[4].default_value = 1.15
    vv = N(nt, 'ShaderNodeVectorMath', operation='SCALE'); L.new(fibre, vv.inputs[0]); L.new(fm.outputs[0], vv.inputs['Scale'])
    inn = N(nt, 'ShaderNodeMath', operation='LESS_THAN'); L.new(rad, inn.inputs[0]); inn.inputs[1].default_value = 1.0*k
    c = mix(nt, ir, vv.outputs[0], inn.outputs[0]); c = mix(nt, (.78, .75, .71), c, fr.outputs[0])
    L.new(c, b.inputs['Base Color']); val(b, Roughness=.35, Coat_Weight=1.0, Coat_Roughness=.03)
    return m

def cloth(name, col, kind="plain", col2=None, rough=.85, scale=1.0, sheen=.25, soft=0.):
    """uses the 'rco' rest-coordinate attribute (metres) so pattern sticks to the garment"""
    m, nt, b = new(name)
    if not nt: return m
    L = nt.links; rc = attr(nt, "rco").outputs['Vector']; c1 = srgb(col); c2 = srgb(col2) if col2 else tuple(x*.7 for x in c1)
    n = noise(nt, 7, 4, rc); c = mix(nt, c1, tuple(x*.80 for x in c1), ramp(nt, n.outputs[0], [(.38, (0,0,0)), (.72, (1,1,1))]))
    s = N(nt, 'ShaderNodeSeparateXYZ'); L.new(rc, s.inputs[0]); nor = None
    ang = N(nt, 'ShaderNodeMath', operation='ADD'); L.new(s.outputs[0], ang.inputs[0]); 
    def sinw(src, f, ph=0):
        a = N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L.new(src, a.inputs[0]); a.inputs[1].default_value = f; a.inputs[2].default_value = ph
        q = N(nt, 'ShaderNodeMath', operation='SINE'); L.new(a.outputs[0], q.inputs[0]); return q.outputs[0]
    if kind in ("knit", "rib"):
        # chunky knit: columns in x (+y), chevron stitches in z
        xy = N(nt, 'ShaderNodeMath', operation='ADD'); L.new(s.outputs[0], xy.inputs[0]); L.new(s.outputs[1], xy.inputs[1])
        f = 560/scale
        colm = sinw(xy.outputs[0], f if kind == "knit" else f*.55); ab = N(nt, 'ShaderNodeMath', operation='ABSOLUTE'); L.new(colm, ab.inputs[0])
        ph = N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L.new(ab.outputs[0], ph.inputs[0]); ph.inputs[1].default_value = 1.6
        zz = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(s.outputs[2], zz.inputs[0]); zz.inputs[1].default_value = 760/scale; L.new(zz.outputs[0], ph.inputs[2])
        st = N(nt, 'ShaderNodeMath', operation='SINE'); L.new(ph.outputs[0], st.inputs[0])
        h = N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L.new(ab.outputs[0], h.inputs[0]); h.inputs[1].default_value = 1.0 if kind == "knit" else 2.0
        hh = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(st.outputs[0], hh.inputs[0]); hh.inputs[1].default_value = .35 if kind == "knit" else .1; L.new(hh.outputs[0], h.inputs[2])
        nor = bump(nt, h.outputs[0], .55*(1-.5*soft), .004*scale)
        c = mix(nt, tuple(x*(.62+.26*soft) for x in c1), c, ramp(nt, h.outputs[0], [(.05, (0,0,0)), (.6, (1,1,1))]))
    elif kind == "quilt":
        q = sinw(s.outputs[2], 3.1416*2/.075); a = N(nt, 'ShaderNodeMath', operation='ABSOLUTE'); q = sinw(s.outputs[2], 3.1416/.062); L.new(q, a.inputs[0])
        pw = N(nt, 'ShaderNodeMath', operation='POWER'); L.new(a.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = .35
        nor = bump(nt, pw.outputs[0], .9, .012); cr = noise(nt, 60, 3, rc); nor = bump(nt, cr.outputs[0], .35, .004, nor)
    elif kind == "tweed":
        t = image(nt, "poly_wool_herringbone_col.jpg", scaled(nt, rc, 2.2/scale)); g = N(nt, 'ShaderNodeRGBToBW'); L.new(t, g.inputs[0])
        c = mix(nt, c2, c1, ramp(nt, g.outputs[0], [(.10, (0,0,0)), (.45, (1,1,1))])); nor = bump(nt, g.outputs[0], .3, .003)
    elif kind == "cord":
        a = N(nt, 'ShaderNodeMath', operation='ADD'); L.new(s.outputs[0], a.inputs[0]); L.new(s.outputs[1], a.inputs[1]); q = sinw(a.outputs[0], 900/scale)
        nor = bump(nt, q, .35, .003); c = mix(nt, c, tuple(x*.65 for x in c1), ramp(nt, q, [(.0, (1,1,1)), (.35, (0,0,0))]))
    elif kind == "sprig":
        v = N(nt, 'ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 17/scale; v.inputs['Randomness'].default_value = .55; L.new(rc, v.inputs['Vector'])
        dt = ramp(nt, v.outputs['Distance'], [(.20, (1,1,1)), (.24, (0,0,0))]); c = mix(nt, c, c2, dt)
        ring = ramp(nt, v.outputs['Distance'], [(.06, (1,1,1)), (.09, (0,0,0))]); c = mix(nt, c, srgb("#e8b84a"), ring)
        w = noise(nt, 900, 1, rc); nor = bump(nt, w.outputs[0], .15, .001)
    elif kind == "cotton":
        xy = N(nt, 'ShaderNodeMath', operation='ADD'); L.new(s.outputs[0], xy.inputs[0]); L.new(s.outputs[1], xy.inputs[1]); a1, a2 = sinw(xy.outputs[0], 3600), sinw(s.outputs[2], 3600)
        h = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(a1, h.inputs[0]); L.new(a2, h.inputs[1]); nor = bump(nt, h.outputs[0], .30, .0010)
        cr = noise(nt, 16, 6, rc, .62); nor = bump(nt, cr.outputs[0], .55, .012, nor); sl = noise(nt, 240, 3, rc); nor = bump(nt, sl.outputs[0], .18, .0012, nor)
        if col2:
            v = N(nt, 'ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 26/scale; v.inputs['Randomness'].default_value = .0; L.new(rc, v.inputs['Vector']); c = mix(nt, c, c2, ramp(nt, v.outputs['Distance'], [(.10, (1,1,1)), (.125, (0,0,0))]))
    else:
        w = noise(nt, 700, 2, rc); nor = bump(nt, w.outputs[0], .25, .0015)
    if kind in ("knit", "rib", "tweed"):
        fz = noise(nt, 1500, 2, rc); nor = bump(nt, fz.outputs[0], .2, .0015, nor)
    L.new(c, b.inputs['Base Color']); L.new(nor, b.inputs['Normal']); val(b, Roughness=rough); b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .4
    return m

def leather(name, col):
    m, nt, b = new(name)
    if not nt: return m
    L = nt.links; rc = attr(nt, "rco").outputs['Vector']; c1 = srgb(col); n = noise(nt, 18, 5, rc)
    L.new(mix(nt, tuple(x*.45 for x in c1), c1, ramp(nt, n.outputs[0], [(.3, (0,0,0)), (.6, (1,1,1))])), b.inputs['Base Color'])
    g = noise(nt, 260, 3, rc); L.new(bump(nt, g.outputs[0], .25, .002), b.inputs['Normal']); val(b, Roughness=.48); b.inputs['Specular IOR Level'].default_value = .5
    return m

def hairmat(name, col, tipcol=None, grey=0, rough=.32):
    m, nt, b = new(name)
    if not nt: return m
    L = nt.links; nt.nodes.remove(b); h = N(nt, 'ShaderNodeBsdfHairPrincipled'); h.model = 'CHIANG'; h.parametrization = 'COLOR'
    hi = N(nt, 'ShaderNodeHairInfo'); c1 = srgb(col); c2 = srgb(tipcol or col)
    c = mix(nt, c1, c2, hi.outputs['Intercept'])
    rd = ramp(nt, hi.outputs['Random'], [(0, (.70,)*3), (1, (1.25,)*3)]); c = mix(nt, c, rd, 1.0, 'MULTIPLY')
    if grey: c = mix(nt, c, srgb("#d9d4c8"), ramp(nt, hi.outputs['Random'], [(max(0, 1-grey-.04), (0,0,0)), (min(1, 1-grey+.04), (1,1,1))]))
    L.new(c, h.inputs['Color']); h.inputs['Roughness'].default_value = rough; h.inputs['Radial Roughness'].default_value = .5
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); L.new(h.outputs[0], out.inputs[0]); return m

def stitched_logo(m, cx, cz, w):
    """Just KnowIt embroidery on the front of a garment, fixed to rest coordinates (metres)"""
    nt = m.node_tree
    if m.get("logo"): return
    m["logo"] = 1; L = nt.links; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); rc = attr(nt, "rco").outputs['Vector']; s = N(nt, 'ShaderNodeSeparateXYZ'); L.new(rc, s.inputs[0]); h = w*342/791; c = N(nt, 'ShaderNodeCombineXYZ')
    for k, (src, ce, d) in enumerate(((s.outputs[0], cx, w), (s.outputs[2], cz, h))):
        a = N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L.new(src, a.inputs[0]); a.inputs[1].default_value = 1/d; a.inputs[2].default_value = .5-ce/d; L.new(a.outputs[0], c.inputs[k])
    i = N(nt, 'ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.abspath(os.path.join(TEX, "..", "brand", "justknowit-white.png")), check_existing=True); i.extension = 'CLIP'; L.new(c.outputs[0], i.inputs[0])
    f = N(nt, 'ShaderNodeMath', operation='LESS_THAN'); L.new(s.outputs[1], f.inputs[0]); f.inputs[1].default_value = -.02; g = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(f.outputs[0], g.inputs[0]); L.new(i.outputs['Alpha'], g.inputs[1])
    old = b.inputs['Base Color'].links[0].from_socket; L.new(mix(nt, old, srgb("#f2ead6"), g.outputs[0]), b.inputs['Base Color']); on = b.inputs['Normal'].links[0].from_socket; L.new(bump(nt, g.outputs[0], .5, .002, on), b.inputs['Normal'])
