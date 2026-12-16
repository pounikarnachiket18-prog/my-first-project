"""Push-pin lying on the rock (end of the clip): rebuild it under the caption.

In frame 701 the pin falls between two caption words and is fully visible.
The pin rests on the rock and the camera moves smoothly, so that one view of
the pin is carried into every other frame by an affine warp estimated with
ECC on the rock around the pin (caption pixels left out), chained frame to
frame, and pasted over the caption-free background.

usage: pin_rock.py WORK_DIR IN_DIR OUT_DIR FIRST LAST
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decap_shift import hole

REF = 701
R = 130          # half size of the region used for alignment


def pin_template(W):
    pins = {int(r[0]): (int(r[1]), int(r[2]), r[3]) for r in np.load(os.path.join(W, 'pin.npy'), allow_pickle=True)}
    im = cv2.imread(os.path.join(W, 'full', f'{REF:04d}.png'))
    x, y, m = pins[REF]
    M = np.zeros(im.shape[:2], np.uint8)
    M[y:y + m.shape[0], x:x + m.shape[1]] = m > 0
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
    red = (((h[..., 0] <= 9) | (h[..., 0] >= 168)) & (h[..., 1] > 90) & (h[..., 2] > 40)).astype(np.uint8)
    M = M | (red & cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))))
    M = cv2.morphologyEx(M, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    cs, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(M, cs, -1, 1, -1)
    M = cv2.dilate(M, np.ones((3, 3), np.uint8))
    ys, xs = np.nonzero(M)
    c = (int(xs.mean()), int(ys.mean()))
    return im, M, c


def align(W, n, prev, c):
    """2x3 affine mapping frame-n pixels to frame-REF pixels."""
    a = cv2.cvtColor(cv2.imread(os.path.join(W, 'full', f'{n:04d}.png')), cv2.COLOR_BGR2GRAY)
    b = cv2.cvtColor(cv2.imread(os.path.join(W, 'full', f'{REF:04d}.png')), cv2.COLOR_BGR2GRAY)
    mask = np.zeros(a.shape, np.uint8)
    x0, y0 = max(c[0] - R, 0), max(c[1] - R, 0)
    mask[y0:c[1] + R, x0:c[0] + R] = 1
    mask &= (1 - hole(cv2.imread(os.path.join(W, 'capmask', f'{n:04d}.png'), 0)))
    w = prev.copy()
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6)
    try:
        cc, w = cv2.findTransformECC(a.astype(np.float32), b.astype(np.float32), w,
                                     cv2.MOTION_AFFINE, crit, mask, 5)
    except cv2.error:
        return prev, 0.0
    return w, cc


def main(W, ind, out, first, last):
    os.makedirs(out, exist_ok=True)
    tim, tm, c = pin_template(W)
    tmf = cv2.GaussianBlur(tm.astype(np.float32), (0, 0), 0.8)
    order = [list(range(REF, last + 1)), list(range(REF - 1, first - 1, -1))]
    for seq in order:
        w = np.eye(2, 3, dtype=np.float32)
        for n in seq:
            if n < first or n > last:
                continue
            bg = cv2.imread(os.path.join(ind, f'{n:04d}.png'))
            if n != REF:
                w, cc = align(W, n, w, c)
            else:
                cc = 1.0
            H, Wd = bg.shape[:2]
            pin = cv2.warpAffine(tim, w, (Wd, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
            a = cv2.warpAffine(tmf, w, (Wd, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)[..., None]
            res = (pin * a + bg * (1 - a)).astype(np.uint8)
            cv2.imwrite(os.path.join(out, f'{n:04d}.png'), res)
            print(n, round(float(cc), 3), w.round(3).tolist(), flush=True)


if __name__ == '__main__':
    W, ind, out, a, b = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    main(W, ind, out, a, b)
