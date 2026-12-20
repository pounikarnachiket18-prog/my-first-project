"""Procedural materials: limestone, mud, water, skin, cloth, hair, wetsuit, etc."""
import bpy, math

_cache = {}

class G:
    """Tiny node-graph helper."""
    def __init__(self, name, blend=None):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True
        self.nt = self.m.node_tree; self.nt.nodes.clear()
        self.out = self.n("ShaderNodeOutputMaterial")
        if blend:
            try: self.m.surface_render_method = blend
            except Exception: pass
    def n(self, t, **kw):
        node = self.nt.nodes.new(t)
        for k, v in kw.items():
            if k.startswith("i_"):
                key = k[2:].replace("__", " ")
                node.inputs[key].default_value = v
            else:
                setattr(node, k, v)
        return node
    def l(self, a, b):
        self.nt.links.new(a, b)
    def bsdf(self, **kw):
        b = self.n("ShaderNodeBsdfPrincipled")
        for k, v in kw.items(): b.inputs[k.replace("_", " ")].default_value = v
        return b
    def ramp(self, fac, stops):
        r = self.n("ShaderNodeValToRGB"); cr = r.color_ramp
        cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
        cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
        for p, c in stops[1:-1]:
            e = cr.elements.new(p); e.color = (*c, 1)
        self.l(fac, r.inputs[0]); return r
    def noise(self, scale, detail=6, rough=0.6, coord=None, dim='3D', w=None):
        nz = self.n("ShaderNodeTexNoise", i_Scale=scale, i_Detail=detail, i_Roughness=rough)
        if w is not None:
            nz.noise_dimensions = '4D'; nz.inputs['W'].default_value = w
        if coord is not None: self.l(coord, nz.inputs['Vector'])
        return nz
    def coord(self, kind="Object"):
        tc = self.n("ShaderNodeTexCoord"); return tc.outputs[kind]
    def done(self, shader, volume=None, disp=None):
        if shader is not None: self.l(shader.outputs[0], self.out.inputs['Surface'])
        if volume is not None: self.l(volume.outputs[0], self.out.inputs['Volume'])
        return self.m

def cached(fn):
    def w(*a, **k):
        key = (fn.__name__, a, tuple(sorted(k.items())))
        if key not in _cache or _cache[key].name not in bpy.data.materials:
            _cache[key] = fn(*a, **k)
        return _cache[key]
    return w

def _photo():
    import os
    if os.environ.get("MAT_STYLE", "photo") != "photo": return None
    from . import ph
    return ph if ph.available() else None

@cached
def limestone(tint=(0.42, 0.36, 0.29), wet=0.5, scale=1.0, name="Limestone", rough_add=0.12):
    P = _photo()
    if P: return P.cave_rock(tint=tint, wet=wet, scale=scale, name=name, rough_add=rough_add)
    g = G(name); co = g.coord("Object")
    n1 = g.noise(1.2 * scale, 8, 0.65, co)
    vor = g.n("ShaderNodeTexVoronoi", i_Scale=3.0 * scale, i_Randomness=1.0); g.l(g.noise(0.8 * scale, 2, 0.5, co).outputs["Color"], vor.inputs['Vector'])
    try: vor.feature = 'DISTANCE_TO_EDGE'
    except Exception: pass
    # vertical flowstone streaks
    mp = g.n("ShaderNodeMapping"); mp.inputs['Scale'].default_value = (6 * scale, 6 * scale, 0.4 * scale); g.l(co, mp.inputs['Vector'])
    streak = g.noise(3.0, 4, 0.5, mp.outputs[0])
    t = tint
    col = g.ramp(n1.outputs['Fac'], [(0.30, (t[0]*0.45, t[1]*0.45, t[2]*0.45)), (0.5, t), (0.72, (t[0]*1.35, t[1]*1.3, t[2]*1.2))])
    sc = g.ramp(streak.outputs['Fac'], [(0.35, (0.55, 0.5, 0.45)), (0.65, (1.0, 1.0, 1.0))])
    mix = g.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY'); mix.inputs[0].default_value = 0.8
    g.l(col.outputs[0], mix.inputs[6]); g.l(sc.outputs[0], mix.inputs[7])
    crev = g.ramp(vor.outputs['Distance'], [(0.0, (0.72, 0.72, 0.72)), (0.05, (1, 1, 1))])
    mix2 = g.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY'); mix2.inputs[0].default_value = 1.0
    g.l(mix.outputs[2], mix2.inputs[6]); g.l(crev.outputs[0], mix2.inputs[7])
    rough = g.ramp(g.noise(2.5, 3, 0.5, co).outputs['Fac'], [(0.4, (0.25 + 0.5 * (1 - wet),) * 3), (0.6, (0.85,) * 3)])
    b = g.bsdf(Specular_IOR_Level=0.45)
    g.l(mix2.outputs[2], b.inputs['Base Color']); g.l(rough.outputs[0], b.inputs['Roughness'])
    bump = g.n("ShaderNodeBump", i_Strength=0.55, i_Distance=0.08)
    hn = g.noise(9 * scale, 10, 0.7, co)
    g.l(hn.outputs['Fac'], bump.inputs['Height']); g.l(bump.outputs[0], b.inputs['Normal'])
    return g.done(b)

