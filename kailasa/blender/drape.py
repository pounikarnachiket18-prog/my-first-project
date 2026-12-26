"""Real cloth simulation (Blender) of a gathered tube of cloth hung from the waist of a moving body"""
import bpy, numpy as np, math
def drape(B, F, top, shape, frames, n=112, m=30, ramp=26, hold=16, loops=2, mass=.35, stiff=6., bend=.6, thick=.006):
    """B(k): body verts for ramp k in 0..1 (float) or cycle frame (int via k>=1: 1+i); top(k): 4x4 of the waist; shape(a,t): waist-space point"""
    keys = [('r', j / ramp) for j in range(ramp + 1)] + [('c', 0)] * hold + [('c', i % frames) for _ in range(loops if frames > 1 else 0) for i in range(frames)]; sub = 3 if frames > 1 else 1
    sc = bpy.data.scenes.new('drape'); win = bpy.context.window; Bv = [B(*k) for k in keys]; T = [top(*k) for k in keys]
    def ob(name, V, F, seq):
        me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.shape_key_add(name='k0'); me.shape_keys.use_relative = False
        for j, v in enumerate(seq[1:]): k = o.shape_key_add(name=f'k{j + 1}', from_mix=False); k.data.foreach_set('co', v.astype(np.float32).ravel())
        for k in me.shape_keys.key_blocks: k.interpolation = 'KEY_LINEAR'
        fr = [k.frame for k in me.shape_keys.key_blocks]
        for j, f in enumerate(fr): me.shape_keys.eval_time = f; me.shape_keys.keyframe_insert('eval_time', frame=1 + j * sub)
        try: cu = me.shape_keys.animation_data.action.fcurves
        except AttributeError: cu = [c for l in me.shape_keys.animation_data.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
        for c in cu:
            for p in c.keyframe_points: p.interpolation = 'LINEAR'
        return o
    b = ob('body', Bv[0], F, Bv); b.modifiers.new('c', 'COLLISION'); b.collision.thickness_outer = thick; b.collision.cloth_friction = 6; b.collision.damping = .6
    P = np.array([[shape(2 * math.pi * i / n, j / (m - 1)) for i in range(n)] for j in range(m)]).reshape(-1, 3); W = lambda M: P @ M[:3, :3].T + M[:3, 3]; i_ = np.arange(n * m).reshape(m, n); q = np.stack([i_[:-1], np.roll(i_, -1, 1)[:-1], np.roll(i_, -1, 1)[1:], i_[1:]], -1).reshape(-1, 4); c = ob('cloth', W(T[0]), q, [W(M) for M in T]); g = c.vertex_groups.new(name='pin'); g.add(list(range(n * 2)), 1., 'REPLACE'); d = c.modifiers.new('cl', 'CLOTH'); s = d.settings; s.vertex_group_mass = 'pin'; s.quality = 7; s.mass = mass; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff * .5; s.bending_stiffness = bend; s.air_damping = 2.2; k = d.collision_settings; k.collision_quality = 3; k.distance_min = thick; k.use_self_collision = False; N = 1 + (len(keys) - 1) * sub; d.point_cache.frame_start = 1; d.point_cache.frame_end = N; sc.frame_start = 1; sc.frame_end = N; out = {}
    for f in range(1, N + 1):
        sc.frame_set(f)
        if (f - 1) % sub == 0 and (f - 1) // sub >= len(keys) - frames: e = c.evaluated_get(sc.view_layers[0].depsgraph); v = np.empty(n * m * 3, np.float32); e.data.vertices.foreach_get('co', v); out[(f - 1) // sub - (len(keys) - frames)] = v.reshape(-1, 3).astype(float)
    R = [out[i] for i in range(frames)]; bpy.data.scenes.remove(sc); return R, q
