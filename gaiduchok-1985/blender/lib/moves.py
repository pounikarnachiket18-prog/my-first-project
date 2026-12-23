"""Slow cinema camera: one unbroken glide per shot at constant speed, no whip pans, no tilt, almost no shake.
The glide keeps moving through the dissolves, so shots melt into each other instead of stopping.
MOVES[shot] = (start, end, f-stop); start/end = (position, target, lens mm). Points may be functions of (u, t) to follow someone.
q = 0..1 runs over the part of the shot that the film shows (docs/shots.json); it goes on past 1 during a dissolve.
Needs no Blender at import time, so the sound build can read it too."""
import json, math, os

REC = {r['id']: r for r in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../../docs/shots.json'))}
hero = lambda z: lambda u, t: (1.35 - .50 * t, 8 + 1.10 * t, z)             # 2A, the walking man
pup = lambda dx, dy, z: lambda u, t: (2.9 + dx, 9.4 + .75 * t + dy, z)      # 2D, beside the pupils
SIGN = (10.45, 50.6, 4.3)                                                    # the brand sign on the five-storey block
MOVES = {
    'H0': (((0, -6.2, .55), (0, 1, 1.25), 28), ((0, -5.0, .75), (0, 1, 1.30), 32), 5.6),
    '1B': (((-4.35, 11.6, .40), (-2.4, 20, 1.2), 26), ((-4.30, 12.2, .45), (-2.5, 20, 1.3), 27), 2.8),
    '5C': (((5.75, 30, 1.6), SIGN, 32), ((5.60, 33, 1.65), SIGN, 48), 5.6),
    'Y1': (((.12, -1.00, 1.45), (0, 0, 1.49), 44), ((0, -.88, 1.48), (0, 0, 1.485), 48), 8), 'Y2': (((-.12, -.98, 1.46), (0, 0, 1.49), 44), ((-.03, -.88, 1.48), (0, 0, 1.485), 47), 8),
    'Y3': (((.12, -.98, 1.52), (0, 0, 1.49), 44), ((.03, -.88, 1.49), (0, 0, 1.485), 47), 8), 'Y4': (((0, -1.02, 1.44), (0, 0, 1.49), 44), ((0, -.88, 1.48), (0, 0, 1.485), 48), 8),
    '1A': (((-.5, -8, 7), (0, 30, 1), 26), ((0, -6, 5.6), (-.1, 32, 1.5), 27), 0), '1C': (((4.6, 36, 1.5), (10.4, 35.1, 1.55), 38), ((5.2, 35.8, 1.5), (10.4, 35.05, 1.5), 42), 2.8),
    '2A': (((2.4, 1.8, 1.25), hero(1.2), 30), ((1.9, 3.6, 1.25), hero(1.25), 34), 2.8), '2D': ((pup(.45, -2.9, .9), pup(0, 1, 1.0), 32), (pup(.25, -2.6, .9), pup(0, 1, 1.0), 34), 2.8),
    '2B': (((-.30, -1.62, 1.55), (0, -.62, .81), 52), ((-.08, -1.50, 1.42), (0, -.62, .81), 60), 4), '2C': (((.35, -2.75, 1.28), (0, -.05, 1.32), 40), ((.18, -2.2, 1.34), (0, -.1, 1.42), 50), 2.8),
    '3A': (((.5, -1.6, .8), (0, 12, 1.9), 26), ((0, -.4, .85), (0, 12, 1.8), 28), 5.6), '3B': (((0, -5.2, .60), (0, 2, 1.5), 28), ((0, -3.7, .75), (0, 2, 1.4), 30), 8),
    '3C': (((.3, -4.6, .60), (0, 1.4, 1.3), 31), ((0, -4.0, .65), (0, 1.4, 1.3), 31), 5.6), '3D': (((1.6, 6.0, 1.2), (.05, 11, 1.3), 32), ((1.0, 5.0, 1.4), (.05, 11.5, 1.4), 30), 4),
    '4A': (((.62, 1.7, 1.40), (-.45, 3.9, 1.45), 34), ((.58, 2.15, 1.42), (-.55, 3.6, 1.5), 38), 2.8), '4B': (((.2, -2.3, .95), (.02, .1, .95), 42), ((.1, -2.1, .97), (0, .1, .95), 44), 2.8),
    '4C': (((.8, -3, .9), (.2, 40, 4), 24), ((.6, -1.2, 1.1), (.2, 40, 4.2), 25), 8), '4D': (((.2, -2.9, 1.25), (0, 1.3, 1.1), 28), ((.05, -2.0, 1.3), (-.1, 1.3, 1.02), 34), 2.8),
    '4E': (((.15, -2.05, 1.45), (0, -.5, .98), 42), ((.05, -1.85, 1.5), (0, -.5, .98), 44), 4), '5A': (((0, .10, 1.5), (0, 7, 1.25), 25), ((0, .45, 1.5), (0, 7, 1.25), 26), 4),
    '5B': (((-4.6, 18.2, 1.4), (-8.2, 21.2, 1.6), 32), ((-5.2, 18.9, 1.45), (-8.0, 21.1, 1.5), 36), 2.8), '5D': (((9.3, 50.6, 1.35), (11.3, 58.5, 1.75), 32), ((9.35, 51.5, 1.4), (11.3, 58.5, 1.7), 34), 2.8),
    '5E': (((-3.4, -4.5, 1.9), (0, 4.5, 1.5), 46), ((-2.4, -2.6, 1.7), (.1, 4.5, 1.45), 52), 2.8), '6A': (((.95, -1.3, .65), (.18, -.1, .04), 48), ((.75, -1.1, .52), (.22, -.1, .04), 52), 5.6),
    '6B': (((2.5, -1.05, .85), (3.2, .03, 0), 32), ((3.1, -1.0, .80), (3.9, .03, 0), 33), 5.6), '6C': (((7.0, -.95, .50), (8.4, .06, .02), 30), ((7.5, -.90, .47), (8.9, .06, .02), 31), 4),
    '6D': (((.45, -3.0, 1.4), (0, 1.5, 1.52), 28), ((.25, -2.6, 1.45), (.02, 1.5, 1.52), 30), 5.6), '7A': (((.25, -2.3, 1.40), (0, .45, 1.0), 34), ((.35, -2.75, 1.48), (0, .45, 1.05), 32), 2.8),
    '7B': (((.9, -3.0, 1.4), (.35, 35, 3.2), 26), ((.8, -1.9, 1.45), (.35, 35, 3.2), 27), 5.6), '7C': (((.8, 16.5, 1.1), (2.6, 23.2, 1.3), 32), ((.6, 17.2, 1.1), (1.9, 23.2, 1.3), 34), 2.8),
}


def at(k, u, t):
    """(position, target, lens, roll, yaw, pitch, f-stop) at authored time t of shot k."""
    A, B, f = MOVES[k]; a, b = REC[k]['win']; q = (t - a) / (b - a); g = lambda v: v(u, t) if callable(v) else v; m = lambda x, y: tuple(i + (j - i) * q for i, j in zip(g(x), g(y)))
    s = q * (REC[k]['t1'] - REC[k]['t0']); return m(A[0], B[0]), m(A[1], B[1]), A[2] * (B[2] / A[2]) ** q, .05 * math.sin(s * 1.1), .06 * math.sin(s * 1.7 + 1), .05 * math.sin(s * 1.3 + 2), f      # a breath of float, not shake


def matrix(st):
    from mathutils import Euler, Matrix, Vector
    p, g, lens, roll, yaw, pitch, f = st; q = (Vector(g) - Vector(p)).to_track_quat('-Z', 'Y').to_matrix(); q = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ q @ Euler((math.radians(pitch), 0, math.radians(roll))).to_matrix(); return Matrix.Translation(p) @ q.to_4x4()


def apply(sc, k, u, t, D, shutter=.6 / 24):
    """Place the camera; returns (cam-to-world, lens) now, at shutter open and at shutter close."""
    from mathutils import Vector
    s = at(k, u, t); o = sc.camera; o.rotation_mode = 'XYZ'; o.matrix_world = matrix(s); d = o.data; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.lens = s[2]; d.clip_start = .02; d.dof.use_dof = s[6] > 0; d.dof.focus_distance = (Vector(s[1]) - Vector(s[0])).length; d.dof.aperture_fstop = s[6] or 8
    out = []
    for h in (-.5, .5): v = at(k, u + h * shutter / D, t + h * shutter); out.append((matrix(v), v[2]))
    return (o.matrix_world.copy(), s[2]), *out