@cached
def mud(tint=(0.16, 0.11, 0.07), wet=0.7, name="Mud"):
    P = _photo()
    if P: return P.cave_mud(tint=tint, wet=wet)
    g = G(name); co = g.coord("Object")
    n = g.noise(4, 8, 0.6, co)
    col = g.ramp(n.outputs['Fac'], [(0.35, (tint[0]*0.6, tint[1]*0.6, tint[2]*0.6)), (0.65, tint)])
    pr = 0.06 + (1.0 - wet) * 0.7   # wet=1 -> mirror puddles, wet=0 -> dry
    puddle = g.ramp(g.noise(0.8, 2, 0.5, co).outputs['Fac'], [(0.55, (0.8,)*3), (0.62, (pr,)*3)])
    b = g.bsdf(); g.l(col.outputs[0], b.inputs['Base Color']); g.l(puddle.outputs[0], b.inputs['Roughness'])
    bump = g.n("ShaderNodeBump", i_Strength=0.35); g.l(g.noise(25, 6, 0.6, co).outputs['Fac'], bump.inputs['Height'])
    g.l(bump.outputs[0], b.inputs['Normal'])
    return g.done(b)

def water_surface(color=(0.05, 0.08, 0.07), murk=0.0, ripple_scale=3.0, anim_speed=0.25, name="Water"):
    """Glossy water with animated ripple normals. W of the 4D noise is keyed by caller via 'w_node'."""
    g = G(name, blend='BLENDED'); co = g.n("ShaderNodeNewGeometry").outputs['Position']
    nz = g.noise(ripple_scale, 4, 0.55, co, w=0.0); nz.name = "RIPPLE"
    nz2 = g.noise(ripple_scale * 4, 3, 0.5, co, w=0.0); nz2.name = "RIPPLE2"
    add = g.n("ShaderNodeMath", operation='ADD'); g.l(nz.outputs['Fac'], add.inputs[0]); g.l(nz2.outputs['Fac'], add.inputs[1])
    bump = g.n("ShaderNodeBump", i_Strength=0.12, i_Distance=0.02); g.l(add.outputs[0], bump.inputs['Height']); bump.name = "RIPPLE_BUMP"
    b = g.bsdf(Base_Color=(*color, 1), Roughness=0.03 + murk * 0.1, IOR=1.33, Transmission_Weight=0.0 if murk > 0.5 else 0.6)
    g.l(bump.outputs[0], b.inputs['Normal'])
    m = g.done(b)
    _animate_w(m, ["RIPPLE", "RIPPLE2"], anim_speed)
    return m

