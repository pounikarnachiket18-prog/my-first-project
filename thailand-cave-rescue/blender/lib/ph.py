"""Photo-scanned (Poly Haven, CC0) materials, HDRI worlds and model instancing.

Every material is box-projected in object space (no UVs needed on procedural geometry), mixes two
scans with a large noise mask so tiling never shows, and uses the scan's height map as bump.
"""
import bpy, os, math, random
from mathutils import Vector, Matrix
from . import materials as M

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets_ext", "ph")
TEX = os.path.join(ROOT, "textures"); HDR = os.path.join(ROOT, "hdris"); MOD = os.path.join(ROOT, "models")

def available():
    return os.path.isdir(TEX)

def _img(path, data=False):
    im = bpy.data.images.load(path, check_existing=True)
    if data:
        try: im.colorspace_settings.name = 'Non-Color'
        except Exception: pass
    return im

def _file(asset, key):
    d = os.path.join(TEX, asset)
    for f in os.listdir(d):
        if f.startswith(key + "."): return os.path.join(d, f)
    return None

class _Scan:
    """Box-projected sampling of one scan's maps."""
    def __init__(self, g, asset, vec, blend=0.3):
        self.g = g; self.asset = asset; self.vec = vec; self.blend = blend
    def tex(self, key, data=False):
        p = _file(self.asset, key)
        if p is None: return None
        t = self.g.n("ShaderNodeTexImage"); t.image = _img(p, data); t.projection = 'BOX'; t.projection_blend = self.blend
        t.interpolation = 'Linear'
        self.g.l(self.vec, t.inputs['Vector']); return t

def _vec(g, scale, rot=0.0, offset=(0, 0, 0)):
    co = g.coord("Object")
    mp = g.n("ShaderNodeMapping")
    mp.inputs['Scale'].default_value = (1.0 / scale,) * 3
    mp.inputs['Rotation'].default_value = (0, 0, rot)
    mp.inputs['Location'].default_value = offset
    g.l(co, mp.inputs['Vector']); return mp.outputs[0]

def _mixc(g, fac, a, b, blend='MIX'):
    m = g.n("ShaderNodeMix", data_type='RGBA', blend_type=blend)
    if isinstance(fac, float): m.inputs[0].default_value = fac
    else: g.l(fac, m.inputs[0])
    if isinstance(a, tuple): m.inputs[6].default_value = (*a, 1)
    else: g.l(a, m.inputs[6])
    if isinstance(b, tuple): m.inputs[7].default_value = (*b, 1)
    else: g.l(b, m.inputs[7])
    return m.outputs[2]

def _mixf(g, fac, a, b):
    m = g.n("ShaderNodeMix", data_type='FLOAT')
    g.l(fac, m.inputs[0]) if not isinstance(fac, float) else setattr(m.inputs[0], "default_value", fac)
    g.l(a, m.inputs[2]) if not isinstance(a, float) else setattr(m.inputs[2], "default_value", a)
    g.l(b, m.inputs[3]) if not isinstance(b, float) else setattr(m.inputs[3], "default_value", b)
    return m.outputs[0]

