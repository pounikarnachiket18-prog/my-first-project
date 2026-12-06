"""Where the operator's hands/boots go on each control (world matrices), built on the live
control objects so the hand moves with the lever/stick it is holding."""
import math
from mathutils import Matrix, Vector
import bpy
import cab, hands


def rot_from_cols(x, y, z):
    m = Matrix((x, y, z)).transposed()
    return m.to_4x4()


# hand orientations (columns = where hand-local X, Y, Z point in the control's frame)
R_GRIP_VERT = {'R': rot_from_cols((-1, 0, 0), (0, 0, 1), (0, 1, 0)),     # thumb up, back of hand outward
               'L': rot_from_cols((-1, 0, 0), (0, 0, -1), (0, -1, 0))}
R_PALM_DOWN = {'R': rot_from_cols((-1, 0, 0), (0, -1, 0), (0, 0, 1)),
               'L': rot_from_cols((-1, 0, 0), (0, -1, 0), (0, 0, 1))}
GRIP_PT = Vector((0.084, 0.0, -0.036))      # where a bar sits in the curled hand (hand-local)


def tilt(m, ax, ang):
    return m @ Matrix.Rotation(ang, 4, ax)


def tip_world(H, finger='index'):
    j = H.joints[finger][-1]
    L = hands.FINGERS[[f[0] for f in hands.FINGERS].index(finger)][2][-1] if finger != 'thumb' else hands.THUMB[2][-1]
    return j.matrix_world @ Vector((L + 0.008, 0, 0))


def target(S, name, side, t=0.0):
    """Returns (world matrix of the hand root, pose name, contact mode)."""
    CB = S.cab
    if name in ('ljoy', 'rjoy'):
        pv = CB.lj if name == 'ljoy' else CB.rj
        g = pv.matrix_world @ Matrix.Translation((-0.012, 0, 0.165))
        R = R_GRIP_VERT[side] @ Matrix.Rotation(-0.25 if side == 'R' else 0.25, 4, 'X')   # palm wraps slightly over
        R = Matrix.Rotation(0.18 if side == 'R' else -0.18, 4, 'Z') @ R                    # forearm from the armrest
        return g @ R @ Matrix.Translation(-GRIP_PT), 'grip', 'grip'
    if name == 'lock':
        g = CB.lock.matrix_world @ Matrix.Translation((-0.005, 0.0, 0.33))
        R = R_PALM_DOWN[side] @ Matrix.Rotation(0.25, 4, 'Y')
        return g @ R @ Matrix.Translation(-GRIP_PT), 'grip', 'grip'
    if name in ('travelL', 'travelR'):
        pv = CB.travel[0 if name == 'travelL' else 1]
        g = pv.matrix_world @ Matrix.Translation((0.205, 0, 0.585))
        R = R_PALM_DOWN[side] @ Matrix.Rotation(0.5, 4, 'Y')
        return g @ R @ Matrix.Translation(-GRIP_PT), 'grip_loose', 'grip'
    if name == 'throttle':
        g = CB.throttle.matrix_world @ Matrix.Translation((0, 0, 0.022))
        R = R_PALM_DOWN[side] @ Matrix.Rotation(1.25, 4, 'Y') @ Matrix.Rotation(0.35, 4, 'Z')
        return g @ R, 'pinch', 'pinch'
    if name == 'start':
        tgt = CB.start.matrix_world @ Vector((0, 0, 0.012))
        R = R_PALM_DOWN[side] @ Matrix.Rotation(0.9, 4, 'Y')
        base = CB.start.parent.matrix_world if CB.start.parent else Matrix()
        return (Matrix.Translation(tgt) @ base.to_quaternion().to_matrix().to_4x4() @ R), 'press', 'tip'
    if name == 'display':
        tgt = CB.screen.matrix_world @ Vector((0.03, 0.0, 0.004))
        sm = CB.screen.matrix_world.to_quaternion().to_matrix()
        nrm = (sm @ Vector((0, 0, 1))).normalized()               # screen normal (toward operator)
        fx = -nrm                                                    # fingers point into the screen
        up = Vector((0, 0, 1))
        y = up.cross(fx).normalized()
        z = fx.cross(y).normalized()
        R = rot_from_cols(tuple(fx), tuple(y), tuple(z)) @ Matrix.Rotation(0.35, 4, 'Y')
        return Matrix.Translation(tgt) @ R, 'point', 'tip'
    raise KeyError(name)


def place_hand(S, side, name, approach=1.0, t=0.0, pose_override=None):
    """approach: 1 = on the control, 0 = pulled back out of frame (toward the operator)."""
    H = S.hand[side]
    bpy.context.view_layer.update()
    mw, pose, mode = target(S, name, side, t)
    p = pose_override or pose
    if approach < 1.0:
        p = hands.blend('relaxed', p, max(0.0, min(1.0, approach)))
    hands.pose_hand(H, p)
    H.root.matrix_world = mw
    bpy.context.view_layer.update()
    if mode == 'pinch':
        want = mw.translation.copy()
        mid = (tip_world(H, 'index') + tip_world(H, 'thumb')) / 2
        mw = Matrix.Translation(want - mid) @ mw
    if mode == 'tip':
        tgt = mw.translation if name != 'start' else mw.translation
        want = S.cab.start.matrix_world @ Vector((0, 0, 0.012)) if name == 'start' else \
            S.cab.screen.matrix_world @ Vector((0.03, 0.0, 0.004))
        d = want - tip_world(H)
        mw = Matrix.Translation(d) @ mw
    # pull back along the forearm (hand-local -X) + up when not engaged
    back = (1.0 - approach)
    if back > 0:
        fwd = (mw.to_quaternion().to_matrix() @ Vector((1, 0, 0))).normalized()
        mw = Matrix.Translation(-fwd * 0.35 * back + Vector((0, 0, 0.06 * back))) @ mw
    H.root.matrix_world = mw
    vis = approach > 0.02
    for ob in [H.root] + list(H.root.children_recursive):
        ob.hide_render = not vis
    return mw


def hide_hand(S, side):
    H = S.hand[side]
    for ob in [H.root] + list(H.root.children_recursive):
        ob.hide_render = True


def boot_on(S, side, where, lift=0.0):
    """where: 'pedal' (travel pedal under that foot) or 'rest' (footrest) or None (hidden)."""
    B = S.boot[side]
    obs = [B] + list(B.children_recursive)
    if where is None:
        for ob in obs:
            ob.hide_render = True
        return
    k = 0 if side == 'L' else 1
    bpy.context.view_layer.update()
    if where == 'pedal':
        pv = S.cab.travel[k]
        ang = 0.6
        ctr = Vector((-0.17, 0, 0.07))
        base = pv.matrix_world
    else:
        ang = 0.45
        y = cab.FOOTREST_Y[k]
        ctr = Vector((-0.92, y, cab.FLOOR + 0.09))
        base = S.m.cab.matrix_world
    X = Vector((-math.cos(ang), 0, math.sin(ang)))
    Z = Vector((math.sin(ang), 0, math.cos(ang)))
    Y = Z.cross(X)
    R = rot_from_cols(tuple(X), tuple(Y), tuple(Z))
    heel = ctr - X * 0.15 + Z * (0.0135 + lift)
    B.matrix_world = base @ Matrix.Translation(heel) @ R
    for ob in obs:
        ob.hide_render = False
