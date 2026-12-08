"""Assemble the full scene in the current bpy session. import build_scene; S = build_scene.build()"""
import os, sys, math
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from lib import grime as _grime
import machine, cab, env
V3 = os.environ.get('JCB_V3', '1') == '1'
V5 = os.environ.get('JCB_V5', '0') == '1'

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
if not os.path.exists(FONT):
    FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'


def make_materials():
    M = {}
    grime = _grime if not V5 else (lambda m, *a, **k: m)
    yel = principled('yellow', JCB_YELLOW, rough=0.32, coat=0.35)
    if not V5:
        grime(yel, scale=1.6, amount=0.05, mud=srgb('#5e4e3c'), zgrad=(0.1, 0.55))
    M['yellow'] = yel
    for k in ('yellow_boom', 'yellow_arm'):
        m = yel.copy(); m.name = k
        add_highlight(m, color=(1.0, 0.92, 0.75, 1), strength=0.32, tint=0.0)
        M[k] = m
    M['black'] = grime(principled('black', IND_BLACK, rough=0.42, coat=0.15), scale=2.0, amount=0.2)
    M['steel'] = principled('steel', SILVER, rough=0.32, metal=1.0)
    M['chrome'] = principled('chrome', (0.92, 0.93, 0.94, 1), rough=0.06, metal=1.0)
    M['rubber'] = principled('rubber', (0.012, 0.012, 0.013, 1), rough=0.62)
    M['glass'] = glass_mat()
    M['under'] = grime(principled('under', IND_BLACK, rough=0.5), scale=1.4, amount=0.75, zgrad=(0.0, 0.9))
    M['track'] = grime(principled('track', (0.06, 0.055, 0.05, 1), rough=0.55, metal=0.7), coord='Generated',
                       scale=3.0, amount=0.85)
    M['logo'] = principled('logo', (0.008, 0.008, 0.009, 1), rough=0.3, coat=0.4)
    bk = grime(principled('bucket', srgb('#2a2c2e'), rough=0.45, metal=0.3), scale=1.5, amount=0.6, mud=srgb('#3a2d21'))
    add_highlight(bk, color=AMBER, strength=0.6, tint=0.1)
    M['bucket'] = bk
    mc = principled('mud_clump', srgb('#2c2219'), rough=0.25)
    M['mud_clump'] = grime(mc, scale=6, amount=0.4, mud=srgb('#3a2d21'), scratch=False)
    M['plastic'] = principled('plastic', srgb('#26292d'), rough=0.55)
    M['plastic_dark'] = principled('plastic_dark', srgb('#141619'), rough=0.6)
    fab = principled('fabric', srgb('#1d1f22'), rough=0.9, spec=0.2)
    nt, ln = nodes(fab)
    wv = nt.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 140
    bp = nt.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
    ln.new(wv.outputs['Fac'], bp.inputs['Height']); ln.new(bp.outputs['Normal'], nt.get('Principled BSDF').inputs['Normal'])
    M['fabric'] = fab
    M['belt'] = principled('belt', srgb('#2b2d31'), rough=0.6)
    M['button_red'] = principled('button_red', srgb('#9a1b12'), rough=0.4)
    M['white_print'] = principled('white_print', (0.8, 0.8, 0.8, 1), rough=0.5)
    M['display'] = emission_image('display', os.path.join(ROOT, 'assets', 'justknowit_white.png'), strength=1.6)
    # highlightable controls: realistic black rubber/plastic + amber glow when explained
    if V5:
        # v5 (reference look): every control starts dark grey and turns its teaching colour when it is
        # introduced, then stays coloured.  HL (0..1) drives the dark->colour mix.
        for k, base in (('hl_lock', '#FF2A12'), ('hl_ljoy', '#1236FF'), ('hl_travel', '#1FC41F'),
                        ('hl_footrest', '#1AAEF2'), ('hl_throttle', '#FF4A14'), ('hl_start', '#FF55E0'),
                        ('hl_rjoy', '#FFC80A')):
            m = principled(k, srgb('#2a2c30'), rough=0.5, coat=0.2)
            nt, ln = nodes(m)
            b = nt.get('Principled BSDF')
            hl = nt.new('ShaderNodeValue'); hl.name = 'HL'; hl.outputs[0].default_value = 0.0
            mx = nt.new('ShaderNodeMix'); mx.data_type = 'RGBA'
            mx.inputs['A'].default_value = srgb('#2a2c30'); mx.inputs['B'].default_value = srgb(base)
            ln.new(hl.outputs[0], mx.inputs['Factor']); ln.new(mx.outputs['Result'], b.inputs['Base Color'])
            M[k] = m
    elif V3:
        # v3: colour-coded controls (one colour per control, like a teaching diagram); glow in the same hue
        for k, base in (('hl_lock', '#E0262A'), ('hl_ljoy', '#2266E0'), ('hl_travel', '#22B04A'),
                        ('hl_footrest', '#12B8D8'), ('hl_throttle', '#F27A12'), ('hl_start', '#E0359A'),
                        ('hl_rjoy', '#8A4FE0')):
            m = principled(k, srgb(base), rough=0.42, coat=0.35)
            add_highlight(m, srgb(base), strength=1.4, tint=0.25)
            M[k] = m
    else:
      for k, base, r in (('hl_ljoy', '#1a1b1e', 0.5), ('hl_rjoy', '#1a1b1e', 0.5), ('hl_lock', '#1a1c20', 0.4),
                       ('hl_travel', '#202226', 0.38), ('hl_footrest', '#2a2c30', 0.7),
                       ('hl_throttle', '#202226', 0.4), ('hl_start', '#3a3d42', 0.3)):
        m = principled(k, srgb(base), rough=r, metal=0.0)
        add_highlight(m, AMBER, strength=1.5, tint=0.12)
        M[k] = m
    if not V5:
        M['ground'] = env.ground_material()
    return M


