"""Vertical structures (table legs, braces) under the caption band.

Shift-map fills copy rock patches across a table leg and chop it up.  A leg is
smooth metal whose shading is constant along its length, so where the hole's
top and bottom boundaries are both smooth and alike in colour, the column is
filled by straight interpolation between them; elsewhere the shift-map fill
is kept.

usage: decap_vert.py FRAMES CAPMASK SHIFT_DIR OUT FIRST LAST
"""
import os
import sys

import cv2
import numpy as np

from decap_shift import hole


def vert_fill(im, sh, m):
    f = im.astype(np.float32)
    out = sh.astype(np.float32).copy()
    H, W = m.shape
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gx = np.abs(cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3))   # vertical edges are fine
    gy = np.abs(cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3))
    wmap = np.zeros((H, W), np.float32)
    vfill = out.copy()
    for x in range(W):
        col = np.nonzero(m[:, x])[0]
        if len(col) == 0:
            continue
        # runs of hole pixels in this column
        breaks = np.nonzero(np.diff(col) > 1)[0]
        starts = np.r_[col[0], col[breaks + 1]]
        ends = np.r_[col[breaks], col[-1]]
        for a, b in zip(starts, ends):
            t0, t1 = a - 1, b + 1
            if t0 < 6 or t1 > H - 7:
                continue
            top = f[t0 - 5:t0 + 1, x].mean(0)
            bot = f[t1:t1 + 6, x].mean(0)
            tex = (gy[t0 - 8:t0 + 1, x].mean() + gy[t1:t1 + 9, x].mean()) / 2
            diff = np.abs(top - bot).max()
            k = np.linspace(0, 1, b - a + 3)[1:-1, None]
            vfill[a:b + 1, x] = top * (1 - k) + bot * k
            # smooth (low vertical gradient) and matching ends -> a leg
            w = np.clip((32 - tex) / 14, 0, 1) * np.clip((75 - diff) / 30, 0, 1)
            wmap[a:b + 1, x] = w
    # legs are wide: keep only runs of columns >= 6 px, soften
    wmap = cv2.morphologyEx(wmap, cv2.MORPH_OPEN, np.ones((1, 7), np.uint8))
    wmap = cv2.GaussianBlur(wmap, (0, 0), 1.5) * m
    out = vfill * wmap[..., None] + out * (1 - wmap[..., None])
    return np.clip(out, 0, 255).astype(np.uint8)


if __name__ == '__main__':
    fd, md, sd, od, a, b = sys.argv[1:7]
    for n in range(int(a), int(b) + 1):
        im = cv2.imread(os.path.join(fd, f'{n:04d}.png'))
        sh = cv2.imread(os.path.join(sd, f'{n:04d}.png'))
        m = hole(cv2.imread(os.path.join(md, f'{n:04d}.png'), 0))
        cv2.imwrite(os.path.join(od, f'{n:04d}.png'), vert_fill(im, sh, m))
