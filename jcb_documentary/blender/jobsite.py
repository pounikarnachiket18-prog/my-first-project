"""v2 construction-site dressing + golden-hour light.

Machine sits at the origin facing -X, dig pit at x≈-8.2. Exterior cameras mostly look
from -Y toward +Y, so the busy background (cabins, fence, crane) is placed at +Y.
All prop materials fade into atmospheric haze with camera distance (aerial perspective).
"""
import math, random
from lib import *
import env

HAZE = srgb('#d9c7a6')   # warm low-sun haze


def haze(m, near=14.0, far=240.0, maxf=0.88, col=HAZE):
    nt, ln = nodes(m)
    out = nt.get('Material Output')
    src = out.inputs['Surface'].links[0].from_socket
    cam = nt.new('ShaderNodeCameraData')
    mr = nt.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = near; mr.inputs['From Max'].default_value = far
    mr.inputs['To Max'].default_value = maxf
    ln.new(cam.outputs['View Distance'], mr.inputs['Value'])
    em = nt.new('ShaderNodeEmission'); em.inputs['Color'].default_value = col; em.inputs['Strength'].default_value = 1.0
    mx = nt.new('ShaderNodeMixShader')
    ln.new(mr.outputs[0], mx.inputs[0]); ln.new(src, mx.inputs[1]); ln.new(em.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs['Surface'])
    return m


def site_materials():
    M = {}
    M['cabin'] = haze(grime(principled('cabin', srgb('#c9ccc9'), rough=0.55), scale=1.2, amount=0.35, zgrad=(0.0, 0.5)))
    M['cabin_trim'] = haze(principled('cabin_trim', srgb('#2d3a4a'), rough=0.5))
    M['window'] = haze(principled('cabin_win', srgb('#1d2a33'), rough=0.08, spec=0.8))
    M['fence'] = haze(principled('fence', srgb('#9aa3a8'), rough=0.35, metal=0.9))
    M['concrete'] = haze(grime(principled('concrete', srgb('#9b968c'), rough=0.85), scale=2.0, amount=0.45))
    M['cone'] = haze(principled('cone', srgb('#e2571b'), rough=0.5))
    M['reflect'] = haze(principled('reflect', srgb('#e6e6e6'), rough=0.25))
    M['barrier'] = haze(grime(principled('barrier', srgb('#d23b1e'), rough=0.6), scale=1.5, amount=0.3, zgrad=(0.0, 0.6)))
    M['barrier_w'] = haze(principled('barrier_w', srgb('#e8e6e0'), rough=0.6))
    M['crane'] = haze(principled('crane', srgb('#e0b400'), rough=0.5), near=20, far=180, maxf=0.8)
    M['timber'] = haze(principled('timber', srgb('#8a6a45'), rough=0.8))
    M['pipe_blue'] = haze(principled('pipe_blue', srgb('#2f5e8c'), rough=0.6))
    # fence mesh: alpha wire grid
    fm = new_mat('fence_mesh')
    nt, ln = nodes(fm)
    b = nt.get('Principled BSDF'); out = nt.get('Material Output')
    b.inputs['Base Color'].default_value = srgb('#8e979c'); b.inputs['Metallic'].default_value = 0.9
    b.inputs['Roughness'].default_value = 0.4
    tc = nt.new('ShaderNodeTexCoord')
    mp = nt.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0)
    ln.new(tc.outputs['Object'], mp.inputs['Vector'])
    br = nt.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.006; br.offset = 0.0; br.squash = 1.0
    br.inputs['Mortar Smooth'].default_value = 0.0
    br.inputs['Brick Width'].default_value = 0.075; br.inputs['Row Height'].default_value = 0.22
    ln.new(mp.outputs['Vector'], br.inputs['Vector'])
    tr = nt.new('ShaderNodeBsdfTransparent'); mx = nt.new('ShaderNodeMixShader')
    ln.new(br.outputs['Fac'], mx.inputs[0]); ln.new(tr.outputs[0], mx.inputs[1]); ln.new(b.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs['Surface'])
    M['fence_mesh'] = fm
    return M


def ground_z(x, y):
    return env.height_at(x, y)


