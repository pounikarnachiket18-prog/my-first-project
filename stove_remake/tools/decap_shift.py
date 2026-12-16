"""Caption removal by shift-map inpainting (OpenCV xphoto INPAINT_SHIFTMAP).

Each hole pixel takes the colour of another part of the same frame, chosen by
a graph cut over a few dominant patch offsets, so stochastic textures (rock,
painted metal) come back sharp instead of blurred.

usage: decap_shift.py FRAMES_DIR CAPMASK_DIR OUT_DIR FIRST LAST
"""
import os
import sys

import cv2
import numpy as np

PAD = 150


def hole(capmask):
    m = (capmask > 0).astype(np.uint8)
    return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))


def fill(im, m):
    if m.max() == 0:
        return im.copy()
    ys = np.nonzero(m)[0]
    y0, y1 = max(ys.min() - PAD, 0), min(ys.max() + PAD, im.shape[0])
    c = cv2.cvtColor(im[y0:y1], cv2.COLOR_BGR2Lab)
    r = np.zeros_like(c)
    cv2.xphoto.inpaint(c, (1 - m[y0:y1]).astype(np.uint8), r,
                       cv2.xphoto.INPAINT_SHIFTMAP)
    out = im.copy()
    r = cv2.cvtColor(r, cv2.COLOR_Lab2BGR)
    w = cv2.GaussianBlur(cv2.dilate(m[y0:y1], np.ones((3, 3), np.uint8)).astype(np.float32),
                         (0, 0), 1.0)[..., None]
    out[y0:y1] = (r * w + im[y0:y1] * (1 - w)).astype(np.uint8)
    return out


if __name__ == '__main__':
    fd, md, od, a, b = sys.argv[1:6]
    for n in range(int(a), int(b) + 1):
        im = cv2.imread(os.path.join(fd, f'{n:04d}.png'))
        mp = os.path.join(md, f'{n:04d}.png')
        m = hole(cv2.imread(mp, 0)) if os.path.exists(mp) else np.zeros(im.shape[:2], np.uint8)
        cv2.imwrite(os.path.join(od, f'{n:04d}.png'), fill(im, m))
        print(n, flush=True)
