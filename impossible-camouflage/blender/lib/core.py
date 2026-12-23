"""Shared look: painterly toon materials, ink outlines, distance haze, mesh helpers."""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, Matrix, noise
import addon_utils
R = math.radians
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable('cycles')
    MATS.clear(); CACHE.clear()
MATS = {}; CACHE = {}

# ------------------------------------------------------------- node helpers
class NT:
    def __init__(s, tree): s.t = tree; s.n = tree.nodes; s.l = tree.links
    def node(s, kind, **kw):
        nd = s.n.new(kind)
        for k, v in kw.items(): setattr(nd, k, v)
        return nd
    def set(s, sock, v):
        if v is None: return
        if isinstance(v, bpy.types.NodeSocket): s.l.new(v, sock)
        else: sock.default_value = v
    def math(s, op, a, b=None, clamp=False):
        m = s.node('ShaderNodeMath', operation=op, use_clamp=clamp)
        s.set(m.inputs[0], a); s.set(m.inputs[1], b); return m.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        m = s.node('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        s.set(m.inputs[0], f); s.set(m.inputs[6], a); s.set(m.inputs[7], b); return m.outputs[2]
    def ramp(s, f, stops):
        r = s.node('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for el, (p, c) in zip(e, stops):
            el.position = p; el.color = c if len(c) == 4 else (*c, 1)
        s.set(r.inputs[0], f); return r.outputs[0]
    def step(s, f, a, b): return s.ramp(f, [(a, (0, 0, 0)), (b, (1, 1, 1))])
    def noise(s, vec, scale, detail=3, dist=0, rough=.5):
        x = s.node('ShaderNodeTexNoise'); s.set(x.inputs['Vector'], vec)
        x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail
        x.inputs['Distortion'].default_value = dist; x.inputs['Roughness'].default_value = rough
        return x.outputs[0]
    def mapping(s, vec, scale=(1, 1, 1), loc=(0, 0, 0)):
        m = s.node('ShaderNodeMapping'); s.set(m.inputs['Vector'], vec)
        m.inputs['Scale'].default_value = scale; m.inputs['Location'].default_value = loc
        return m.outputs[0]

def hx(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)

def haze_group():
    g = bpy.data.node_groups.get('Haze')
    if g: return g
    g = bpy.data.node_groups.new('Haze', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    t = NT(g); i = t.node('NodeGroupInput'); o = t.node('NodeGroupOutput')
    cd = t.node('ShaderNodeCameraData')
    d = t.node('ShaderNodeValue'); d.name = 'Dist'; d.outputs[0].default_value = 1e6
    f = t.math('SUBTRACT', 1, t.math('EXPONENT', t.math('DIVIDE', cd.outputs['View Distance'],
              t.math('MULTIPLY', d.outputs[0], -1))))
    f = t.math('MULTIPLY', f, .85)
    em = t.node('ShaderNodeEmission'); em.name = 'Col'; em.inputs[0].default_value = hx('#a9d3ea')
    mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], f)
    t.l.new(i.outputs[0], mx.inputs[1]); t.l.new(em.outputs[0], mx.inputs[2]); t.l.new(mx.outputs[0], o.inputs[0])
    return g
def set_haze(dist, col='#a9d3ea', strength=1):
    g = haze_group(); g.nodes['Dist'].outputs[0].default_value = dist
    g.nodes['Col'].inputs[0].default_value = hx(col); g.nodes['Col'].inputs[1].default_value = strength
def finish(t, shader):
    h = t.node('ShaderNodeGroup'); h.node_tree = haze_group(); t.l.new(shader, h.inputs[0])
    o = t.node('ShaderNodeOutputMaterial'); t.l.new(h.outputs[0], o.inputs[0])

def newmat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear()
    MATS[name] = m; return m, NT(m.node_tree)

def mat(name, col, paint=.35, rough=.6, metal=0, scale=3, rnd=0, emit=0, flat=False, trans=0):
    """Painterly surface: base colour broken up by soft brush-like noise."""
    if name in MATS: return MATS[name]
    m, t = newmat(name); c = hx(col)
    tc = t.node('ShaderNodeTexCoord').outputs['Object']
    if flat:
        # ink / paper: mostly self-lit so faces stay clean like the reference
        em = t.node('ShaderNodeEmission'); em.inputs[0].default_value = c; em.inputs[1].default_value = 1
        df = t.node('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = c
        mx = t.node('ShaderNodeMixShader'); mx.inputs[0].default_value = .45
        t.l.new(em.outputs[0], mx.inputs[1]); t.l.new(df.outputs[0], mx.inputs[2]); finish(t, mx.outputs[0]); return m
    n = t.noise(tc, scale, 4, 1.2); n2 = t.noise(tc, scale*6, 3, .4)
    k = t.math('ADD', t.math('MULTIPLY', n, .75), t.math('MULTIPLY', n2, .25))
    dark = tuple(x*(1-paint) for x in c[:3])+(1,); light = tuple(min(1, x*(1+paint)+paint*.03) for x in c[:3])+(1,)
    col_ = t.ramp(k, [(.32, dark), (.5, c), (.68, light)])
    if rnd:
        oi = t.node('ShaderNodeObjectInfo').outputs['Random']
        h = t.node('ShaderNodeHueSaturation'); t.set(h.inputs['Color'], col_)
        t.set(h.inputs['Hue'], t.math('ADD', .5-rnd*.06, t.math('MULTIPLY', oi, rnd*.1)))
        t.set(h.inputs['Value'], t.math('ADD', 1-rnd*.45, t.math('MULTIPLY', oi, rnd*.9))); col_ = h.outputs[0]
    b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], col_)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: t.set(b.inputs['Emission Color'], col_); b.inputs['Emission Strength'].default_value = emit
    out = b.outputs[0]
    if trans:
        tr = t.node('ShaderNodeBsdfTranslucent'); t.set(tr.inputs[0], col_)
        mx = t.node('ShaderNodeMixShader'); mx.inputs[0].default_value = trans
        t.l.new(out, mx.inputs[1]); t.l.new(tr.outputs[0], mx.inputs[2]); out = mx.outputs[0]
    finish(t, out); return m