def scan_mat(name, a, b=None, scale=2.0, scale_b=None, mask_scale=0.15, mask_bias=0.5, tint=(1, 1, 1), wet=0.0,
             bump=0.6, rough_add=0.0, low_coat=None, low_z=(0.0, 0.6), streaks=0.0, var=0.25, spec=0.5, top_coat=None):
    """a, b: Poly Haven texture ids. low_coat: (asset, colour mult) painted onto the lowest part (mud line).
    wet: 0..1 darkens and gloss. streaks: vertical flowstone darkening."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    g = M.G(name)
    va = _vec(g, scale); A = _Scan(g, a, va)
    ca, ra, ha = A.tex("diffuse"), A.tex("rough", True), A.tex("displacement", True)
    col = ca.outputs['Color']; rough = ra.outputs['Color'] if ra else None; height = ha.outputs['Color'] if ha else None
    co = g.coord("Object")
    if b:
        vb = _vec(g, scale_b or scale * 1.37, rot=0.7, offset=(3.1, 7.7, 1.3)); B = _Scan(g, b, vb)
        cb, rb, hb = B.tex("diffuse"), B.tex("rough", True), B.tex("displacement", True)
        mk = g.noise(mask_scale, 5, 0.6, co)
        mr = g.ramp(mk.outputs['Fac'], [(mask_bias - 0.08, (0, 0, 0)), (mask_bias + 0.08, (1, 1, 1))])
        f = mr.outputs[0]
        col = _mixc(g, f, col, cb.outputs['Color'])
        if rough is not None and rb: rough = _mixc(g, f, rough, rb.outputs['Color'])
        if height is not None and hb: height = _mixc(g, f, height, hb.outputs['Color'])
    # large-scale tone variation (breaks repetition) and tint
    vn = g.noise(0.06, 3, 0.5, co)
    vr = g.ramp(vn.outputs['Fac'], [(0.3, tuple(t * (1 - var) for t in tint)), (0.7, tuple(t * (1 + var) for t in tint))])
    col = _mixc(g, 1.0, col, vr.outputs[0], 'MULTIPLY')
    if streaks > 0:
        mp = g.n("ShaderNodeMapping"); mp.inputs['Scale'].default_value = (0.7, 0.7, 0.06); g.l(co, mp.inputs['Vector'])
        st = g.ramp(g.noise(2.0, 4, 0.5, mp.outputs[0]).outputs['Fac'], [(0.4, (1 - streaks,) * 3), (0.62, (1, 1, 1))])
        col = _mixc(g, 1.0, col, st.outputs[0], 'MULTIPLY')
    if low_coat:
        asset, cm = low_coat
        C = _Scan(g, asset, _vec(g, scale * 0.8, rot=1.3))
        cc = C.tex("diffuse")
        sep = g.n("ShaderNodeSeparateXYZ"); g.l(co, sep.inputs[0])
        edge = g.n("ShaderNodeMath", operation='ADD'); g.l(sep.outputs['Z'], edge.inputs[0])
        jn = g.noise(1.2, 4, 0.6, co); jm = g.n("ShaderNodeMath", operation='MULTIPLY'); g.l(jn.outputs['Fac'], jm.inputs[0]); jm.inputs[1].default_value = 0.5
        g.l(jm.outputs[0], edge.inputs[1])
        lr = g.ramp(edge.outputs[0], [(low_z[1] + 0.25, (1, 1, 1)), (low_z[1] + 0.55, (0, 0, 0))])
        cm_ = _mixc(g, 1.0, cc.outputs['Color'], tuple(cm), 'MULTIPLY')
        col = _mixc(g, lr.outputs[0], col, cm_)
        if rough is not None:
            rough = _mixc(g, lr.outputs[0], rough, (0.35, 0.35, 0.35))
    if top_coat:   # moss/vegetation on upward-facing ledges
        asset, cm, amt = top_coat
        T = _Scan(g, asset, _vec(g, scale * 0.6, rot=2.1, offset=(5.5, 1.1, 2.2)))
        tcx = T.tex("diffuse")
        geo = g.n("ShaderNodeNewGeometry"); sepn = g.n("ShaderNodeSeparateXYZ"); g.l(geo.outputs['Normal'], sepn.inputs[0])
        jn2 = g.noise(0.6, 4, 0.6, co); ad = g.n("ShaderNodeMath", operation='MULTIPLY_ADD')
        g.l(jn2.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.6; g.l(sepn.outputs['Z'], ad.inputs[2])
        tr = g.ramp(ad.outputs[0], [(0.45, (0, 0, 0)), (0.85, (amt,) * 3)])
        tc_ = _mixc(g, 1.0, tcx.outputs['Color'], tuple(cm), 'MULTIPLY')
        col = _mixc(g, tr.outputs[0], col, tc_)
        if rough is not None: rough = _mixc(g, tr.outputs[0], rough, (0.8, 0.8, 0.8))
    bs = g.bsdf(Specular_IOR_Level=spec)
    if wet > 0:
        col = _mixc(g, 1.0, col, (1 - 0.45 * wet,) * 3, 'MULTIPLY')
    g.l(col, bs.inputs['Base Color'])
    if rough is not None:
        rm = g.n("ShaderNodeMath", operation='MULTIPLY_ADD'); g.l(rough, rm.inputs[0])
        rm.inputs[1].default_value = 1.0 - 0.6 * wet; rm.inputs[2].default_value = rough_add - 0.05 * wet
        cl = g.n("ShaderNodeClamp"); g.l(rm.outputs[0], cl.inputs[0]); g.l(cl.outputs[0], bs.inputs['Roughness'])
    if height is not None and bump > 0:
        bp = g.n("ShaderNodeBump", i_Strength=bump, i_Distance=0.02 * scale)
        g.l(height, bp.inputs['Height'])
        # fine extra relief so close-ups keep detail
        bp2 = g.n("ShaderNodeBump", i_Strength=0.15, i_Distance=0.003)
        g.l(g.noise(40 / scale, 6, 0.6, co).outputs['Fac'], bp2.inputs['Height']); g.l(bp.outputs[0], bp2.inputs['Normal'])
        g.l(bp2.outputs[0], bs.inputs['Normal'])
    return g.done(bs)

# ---------------------------------------------------------------- presets used by materials.py
def cave_rock(tint=(0.42, 0.36, 0.29), wet=0.5, scale=1.0, name="Limestone", rough_add=0.12):
    k = (0.42 + 0.36 + 0.29) / 3; t = tuple(c / k * 0.75 for c in tint)
    return scan_mat(name, "rock_face_03", "cliff_side", scale=3.2 / max(scale, 0.2), mask_scale=0.08, mask_bias=0.58,
                    tint=t, wet=wet, bump=0.9, streaks=0.35, low_coat=("brown_mud_02", (0.8, 0.7, 0.6)), low_z=(0.0, -9.0), rough_add=rough_add)

def cave_mud(tint=(0.16, 0.11, 0.07), wet=0.7):
    t = tuple(c / 0.11 * 0.8 for c in tint)
    return scan_mat(f"PHMud_{tint}_{wet}", "brown_mud_02", "river_small_rocks", scale=1.6, mask_scale=0.25, mask_bias=0.62,
                    tint=t, wet=wet, bump=0.7)

def cliff_rock(tint=(0.5, 0.51, 0.48), wet=0.15, name="PHCliff"):
    """Exterior karst limestone: pale grey cracked scans, dark rain streaks, moss on ledges."""
    return scan_mat(name, "marble_cliff_01", "rock_face_03", scale=11.0, scale_b=15.0, mask_scale=0.05, mask_bias=0.55, tint=tint, wet=wet,
                    bump=0.35, streaks=0.35, var=0.35, top_coat=("mossy_rock", (0.42, 0.55, 0.3), 0.75))

def forest_floor(name="PHForestFloor"):
    return scan_mat(name, "forest_ground_04", "mud_forest", scale=2.5, mask_scale=0.05, tint=(0.95, 0.95, 0.9), bump=0.5)

def grass_ground(name="PHGrass"):
    return scan_mat(name, "leafy_grass", "sparse_grass", scale=3.0, mask_scale=0.03, tint=(0.75, 0.9, 0.6), bump=0.3, var=0.2)

# ---------------------------------------------------------------- worlds
def hdri_world(asset, strength=1.0, rot_deg=0.0, tint=(1, 1, 1), sat=1.0, blur_bg=None):
    w = bpy.context.scene.world; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot_deg)); nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = _img(os.path.join(HDR, asset + ".hdr"))
    nt.links.new(mp.outputs[0], env.inputs['Vector'])
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs['Saturation'].default_value = sat
    nt.links.new(env.outputs['Color'], hs.inputs['Color'])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    nt.links.new(hs.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1)
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs['Strength'].default_value = strength
    nt.links.new(mx.outputs[2], bg.inputs['Color']); nt.links.new(bg.outputs[0], out.inputs['Surface'])
    return bg

# ---------------------------------------------------------------- models
_LIB = {}
def model(asset):
    """Append a Poly Haven model's objects once; returns list of (hidden) source objects."""
    if asset in _LIB: return _LIB[asset]
    path = os.path.join(MOD, asset, asset + ".blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    obs = [o for o in dst.objects if o is not None and o.type == 'MESH']
    col = bpy.data.collections.get("_PH_SRC") or bpy.data.collections.new("_PH_SRC")
    for o in obs:
        col.objects.link(o); o.hide_render = True; o.hide_viewport = True
        for m in o.data.materials:
            if m: _fix_images(m, os.path.join(MOD, asset))
    _LIB[asset] = obs
    return obs

def _fix_images(m, d):
    if not m.use_nodes: return
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image is not None:
            fp = bpy.path.abspath(n.image.filepath, library=n.image.library)
            if not os.path.exists(fp):
                cand = os.path.join(d, "textures", os.path.basename(n.image.filepath))
                if os.path.exists(cand): n.image.filepath = cand; n.image.reload()

def instance(asset, loc, rot_z=0.0, scale=1.0, col=None, name=None, part=None, tilt=(0.0, 0.0)):
    """Linked duplicate (shared mesh) of a Poly Haven model part."""
    src = model(asset)
    if part is not None: src = [src[part % len(src)]]
    out = []
    for s in src:
        o = bpy.data.objects.new(name or f"{asset}_i", s.data)
        (col or bpy.context.collection).objects.link(o)
        o.location = loc; o.rotation_euler = (tilt[0], tilt[1], rot_z); o.scale = (scale,) * 3
        out.append(o)
    return out

def pick(asset, want=("LOD1",), avoid=("leaves_", "branches_", "geometry_nodes", "tiny_")):
    """Source objects of an asset whose names contain any of `want` (or all, if want is empty) and none of `avoid`."""
    src = model(asset)
    out = [o for o in src if (not want or any(w in o.name for w in want)) and not any(a in o.name for a in avoid)]
    return out or [o for o in src if not any(a in o.name for a in avoid)] or src

def far_lod(src, ratio=0.12):
    """Decimated copy of a heavy mesh for distant instances (cached per source)."""
    key = src.name + "_far"
    if key in bpy.data.objects: return bpy.data.objects[key]
    o = src.copy(); o.name = key
    col = bpy.data.collections.get("_PH_SRC"); col.objects.link(o)
    cdir = os.path.join(ROOT, "cache"); os.makedirs(cdir, exist_ok=True)
    cf = os.path.join(cdir, f"{key}_{ratio}.blend")
    if os.path.exists(cf):          # decimating a 500k-poly tree takes a minute: done once, then loaded
        with bpy.data.libraries.load(cf, link=False) as (src_, dst_):
            dst_.meshes = [n for n in src_.meshes if n == key]
        o.data = dst_.meshes[0]; _same_mats(o, src)
        return o
    o.data = src.data.copy()
    d = o.modifiers.new("dec", 'DECIMATE'); d.ratio = ratio; d.use_collapse_triangulate = True
    # the source collection is not in the scene, so link the copy to the scene while the modifier is evaluated
    sc_col = bpy.context.scene.collection; sc_col.objects.link(o); o.hide_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; me.name = key
    sc_col.objects.unlink(o); o.hide_viewport = True
    print("far_lod", key, len(src.data.polygons), "->", len(me.polygons))
    try: bpy.data.libraries.write(cf + ".tmp", {me}, fake_user=True); os.replace(cf + ".tmp", cf)
    except Exception as e: print("far_lod cache write failed", e)
    _same_mats(o, src)
    return o

def _same_mats(o, src):
    """The cached mesh carries the material it was saved with: use the source's current (possibly tinted) materials instead."""
    for i, m in enumerate(src.data.materials):
        if i < len(o.data.materials): o.data.materials[i] = m

def place(src, loc, rot_z=0.0, scale=1.0, col=None, name=None, tilt=(0.0, 0.0)):
    o = bpy.data.objects.new(name or src.name + "_i", src.data)
    (col or bpy.context.collection).objects.link(o)
    o.location = loc; o.rotation_euler = (tilt[0], tilt[1], rot_z); o.scale = (scale,) * 3
    return o

def tinted(mat, sat=0.6, mult=(0.85, 0.85, 0.82), name=None, val=1.0):
    """Copy of a scanned asset's material with its base colour desaturated and tinted (e.g. sandstone -> grey limestone)."""
    key = name or f"{mat.name}_t{sat}_{mult}_{val}"
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = mat.copy(); m.name = key; nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None or not b.inputs['Base Color'].links: return m
    src = b.inputs['Base Color'].links[0].from_socket
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = val
    nt.links.new(src, hs.inputs['Color'])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    nt.links.new(hs.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*mult, 1)
    nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    return m

def parts(asset):
    return len(model(asset))