def _animate_w(m, names, speed):
    sc = bpy.context.scene
    for nm in names:
        nd = m.node_tree.nodes[nm]
        s = nd.inputs['W']
        s.default_value = 0.0; s.keyframe_insert("default_value", frame=1)
        s.default_value = speed * 60; s.keyframe_insert("default_value", frame=1 + 60 * sc.render.fps)
    try:
        from .core import fcurves_of
    except Exception:
        from core import fcurves_of
    for fc in fcurves_of(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def underwater_volume(color=(0.10, 0.45, 0.40), density=0.08, scatter=0.02, name="UWVol"):
    g = G(name)
    vol = g.n("ShaderNodeVolumePrincipled")
    vol.inputs['Color'].default_value = (*color, 1)
    vol.inputs['Density'].default_value = scatter
    vol.inputs['Absorption Color'].default_value = (1 - color[0] * 0.8, 1 - color[1] * 0.5, 1 - color[2] * 0.5, 1)
    vol.inputs['Anisotropy'].default_value = 0.6
    try: vol.inputs['Absorption Color'].default_value = (0.55, 0.12, 0.15, 1)
    except Exception: pass
    abs_ = g.n("ShaderNodeVolumeAbsorption"); abs_.inputs['Color'].default_value = (0.35, 0.8, 0.7, 1); abs_.inputs['Density'].default_value = density
    add = g.n("ShaderNodeAddShader"); g.l(vol.outputs[0], add.inputs[0]); g.l(abs_.outputs[0], add.inputs[1])
    return g.done(None, volume=add)

def murk_volume(color=(0.35, 0.25, 0.12), density=0.35, name="Murk"):
    g = G(name)
    vol = g.n("ShaderNodeVolumePrincipled")
    vol.inputs['Color'].default_value = (*color, 1); vol.inputs['Density'].default_value = density
    vol.inputs['Anisotropy'].default_value = 0.5
    return g.done(None, volume=vol)

@cached
def skin(tone, name="Skin", rough=0.42, sss=0.12, flush=0.0):
    g = G(name); co = g.coord("Object")
    b = g.bsdf(Roughness=rough, Subsurface_Weight=sss, Subsurface_Scale=0.02)
    try: b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
    except Exception: pass
    n = g.noise(40, 4, 0.5, co)
    col = g.ramp(n.outputs['Fac'], [(0.3, tuple(c * 0.92 for c in tone)), (0.7, tuple(min(1, c * 1.05 + flush * (0.04 if i == 0 else 0)) for i, c in enumerate(tone)))])
    ao = g.n("ShaderNodeAmbientOcclusion", i_Distance=0.035)
    aor = g.ramp(ao.outputs['AO'], [(0.0, (0.35, 0.22, 0.2)), (1.0, (1.0, 1.0, 1.0))])
    mx = g.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1.0
    g.l(col.outputs[0], mx.inputs[6]); g.l(aor.outputs[0], mx.inputs[7])
    g.l(mx.outputs[2], b.inputs['Base Color'])
    bump = g.n("ShaderNodeBump", i_Strength=0.03, i_Distance=0.001); g.l(g.noise(180, 2, 0.5, co).outputs['Fac'], bump.inputs['Height'])
    g.l(bump.outputs[0], b.inputs['Normal'])
    return g.done(b)

@cached
def cloth(color, name="Cloth", rough=0.85, sheen=0.12, weave=220.0, dirt=0.0):
    g = G(name); co = g.coord("Object")
    b = g.bsdf(Roughness=rough, Sheen_Weight=sheen)
    try: b.inputs['Sheen Tint'].default_value = (*[min(1.0, c * 2.0 + 0.05) for c in color], 1)
    except Exception: pass
    base = color
    if dirt > 0:
        n = g.noise(3, 5, 0.6, co)
        col = g.ramp(n.outputs['Fac'], [(0.45, base), (0.75, (base[0] * 0.6 + 0.08 * dirt, base[1] * 0.6 + 0.05 * dirt, base[2] * 0.6 + 0.02 * dirt))])
        g.l(col.outputs[0], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = (*base, 1)
    bump = g.n("ShaderNodeBump", i_Strength=0.12, i_Distance=0.003)
    wv = g.n("ShaderNodeTexWave", i_Scale=weave); g.l(co, wv.inputs['Vector'])
    g.l(wv.outputs['Fac'], bump.inputs['Height']); g.l(bump.outputs[0], b.inputs['Normal'])
    return g.done(b)

@cached
def hair(color, name="Hair"):
    g = G(name); co = g.coord("Object")
    mp = g.n("ShaderNodeMapping"); mp.inputs['Scale'].default_value = (60, 60, 4); g.l(co, mp.inputs['Vector'])
    n = g.noise(1.0, 3, 0.5, mp.outputs[0])
    col = g.ramp(n.outputs['Fac'], [(0.3, tuple(c * 0.6 for c in color)), (0.7, tuple(min(1, c * 1.8 + 0.004) for c in color))])
    b = g.bsdf(Roughness=0.72, Coat_Weight=0.0, Sheen_Weight=0.1, Specular_IOR_Level=0.18)
    g.l(col.outputs[0], b.inputs['Base Color'])
    bump = g.n("ShaderNodeBump", i_Strength=0.4, i_Distance=0.004); g.l(n.outputs['Fac'], bump.inputs['Height']); g.l(bump.outputs[0], b.inputs['Normal'])
    return g.done(b)

@cached
def plain(color, rough=0.5, metal=0.0, name="Plain", coat=0.0, emit=None, estr=0.0, alpha=1.0, transmission=0.0):
    g = G(name, blend='BLENDED' if alpha < 1 or transmission > 0 else None)
    b = g.bsdf(Base_Color=(*color, 1), Roughness=rough, Metallic=metal, Coat_Weight=coat, Alpha=alpha,
               Transmission_Weight=transmission)
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    return g.done(b)

@cached
def emission(color, strength, name="Emit"):
    g = G(name); e = g.n("ShaderNodeEmission"); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength
    return g.done(e)

def beam(color=(1.0, 0.92, 0.75), strength=0.6, name="Beam"):
    """Soft additive light-cone material (fake volumetric beam): fades along local -Z and to the rim."""
    g = G(name, blend='BLENDED')
    try: g.m.use_backface_culling = False
    except Exception: pass
    tc = g.n("ShaderNodeTexCoord")
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(tc.outputs['Generated'], sep.inputs[0])
    # along beam: generated Z (0 at tip... depends on cone orientation); fade by z
    along = g.ramp(sep.outputs['Z'], [(0.0, (0.0,) * 3), (0.75, (1.0,) * 3), (1.0, (0.4,) * 3)])
    lw = g.n("ShaderNodeLayerWeight", i_Blend=0.35)
    facing = g.ramp(lw.outputs['Facing'], [(0.0, (1.0,) * 3), (0.85, (0.0,) * 3)])
    mul = g.n("ShaderNodeMath", operation='MULTIPLY'); g.l(along.outputs[0], mul.inputs[0]); g.l(facing.outputs[0], mul.inputs[1])
    mul2 = g.n("ShaderNodeMath", operation='MULTIPLY'); g.l(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = strength
    mul2.name = "BEAM_STRENGTH"
    e = g.n("ShaderNodeEmission"); e.inputs[0].default_value = (*color, 1)
    g.l(mul2.outputs[0], e.inputs[1])
    tr = g.n("ShaderNodeBsdfTransparent")
    add = g.n("ShaderNodeAddShader"); g.l(e.outputs[0], add.inputs[0]); g.l(tr.outputs[0], add.inputs[1])
    return g.done(add)

@cached
def wetsuit(color=(0.012, 0.012, 0.014), name="Wetsuit", panel=(0.035, 0.04, 0.05), pz=None, kz=None, mud=0.6):
    """Neoprene: matte-ish rubber with fine knit bump, lighter shoulder panels above pz, wet sheen, mud below kz."""
    g = G(name); co = g.coord("Object")
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(co, sep.inputs[0])
    col = g.n("ShaderNodeMix", data_type='RGBA'); col.inputs[6].default_value = (*color, 1); col.inputs[7].default_value = (*panel, 1)
    if pz is not None:
        pm = g.ramp(sep.outputs['Z'], [(pz - 0.005, (0,) * 3), (pz + 0.005, (1,) * 3)]); g.l(pm.outputs[0], col.inputs[0])
    else: col.inputs[0].default_value = 0
    out = col.outputs[2]
    wet = g.noise(3, 3, 0.5, co)
    rgh = g.ramp(wet.outputs['Fac'], [(0.35, (0.28,) * 3), (0.65, (0.55,) * 3)]).outputs[0]
    if kz is not None and mud > 0:
        mn = g.noise(9, 5, 0.65, co)
        mx = g.n("ShaderNodeMath", operation='MULTIPLY_ADD'); g.l(mn.outputs['Fac'], mx.inputs[0]); mx.inputs[1].default_value = 0.12
        g.l(sep.outputs['Z'], mx.inputs[2])
        mm = g.ramp(mx.outputs[0], [(kz - 0.05, (mud,) * 3), (kz + 0.12, (0,) * 3)])
        m2 = g.n("ShaderNodeMix", data_type='RGBA'); g.l(mm.outputs[0], m2.inputs[0]); g.l(out, m2.inputs[6])
        m2.inputs[7].default_value = (0.09, 0.065, 0.04, 1); out = m2.outputs[2]
        r2 = g.n("ShaderNodeMix", data_type='RGBA'); g.l(mm.outputs[0], r2.inputs[0]); g.l(rgh, r2.inputs[6])
        r2.inputs[7].default_value = (0.75, 0.75, 0.75, 1); rgh = r2.outputs[2]
    b = g.bsdf(Roughness=0.45, Coat_Weight=0.12, Coat_Roughness=0.25, Specular_IOR_Level=0.35)
    g.l(out, b.inputs['Base Color']); g.l(rgh, b.inputs['Roughness'])
    bump = g.n("ShaderNodeBump", i_Strength=0.25, i_Distance=0.002); g.l(g.noise(420, 2, 0.5, co).outputs['Fac'], bump.inputs['Height'])
    g.l(bump.outputs[0], b.inputs['Normal'])
    return g.done(b)

@cached
def webbing(color=(0.015, 0.015, 0.017), name="Webbing"):
    g = G(name); co = g.coord("Object")
    b = g.bsdf(Base_Color=(*color, 1), Roughness=0.75)
    w = g.noise(900, 1, 0.5, co)
    bump = g.n("ShaderNodeBump", i_Strength=0.35, i_Distance=0.001); g.l(w.outputs['Fac'], bump.inputs['Height'])
    g.l(bump.outputs[0], b.inputs['Normal'])
    return g.done(b)

@cached
def leaves(color=(0.05, 0.16, 0.03), name="Leaves"):
    """Canopy: leaf clumps (voronoi) with dark gaps between them, fine leaf grain, per-tree hue shift."""
    g = G(name); co = g.coord("Object")
    warp = g.noise(3, 3, 0.5, co)
    wv = g.n("ShaderNodeVectorMath", operation='MULTIPLY_ADD'); wv.inputs[1].default_value = (0.35, 0.35, 0.35)
    g.l(warp.outputs['Color'], wv.inputs[0]); g.l(co, wv.inputs[2])
    vor = g.n("ShaderNodeTexVoronoi", i_Scale=6.0, i_Randomness=1.0); vor.feature = 'F1'
    g.l(wv.outputs[0], vor.inputs['Vector'])
    gap = g.n("ShaderNodeMapRange", i_From__Min=0.55, i_From__Max=0.05, i_To__Min=0.0, i_To__Max=1.0); g.l(vor.outputs['Distance'], gap.inputs['Value'])
    n = g.noise(5, 4, 0.6, co)
    info = g.n("ShaderNodeObjectInfo")
    hue = g.n("ShaderNodeMath", operation='ADD'); g.l(n.outputs['Fac'], hue.inputs[0]); g.l(info.outputs['Random'], hue.inputs[1])
    hm = g.n("ShaderNodeMath", operation='MULTIPLY'); hm.inputs[1].default_value = 0.6; g.l(hue.outputs[0], hm.inputs[0])
    col = g.ramp(hm.outputs[0], [(0.15, tuple(c * 0.6 for c in color)), (0.45, color), (0.75, (color[0] * 1.6 + 0.02, color[1] * 1.25, color[2] * 0.8)),
                                 (1.0, (color[0] * 1.2, color[1] * 1.5, color[2] * 1.3))])
    shade = g.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY'); shade.inputs[0].default_value = 1.0
    dk = g.ramp(gap.outputs[0], [(0.0, (0.3, 0.3, 0.3)), (0.6, (0.85, 0.85, 0.85)), (1.0, (1.0, 1.0, 1.0))])
    g.l(col.outputs[0], shade.inputs[6]); g.l(dk.outputs[0], shade.inputs[7])
    b = g.bsdf(Roughness=0.7, Subsurface_Weight=0.0)
    try: b.inputs['Transmission Weight'].default_value = 0.0
    except Exception: pass
    g.l(shade.outputs[2], b.inputs['Base Color'])
    hs = g.n("ShaderNodeMath", operation='ADD'); g.l(gap.outputs[0], hs.inputs[0])
    fine = g.noise(60, 3, 0.7, co); fm = g.n("ShaderNodeMath", operation='MULTIPLY'); fm.inputs[1].default_value = 0.35; g.l(fine.outputs['Fac'], fm.inputs[0]); g.l(fm.outputs[0], hs.inputs[1])
    bump = g.n("ShaderNodeBump", i_Strength=0.9, i_Distance=0.05); g.l(hs.outputs[0], bump.inputs['Height']); g.l(bump.outputs[0], b.inputs['Normal'])
    return g.done(b)

@cached
def grass(color=(0.09, 0.2, 0.04), name="Grass"):
    g = G(name); co = g.coord("Object")
    n = g.noise(0.6, 5, 0.6, co); n2 = g.noise(30, 3, 0.6, co)
    col = g.ramp(n.outputs['Fac'], [(0.35, tuple(c * 0.7 for c in color)), (0.65, tuple(c * 1.25 for c in color))])
    mx = g.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 0.4
    g.l(col.outputs[0], mx.inputs[6]); g.l(n2.outputs['Color'], mx.inputs[7])
    b = g.bsdf(Roughness=0.8); g.l(mx.outputs[2], b.inputs['Base Color'])
    return g.done(b)

def terrain_mat(name="Terrain"):
    """Karst terrain: lumpy jungle canopy everywhere except truly steep faces, which show grey limestone."""
    g = G(name); co = g.coord("Object")
    geo = g.n("ShaderNodeNewGeometry")
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(geo.outputs['Normal'], sep.inputs[0])
    brk = g.noise(0.02, 4, 0.6, co)
    sl = g.n("ShaderNodeMath", operation='ADD'); g.l(sep.outputs['Z'], sl.inputs[0])
    sh = g.n("ShaderNodeMath", operation='MULTIPLY'); g.l(brk.outputs['Fac'], sh.inputs[0]); sh.inputs[1].default_value = 0.35; g.l(sh.outputs[0], sl.inputs[1])
    slope = g.ramp(sl.outputs[0], [(0.42, (1.0,) * 3), (0.55, (0.0,) * 3)])   # 1 = cliff
    big = g.noise(0.012, 5, 0.6, co); fine = g.noise(0.45, 6, 0.7, co)
    veg = g.ramp(big.outputs['Fac'], [(0.3, (0.018, 0.05, 0.012)), (0.5, (0.035, 0.09, 0.02)), (0.72, (0.07, 0.13, 0.03))])
    crowns = g.ramp(fine.outputs['Fac'], [(0.35, (0.35,) * 3), (0.65, (1.15,) * 3)])
    vm = g.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY'); vm.inputs[0].default_value = 1.0
    g.l(veg.outputs[0], vm.inputs[6]); g.l(crowns.outputs[0], vm.inputs[7])
    rock = g.ramp(g.noise(0.08, 8, 0.65, co).outputs['Fac'], [(0.35, (0.1, 0.095, 0.09)), (0.55, (0.22, 0.2, 0.17)), (0.75, (0.3, 0.24, 0.17))])
    mx = g.n("ShaderNodeMix", data_type='RGBA'); g.l(slope.outputs[0], mx.inputs[0]); g.l(vm.outputs[2], mx.inputs[6]); g.l(rock.outputs[0], mx.inputs[7])
    b = g.bsdf(Roughness=0.9); g.l(mx.outputs[2], b.inputs['Base Color'])
    bump = g.n("ShaderNodeBump", i_Strength=0.9, i_Distance=2.0); g.l(fine.outputs['Fac'], bump.inputs['Height']); g.l(bump.outputs[0], b.inputs['Normal'])
    return g.done(b)


def add_ring_ripple(mat, center=(0.0, 0.0), t0=1.0, speed=0.25, k=70.0, amp=0.06, decay=1.6, fps=12, name="RING"):
    """Expanding ring ripple in a water material's normal (no extra geometry).
    Inserts a Bump after RIPPLE_BUMP; radius R and amplitude A are keyed over time."""
    nt = mat.node_tree; N = nt.nodes; L = nt.links
    rb = N["RIPPLE_BUMP"]; target = rb.outputs[0].links[0].to_socket
    pos = N.new("ShaderNodeNewGeometry").outputs['Position']
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(pos, sep.inputs[0])
    cx = N.new("ShaderNodeMath"); cx.operation = 'SUBTRACT'; L.new(sep.outputs[0], cx.inputs[0]); cx.inputs[1].default_value = center[0]
    cy = N.new("ShaderNodeMath"); cy.operation = 'SUBTRACT'; L.new(sep.outputs[1], cy.inputs[0]); cy.inputs[1].default_value = center[1]
    cmb = N.new("ShaderNodeCombineXYZ"); L.new(cx.outputs[0], cmb.inputs[0]); L.new(cy.outputs[0], cmb.inputs[1])
    dist = N.new("ShaderNodeVectorMath"); dist.operation = 'LENGTH'; L.new(cmb.outputs[0], dist.inputs[0])
    R = N.new("ShaderNodeValue"); R.name = name + "_R"
    A = N.new("ShaderNodeValue"); A.name = name + "_A"
    dd = N.new("ShaderNodeMath"); dd.operation = 'SUBTRACT'; L.new(dist.outputs['Value'], dd.inputs[0]); L.new(R.outputs[0], dd.inputs[1])
    ph = N.new("ShaderNodeMath"); ph.operation = 'MULTIPLY'; L.new(dd.outputs[0], ph.inputs[0]); ph.inputs[1].default_value = k
    sn = N.new("ShaderNodeMath"); sn.operation = 'SINE'; L.new(ph.outputs[0], sn.inputs[0])
    # gaussian envelope trailing the front (rings only inside the front)
    e1 = N.new("ShaderNodeMath"); e1.operation = 'MULTIPLY'; L.new(dd.outputs[0], e1.inputs[0]); e1.inputs[1].default_value = 9.0
    e2 = N.new("ShaderNodeMath"); e2.operation = 'POWER'; L.new(e1.outputs[0], e2.inputs[0]); e2.inputs[1].default_value = 2.0
    e3 = N.new("ShaderNodeMath"); e3.operation = 'MULTIPLY'; L.new(e2.outputs[0], e3.inputs[0]); e3.inputs[1].default_value = -1.0
    e4 = N.new("ShaderNodeMath"); e4.operation = 'EXPONENT'; L.new(e3.outputs[0], e4.inputs[0])
    r1 = N.new("ShaderNodeMath"); r1.operation = 'MULTIPLY'; L.new(sn.outputs[0], r1.inputs[0]); L.new(e4.outputs[0], r1.inputs[1])
    r2 = N.new("ShaderNodeMath"); r2.operation = 'MULTIPLY'; L.new(r1.outputs[0], r2.inputs[0]); L.new(A.outputs[0], r2.inputs[1])
    bump = N.new("ShaderNodeBump"); bump.inputs['Strength'].default_value = 1.0; bump.inputs['Distance'].default_value = 0.01
    L.new(r2.outputs[0], bump.inputs['Height']); L.new(rb.outputs[0], bump.inputs['Normal']); L.new(bump.outputs[0], target)
    f = lambda t: 1 + t * fps
    for t, r, a in ((t0 - 0.01, 0.0, 0.0), (t0, 0.0, amp)):
        R.outputs[0].default_value = r; A.outputs[0].default_value = a
        R.outputs[0].keyframe_insert("default_value", frame=f(t)); A.outputs[0].keyframe_insert("default_value", frame=f(t))
    for i in range(1, 9):
        t = t0 + i * 0.4
        R.outputs[0].default_value = speed * (t - t0); A.outputs[0].default_value = amp * math.exp(-decay * (t - t0))
        R.outputs[0].keyframe_insert("default_value", frame=f(t)); A.outputs[0].keyframe_insert("default_value", frame=f(t))
    return bump


def apply_haze(color=(0.75, 0.72, 0.65), start=60.0, end=1800.0, max_amt=0.85, strength=1.0, skip=("Beam", "Clouds", "Sky")):
    """Aerial perspective without volumes: blend every surface toward a haze emission by camera distance."""
    for m in bpy.data.materials:
        if not m.use_nodes or any(m.name.startswith(s) for s in skip): continue
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if out is None or not out.inputs['Surface'].links: continue
        if "HAZE_MIX" in nt.nodes: continue
        src = out.inputs['Surface'].links[0].from_socket
        cd = nt.nodes.new("ShaderNodeCameraData")
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = start; mr.inputs[2].default_value = end
        mr.inputs[3].default_value = 0.0; mr.inputs[4].default_value = max_amt; mr.clamp = True
        try: mr.interpolation_type = 'SMOOTHSTEP'
        except Exception: pass
        nt.links.new(cd.outputs['View Distance'], mr.inputs[0])
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = strength
        mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "HAZE_MIX"
        nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs['Surface'])


def darken_with_depth(mat, axis=1, start=2.0, end=12.0, floor=0.02, name=None):
    """Fake occlusion for cave interiors: scale Base Color (and kill spec) toward `floor` along a world axis.
    Returns a new material copy so the outside rock keeps its look."""
    m = mat.copy(); m.name = name or (mat.name + "_deep")
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs['Position'], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = start; mr.inputs[2].default_value = end
    mr.inputs[3].default_value = 1.0; mr.inputs[4].default_value = floor; mr.clamp = True
    L.new(sep.outputs[axis], mr.inputs[0])
    bc = b.inputs['Base Color']
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    if bc.links: L.new(bc.links[0].from_socket, mx.inputs[6])
    else: mx.inputs[6].default_value = bc.default_value
    L.new(mr.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], bc)
    sp = b.inputs.get('Specular IOR Level')
    if sp is not None:
        sm = N.new("ShaderNodeMath"); sm.operation = 'MULTIPLY'; sm.inputs[0].default_value = 0.5
        L.new(mr.outputs[0], sm.inputs[1]); L.new(sm.outputs[0], sp)
    return m