def planks(name, col, w=.28, l=4.5, rough=.55, gap=.03, vary=.3):
    """Wood planking from UVs measured in metres."""
    if name in MATS: return MATS[name]
    m, t = newmat(name); c = hx(col); uv = t.node('ShaderNodeTexCoord').outputs['UV']
    br = t.node('ShaderNodeTexBrick'); t.set(br.inputs['Vector'], uv)
    br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = l; br.inputs['Row Height'].default_value = w
    br.inputs['Mortar Size'].default_value = gap*w*1.6; br.inputs['Mortar Smooth'].default_value = .2; br.offset = .37
    br.inputs['Color1'].default_value = tuple(x*(1-vary) for x in c[:3])+(1,)
    br.inputs['Color2'].default_value = tuple(min(1, x*(1+vary)) for x in c[:3])+(1,)
    br.inputs['Mortar'].default_value = tuple(x*.22 for x in c[:3])+(1,)
    g = t.noise(t.mapping(uv, (.6, 9, 1)), 2.2, 4, .8)
    g2 = t.noise(uv, .35, 3, 1)
    k = t.math('ADD', .72, t.math('ADD', t.math('MULTIPLY', g, .34), t.math('MULTIPLY', g2, .24)))
    cc = t.node('ShaderNodeCombineColor')
    for i in range(3): t.set(cc.inputs[i], k)
    col_ = t.mix(1, br.outputs['Color'], cc.outputs[0], 'MULTIPLY')
    b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], col_); b.inputs['Roughness'].default_value = rough
    finish(t, b.outputs[0]); return m

