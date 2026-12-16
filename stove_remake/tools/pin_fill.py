"""Rebuild the push-pin where a caption covered it (pin layer over the background
layer from decap_flow.py REJECT_RED=1).

For frame n the pin, as seen in nearby frames j, is aligned to n with an affine fitted
by ECC on the pin silhouettes (caption areas excluded), and pin pixels that fall
under n's caption are copied from the nearest frame where they were visible.

usage: pin_fill.py FRAMES_DIR MASK_DIR BG_DIR OUT_DIR FIRST LAST  (1-based, inclusive)"""
import os, sys
import cv2
import numpy as np

src, mdir, bgdir, dst = sys.argv[1:5]
F0, F1 = int(sys.argv[5]), int(sys.argv[6])
R = int(os.environ.get('PIN_RANGE', 12))
os.makedirs(dst, exist_ok=True)
cv2.setNumThreads(2)


def capm(n, shape):
    p = os.path.join(mdir, f'{n:04d}.png')
    m = cv2.imread(p, 0) if os.path.exists(p) else None
    if m is None:
        return np.zeros(shape, bool)
    return cv2.dilate((m > 0).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0


def pinmask(im):
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
    r = ((h[..., 0] <= 9) | (h[..., 0] >= 168)) & (h[..., 1] > 90) & (h[..., 2] > 40)
    r = cv2.morphologyEx(r.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(r, 8)
    keep = np.zeros_like(r, bool)
    for i in range(1, k):
        if st[i, 4] > 150:
            keep |= lab == i
    return keep


cache = {}


def load(n):
    if n not in cache:
        im = cv2.imread(os.path.join(src, f'{n:04d}.png'))
        if im is None:
            cache[n] = None
        else:
            c = capm(n, im.shape[:2])
            cache[n] = (im, pinmask(im) & ~c, c)
    return cache[n]


for n in range(F0, F1 + 1):
    bg = cv2.imread(os.path.join(bgdir, f'{n:04d}.png'))
    im, pm, cm = load(n)
    out = bg.copy()
    # caption pixels near the visible pin: where the pin may continue under the caption
    near = cv2.dilate(pm.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (121, 121))) > 0
    todo = cm & near
    if not pm.any() or not todo.any():
        cv2.imwrite(os.path.join(dst, f'{n:04d}.png'), out)
        print(n, 'no pin under caption', flush=True)
        continue
    tmpl_valid = (~cm).astype(np.uint8)
    T = cv2.GaussianBlur(pm.astype(np.float32), (0, 0), 2)
    layer = np.zeros(im.shape, np.float32); lmask = np.zeros(im.shape[:2], bool); decided = np.zeros(im.shape[:2], bool)
    used = []
    pred = np.zeros(im.shape[:2], bool)
    for j in sorted((j for j in range(n - R, n + R + 1) if j != n), key=lambda j: (abs(j - n), j)):
        if not todo.any():
            break
        L = load(j)
        if L is None:
            continue
        imj, pmj, cmj = L
        if not pmj.any():
            continue
        I = cv2.GaussianBlur(pmj.astype(np.float32), (0, 0), 2)
        # initialise with the centroid shift
        yj, xj = np.nonzero(pmj); yn, xn = np.nonzero(pm)
        Wm = np.array([[1, 0, xj.mean() - xn.mean()], [0, 1, yj.mean() - yn.mean()]], np.float32)
        try:
            # template = frame n (valid outside its caption), input = frame j:  j(W x) ~ n(x)
            _, Wm = cv2.findTransformECC(T, I, Wm, cv2.MOTION_AFFINE,
                                         (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5), tmpl_valid, 3)
        except cv2.error:
            continue
        # residual of the fit on the visible pin outline
        Ij = cv2.warpAffine(I, Wm, (im.shape[1], im.shape[0]), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR)
        err = float(np.abs(Ij - T)[tmpl_valid > 0].mean())
        if err > 0.02:
            continue
        wim = cv2.warpAffine(imj, Wm, (im.shape[1], im.shape[0]), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR)
        wpin = cv2.warpAffine(pmj.astype(np.uint8), Wm, (im.shape[1], im.shape[0]), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_NEAREST) > 0
        wcap = cv2.warpAffine(cmj.astype(np.uint8), Wm, (im.shape[1], im.shape[0]), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_NEAREST,
                              borderValue=1) > 0
        pred |= wpin & cm & near
        known = todo & ~wcap            # j saw these points
        if not known.any():
            continue
        take_pin = known & wpin
        layer[take_pin] = wim[take_pin]
        lmask |= take_pin
        decided |= known
        todo &= ~known
        used.append((j, round(err, 4), int(take_pin.sum())))
    a = cv2.GaussianBlur(lmask.astype(np.float32), (0, 0), 0.8)[..., None]
    a = np.where(lmask[..., None], 1.0, a * cm[..., None])
    out = (bg * (1 - a) + layer * a).astype(np.uint8)
    # pin parts no nearby frame showed: inside the predicted outline, inpaint from the
    # surrounding pin (smooth plastic, so this is safe)
    pred = cv2.morphologyEx(pred.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    holes = pred & ~lmask & cm
    if holes.any():
        out = cv2.inpaint(out, holes.astype(np.uint8), 5, cv2.INPAINT_TELEA)
    cv2.imwrite(os.path.join(dst, f'{n:04d}.png'), out)
    print(n, 'pin px', int(lmask.sum()), 'undecided', int(todo.sum()), used[:6], flush=True)
