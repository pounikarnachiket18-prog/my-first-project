"""human.py parts -> Blender meshes and materials"""
import os, bpy, numpy as np, human as Hu
from mesh import *
from materials import M
D = Hu.MHD
def mats():
    def im(p, nc=False): return image(p, nc)
    def skin(n, p, tint, sat=1.):
        s = Sh(n); uv = s.n('ShaderNodeUVMap', uv_map='uv').outputs[0]; t = s.n('ShaderNodeTexImage', {'Vector': uv}); t.image = im(p); c = s.mix(1., s.hsv(t.outputs[0], .5, sat), tint, 'MULTIPLY'); p_ = s.objco(); d = s.smooth(s.noise(p_, 9., 4, .65), .50, .72); c = s.mix(s.math('MULTIPLY', d, .30), c, (.34, .25, .17)); b = s.n('ShaderNodeRGBToBW', {0: t.outputs[0]}).outputs[0]; nb = s.bump(s.math('ADD', s.math('MULTIPLY', b, 1.), s.math('MULTIPLY', s.noise(p_, 420., 2), .10)), .28, .004)
        o = s.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .56, 'Specular IOR Level': .30, 'Normal': nb, 'Subsurface Weight': .10, 'Subsurface Radius': (1., .32, .16), 'Subsurface Scale': .012}).outputs[0]; M[n] = s.out(o)
    k = D + '/sys/skins/'; skin('skin0', k + 'old_asian_male/old_lightskinned_male_diffuse2.png', (.50, .42, .36)); skin('skin1', k + 'middleage_caucasian_male/middleage_lightskinned_male_diffuse.png', (.42, .33, .26)); skin('skin2', k + 'middleage_african_male/middleage_darkskinned_male_diffuse.png', (1.05, 1.0, .95)); skin('skinq', D + '/skins01/skins/cutoff3d_indian_female_skin/indian_skin2e.png', (.62, .52, .44))
    def cloth(n, col, rough=.85, sc=1., sheen=.0, wrinkle=1., spec=.2):
        s = Sh(n); p = s.objco(); w = s.noise(s.scale(p, (1, 1, .35)), 14 * sc, 4, .6); di = s.smooth(s.noise(p, 5, 4, .65), .42, .75); c = s.mix(s.math('MULTIPLY', di, .45), col, tuple(v * q for v, q in zip(col, (.55, .46, .36)))); th = s.n('ShaderNodeTexWave', {'Vector': p, 'Scale': 160.}).outputs[1]; M[n] = s.out(s.bsdf(c, rough, nrm=s.bump(s.math('ADD', w, s.math('MULTIPLY', th, .04)), .55 * wrinkle, .012), spec=spec))
    for i, m in enumerate(Hu.MEN): cloth(f'cloth{i}', m['cloth']); cloth(f'turban{i}', m['tcol'], .8, 2.2)
    cloth('silkred', (.40, .008, .022), .34, 1., wrinkle=.6, spec=.55); cloth('blouse', (.34, .15, .015), .72, 1.4, wrinkle=.8, spec=.25); cloth('basket', (.30, .17, .06), .8, 3); cloth('toolwood', (.22, .11, .045), .55, 3)
    def simple(n, col, r, me=0.): s = Sh(n); M[n] = s.out(s.bsdf(col, r, me))
    s = Sh('hairm'); w = s.noise(s.scale(s.objco(), (40, 400, 90)), 1., 3); M['hairm'] = s.out(s.bsdf(s.mix(w, (.006, .005, .004), (.024, .018, .014)), .62, nrm=s.bump(w, .5, .004), spec=.3)); simple('jasmine', (.82, .80, .70), .6); simple('rubble', (.33, .22, .14), .95)
    s = Sh('zari'); w = s.n('ShaderNodeTexVoronoi', {'Vector': s.objco(), 'Scale': 60.}).outputs[0]; M['zari'] = s.out(s.bsdf(s.mix(s.smooth(w, .2, .5), (.85, .50, .10), (.42, .16, .02)), .32, .75)); s = Sh('iron'); M['iron'] = s.out(s.bsdf(s.mix(s.noise(s.objco(), 40, 4), (.10, .095, .09), (.28, .25, .22)), .42, .85))
    def alpha(n, p, tint):
        s = Sh(n); t = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap', uv_map='uv').outputs[0]}); t.image = im(p); d = s.bsdf(s.mix(1., t.outputs[0], tint, 'MULTIPLY'), .38, spec=.5); M[n] = s.out(s.n('ShaderNodeMixShader', {0: t.outputs[1], 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: d}).outputs[0])
    alpha('brow', D + '/sys/eyebrows/eyebrow001/eyebrow001.png', (.25, .2, .18)); alpha('bun', D + '/hair01/hair/rehmanpolanski_hair_bun_brown/Hair_bun_brown.png', (.10, .08, .08)); alpha('eye', D + '/sys/eyes/materials/brown_eye.png', (.8, .8, .8))
def mesh(name, P, over=None):
    """one mesh datablock with a material slot per part"""
    V, L, K, U, m, n = [], [], [], [], [], 0; slots = []
    for mat, v, f, uv, _ in P:
        mat = over or mat
        if mat not in slots: slots.append(mat)
        f = np.asarray(f, np.int64); w = f.shape[1]; k = np.ones(f.shape, bool)
        if w == 4: k[:, 3] = (f[:, 3] != f[:, 2]) & (f[:, 3] != f[:, 0])
        V.append(np.asarray(v, np.float32)); L.append((f + n)[k]); K.append(k.sum(1)); m.append(np.full(len(f), slots.index(mat))); n += len(v); U.append(np.asarray(uv, np.float32)[k] if uv is not None else np.zeros((int(k.sum()), 2), np.float32))
    V, L, K, U, m = (np.concatenate(x) for x in (V, L, K, U, m)); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L.astype(np.int32)); me.polygons.add(len(K)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(K)[:-1]].astype(np.int32)); [me.materials.append(M[s]) for s in slots]; me.polygons.foreach_set('material_index', m.astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(K), bool)); me.uv_layers.new(name='uv').data.foreach_set('uv', U.ravel()); me.validate(); me.update(calc_edges=True); return me