def image_mat(name, path, rough=.8, emit=0):
    if name in MATS: return MATS[name]
    m, t = newmat(name); im = t.node('ShaderNodeTexImage'); im.image = bpy.data.images.load(path)
    b = t.node('ShaderNodeBsdfPrincipled'); t.l.new(im.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if emit: t.l.new(im.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    finish(t, b.outputs[0]); return m

def ink_mat():
    if 'ink_shell' in MATS: return MATS['ink_shell']
    m, t = newmat('ink_shell'); g = t.node('ShaderNodeNewGeometry').outputs['Backfacing']
    cam = t.node('ShaderNodeLightPath').outputs['Is Camera Ray']
    vis = t.math('MULTIPLY', cam, t.math('SUBTRACT', 1, g))
    em = t.node('ShaderNodeEmission'); em.inputs[0].default_value = hx('#120d12')
    tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], vis)
    t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(em.outputs[0], mx.inputs[2])
    o = t.node('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o.inputs[0]); return m
def ink(ob, w=.012):
    """Black contour: inverted hull seen by camera rays only."""
    ob.data.materials.append(ink_mat())
    s = ob.modifiers.new('ink', 'SOLIDIFY'); s.thickness = w; s.offset = 1; s.use_flip_normals = True
    s.use_rim = False; s.material_offset = len(ob.data.materials)-1; return ob

# ------------------------------------------------------------- mesh helpers
def link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent: ob.parent = parent
    return ob
def empty(name='e', loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc; return link(o, parent)
def mesh(name, V, F, mats=(), mi=None, uv=None, smooth=False, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index', mi)
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    if uv is not None:
        l = me.uv_layers.new(); vi = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', vi)
        l.data.foreach_set('uv', np.asarray(uv, float)[vi].ravel())
    me.update(); return link(bpy.data.objects.new(name, me), parent)
def from_bm(name, bm, m, smooth=False, parent=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    return link(bpy.data.objects.new(name, me), parent)
def box(size, loc=(0, 0, 0), m=None, bevel=.0, rot=(0, 0, 0), parent=None, uvm=False):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', profile=.6)
    if uvm:
        l = bm.loops.layers.uv.new()
        for f in bm.faces:
            n = f.normal
            for lp in f.loops:
                p = lp.vert.co
                lp[l].uv = (p.x+p.y, p.z) if abs(n.z) < .7 else ((p.x, p.y) if size[0] >= size[1] else (p.y, p.x))
    o = from_bm('box', bm, m, False, parent); o.location = loc; o.rotation_euler = rot; return o
def sphere(r, loc=(0, 0, 0), m=None, seg=20, scale=(1, 1, 1), parent=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg//2, radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    o = from_bm('sph', bm, m, True, parent); o.location = loc; return o
def tube(pts, r, m=None, n=8, parent=None, smooth=True, caps=True):
    """Swept tube; r is a number or one radius per point."""
    P = [Vector(p) for p in pts]; k = len(P); rr = r if isinstance(r, (list, tuple)) else [r]*k
    V = []; F = []; up = None
    for i, p in enumerate(P):
        d = (P[min(i+1, k-1)]-P[max(i-1, 0)]).normalized()
        if up is None: up = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))
        s = d.cross(up).normalized(); up = s.cross(d).normalized()
        for j in range(n):
            a = 2*math.pi*j/n; V.append(p+(s*math.cos(a)+up*math.sin(a))*rr[i])
    for i in range(k-1):
        for j in range(n):
            a = i*n+j; b = i*n+(j+1) % n; F.append((a, b, b+n, a+n))
    if caps: F += [tuple(range(n))[::-1], tuple(range((k-1)*n, k*n))]
    return mesh('tube', V, F, m, smooth=smooth, parent=parent)
def tubes(segs, r, m, n=4, parent=None):
    """Many straight ropes in a single mesh."""
    V = []; F = []
    for a, b in segs:
        a = Vector(a); b = Vector(b); d = (b-a).normalized()
        u = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0)); s = d.cross(u).normalized(); u = s.cross(d); o = len(V)
        for p in (a, b):
            for j in range(n): V.append(p+(s*math.cos(2*math.pi*j/n)+u*math.sin(2*math.pi*j/n))*r)
        F += [(o+j, o+(j+1) % n, o+n+(j+1) % n, o+n+j) for j in range(n)]
    return mesh('ropes', V, F, m, smooth=True, parent=parent)
def lathe(prof, m, n=32, parent=None, loc=(0, 0, 0), smooth=True, sc=(1, 1)):
    V = [(r*math.cos(2*math.pi*j/n)*sc[0], r*math.sin(2*math.pi*j/n)*sc[1], z) for r, z in prof for j in range(n)]
    F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]
    F += [tuple(range(n))[::-1], tuple(range((len(prof)-1)*n, len(prof)*n))]
    o = mesh('lathe', V, F, m, smooth=smooth, parent=parent); o.location = loc
    return o
def text(s, size, loc, rot, m, depth=.01, parent=None):
    c = bpy.data.curves.new('txt', 'FONT'); c.body = s; c.size = size; c.extrude = depth; c.align_x = 'CENTER'; c.align_y = 'CENTER'
    f = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
    if os.path.exists(f): c.font = bpy.data.fonts.load(f, check_existing=True)
    c.materials.append(m); o = bpy.data.objects.new('txt', c); o.location = loc; o.rotation_euler = rot; return link(o, parent)
