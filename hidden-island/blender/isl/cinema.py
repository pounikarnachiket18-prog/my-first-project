"""Feature-film light: one low sun that tints the mist and the sky, height fog, shallow focus, and scene-linear frames for the finishing pass."""
import json, time
from isl.world import *
from bpy_extras.object_utils import world_to_camera_view
SUN = [None]
def sunvec(el, az): return Vector((math.cos(R(el))*math.sin(R(az)), -math.cos(R(el))*math.cos(R(az)), math.sin(R(el))))
def dawn(el=17, az=148, power=5.5, key='#ffc27d', warm='#ffd49a', cool='#a9c3c6', top='#5f93ad', dist=420, low=.35, hs=30, cap=.93, glow=1., cloud=.50, soft=.8, strength=.85, seed=7):
    """Sky, sun and air as one system: anything seen towards the sun melts into gold, anything away from it into cool mist."""
    v = sunvec(el, az); SUN[0] = v; w = bpy.data.worlds.new('dawn'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); t = NT(w.node_tree); C = dict(warm=warm, cool=cool)
    def towards(t, d, p):
        n = t.node('ShaderNodeVectorMath', operation='DOT_PRODUCT'); t.set(n.inputs[0], d); n.inputs[1].default_value = v; return t.math('POWER', t.math('MAXIMUM', n.outputs['Value'], 0), p)
    d = t.node('ShaderNodeTexCoord').outputs['Generated']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], d); z = t.math('MAXIMUM', sp.outputs[2], 0)
    air = t.mix(t.math('MULTIPLY', towards(t, d, 5), .95), hx(cool), hx(warm)); base = t.mix(t.ramp(z, [(.02, (0, 0, 0)), (.55, (1, 1, 1))]), air, hx(top))
    q = t.math('ADD', z, .14); cv = t.node('ShaderNodeCombineXYZ'); t.set(cv.inputs[0], t.math('DIVIDE', sp.outputs[0], q)); t.set(cv.inputs[1], t.math('DIVIDE', sp.outputs[1], q)); cv.inputs[2].default_value = seed
    a = t.math('MULTIPLY', t.step(t.noise(cv.outputs[0], .95, 8, .6, .6), cloud, cloud+.22), t.step(z, .03, .20)); lit = t.mix(towards(t, d, 3), hx('#c9d3d6'), hx('#ffe6c0')); sh = t.mix(t.step(t.noise(cv.outputs[0], 2.6, 4, .4), .35, .65), t.mix(.45, lit, hx(top)), lit)
    col = t.mix(t.math('MULTIPLY', a, .85), base, sh); bg = t.node('ShaderNodeBackground'); t.set(bg.inputs[0], col); bg.inputs[1].default_value = strength
    gl = t.node('ShaderNodeBackground'); gl.inputs[0].default_value = hx(key); t.set(gl.inputs[1], t.math('ADD', t.math('MULTIPLY', towards(t, d, 28), .55*glow), t.math('MULTIPLY', towards(t, d, 420), 3.2*glow))); ad = t.node('ShaderNodeAddShader'); t.l.new(bg.outputs[0], ad.inputs[0]); t.l.new(gl.outputs[0], ad.inputs[1]); o = t.node('ShaderNodeOutputWorld'); t.l.new(ad.outputs[0], o.inputs[0])
    g = haze_group(); h = NT(g); D_ = g.nodes['Dist']; em = g.nodes['Col']; D_.outputs[0].default_value = dist; ge = h.node('ShaderNodeNewGeometry'); neg = h.node('ShaderNodeVectorMath', operation='SCALE'); h.l.new(ge.outputs['Incoming'], neg.inputs[0]); neg.inputs['Scale'].default_value = -1
    h.set(em.inputs[0], h.mix(h.math('MULTIPLY', towards(h, neg.outputs[0], 5), .95), hx(cool), hx(warm))); em.inputs[1].default_value = strength
    s2 = h.node('ShaderNodeSeparateXYZ'); h.l.new(ge.outputs['Position'], s2.inputs[0]); thick = h.math('ADD', low, h.math('MULTIPLY', h.math('EXPONENT', h.math('DIVIDE', h.math('MAXIMUM', s2.outputs[2], 0), -hs)), 1-low))
    for n in list(g.nodes):
        if n.type == 'MATH' and n.operation == 'MULTIPLY' and n.inputs[0].links and n.inputs[0].links[0].from_node == D_: h.set(n.inputs[0], h.math('DIVIDE', D_.outputs[0], thick))
        if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value-.85) < 1e-4 and not n.inputs[1].links: n.inputs[1].default_value = cap
    s = sun(el, az, power, key, soft); return dict(sun=s, dist=D_.outputs[0], glow=gl.inputs[1], bg=bg.inputs[1], em=em.inputs[1])
def focus(c, p, f=2.8):
    d = c.data.dof; d.use_dof = True; d.aperture_fstop = f; d.focus_distance = max(.2, (Vector(p)-c.location).dot(c.matrix_basis.to_quaternion()@Vector((0, 0, -1))))
def film(shot, out, frames, w=720, h=1280, spp=6, threads=2):
    frame_wide(shot, w, h); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.resolution_x = w; r.resolution_y = h; r.threads_mode = 'FIXED'; r.threads = threads; r.use_persistent_data = True; c = sc.cycles; c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoising_quality = 'FAST'; c.use_light_tree = False; c.auto_scrambling_distance = True
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transparent_max_bounces = 48; c.seed = 7; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; sc.world.cycles.sampling_method = 'MANUAL'; sc.world.cycles.sample_map_resolution = 512
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'DWAA'; os.makedirs(out, exist_ok=True); r.use_motion_blur = BLUR; r.motion_blur_shutter = .5; r.fps = 30
    for f in frames:
        p = f'{out}/{f:04d}.exr'
        if os.path.exists(p): continue
        if os.path.exists('/tmp/STOP_ISL'): break
        t0 = time.time(); act.__globals__['CHG'][0] = False; act.__globals__['MOUTHS'].clear(); blur_pose(shot, f) if BLUR else shot(f/30)
        if os.environ.get('LIPS') and not act.__globals__['CHG'][0]: continue      # a frame in which no mouth has changed
        sc.frame_set(f); bpy.context.view_layer.update(); t1 = time.time();
        if os.environ.get('LIPS'):
            B = act.__globals__['mouth_box'](sc.camera)
            if not B: continue
            json.dump(B, open(p[:-3]+'box', 'w'))
        cam = sc.camera; q = world_to_camera_view(sc, cam, cam.matrix_world.translation+SUN[0]*1000)
        json.dump([q.x, 1-q.y, q.z], open(p[:-3]+'json', 'w')); r.filepath = p+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr', p); print('FRAME', f, round(time.time()-t0, 1), 'setup', round(t1-t0, 1), flush=True)
