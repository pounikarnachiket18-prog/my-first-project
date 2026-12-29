"""Billowing smoke and fire: lumpy soft-edged clouds. Each cloud is a displaced ball whose silhouette melts away, so many of them read as one mass."""
from hunt import *
_L = []
def lumps(k):
    if len(_L) < 6 or any(m.users < 0 for m in _L):
        _L.clear()
        for q in range(6):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); 
            for v in bm.verts:
                p = v.co.copy(); n = 0
                for f, a in ((1.5, .30), (3.1, .20), (6.3, .10)): n += a*(1-2.2*abs(noise.noise(p*f+Vector((q*7.1, q*3.3, f)))))
                v.co = p*(.72+n)
            me = bpy.data.meshes.new(f'lump{q}'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.use_fake_user = True; _L.append(me)
    return _L[k % 6]
def smokemat(name, dark, light, op=.92, glow=.0):
    if name in MATS: return MATS[name]
    m, t = newmat(name); g = t.node('ShaderNodeNewGeometry'); lw = t.node('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; fc = t.math('SUBTRACT', 1, lw.outputs['Facing']); q = t.node('ShaderNodeTexCoord').outputs['Object']; n = t.noise(q, 2.2, 6, .8, .6); al = t.math('MULTIPLY', t.step(t.math('ADD', fc, t.math('MULTIPLY', t.math('SUBTRACT', n, .5), .8)), .10, .62), op)
    c = t.ramp(t.math('ADD', t.math('MULTIPLY', n, .7), t.math('MULTIPLY', fc, .3)), [(.30, hx(dark)), (.62, hx(light))]); d = t.node('ShaderNodeBsdfDiffuse'); t.set(d.inputs[0], c); e = t.node('ShaderNodeEmission'); t.set(e.inputs[0], c); e.inputs[1].default_value = glow; a = t.node('ShaderNodeAddShader'); t.l.new(d.outputs[0], a.inputs[0]); t.l.new(e.outputs[0], a.inputs[1]); h = t.node('ShaderNodeGroup'); h.node_tree = haze_group(); t.l.new(a.outputs[0], h.inputs[0]); tr = t.node('ShaderNodeBsdfTransparent'); x = t.node('ShaderNodeMixShader'); t.set(x.inputs[0], al); t.l.new(tr.outputs[0], x.inputs[1]); t.l.new(h.outputs[0], x.inputs[2]); o = t.node('ShaderNodeOutputMaterial'); t.l.new(x.outputs[0], o.inputs[0]); return m
def firemat(name='fireball', k=2.0):
    if name in MATS: return MATS[name]
    m, t = newmat(name); lw = t.node('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; fc = t.math('SUBTRACT', 1, lw.outputs['Facing']); q = t.node('ShaderNodeTexCoord').outputs['Object']; n = t.noise(q, 1.9, 7, 1.0, .62); hot = t.node('ShaderNodeObjectInfo').outputs['Color']; sp = t.node('ShaderNodeSeparateColor'); t.set(sp.inputs[0], hot); f = t.math('ADD', t.math('ADD', t.math('MULTIPLY', n, 1.25), t.math('MULTIPLY', fc, .30)), t.math("SUBTRACT", sp.outputs[0], .86))
    c = t.ramp(f, [(.12, hx('#150a0c')), (.30, hx('#5e1408')), (.44, hx('#d93a06')), (.56, hx("#ff9a1c")), (.72, hx('#ffd257')), (.95, hx('#fff4c8'))]); e = t.node('ShaderNodeEmission'); t.set(e.inputs[0], c); t.set(e.inputs[1], t.math('ADD', .35, t.math('MULTIPLY', t.step(f, .25, .9), k))); al = t.step(t.math('ADD', fc, t.math('MULTIPLY', t.math('SUBTRACT', n, .5), .9)), .06, .40); tr = t.node('ShaderNodeBsdfTransparent'); x = t.node('ShaderNodeMixShader'); t.set(x.inputs[0], al); t.l.new(tr.outputs[0], x.inputs[1]); t.l.new(e.outputs[0], x.inputs[2]); o = t.node('ShaderNodeOutputMaterial'); t.l.new(x.outputs[0], o.inputs[0]); return m
def cloud(k, m):
    me = lumps(k).copy(); me.materials.append(m); o = link(bpy.data.objects.new('cloud', me)); o.location = (0, 0, -900); return o
