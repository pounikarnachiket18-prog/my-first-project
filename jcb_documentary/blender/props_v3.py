"""v3 additions: dashboard shelf with a Ganpati Bappa idol and a retro radio, and the JUST KNOW IT logo badge
on the machine.  Called from build_scene.build(v3=True)."""
import os, math
import bpy
from lib import *
from cab import uv_quad

D = bpy.data
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def image_mat(name, path, rough=0.35, coat=0.4):
    m = principled(name, (1, 1, 1, 1), rough=rough, coat=coat)
    nt, ln = nodes(m)
    tex = nt.new('ShaderNodeTexImage')
    tex.image = D.images.load(path)
    tex.interpolation = 'Cubic'
    ln.new(tex.outputs['Color'], nt.get('Principled BSDF').inputs['Base Color'])
    return m


def v3_materials():
    return {
        'vermilion': principled('vermilion', srgb('#E0561C'), rough=0.38, coat=0.5),
        'vermilion_dk': principled('vermilion_dk', srgb('#C2431A'), rough=0.42, coat=0.4),
        'gold': principled('gold', srgb('#E2B33C'), rough=0.24, metal=1.0),
        'marigold': principled('marigold', srgb('#F4A21A'), rough=0.6),
        'lotus': principled('lotus', srgb('#D8457A'), rough=0.5, coat=0.3),
        'eye': principled('eye', (0.01, 0.01, 0.01, 1), rough=0.2, coat=1.0),
        'cream': principled('cream', srgb('#EFE3C8'), rough=0.5),
        'radio_body': principled('radio_body', srgb('#1F8C8A'), rough=0.35, coat=0.5),
        'grille': principled('grille', srgb('#2a2520'), rough=0.8),
        'dash': principled('dash', srgb('#22252a'), rough=0.6),
        'badge': image_mat('jki_badge', os.path.join(ROOT, 'assets', 'justknowit_badge_wide.png')),
    }


def ganpati(mats, parent, loc, face=0.0, s=1.0):
    """Seated Ganpati idol (~0.16 m), facing local +X (towards the operator).  Simple, respectful forms."""
    g = empty('ganpati', loc, parent, rot=(0, 0, face))
    g.scale = (s, s, s)
    V, Vd, G = mats['vermilion'], mats['vermilion_dk'], mats['gold']
    cyl('gp_plinth', 0.042, 0.012, (0, 0, 0), mat=G, parent=g, n=32, bevel=0.002)
    cyl('gp_lotus', 0.036, 0.016, (0, 0, 0.012), mat=mats['lotus'], parent=g, n=32, r2=0.044)
    for k in range(10):  # lotus petals
        a = 2 * math.pi * k / 10
        sphere(f'gp_petal{k}', 0.012, (0.04 * math.cos(a), 0.04 * math.sin(a), 0.024), mats['lotus'], g, n=10, m=6,
               scale=(1.0, 0.55, 0.35)).rotation_euler = (0, 0, a)
    sphere('gp_lap', 0.034, (0.006, 0, 0.042), Vd, g, n=20, m=12, scale=(1.0, 1.25, 0.42))
    sphere('gp_belly', 0.028, (0.01, 0, 0.066), V, g, n=20, m=12)
    sphere('gp_chest', 0.022, (0.0, 0, 0.088), V, g, n=18, m=10, scale=(0.9, 1.05, 1.0))
    torus_ring('gp_garland', 0.021, 0.0035, (0.002, 0, 0.09), (0, 0.35, 0), mats['marigold'], g, n=24, m=6)
    sphere('gp_head', 0.021, (0.004, 0, 0.12), V, g, n=20, m=12)
    for sy in (-1, 1):
        sphere(f'gp_ear{sy}', 0.022, (-0.004, sy * 0.025, 0.118), Vd, g, n=16, m=10, scale=(0.22, 0.85, 1.0))
        sphere(f'gp_eye{sy}', 0.0028, (0.022, sy * 0.008, 0.126), mats['eye'], g, n=8, m=6)
        # four arms: upper pair raised, lower pair resting
        tube_between(f'gp_uarm{sy}', (0.0, sy * 0.02, 0.095), (0.012, sy * 0.04, 0.115), 0.0055, V, g, n=10)
        sphere(f'gp_uhand{sy}', 0.0065, (0.013, sy * 0.041, 0.117), V, g, n=10, m=6)
        tube_between(f'gp_larm{sy}', (0.0, sy * 0.022, 0.088), (0.026, sy * 0.03, 0.064), 0.006, V, g, n=10)
        sphere(f'gp_lhand{sy}', 0.007, (0.028, sy * 0.031, 0.062), V, g, n=10, m=6)
        cyl(f'gp_bangle{sy}', 0.0068, 0.003, (0.022, sy * 0.029, 0.068), (0, 1.0, 0), mat=G, parent=g, n=12)
    sphere('gp_modak', 0.008, (0.033, -0.031, 0.068), mats['cream'], g, n=10, m=8, scale=(1, 1, 1.2))
    cyl('gp_axe', 0.0015, 0.03, (0.013, 0.041, 0.1), mat=G, parent=g, n=6)
    # trunk curling to the left
    curve_tube('gp_trunk', [(0.02, 0, 0.116), (0.03, 0.0, 0.1), (0.034, -0.004, 0.082), (0.03, -0.014, 0.07),
                            (0.024, -0.018, 0.074)], 0.006, V, g)
    for sy in (-1, 1):
        cyl(f'gp_tusk{sy}', 0.002, 0.012, (0.02, sy * 0.008, 0.11), (0, 1.9, 0), mat=mats['cream'], parent=g, n=8, r2=0.0005)
    # crown (mukut) + tilak
    cyl('gp_crown', 0.016, 0.03, (0.0, 0, 0.134), mat=G, parent=g, n=20, r2=0.004)
    torus_ring('gp_crownband', 0.016, 0.002, (0.0, 0, 0.136), mat=G, parent=g, n=20, m=6)
    sphere('gp_tilak', 0.003, (0.024, 0, 0.133), mats['lotus'], g, n=8, m=6)
    # marigold flowers at the base
    for k, (dx, dy) in enumerate(((0.035, 0.05), (0.04, -0.05), (0.055, 0.0))):
        sphere(f'gp_flower{k}', 0.009, (dx, dy, 0.008), mats['marigold'], g, n=10, m=8, scale=(1, 1, 0.6))
    return g


