"""Operator: gloved hands (articulated fingers) + work boots for the control demonstrations.

Hand local frame (wrist at origin): fingers point +X, palm faces -Z, back of hand +Z.
Right hand: thumb on +Y. Left hand is built mirrored (thumb on -Y).
pose_hand(H, pose) sets every joint from a named pose (blendable dicts).
"""
import math
from mathutils import Matrix, Vector, Euler
from lib import *

# (name, base (x, y, z) on palm, segment lengths, radius)
FINGERS = [
    ('index', (0.098, 0.031, 0.0), (0.046, 0.028, 0.024), 0.0128),
    ('middle', (0.102, 0.0095, 0.0), (0.050, 0.032, 0.025), 0.0134),
    ('ring', (0.098, -0.0125, 0.0), (0.046, 0.030, 0.023), 0.0128),
    ('pinky', (0.090, -0.033, 0.0), (0.036, 0.023, 0.020), 0.0116),
]
THUMB = ('thumb', (0.028, 0.042, -0.012), (0.042, 0.032, 0.027), 0.0148)


def capsule(name, L, r, mat, parent, n=14, m=6):
    """Capsule along +X from 0 to L (rounded ends)."""
    v, f = [], []
    rings = []
    for j in range(m + 1):  # back hemisphere
        b = -math.pi / 2 + (math.pi / 2) * j / m
        rings.append((r * math.sin(b), r * math.cos(b)))
    for j in range(m + 1):  # front hemisphere
        b = (math.pi / 2) * j / m
        rings.append((L + r * math.sin(b) * 0.9, r * math.cos(b)))
    for (x, rr) in rings:
        for i in range(n):
            a = 2 * math.pi * i / n
            v.append((x, rr * math.cos(a), rr * math.sin(a) * 0.9))
    R = len(rings)
    for j in range(R - 1):
        for i in range(n):
            a = j * n + i; b = j * n + (i + 1) % n
            f.append((a, b, b + n, a + n))
    return mesh_ob(name, v, f, mat, parent, smooth_angle=89)


def glove_materials():
    g = principled('glove', srgb('#2b2d31'), rough=0.78, spec=0.35)
    nt, ln = nodes(g)
    b = nt.get('Principled BSDF')
    n = nt.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 420; n.inputs['Detail'].default_value = 4
    bp = nt.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12
    ln.new(n.outputs['Fac'], bp.inputs['Height']); ln.new(bp.outputs['Normal'], b.inputs['Normal'])
    grime(g, coord='Object', scale=9, amount=0.25, mud=srgb('#3b2e22'), scratch=False)
    palm = principled('glove_palm', srgb('#4a4d52'), rough=0.6, spec=0.4)   # nitrile dipped palm
    cuff = principled('glove_cuff', srgb('#d9a800'), rough=0.85)            # JCB-yellow knit cuff
    sleeve = principled('sleeve', srgb('#20262e'), rough=0.9, spec=0.2)
    nt, ln = nodes(sleeve)
    wv = nt.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 180
    bp = nt.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.1
    ln.new(wv.outputs['Fac'], bp.inputs['Height']); ln.new(bp.outputs['Normal'], nt.get('Principled BSDF').inputs['Normal'])
    band = principled('reflect_band', srgb('#cfd3d6'), rough=0.3, metal=0.4)
    boot = grime(principled('boot', srgb('#2a211a'), rough=0.55, coat=0.2), scale=4, amount=0.7, mud=srgb('#4a3a2a'),
                 zgrad=(0.0, 0.6), scratch=False)
    sole = principled('boot_sole', srgb('#141414'), rough=0.8)
    trouser = principled('trouser', srgb('#2a2f36'), rough=0.92, spec=0.2)
    return dict(glove=g, glove_palm=palm, glove_cuff=cuff, sleeve=sleeve, reflect_band=band, boot=boot, boot_sole=sole,
                trouser=trouser)


class Hand:
    pass


def build_hand(side, M):
    """side: 'R' or 'L'. Returns Hand with .root (place this), .joints dict."""
    H = Hand()
    H.side = side
    s = 1 if side == 'R' else -1
    H.root = empty(f'hand{side}_root')
    H.flip = empty(f'hand{side}_flip', parent=H.root)
    H.joints = {}
    P = H.flip
    # palm: rounded block, slightly cupped thickness
    box(f'hand{side}_palm', (0.106, 0.094, 0.042), (0.053, 0.0, 0.0), M['glove'], P, bevel=0.019, seg=3)
    box(f'hand{side}_palmpad', (0.094, 0.086, 0.008), (0.055, 0.0, -0.019), M['glove_palm'], P, bevel=0.004, seg=2)
    sphere(f'hand{side}_heel', 0.032, (0.02, 0.0, -0.004), M['glove'], P, n=16, m=10, scale=(1.15, 1.5, 0.8))
    # cuff + sleeve (forearm) behind the wrist
    cyl(f'hand{side}_cuff', 0.04, 0.07, (-0.065, 0, 0), (0, math.pi / 2, 0), M['glove_cuff'], P, n=20, r2=0.036)
    cyl(f'hand{side}_sleeve', 0.058, 0.5, (-0.56, 0, 0), (0, math.pi / 2, 0), M['sleeve'], P, n=22, r2=0.048)
    cyl(f'hand{side}_band', 0.0585, 0.035, (-0.33, 0, 0), (0, math.pi / 2, 0), M['reflect_band'], P, n=22, r2=0.0575)
    for nm, base, segs, r in FINGERS + [THUMB]:
        parent = empty(f'hand{side}_{nm}_0', (base[0], base[1] * s, base[2]), P)
        if nm == 'thumb':
            parent.rotation_euler = (0, 0, 0)
        joints = [parent]
        cur = parent
        for k, L in enumerate(segs):
            capsule(f'hand{side}_{nm}_seg{k}', L, r * (1 - 0.06 * k), M['glove'], cur)
            if k < len(segs) - 1:
                nxt = empty(f'hand{side}_{nm}_{k + 1}', (L, 0, 0), cur)
                joints.append(nxt)
                cur = nxt
        H.joints[nm] = joints
    return H


