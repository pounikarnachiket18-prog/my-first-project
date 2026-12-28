import bpy, numpy as np
from mathutils import Vector
from mesh import *
R = np.random.RandomState

def import_rocks():
    names = ['boulder_01', 'namaqualand_boulder_02', 'namaqualand_boulder_03', 'namaqualand_boulder_04', 'namaqualand_boulder_05', 'namaqualand_boulder_06', 'rock_07', 'rock_09', 'stone_01', 'moon_rock_01']
    out = {}
    for n in names:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/mod/{n}/{n}.gltf'); new = [o for o in bpy.data.objects if o not in before]
        ms = [o for o in new if o.type == 'MESH']; o = ms[0]; me = o.data.copy(); W = o.matrix_world.copy()
        for q in new: bpy.data.objects.remove(q)
        me.transform(W); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        lo, hi = co.min(0), co.max(0); co = (co - (lo + hi) / 2) / ((hi - lo) / 2); me.vertices.foreach_set('co', co.ravel()); me.update()
        out[n] = me
    return out

def rock_mat(me, name, tint, val, moss=.0):
    """weathered Deccan basalt, box-projected (no UVs/tangents: those are re-uploaded every frame)"""
    s = Sh(name); p = s.pos(); o = s.n('ShaderNodeObjectInfo').outputs['Random']
    raw = s.img('worn_rock_natural_01', s.scale(p, .42), box=True); l = s.n('ShaderNodeRGBToBW', {0: raw}).outputs[0]
    base = s.mix(o, tuple(np.array((.62, .57, .52)) * np.array(tint) * val), tuple(np.array((1.35, 1.16, .92)) * np.array(tint) * val))
    n = s.noise(p, 1.6, 2, .65); c = s.mix(1., s.n('ShaderNodeCombineColor', {0: l, 1: l, 2: l}).outputs[0], base, 'MULTIPLY'); c = s.mix(s.math('MULTIPLY', s.smooth(n, .5, .68), .6), c, (.075, .066, .058))
    if moss:
        nz = s.n('ShaderNodeSeparateXYZ', {0: s.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
        c = s.mix(s.math('MULTIPLY', s.smooth(s.math('ADD', nz, s.math('MULTIPLY', n, 1.1)), 1.42 - moss * .4, 1.66 - moss * .3), .85), c, (.095, .165, .024))
    return s.out(s.bsdf(c, .85, nrm=s.bump(l, .9, .07), spec=.3), simple=(.16, .15, .12))

def river_boulder(i):
    """water-worn boulder: icosphere squashed by random facets, then noise at three scales"""
    import bmesh
    r = R(100 + i); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1.); V = np.array([v.co[:] for v in bm.verts]); me = bpy.data.meshes.new(f'rb{i}'); bm.to_mesh(me); bm.free()
    D = V.copy(); rad = np.ones(len(V))
    for k in range(13):
        n = r.normal(size=3); n[2] *= .7; n /= np.linalg.norm(n); h = r.uniform(.74, .95); c = D @ n; q = np.where(c > .02, h / np.maximum(c, .02), 9.); rad = -np.log(np.exp(-rad * 16) + np.exp(-q * 16)) / 16
    from mathutils import noise as mn
    o = Vector(r.uniform(-50, 50, 3)); f = np.array([mn.fractal(Vector(v) * 1.5 + o, 1., 2., 3) for v in D]); g = np.array([mn.fractal(Vector(v) * 6 + o, .9, 2.1, 4) for v in D]); rad += .055 * f + .016 * g
    P = D * rad[:, None]; P = P / np.abs(P).max(0); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update()
    tn = [(1.02, .88, .72), (1.18, 1.0, .74), (.92, .78, .68), (.86, .82, .78), (1.08, .84, .62), (.98, .93, .84)][i]
    s = Sh(f'rbm{i}'); p = s.objco(); a = s.img('worn_rock_natural_01', s.scale(p, .62), box=True); b = s.img('lichen_rock', s.scale(p, .5), box=True); n1 = s.noise(p, 1.3, 3, .62); n2 = s.noise(p, 7., 3, .7)
    c = s.tint(a, tn, .85); c = s.hsv(c, .5, 1.12, .92); c = s.mix(s.math('MULTIPLY', s.smooth(n1, .50, .66), .55), c, s.tint(b, (1.5, 1.35, 1.2), .85)); c = s.mix(s.math('MULTIPLY', s.smooth(n2, .56, .72), .5), c, (.10, .078, .06)); c = s.mix(s.math('MULTIPLY', s.smooth(n2, .44, .30), .30), c, (.46, .38, .29))
    z = s.n('ShaderNodeSeparateXYZ', {0: s.pos()}).outputs[2]; wet = s.math('MULTIPLY', s.smooth(z, 1.75, 1.2), .55); c = s.mix(wet, c, (.045, .036, .028))
    h = s.math('MULTIPLY', n2, 1.3); me.materials.clear(); me.materials.append(s.out(s.bsdf(c, .72, nrm=s.bump(h, .75, .06), spec=.35), simple=(.3, .25, .19)))
    ob = bpy.data.objects.new(f'hero{i}', me); bpy.context.scene.collection.objects.link(ob); ob.location = (0, 0, -500); return ob