def radio(mats, parent, loc, face=0.0):
    """Retro transistor radio facing local +X."""
    r = empty('radio_v3', loc, parent, rot=(0, 0, face))
    box('rd_body', (0.07, 0.2, 0.12), (0, 0, 0.06), mats['radio_body'], r, bevel=0.012, seg=3)
    box('rd_front', (0.004, 0.18, 0.1), (0.036, 0, 0.06), mats['cream'], r, bevel=0.003)
    cyl('rd_speaker', 0.036, 0.004, (0.038, -0.035, 0.058), (0, math.pi / 2, 0), mat=mats['grille'], parent=r, n=28)
    for k in range(5):
        torus_ring(f'rd_ring{k}', 0.008 + k * 0.006, 0.0012, (0.041, -0.035, 0.058), (0, math.pi / 2, 0),
                   mats['gold'], r, n=24, m=5)
    box('rd_window', (0.004, 0.07, 0.022), (0.039, 0.05, 0.08), mats['eye'], r, bevel=0.002)
    for k in range(6):
        box(f'rd_tick{k}', (0.002, 0.002, 0.012), (0.042, 0.022 + k * 0.011, 0.08), mats['cream'], r, bevel=0)
    for k, dy in enumerate((0.028, 0.072)):
        cyl(f'rd_knob{k}', 0.011, 0.012, (0.038, dy, 0.038), (0, math.pi / 2, 0), mat=mats['gold'], parent=r, n=20,
            bevel=0.002)
    tube_between('rd_antenna', (-0.02, 0.085, 0.118), (-0.05, 0.13, 0.32), 0.0022, mats['gold'], r, n=8)
    tube_between('rd_handleL', (0.0, -0.08, 0.118), (0.0, -0.06, 0.14), 0.004, mats['grille'], r, n=8)
    tube_between('rd_handle', (0.0, -0.06, 0.14), (0.0, 0.04, 0.14), 0.004, mats['grille'], r, n=8)
    tube_between('rd_handleR', (0.0, 0.04, 0.14), (0.0, 0.06, 0.118), 0.004, mats['grille'], r, n=8)
    return r


def build_dash(M, mats):
    """Dashboard shelf along the bottom of the windscreen, idol on the left, radio on the right."""
    P = M.cab
    if os.environ.get('JCB_V5', '0') == '1':
        # v5: keep the windscreen clear like the reference: small corner shelf (front-right) for the idol,
        # radio on the right console behind the start button
        box('dash_shelf', (0.2, 0.22, 0.035), (-1.0, -0.56, 0.96), mats['dash'], P, bevel=0.01, seg=3)
        box('dash_lip', (0.02, 0.22, 0.04), (-0.905, -0.56, 0.985), mats['dash'], P, bevel=0.006)
        ganpati(mats, P, (-1.0, -0.56, 0.978), face=0.0, s=1.6)
        radio(mats, P, (0.24, -0.45, 0.865), face=math.pi)
        return
    box('dash_shelf', (0.2, 0.86, 0.035), (-1.0, -0.86, 0.96), mats['dash'], P, bevel=0.01, seg=3)
    box('dash_lip', (0.02, 0.86, 0.04), (-0.905, -0.86, 0.985), mats['dash'], P, bevel=0.006)
    ganpati(mats, P, (-1.0, -1.06, 0.978), face=0.0, s=1.6)
    radio(mats, P, (-1.0, -0.66, 0.978), face=0.0)


def build_badges(M, mats, font=None):
    """JUST KNOW IT badge: engine side panel + both sides of the boom."""
    mb = mats['badge']
    U = M.upper
    for s in (-1, 1):
        uv_quad(f'jki_boom{s}', 0.86, 0.4, mb, M.boom, (-3.0, s * (0.25 + 0.006), 1.76),
                (math.pi / 2, 0, 0 if s < 0 else math.pi))