# Poses: per finger (base_curl, mid_curl, tip_curl, spread) radians; thumb: (yaw, pitch, mid, tip)
POSES = {
    'relaxed': dict(f=[(0.35, 0.45, 0.3, 0.0)] * 4, thumb=(0.6, 0.35, 0.25, 0.2)),
    'grip': dict(f=[(1.25, 1.35, 0.9, 0.0)] * 4, thumb=(1.1, 0.9, 0.55, 0.45)),
    'grip_loose': dict(f=[(1.05, 1.15, 0.75, 0.0)] * 4, thumb=(0.95, 0.7, 0.4, 0.3)),
    'point': dict(f=[(0.15, 0.15, 0.08, 0.05), (1.35, 1.4, 0.9, 0), (1.35, 1.4, 0.9, 0), (1.3, 1.4, 0.9, 0)],
                  thumb=(1.0, 0.85, 0.6, 0.45)),
    'press': dict(f=[(0.55, 0.35, 0.1, 0.05), (1.35, 1.4, 0.9, 0), (1.35, 1.4, 0.9, 0), (1.3, 1.4, 0.9, 0)],
                  thumb=(1.0, 0.85, 0.6, 0.45)),
    'pinch': dict(f=[(0.75, 0.75, 0.45, 0.05), (0.95, 1.0, 0.6, 0), (1.25, 1.3, 0.85, 0), (1.3, 1.4, 0.9, 0)],
                  thumb=(1.05, 0.55, 0.3, 0.2)),
    'flat': dict(f=[(0.1, 0.1, 0.05, 0.03)] * 4, thumb=(0.45, 0.2, 0.1, 0.05)),
}


def blend(a, b, f):
    pa, pb = POSES[a] if isinstance(a, str) else a, POSES[b] if isinstance(b, str) else b
    return dict(f=[tuple(x + (y - x) * f for x, y in zip(fa, fb)) for fa, fb in zip(pa['f'], pb['f'])],
                thumb=tuple(x + (y - x) * f for x, y in zip(pa['thumb'], pb['thumb'])))


def pose_hand(H, pose):
    p = POSES[pose] if isinstance(pose, str) else pose
    s = 1 if H.side == 'R' else -1
    spreads = (0.09, 0.0, -0.07, -0.15)
    for (nm, *_), (c0, c1, c2, sp) in zip(FINGERS, p['f']):
        j = H.joints[nm]
        # curl = rotation about +Y (pushes +X toward -Z: into the palm)
        j[0].rotation_euler = (0, c0, s * (spreads[FINGERS.index(next(F for F in FINGERS if F[0] == nm))] + sp))
        j[1].rotation_euler = (0, c1, 0)
        j[2].rotation_euler = (0, c2, 0)
    yaw, pitch, mid, tip = p['thumb']
    j = H.joints['thumb']
    # thumb base points forward-out, swings across the palm (yaw) and down (pitch)
    j[0].rotation_euler = Euler((s * -0.9, pitch, s * (0.75 - yaw * 0.55)), 'ZYX')
    j[1].rotation_euler = (0, mid, 0)
    j[2].rotation_euler = (0, tip, 0)


def place(H, world_matrix, visible=True):
    H.root.matrix_world = world_matrix
    for ob in H.root.children_recursive:
        ob.hide_render = not visible


def build_boot(side, M):
    """Boot local frame: sole on z=0 plane, toe toward +X, heel at origin. Trouser leg rises to +Z/-X."""
    root = empty(f'boot{side}_root')
    box(f'boot{side}_sole', (0.3, 0.105, 0.03), (0.13, 0, 0.015), M['boot_sole'], root, bevel=0.012, seg=2)
    box(f'boot{side}_upper', (0.26, 0.098, 0.08), (0.12, 0, 0.07), M['boot'], root, bevel=0.035, seg=3)
    sphere(f'boot{side}_toe', 0.05, (0.235, 0, 0.055), M['boot'], root, n=16, m=10, scale=(1.2, 1.0, 0.75))
    cyl(f'boot{side}_ankle', 0.055, 0.16, (0.04, 0, 0.08), mat=M['boot'], parent=root, n=18, r2=0.05)
    cyl(f'boot{side}_trouser', 0.07, 0.55, (0.02, 0, 0.2), (0, -0.35, 0), M['trouser'], root, n=20, r2=0.075)
    return root