def inst(src, loc, rot=(0, 0, 0), s=1, parent=None):
    o = bpy.data.objects.new(src.name, src.data); o.location = loc; o.rotation_euler = rot
    o.scale = (s, s, s) if isinstance(s, (int, float)) else s
    for md in src.modifiers:
        if md.type == 'SOLIDIFY':
            k = o.modifiers.new('ink', 'SOLIDIFY')
            for a in ('thickness', 'offset', 'use_flip_normals', 'use_rim', 'material_offset'): setattr(k, a, getattr(md, a))
    return link(o, parent)
def join(obs, name='joined'):
    """Merge meshes (applying transforms) into one datablock, keeping materials."""
    bm = bmesh.new(); ms = []; bpy.context.view_layer.update()
    for o in obs:
        n0 = len(bm.faces); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); fs = bm.faces[n0:]
        vs = {v for f in fs for v in f.verts}; bmesh.ops.transform(bm, matrix=o.matrix_world, verts=list(vs))
        idx = []
        for m in o.data.materials:
            if m not in ms: ms.append(m)
            idx.append(ms.index(m))
        for f in fs: f.material_index = idx[f.material_index] if idx else 0
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in ms: me.materials.append(m)
    for o in obs: bpy.data.objects.remove(o)
    return link(bpy.data.objects.new(name, me))
def stash(o):
    """Keep a master asset out of the render while its mesh is instanced."""
    o.hide_render = True; o.hide_viewport = True; return o

# ------------------------------------------------------------- scene set-up
def sky(top='#2f74c8', hor='#bfe0f2', cloud=.52, strength=1., cloudcol='#ffffff', seed=0):
    w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); t = NT(w.node_tree)
    d = t.node('ShaderNodeTexCoord').outputs['Generated']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], d)
    z = t.math('MAXIMUM', sp.outputs[2], 0)
    base = t.ramp(z, [(0, hx(hor)), (.22, tuple((a+b)/2 for a, b in zip(hx(hor), hx(top)))), (.6, hx(top))])
    q = t.math('ADD', z, .16); cv = t.node('ShaderNodeCombineXYZ')
    t.set(cv.inputs[0], t.math('DIVIDE', sp.outputs[0], q)); t.set(cv.inputs[1], t.math('DIVIDE', sp.outputs[1], q)); cv.inputs[2].default_value = seed
    n = t.noise(cv.outputs[0], 1.15, 7, .5, .58)
    a = t.math('MULTIPLY', t.step(n, cloud, cloud+.13), t.step(z, .015, .12))
    shade = t.ramp(t.noise(cv.outputs[0], 3.2, 3, .3), [(.35, tuple(x*.78 for x in hx(cloudcol)[:3])), (.6, hx(cloudcol))])
    bg = t.node('ShaderNodeBackground'); t.set(bg.inputs[0], t.mix(a, base, shade)); bg.inputs[1].default_value = strength
    o = t.node('ShaderNodeOutputWorld'); t.l.new(bg.outputs[0], o.inputs[0])
def sun(elev=48, az=-40, strength=4.2, col='#fff0d2', soft=1.2):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.color = hx(col)[:3]; l.angle = R(soft)
    o = bpy.data.objects.new('sun', l); o.rotation_euler = (R(90-elev), 0, R(az)); return link(o)
def area(loc, target, size, power, col='#ffffff'):
    l = bpy.data.lights.new('area', 'AREA'); l.energy = power; l.size = size; l.color = hx(col)[:3]
    o = bpy.data.objects.new('area', l); o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return link(o)
def camera(loc, target, lens=35, dof=None, fstop=2.8):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.clip_end = 5000; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36
    o = link(bpy.data.objects.new('cam', c)); aim(o, loc, target)
    if dof is not None: c.dof.use_dof = True; c.dof.focus_distance = dof; c.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o; return o
def aim(o, loc, target):
    o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def render(path, w=1080, h=1920, samples=48, threads=2):
    s = bpy.context.scene; r = s.render; s.render.engine = 'CYCLES'; r.resolution_x = w; r.resolution_y = h
    r.threads_mode = 'FIXED'; r.threads = threads; c = s.cycles
    c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 16; c.caustics_reflective = False; c.caustics_refractive = False
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    r.image_settings.file_format = 'PNG'; r.filepath = path; bpy.ops.render.render(write_still=True)
