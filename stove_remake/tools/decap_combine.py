"""Assemble the final caption-free frames from the per-method results.

The choices below were made by looking at every third frame of each method
side by side (contact sheets of the caption band):
  clean2   temporal fill (SIFT homographies from neighbouring frames):
           best where solid objects with curved edges cross the band
  shift    shift-map patch fill (decap_shift.py): best on rock and on the
           plain red can wall
  pinfill  pin close-up: flow background + pin rebuilt from nearby frames
  vert     table legs: shift-map + vertical interpolation (decap_vert.py)
  pinrock  pin on the rock: one clear view of the pin warped in (pin_rock.py)
  mat      cutting-mat grid lines rebuilt over a base fill (mat_synth.py)

usage: decap_combine.py WORK_DIR OUT_DIR
Needs WORK_DIR/{clean2,shift,pinfill,vert,full,capmask} and pin.npy; the mat
frames are rebuilt here with mat_synth over the base listed for them.
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mat_synth
from decap_shift import hole

# (first, last, base fill, rebuild mat grid on top)
PLAN = [
    (1, 33, 'clean2', True),
    (34, 37, 'shift', True),
    (38, 91, 'clean2', True),
    (92, 153, 'pinfill', True),
    (154, 155, 'clean2', True),
    (156, 178, 'shift', True),
    (179, 195, 'clean2', True),
    (196, 208, 'shift', True),
    (209, 227, 'vert', False),
    (228, 365, 'shift', False),
    (366, 471, 'clean2', False),
    (472, 499, 'shift', False),
    (500, 508, 'clean2', False),
    (509, 643, 'shift', False),
    (644, 653, 'clean2', False),
    (654, 671, 'shift', False),
    (672, 680, 'clean2', False),
    (681, 686, 'shift', False),
    (687, 687, 'shift+pin', False),
    (688, 748, 'pinrock', False),          # pin_rock.py over the shift fill
]


def pin_from(clean, n, pins):
    """Pin pixels (red head + needle) taken from the temporal fill, which
    kept the pin, over the shift-map fill, which kept the rock clean."""
    if n not in pins:
        return None
    x, y, m = pins[n]
    M = np.zeros(clean.shape[:2], np.uint8)
    M[y:y + m.shape[0], x:x + m.shape[1]] = (m > 0)
    h = cv2.cvtColor(clean, cv2.COLOR_BGR2HSV).astype(int)
    red = (((h[..., 0] <= 9) | (h[..., 0] >= 168)) & (h[..., 1] > 90) & (h[..., 2] > 40)).astype(np.uint8)
    near = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    M = M | (red & near)
    M = cv2.morphologyEx(M, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    cs, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(M, cs, -1, 1, -1)
    return cv2.GaussianBlur(cv2.dilate(M, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)


def main(W, out, first=1, last=748):
    os.makedirs(out, exist_ok=True)
    pins = {int(r[0]): (int(r[1]), int(r[2]), r[3])
            for r in np.load(os.path.join(W, 'pin.npy'), allow_pickle=True)}
    for a, b, src, mat in PLAN:
        for n in range(max(a, first), min(b, last) + 1):
            f = f'{n:04d}.png'
            if src == 'shift+pin':
                im = cv2.imread(os.path.join(W, 'shift', f))
                cl = cv2.imread(os.path.join(W, 'clean2', f))
                w = pin_from(cl, n, pins)
                if w is not None:
                    im = (cl * w[..., None] + im * (1 - w[..., None])).astype(np.uint8)
            else:
                im = cv2.imread(os.path.join(W, src, f))
            if mat:
                cm = cv2.imread(os.path.join(W, 'capmask', f), 0)
                m = hole(cm) if cm is not None else None
                if m is not None and m.max():
                    full = cv2.imread(os.path.join(W, 'full', f))
                    im, _ = mat_synth.synth(full, im, m)
            cv2.imwrite(os.path.join(out, f), im)
            print(n, src, flush=True)


if __name__ == '__main__':
    W, out = sys.argv[1], sys.argv[2]
    rng = [int(v) for v in sys.argv[3:5]] if len(sys.argv) > 4 else [1, 748]
    main(W, out, *rng)
