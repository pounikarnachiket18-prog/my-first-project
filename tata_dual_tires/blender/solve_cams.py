"""Fit camera position / aim / focal length to points measured on reference frames.

Image coordinates are fractions of width (x) and height (y, from the top),
measured on the reference video with a 10 % grid.
"""
import json
import math

import numpy as np
from scipy.optimize import least_squares

AR = 9 / 16           # width / height
X_R, X_F = -1.95, -3.20
HZ = 0.505
OY = 1.07             # outer tire centre |Y|
FACE = 1.20           # outer wheel face / hub cap |Y|

# world point -> measured image point
OBS = {
    "A0": [((X_R, -FACE, HZ), (0.53, 0.505)), ((X_F, -FACE, HZ), (0.33, 0.495)),
           ((X_R, -OY, 0.0), (0.53, 0.63)), ((X_R, -OY, 1.03), (0.53, 0.408)),
           ((X_F, -OY, 0.0), (0.33, 0.585)), ((X_F, -OY, 1.03), (0.33, 0.41)),
           ((X_R, -1.31, 1.13), (0.53, 0.398))],
    "B0": [((X_R, -FACE - 0.09, HZ), (0.368, 0.508)), ((X_R, -1.19, HZ + 0.30), (0.37, 0.348)),
           ((X_R, -1.19, HZ - 0.30), (0.37, 0.68)), ((X_R - 0.30, -1.19, HZ), (0.146, 0.51)),
           ((X_R - 0.527, -1.21, HZ), (0.056, 0.51)), ((X_R, -1.21, 1.03), (0.40, 0.207)),
           ((X_R, -1.21, 0.0), (0.42, 0.80)), ((X_R + 0.527, -1.21, HZ), (0.69, 0.51))],
    "C0": [((X_F, -FACE, HZ), (0.29, 0.515)), ((X_R, -FACE, HZ), (0.71, 0.515)),
           ((X_F, -OY, 0.0), (0.29, 0.615)), ((X_R, -OY, 1.03), (0.71, 0.42)),
           ((X_F, -1.31, 1.13), (0.29, 0.40)), ((X_R, -1.31, 1.13), (0.71, 0.40))],
    "D0": [((0.025, -1.075, 1.23), (0.083, 0.344)), ((0.025, 1.075, 1.23), (0.911, 0.344)),
           ((0.014, 0.0, 1.23), (0.50, 0.344)), ((X_R, 0.0, HZ), (0.50, 0.50)),
           ((X_R, -0.584, 0.0), (0.30, 0.60)), ((X_R, -0.584, 1.03), (0.30, 0.40))],
    "F0": [((X_F, -FACE, HZ), (0.244, 0.49)), ((X_R, -FACE, HZ), (0.64, 0.49)),
           ((X_R, -OY, 1.03), (0.64, 0.375)), ((X_R, -OY, 0.0), (0.64, 0.633)),
           ((X_F, -OY, 1.03), (0.244, 0.383)), ((X_F, -OY, 0.0), (0.244, 0.594)),
           ((X_R, -1.31, 1.13), (0.64, 0.344))],
    "G1": [((X_F, -FACE, HZ), (0.29, 0.50)), ((X_R, -FACE - 0.05, HZ), (0.71, 0.51)),
           ((X_R, -0.85, 1.04), (0.71, 0.35)), ((X_R, -0.85, 0.0), (0.71, 0.656)),
           ((X_R, -1.31, 1.13), (0.71, 0.31))],
}


def basis(yaw, pitch):
    d = np.array([math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)])
    r = np.cross(d, [0, 0, 1.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, d)
    return d, r, u


def project(params, P):
    cx, cy, cz, yaw, pitch, f = params
    d, r, u = basis(yaw, pitch)
    v = np.array(P) - np.array([cx, cy, cz])
    z = v @ d
    x = 0.5 + (f / 36) * (v @ r) / z
    y = 0.5 - (f / 36) * (v @ u) / z / (1 / AR) * (1 / AR) * (1 / AR) ** 0 * (1 / AR) ** 0
    # vertical: tan-extent of half height = (18/f) * (H/W)
    y = 0.5 - (v @ u) / z / (2 * (18 / f) / AR)
    return np.array([x, y])


LEVEL = {'A0', 'C0', 'F0', 'G1', 'D0'}


def solve(name, guess):
    obs = OBS[name]

    def res(p):
        out = []
        for P, m in obs:
            out.extend(project(p, P) - np.array(m))
        # mild priors keep it sane
        out.append((p[5] - guess[5]) * 0.0005)
        if name in LEVEL:
            out.append(p[4] * 0.08)
        return out

    lo = [-40, -40, 0.1, -math.pi * 2, -1.2, 10]
    hi = [40, 40, 4.0, math.pi * 2, 1.2, 400]
    r = least_squares(res, guess, bounds=(lo, hi))
    p = r.x
    d, _, _ = basis(p[3], p[4])
    loc = p[:3]
    tgt = loc + d * 4
    err = np.abs(np.array(res(p))[:-1]).max()
    return dict(loc=[round(float(v), 4) for v in loc], tgt=[round(float(v), 4) for v in tgt],
                lens=round(float(p[5]), 2), maxerr=round(float(err), 4))


if __name__ == "__main__":
    guesses = {
        "A0": [-0.5, -4.0, 0.55, math.radians(120), 0.0, 30],
        "B0": [-1.3, -2.3, 0.45, math.radians(115), 0.0, 24],
        "C0": [-2.6, -6.0, 0.8, math.radians(90), 0.0, 50],
        "D0": [15, 0.0, 0.5, math.radians(180), 0.0, 200],
        "F0": [-1.0, -3.6, 0.55, math.radians(105), 0.0, 30],
        "G1": [-1.2, -3.2, 0.55, math.radians(100), 0.0, 30],
    }
    out = {k: solve(k, g) for k, g in guesses.items()}
    print(json.dumps(out, indent=1))
    json.dump(out, open(__file__.replace("solve_cams.py", "cams_solved.json"), "w"), indent=1)