def cabin(name, x, y, rotz, M, stack=0):
    z = ground_z(x, y) + 0.15 + stack * 2.6
    root = empty(name, (x, y, z), None, (0, 0, rotz))
    box(name + '_body', (6.0, 2.45, 2.55), (0, 0, 1.3), M['cabin'], root, bevel=0.04)
    for k in range(9):
        box(f'{name}_rib{k}', (0.05, 2.5, 2.4), (-2.8 + k * 0.7, 0, 1.3), M['cabin'], root, bevel=0.01)
    box(name + '_roof', (6.1, 2.55, 0.08), (0, 0, 2.6), M['cabin_trim'], root, bevel=0.02)
    box(name + '_base', (6.1, 2.55, 0.12), (0, 0, 0.0), M['cabin_trim'], root, bevel=0.02)
    for k, px in enumerate((-1.8, 0.6, 2.1)):
        box(f'{name}_win{k}', (0.9, 0.04, 0.8), (px, -1.24, 1.6), M['window'], root, bevel=0.01)
    box(name + '_door', (0.9, 0.04, 2.0), (-0.6, -1.24, 1.05), M['cabin_trim'], root, bevel=0.01)
    if stack == 0:
        for k in range(3):  # steps
            box(f'{name}_step{k}', (1.0, 0.3, 0.1), (-0.6, -1.45 - k * 0.3, 0.1 + 0.18 * (2 - k)), M['concrete'], root)
    return root


def heras(x0, y0, x1, y1, M, name='heras'):
    n = int(math.hypot(x1 - x0, y1 - y0) / 3.5)
    a = math.atan2(y1 - y0, x1 - x0)
    for i in range(n):
        f = (i + 0.5) / n
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        z = ground_z(x, y)
        root = empty(f'{name}{i}', (x, y, z), None, (0, 0, a + random.uniform(-0.03, 0.03)))
        for dx in (-1.72, 1.72):
            box(f'{name}{i}_post{dx}', (0.04, 0.04, 2.0), (dx, 0, 1.05), M['fence'], root, bevel=0.005)
            box(f'{name}{i}_foot{dx}', (0.62, 0.22, 0.14), (dx, 0, 0.07), M['concrete'], root, bevel=0.02)
        for zz in (0.07, 2.04):
            box(f'{name}{i}_rail{zz}', (3.44, 0.04, 0.04), (0, 0, zz + 0.05), M['fence'], root, bevel=0.005)
        q = mesh_ob(f'{name}{i}_mesh', [(-1.7, 0, 0.12), (1.7, 0, 0.12), (1.7, 0, 2.06), (-1.7, 0, 2.06)],
                    [(0, 1, 2, 3)], M['fence_mesh'], root)


def cone(name, x, y, M):
    z = ground_z(x, y)
    root = empty(name, (x, y, z))
    box(name + '_base', (0.38, 0.38, 0.04), (0, 0, 0.02), M['cone'], root, bevel=0.01)
    c = cyl(name + '_body', 0.15, 0.68, (0, 0, 0.04), mat=M['cone'], parent=root, n=20, r2=0.025)
    cyl(name + '_band', 0.105, 0.12, (0, 0, 0.3), mat=M['reflect'], parent=root, n=20, r2=0.085)
    return root


def barrier(name, x, y, rotz, M, red=True):
    z = ground_z(x, y)
    root = empty(name, (x, y, z), None, (0, 0, rotz))
    prism(name + '_b', [(-0.85, 0), (0.85, 0), (0.75, 0.6), (0.3, 0.8), (-0.3, 0.8), (-0.75, 0.6)], -0.22, 0.22, 'Y',
          M['barrier'] if red else M['barrier_w'], root, bevel=0.05)
    return root


