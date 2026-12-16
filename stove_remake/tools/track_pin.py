"""Track the red push-pin through the shots and save its per-frame mask (npz of boxes + masks).
usage: track_pin.py FRAMES_DIR OUT.npz"""
import sys, glob, cv2, numpy as np
src, out = sys.argv[1:3]
files = sorted(glob.glob(src + '/*.png'))
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)

def red(im, loose=False):
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int); H, S, V = h[..., 0], h[..., 1], h[..., 2]
    if loose:
        return ((H <= 9) | (H >= 168)) & (S > 90) & (V > 40)
    return ((H <= 6) | (H >= 172)) & (S > 150) & (V > 70)

# (frame, x, y) seeds: start of each stretch where the pin is on screen
SEGMENTS = [(94, 160, (188, 900)), (240, 347, None), (512, 748, None)]
masks = {}
prev_small = None
pos = None
for seg_a, seg_b, seed in SEGMENTS:
    pos = None; last = None
    for n in range(seg_a, seg_b + 1):
        im = cv2.imread(files[n - 1])
        small = cv2.cvtColor(cv2.resize(im, (180, 320)), cv2.COLOR_BGR2GRAY)
        if pos is not None and prev_small is not None:
            F = dis.calc(prev_small, small, None)
            sx, sy = int(np.clip(pos[0] / 4, 0, 179)), int(np.clip(pos[1] / 4, 0, 319))
            pos = (pos[0] + 4 * F[sy, sx, 0], pos[1] + 4 * F[sy, sx, 1])
        prev_small = small
        m = red(im).astype(np.uint8)
        k, lab, st, c = cv2.connectedComponentsWithStats(m, 8)
        cand = []
        for i in range(1, k):
            if st[i, 4] < 20: continue
            if pos is None:
                if seed is not None:          # close-up shot: big pin head, re-acquire near last spot
                    ref = last if last is not None else seed
                    d = np.hypot(c[i][0] - ref[0], c[i][1] - ref[1])
                    if d < 420 and 1500 < st[i, 4] < 16000 and c[i][1] > 800: cand.append((d, i))
                    elif n >= 153 and 150 < st[i, 4] < 6000 and c[i][0] > 450 and c[i][1] > 1000: cand.append((0, i))
                else:                         # pin lying on the rock, left edge of frame
                    if 60 < st[i, 4] < 3000 and c[i][0] < 200 and c[i][1] > 600 and st[i, 2] < 90 and st[i, 3] < 90:
                        cand.append((c[i][0], i))
            else:
                d = np.hypot(c[i][0] - pos[0], c[i][1] - pos[1])
                if d < 70: cand.append((d, i))
        if not cand:
            pos = None
            continue
        cand.sort(); i = cand[0][1]
        pos = tuple(c[i]); last = pos
        comp = lab == i
        lim = cv2.dilate(comp.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
        lm = (red(im, True) & lim).astype(np.uint8)
        kk, ll = cv2.connectedComponents(lm, connectivity=8)
        ids = np.unique(ll[comp & (lm > 0)])
        mm = np.isin(ll, ids[ids > 0])
        ys, xs = np.where(mm)
        masks[n] = (xs.min(), ys.min(), mm[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
np.save(out, np.array([(n, *v) for n, v in sorted(masks.items())], dtype=object), allow_pickle=True)
print(len(masks), 'frames with pin')
missing = [n for a, b, _ in SEGMENTS for n in range(a, b + 1) if n not in masks]
print('missing', missing)