def setup_render(res=720, samples=16):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 10
    sc.cycles.sample_clamp_indirect = 4.0
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.use_persistent_data = True
    sc.cycles.use_fast_gi = True
    sc.cycles.fast_gi_method = 'REPLACE'
    sc.cycles.ao_bounces_render = 1
    sc.world.light_settings.distance = 2.0
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = 30
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 94
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = 0.0
    if V5:
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.look = 'None'
        sc.view_settings.exposure = -0.35


class Scene:
    pass


def soil_material():
    m = principled('soil_v2', srgb('#4b3a29'), rough=0.62)
    nt, ln = nodes(m)
    b = nt.get('Principled BSDF')
    tc = nt.new('ShaderNodeTexCoord')
    n1 = nt.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 7; n1.inputs['Detail'].default_value = 8
    ln.new(tc.outputs['Object'], n1.inputs['Vector'])
    ramp = nt.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position = 0.35; e[0].color = srgb('#2e2319'); e[1].position = 0.72; e[1].color = srgb('#6b5640')
    ln.new(n1.outputs['Fac'], ramp.inputs['Fac']); ln.new(ramp.outputs['Color'], b.inputs['Base Color'])
    rr = nt.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.25; rr.inputs['To Max'].default_value = 0.85
    ln.new(n1.outputs['Fac'], rr.inputs['Value']); ln.new(rr.outputs[0], b.inputs['Roughness'])
    g = nt.new('ShaderNodeTexVoronoi'); g.inputs['Scale'].default_value = 60
    ln.new(tc.outputs['Object'], g.inputs['Vector'])
    bp = nt.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.45; bp.inputs['Distance'].default_value = 0.01
    ln.new(g.outputs['Distance'], bp.inputs['Height']); ln.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def build(v2=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = Scene()
    S.v2 = v2
    S.mats = make_materials()
    if v2:
        import hands
        S.mats['mud_clump'] = soil_material()
    font = bpy.data.fonts.load(FONT)
    S.m = machine.build(S.mats, font)
    S.cab = cab.build(S.m, S.mats, os.path.join(ROOT, 'assets', 'display'))
    if V3:
        import props_v3
        S.mats.update(props_v3.v3_materials())
        props_v3.build_dash(S.m, S.mats)
        props_v3.build_badges(S.m, S.mats)
    if V5:
        import env5
        S.ground = env5.build_ground(S.mats)
    else:
        S.ground = env.build_ground(S.mats)
    if v2:
        import jobsite, hands
        jobsite.build(S.mats)
        jobsite.build_world_golden()
        S.mats.update(hands.glove_materials())
        S.hand = {sd: hands.build_hand(sd, S.mats) for sd in ('L', 'R')}
        S.boot = {sd: hands.build_boot(sd, S.mats) for sd in ('L', 'R')}
    elif V5:
        env5.build_world()
    else:
        env.build_world()
    camd = bpy.data.cameras.new('cam')
    camd.sensor_width = 36
    camd.dof.use_dof = True
    S.cam = bpy.data.objects.new('cam', camd)
    link(S.cam)
    bpy.context.scene.camera = S.cam
    # soft interior fill (cab), invisible to camera
    fl = bpy.data.lights.new('cabfill', 'AREA'); fl.energy = 18; fl.size = 0.8; fl.color = (1.0, 0.95, 0.9)
    S.cabfill = bpy.data.objects.new('cabfill', fl)
    link(S.cabfill, S.m.cab)
    S.cabfill.location = (-0.3, -0.84, 1.9)
    try:
        S.cabfill.visible_camera = False
    except Exception:
        pass
    # mud clumps for bucket dump
    S.clumps = []
    import random
    rnd = random.Random(3)
    nclump = 30 if v2 else 14
    for i in range(nclump):
        big = (i < 14) or not v2
        r = rnd.uniform(0.09, 0.19) if big else rnd.uniform(0.035, 0.07)
        c = sphere(f'clump{i}', r, (0, 0, -50), S.mats['mud_clump'], n=16, m=10,
                   scale=(1, rnd.uniform(0.7, 1.2), rnd.uniform(0.55, 0.9)))
        dm = c.modifiers.new('disp', 'DISPLACE')
        tx = bpy.data.textures.new(f'clumptex{i}', 'CLOUDS'); tx.noise_scale = 0.08 if not v2 else 0.05 * r / 0.12 + 0.02
        tx.noise_depth = 2
        dm.texture = tx; dm.strength = 0.06 if not v2 else r * 0.7
        S.clumps.append(c)
    setup_render()
    if V5:
        # reference look: open cab (no glass), plain sRGB colours
        for ob in bpy.data.objects:
            if ob.type == 'MESH' and any(sl.material and sl.material.name.startswith('glass') for sl in ob.material_slots):
                ob.hide_render = True
    return S
