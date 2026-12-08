"""v5 environment = the reference look: flat light-grey concrete slab floor to the horizon,
bright blue sky with big white cumulus clouds, strong neutral sun.  No dirt, no haze."""
import math
import bpy
from lib import *

D, C = bpy.data, bpy.context
TILE = 3.2  # slab size (m)


def floor_material():
    m = new_mat('floor5')
    nt, ln = nodes(m)
    b = nt.get('Principled BSDF')
    tc = nt.new('ShaderNodeTexCoord')
    sc = nt.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = 1.0 / TILE
    ln.new(tc.outputs['Object'], sc.inputs[0])
    fl = nt.new('ShaderNodeVectorMath'); fl.operation = 'FLOOR'; ln.new(sc.outputs[0], fl.inputs[0])
    fr = nt.new('ShaderNodeVectorMath'); fr.operation = 'FRACTION'; ln.new(sc.outputs[0], fr.inputs[0])
    sep = nt.new('ShaderNodeSeparateXYZ'); ln.new(fr.outputs[0], sep.inputs[0])
    # joint mask: distance to tile edge
    def edge(out):
        a = nt.new('ShaderNodeMath'); a.operation = 'SUBTRACT'; a.inputs[1].default_value = 0.5
        ln.new(out, a.inputs[0])
        ab = nt.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; ln.new(a.outputs[0], ab.inputs[0])
        return ab
    ex, ey = edge(sep.outputs['X']), edge(sep.outputs['Y'])
    mx = nt.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
    ln.new(ex.outputs[0], mx.inputs[0]); ln.new(ey.outputs[0], mx.inputs[1])
    joint = nt.new('ShaderNodeMapRange')
    joint.inputs['From Min'].default_value = 0.4955; joint.inputs['From Max'].default_value = 0.4985
    ln.new(mx.outputs[0], joint.inputs['Value'])
    # per-slab tone
    wn = nt.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'
    ln.new(fl.outputs[0], wn.inputs['Vector'])
    tone = nt.new('ShaderNodeValToRGB')
    e = tone.color_ramp.elements
    e[0].color = srgb('#8e8f90'); e[1].color = srgb('#acacab')
    ln.new(wn.outputs['Value'], tone.inputs['Fac'])
    # concrete mottling + streaks
    n1 = nt.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 2.2; n1.inputs['Detail'].default_value = 10
    n1.inputs['Roughness'].default_value = 0.62
    ln.new(tc.outputs['Object'], n1.inputs['Vector'])
    ov = nt.new('ShaderNodeMix'); ov.data_type = 'RGBA'; ov.blend_type = 'OVERLAY'
    ov.inputs['Factor'].default_value = 0.5
    ln.new(tone.outputs['Color'], ov.inputs['A']); ln.new(n1.outputs['Fac'], ov.inputs['B'])
    jm = nt.new('ShaderNodeMix'); jm.data_type = 'RGBA'
    ln.new(joint.outputs[0], jm.inputs['Factor'])
    ln.new(ov.outputs['Result'], jm.inputs['A']); jm.inputs['B'].default_value = srgb('#6f7378')
    ln.new(jm.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.82
    b.inputs['Specular IOR Level'].default_value = 0.12
    g = nt.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = 60; g.inputs['Detail'].default_value = 6
    ln.new(tc.outputs['Object'], g.inputs['Vector'])
    bp = nt.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12
    ln.new(g.outputs['Fac'], bp.inputs['Height']); ln.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def build_ground(mats):
    m = floor_material()
    mats['ground'] = m
    ob = mesh_ob('floor5', [(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], m)
    return ob


def build_world():
    w = D.worlds.new('sky5')
    C.scene.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt, ln = w.node_tree.nodes, w.node_tree.links
    bg = nt.get('Background')
    tc = nt.new('ShaderNodeTexCoord')
    sep = nt.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Generated'], sep.inputs[0])
    zc = nt.new('ShaderNodeMath'); zc.operation = 'MAXIMUM'; zc.inputs[1].default_value = 0
    ln.new(sep.outputs['Z'], zc.inputs[0])
    grad = nt.new('ShaderNodeValToRGB')
    e = grad.color_ramp.elements
    e[0].position = 0.0; e[0].color = srgb('#dfe6ee')
    e[1].position = 0.6; e[1].color = srgb('#2f6fd0')
    m1 = e.new(0.06); m1.color = srgb('#b9cde6')
    m2 = e.new(0.25); m2.color = srgb('#5d92dc')
    ln.new(zc.outputs[0], grad.inputs['Fac'])
    # clouds projected on a plane: xy / (z + k)
    den = nt.new('ShaderNodeMath'); den.operation = 'ADD'; den.inputs[1].default_value = 0.12
    ln.new(zc.outputs[0], den.inputs[0])
    dx = nt.new('ShaderNodeMath'); dx.operation = 'DIVIDE'; ln.new(sep.outputs['X'], dx.inputs[0]); ln.new(den.outputs[0], dx.inputs[1])
    dy = nt.new('ShaderNodeMath'); dy.operation = 'DIVIDE'; ln.new(sep.outputs['Y'], dy.inputs[0]); ln.new(den.outputs[0], dy.inputs[1])
    comb = nt.new('ShaderNodeCombineXYZ')
    ln.new(dx.outputs[0], comb.inputs['X']); ln.new(dy.outputs[0], comb.inputs['Y'])
    cn = nt.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 1.1; cn.inputs['Detail'].default_value = 12
    cn.inputs['Roughness'].default_value = 0.58
    ln.new(comb.outputs[0], cn.inputs['Vector'])
    cr = nt.new('ShaderNodeMapRange')
    cr.inputs['From Min'].default_value = 0.47; cr.inputs['From Max'].default_value = 0.62
    ln.new(cn.outputs['Fac'], cr.inputs['Value'])
    hor = nt.new('ShaderNodeMapRange'); hor.inputs['From Min'].default_value = 0.0; hor.inputs['From Max'].default_value = 0.08
    ln.new(zc.outputs[0], hor.inputs['Value'])
    cf = nt.new('ShaderNodeMath'); cf.operation = 'MULTIPLY'
    ln.new(cr.outputs[0], cf.inputs[0]); ln.new(hor.outputs[0], cf.inputs[1])
    # cloud shading: bright tops, soft grey undersides
    shade = nt.new('ShaderNodeMapRange')
    shade.inputs['From Min'].default_value = 0.5; shade.inputs['From Max'].default_value = 0.75
    ln.new(cn.outputs['Fac'], shade.inputs['Value'])
    cc = nt.new('ShaderNodeMix'); cc.data_type = 'RGBA'
    cc.inputs['A'].default_value = srgb('#aeb6c2'); cc.inputs['B'].default_value = srgb('#ffffff')
    ln.new(shade.outputs[0], cc.inputs['Factor'])
    mix = nt.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    ln.new(grad.outputs['Color'], mix.inputs['A']); ln.new(cc.outputs['Result'], mix.inputs['B'])
    ln.new(cf.outputs[0], mix.inputs['Factor'])
    ln.new(mix.outputs['Result'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.25
    sun = D.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.angle = math.radians(2.0)
    sun.color = (1.0, 0.98, 0.95)
    so = D.objects.new('sun', sun); link(so)
    so.rotation_euler = (math.radians(45), 0, math.radians(-30))
    return w