def tower_crane(x, y, M):
    z = ground_z(x, y) if abs(x) < 20 and abs(y) < 20 else 0.0
    root = empty('tcrane', (x, y, z), None, (0, 0, -0.5))
    H = 42
    for k in range(4):
        cx, cy = (-0.8, 0.8)[k % 2], (-0.8, 0.8)[k // 2]
        box(f'tc_leg{k}', (0.18, 0.18, H), (cx, cy, H / 2), M['crane'], root, bevel=0)
    for j in range(0, H, 3):  # lattice bracing
        for s in (-0.8, 0.8):
            tube_between(f'tc_br{j}{s}', (s, -0.8, j), (s, 0.8, j + 3), 0.05, M['crane'], root, n=6)
            tube_between(f'tc_bq{j}{s}', (-0.8, s, j), (0.8, s, j + 3), 0.05, M['crane'], root, n=6)
    box('tc_cab', (2.2, 2.0, 2.0), (1.6, 0, H + 1.0), M['cabin'], root)
    box('tc_jib', (48, 1.2, 1.2), (14, 0, H + 2.6), M['crane'], root, bevel=0)
    box('tc_cjib', (14, 1.2, 0.9), (-10, 0, H + 2.6), M['crane'], root, bevel=0)
    box('tc_cw', (3, 2.2, 2.2), (-15, 0, H + 1.4), M['concrete'], root)
    box('tc_peak', (0.9, 0.9, 7), (0, 0, H + 5.5), M['crane'], root, bevel=0)
    for s, L in ((1, 36), (-1, 15)):
        tube_between(f'tc_tie{s}', (0, 0, H + 9), (s * L, 0, H + 3.2), 0.06, M['crane'], root, n=6)
    tube_between('tc_hook', (24, 0, H + 2), (24, 0, H - 14), 0.03, M['concrete'], root, n=6)
    box('tc_block', (0.6, 0.4, 0.8), (24, 0, H - 14.4), M['crane'], root)


def build(mats):
    random.seed(11)
    M = site_materials()
    mats.update(M)
    # welfare cabins behind the dig (background of the side-on exterior shots)
    cabin('cabinA', 9.0, 17.0, 0.0, M)
    cabin('cabinB', 15.3, 17.0, 0.0, M)
    cabin('cabinC', 12.0, 17.0, 0.0, M, stack=1)
    cabin('cabinD', -21.0, 12.0, 0.35, M)
    # Heras fence: site boundary (behind cabins and across the far end)
    heras(-26, 13.5, 4.5, 13.5, M)
    heras(-26, -15, -26, 13, M, 'herasW')
    heras(22, -15, 22, 13, M, 'herasE')
    # concrete pipes + timber pallets near the spoil heap
    for k in range(5):
        r = 0.55
        x, y = -15.5 + (k % 3) * 1.25 + (0.62 if k >= 3 else 0), 7.0
        z = ground_z(x, y) + r + (1.0 if k >= 3 else 0.0)
        cyl(f'cpipe{k}', r, 2.4, (x, y - 1.2, z), (-math.pi / 2, 0, 0), M['concrete'], n=24, r2=r, cap=True)
    for k in range(3):
        x, y = 3.0 + k * 1.4, 9.5
        box(f'pallet{k}', (1.2, 1.0, 0.15), (x, y, ground_z(x, y) + 0.08), M['timber'], bevel=0.01)
        box(f'blocks{k}', (1.1, 0.9, 0.6), (x, y, ground_z(x, y) + 0.45), M['concrete'], bevel=0.02)
    for k in range(4):
        x = -2.0 + k * 0.9
        cyl(f'duct{k}', 0.16, 4.5, (x, 11.0, ground_z(x, 11) + 0.17), (0, math.pi / 2, 0.05), M['pipe_blue'], n=16)
    # cones + barriers ring the excavation (keep people clear of the swing zone)
    for k, (x, y) in enumerate(((-11.2, -2.6), (-11.4, 1.0), (-11.0, 3.4), (-5.4, -6.5), (-2.0, -6.8), (1.6, -6.6))):
        cone(f'cone{k}', x, y, M)
    for k, (x, y, a) in enumerate(((-12.6, -1.2, 1.57), (-12.6, 0.6, 1.57), (-12.4, 2.4, 1.5))):
        barrier(f'barrier{k}', x, y, a, M, red=(k % 2 == 0))
    tower_crane(55.0, 85.0, M)
    return M


def build_world_golden():
    """Low warm sun (long shadows, rim light on the yellow paint) + warm hazy sky."""
    w = env.build_world()
    nt = w.node_tree.nodes
    # warm the horizon + lower sky; keep the cloud setup from env
    for node in nt:
        if node.bl_idname == 'ShaderNodeValToRGB' and len(node.color_ramp.elements) == 4:
            el = sorted(node.color_ramp.elements, key=lambda e: e.position)
            el[0].color = srgb('#f1d2a2'); el[1].color = srgb('#e3c9a5'); el[2].color = srgb('#a9b9c8'); el[3].color = srgb('#5b84b5')
    nt.get('Background').inputs['Strength'].default_value = 1.15
    sun = D.objects['sun']
    sun.data.energy = 5.2
    sun.data.color = (1.0, 0.8, 0.6)
    sun.data.angle = math.radians(1.5)
    # elevation ≈ 20°, raking in from the machine's front-left -> long shadows, warm grazing light on the paint
    sun.rotation_euler = (math.radians(70), 0, math.radians(-55))
    return w
