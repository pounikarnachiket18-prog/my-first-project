"""Construction-site environment: displaced wet-mud ground with track ruts, dig pit, spoil
piles, puddles; procedural sky with clouds; sun + fill."""
import math
import numpy as np
from lib import *

rng = np.random.default_rng(7)


def value_noise(x, y, scale, seed):
    r = np.random.default_rng(seed)
    g = r.random((257, 257)).astype(np.float32)
    xs, ys = x / scale, y / scale
    xi, yi = np.floor(xs).astype(int), np.floor(ys).astype(int)
    fx, fy = xs - xi, ys - yi
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    xi %= 256; yi %= 256
    a = g[xi, yi]; b = g[xi + 1, yi]; c = g[xi, yi + 1]; d = g[xi + 1, yi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(x, y, scale, oct=5, seed=1):
    s, amp, tot = 0, 1.0, 0
    for o in range(oct):
        s = s + amp * (value_noise(x, y, scale / (2 ** o), seed + o) - 0.5)
        tot += amp
        amp *= 0.5
    return s / tot


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def height(x, y):
    h = fbm(x + 100, y + 100, 6.0, 5, 3) * 0.22 + fbm(x, y, 0.6, 3, 11) * 0.035
    wet = np.zeros_like(x)
    # old track ruts running along X (machine path) and a crossing set at an angle
    for yc in (-1.195, 1.195, -3.6, 3.2):
        d = np.abs(y - yc)
        w = smooth(0.42, 0.25, d)
        cle = 0.012 * np.sign(np.sin(x * 2 * math.pi / 0.19)) * w
        h = h - 0.07 * w + cle
        wet = np.maximum(wet, w * smooth(0.45, 0.75, value_noise(x, y, 1.3, 21)))
    for k in range(2):
        yy = (y - 2.5) * math.cos(0.6) - (x + 6) * math.sin(0.6) + k * 2.4
        w = smooth(0.4, 0.22, np.abs(yy)) * smooth(-14, -8, x)
        h = h - 0.06 * w
        wet = np.maximum(wet, w * smooth(0.5, 0.8, value_noise(x, y, 1.7, 31)))
    # excavation pit ahead of the machine (x -9.5..-6.5)
    pd = np.sqrt(((x + 8.2) / 1.9) ** 2 + (y / 1.7) ** 2)
    pit = smooth(1.0, 0.55, pd)
    h = h - 0.75 * pit
    wet = np.maximum(wet, smooth(0.45, 0.2, pd))
    # spoil piles
    for cx, cy, r, hh in ((-7.6, 4.3, 2.2, 1.25), (-10.5, -4.5, 2.6, 0.9), (6.5, 6.0, 3.0, 0.8)):
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r
        h = h + hh * smooth(1.0, 0.0, d) ** 1.4 * (1 + 0.25 * fbm(x, y, 0.8, 3, 41))
    # flatten / pool water in low wet areas
    wet = np.clip(wet, 0, 1)
    h = h - 0.01 * wet
    return h, wet


def build_ground(mats):
    # detailed patch
    n = 300
    xs = np.linspace(-24, 16, n)
    ys = np.linspace(-20, 20, n)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    H, WET = height(X, Y)
    # fade displacement to 0 at the patch border
    edge = smooth(0, 3.0, np.minimum.reduce([X - xs[0], xs[-1] - X, Y - ys[0], ys[-1] - Y]))
    H = H * edge - 0.02 * (1 - edge)
    verts = np.stack([X.ravel(), Y.ravel(), H.ravel()], 1)
    idx = np.arange(n * n).reshape(n, n)
    faces = np.stack([idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()], 1)
    me = D.meshes.new('ground')
    me.vertices.add(len(verts)); me.vertices.foreach_set('co', verts.astype(np.float32).ravel())
    me.loops.add(faces.size); me.loops.foreach_set('vertex_index', faces.astype(np.int32).ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set('loop_start', (np.arange(len(faces)) * 4).astype(np.int32))
    me.update(); me.validate()
    at = me.attributes.new('wet', 'FLOAT', 'POINT')
    at.data.foreach_set('value', (WET * edge).astype(np.float32).ravel())
    me.shade_smooth()
    me.materials.append(mats['ground'])
    ob = D.objects.new('ground', me)
    link(ob)
    # far ground disc
    far = mesh_ob('far_ground', [(-2000, -2000, -0.03), (2000, -2000, -0.03), (2000, 2000, -0.03), (-2000, 2000, -0.03)],
                  [(0, 1, 2, 3)], mats['ground'])
    # distant soil mounds / embankments on the horizon
    r = np.random.default_rng(5)
    for k in range(14):
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(60, 160)
        s = sphere(f'mound{k}', 1.0, (d * math.cos(a), d * math.sin(a), -2), mats['ground'], n=20, m=10,
                   scale=(r.uniform(10, 26), r.uniform(8, 16), r.uniform(1.8, 4.0)))
    return ob


def height_at(x, y):
    h, _ = height(np.array([x]), np.array([y]))
    return float(h[0])


def ground_material():
    m = new_mat('ground')
    nt, ln = nodes(m)
    b = nt.get('Principled BSDF')
    out = nt.get('Material Output')
    tc = nt.new('ShaderNodeTexCoord')
    n1 = nt.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.35; n1.inputs['Detail'].default_value = 6
    ln.new(tc.outputs['Object'], n1.inputs['Vector'])
    ramp = nt.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position = 0.35; e[0].color = srgb('#3d3127')
    e[1].position = 0.7; e[1].color = srgb('#6e5c49')
    mid = e.new(0.52); mid.color = srgb('#55483C')
    ln.new(n1.outputs['Fac'], ramp.inputs['Fac'])
    wet = nt.new('ShaderNodeAttribute'); wet.attribute_name = 'wet'
    # wetness darkens + makes glossy
    darken = nt.new('ShaderNodeMix'); darken.data_type = 'RGBA'
    ln.new(ramp.outputs['Color'], darken.inputs['A']); darken.inputs['B'].default_value = srgb('#241b13')
    ln.new(wet.outputs['Fac'], darken.inputs['Factor'])
    ln.new(darken.outputs['Result'], b.inputs['Base Color'])
    rough = nt.new('ShaderNodeMapRange')
    rough.inputs['To Min'].default_value = 0.78; rough.inputs['To Max'].default_value = 0.06
    ln.new(wet.outputs['Fac'], rough.inputs['Value'])
    # general dampness noise
    rn = nt.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value = 1.8
    ln.new(tc.outputs['Object'], rn.inputs['Vector'])
    rmul = nt.new('ShaderNodeMath'); rmul.operation = 'MULTIPLY_ADD'
    ln.new(rn.outputs['Fac'], rmul.inputs[0]); rmul.inputs[1].default_value = 0.35
    ln.new(rough.outputs[0], rmul.inputs[2])
    rmin = nt.new('ShaderNodeMath'); rmin.operation = 'MINIMUM'; rmin.inputs[1].default_value = 0.95
    ln.new(rmul.outputs[0], rmin.inputs[0])
    wr = nt.new('ShaderNodeMath'); wr.operation = 'MULTIPLY_ADD'
    ln.new(wet.outputs['Fac'], wr.inputs[0]); wr.inputs[1].default_value = -0.4
    ln.new(rmin.outputs[0], wr.inputs[2])
    ln.new(wr.outputs[0], b.inputs['Roughness'])
    # soil grain + clods bump (reduced where wet)
    g1 = nt.new('ShaderNodeTexNoise'); g1.inputs['Scale'].default_value = 9; g1.inputs['Detail'].default_value = 10
    g1.inputs['Roughness'].default_value = 0.7
    ln.new(tc.outputs['Object'], g1.inputs['Vector'])
    vor = nt.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 26
    ln.new(tc.outputs['Object'], vor.inputs['Vector'])
    addh = nt.new('ShaderNodeMath'); addh.operation = 'MULTIPLY_ADD'
    ln.new(vor.outputs['Distance'], addh.inputs[0]); addh.inputs[1].default_value = 0.5
    ln.new(g1.outputs['Fac'], addh.inputs[2])
    dry = nt.new('ShaderNodeMath'); dry.operation = 'SUBTRACT'; dry.inputs[0].default_value = 1.0
    ln.new(wet.outputs['Fac'], dry.inputs[1])
    bs = nt.new('ShaderNodeMath'); bs.operation = 'MULTIPLY_ADD'
    ln.new(dry.outputs[0], bs.inputs[0]); bs.inputs[1].default_value = 0.55; bs.inputs[2].default_value = 0.08
    bump = nt.new('ShaderNodeBump'); bump.inputs['Distance'].default_value = 0.02
    ln.new(bs.outputs[0], bump.inputs['Strength']); ln.new(addh.outputs[0], bump.inputs['Height'])
    ln.new(bump.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Specular IOR Level'].default_value = 0.5
    # aerial perspective: blend to haze with camera distance
    cam = nt.new('ShaderNodeCameraData')
    mr = nt.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 12; mr.inputs['From Max'].default_value = 260
    mr.inputs['To Max'].default_value = 0.85
    ln.new(cam.outputs['View Distance'], mr.inputs['Value'])
    em = nt.new('ShaderNodeEmission'); em.inputs['Color'].default_value = srgb('#c9c4b8'); em.inputs['Strength'].default_value = 1.0
    mx = nt.new('ShaderNodeMixShader')
    ln.new(mr.outputs[0], mx.inputs[0]); ln.new(b.outputs[0], mx.inputs[1]); ln.new(em.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs['Surface'])
    return m


def build_world():
    w = D.worlds.new('sky')
    C.scene.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt, ln = w.node_tree.nodes, w.node_tree.links
    bg = nt.get('Background')
    tc = nt.new('ShaderNodeTexCoord')
    sep = nt.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Generated'], sep.inputs[0])
    # vertical gradient
    grad = nt.new('ShaderNodeValToRGB')
    e = grad.color_ramp.elements
    e[0].position = 0.0; e[0].color = srgb('#d7d6cf')
    e[1].position = 0.55; e[1].color = srgb('#4f7fb8')
    m1 = e.new(0.08); m1.color = srgb('#c3ccd2')
    m2 = e.new(0.25); m2.color = srgb('#87a7c8')
    zc = nt.new('ShaderNodeMath'); zc.operation = 'MAXIMUM'; zc.inputs[1].default_value = 0
    ln.new(sep.outputs['Z'], zc.inputs[0]); ln.new(zc.outputs[0], grad.inputs['Fac'])
    # clouds: project direction onto plane: xy / (z + 0.08)
    den = nt.new('ShaderNodeMath'); den.operation = 'ADD'; den.inputs[1].default_value = 0.1
    ln.new(zc.outputs[0], den.inputs[0])
    comb = nt.new('ShaderNodeCombineXYZ')
    dx = nt.new('ShaderNodeMath'); dx.operation = 'DIVIDE'; ln.new(sep.outputs['X'], dx.inputs[0]); ln.new(den.outputs[0], dx.inputs[1])
    dy = nt.new('ShaderNodeMath'); dy.operation = 'DIVIDE'; ln.new(sep.outputs['Y'], dy.inputs[0]); ln.new(den.outputs[0], dy.inputs[1])
    ln.new(dx.outputs[0], comb.inputs['X']); ln.new(dy.outputs[0], comb.inputs['Y'])
    cn = nt.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 0.9; cn.inputs['Detail'].default_value = 9
    cn.inputs['Roughness'].default_value = 0.6
    ln.new(comb.outputs[0], cn.inputs['Vector'])
    cr = nt.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.5; cr.color_ramp.elements[1].position = 0.72
    ln.new(cn.outputs['Fac'], cr.inputs['Fac'])
    hor = nt.new('ShaderNodeMapRange'); hor.inputs['From Min'].default_value = 0.0; hor.inputs['From Max'].default_value = 0.12
    ln.new(zc.outputs[0], hor.inputs['Value'])
    cf = nt.new('ShaderNodeMath'); cf.operation = 'MULTIPLY'
    bw = nt.new('ShaderNodeRGBToBW'); ln.new(cr.outputs['Color'], bw.inputs[0])
    ln.new(bw.outputs[0], cf.inputs[0]); ln.new(hor.outputs[0], cf.inputs[1])
    cloudcol = nt.new('ShaderNodeMix'); cloudcol.data_type = 'RGBA'
    cloudcol.inputs['A'].default_value = srgb('#9aa0a6'); cloudcol.inputs['B'].default_value = srgb('#f4f1ea')
    ln.new(cn.outputs['Fac'], cloudcol.inputs['Factor'])
    mix = nt.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    ln.new(grad.outputs['Color'], mix.inputs['A']); ln.new(cloudcol.outputs['Result'], mix.inputs['B'])
    fc = nt.new('ShaderNodeMath'); fc.operation = 'MULTIPLY'; fc.inputs[1].default_value = 0.85
    ln.new(cf.outputs[0], fc.inputs[0]); ln.new(fc.outputs[0], mix.inputs['Factor'])
    ln.new(mix.outputs['Result'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.15
    # sun (warm, late morning) from camera-left front, + sky fill
    sun = D.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(1.2)
    sun.color = (1.0, 0.93, 0.82)
    so = D.objects.new('sun', sun); link(so)
    so.rotation_euler = (math.radians(52), 0, math.radians(-38))
    return w
