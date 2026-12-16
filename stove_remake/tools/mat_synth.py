"""Rebuild the green cutting-mat grid under the caption band.

The mat is a plane seen through a pinhole camera, so every grid line is a
straight line in the frame.  Lines are found outside the hole (Hough on the
pale-line mask, refined by least squares), continued straight through the
hole, and drawn over a smooth fill of the mat's own green (which keeps the
shadows' low-frequency shading).  Only hole pixels whose fill (from another
method) is mat-green are replaced, so cans, knife and stove keep that fill.

usage: mat_synth.py FRAMES CAPMASK BASE_DIR OUT FIRST LAST
  BASE_DIR: an earlier caption fill, used for the non-mat parts of the hole
"""
import os
import sys

import cv2
import numpy as np

from decap_shift import hole

PAD = 110


def green(hsv):
    h, s, v = hsv[..., 0].astype(np.int16), hsv[..., 1], hsv[..., 2]
    return (h >= 52) & (h <= 88) & (s > 45) & (v > 40)


def line_mask(img, matm):
    g = img[..., 1].astype(np.float32)
    bg = cv2.medianBlur(img, 15)[..., 1].astype(np.float32)
    # lines are paler (less saturated, brighter) than the mat around them
    return (((g - bg) > 18) | ((g - bg) > 0.2 * bg + 4)) & matm, bg


def find_lines(L, hm):
    """Straight lines from the line mask outside the hole."""
    ring = cv2.dilate(hm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (121, 121))) & (1 - hm)
    Lr = (L & (ring > 0)).astype(np.uint8) * 255
    segs = cv2.HoughLinesP(Lr, 1, np.pi / 720, 25, minLineLength=22, maxLineGap=4)
    if segs is None:
        return []
    ys, xs = np.nonzero(Lr)
    pts = np.stack([xs, ys], 1).astype(np.float32)
    lines = []
    for x1, y1, x2, y2 in segs.reshape(-1, 4):
        d = np.array([x2 - x1, y2 - y1], np.float32)
        d /= np.linalg.norm(d)
        nrm = np.array([-d[1], d[0]])
        c = nrm @ np.array([x1, y1], np.float32)
        dup = False
        for (n2, c2, _) in lines:
            if abs(n2 @ nrm) > 0.9995 and abs(c2 - c * np.sign(n2 @ nrm)) < 4:
                dup = True
                break
        if dup:
            continue
        # refine: start from the pixels next to the segment itself, then
        # widen along the line; a crossing grid line must not rotate it
        mid = np.array([(x1 + x2) / 2, (y1 + y2) / 2], np.float32)
        half = np.hypot(x2 - x1, y2 - y1) / 2 + 30
        n2, c2 = nrm, c
        for span, tol in ((half, 2.5), (half + 120, 2.0), (4000, 2.0)):
            along = np.abs((pts - mid) @ np.array([n2[1], -n2[0]]))
            sel = pts[(np.abs(pts @ n2 - c2) < tol) & (along < span)]
            if len(sel) < 20:
                break
            mu = sel.mean(0)
            dd = np.linalg.svd(sel - mu, full_matrices=False)[2][0]
            cand = np.array([-dd[1], dd[0]])
            if abs(cand @ nrm) < np.cos(np.radians(3)):
                break
            if cand @ n2 < 0:
                cand = -cand
            n2, c2 = cand, cand @ mu
        sel = pts[np.abs(pts @ n2 - c2) < 2.0]
        if len(sel) < 20:
            continue
        dist2 = sel @ n2 - c2
        width = float(np.clip(np.std(dist2) * 3.2, 1.5, 3.6))
        dup = False
        for (n3, c3, _) in lines:
            if abs(n3 @ n2) > 0.9995 and abs(c3 - c2 * np.sign(n3 @ n2)) < 4:
                dup = True
                break
        if not dup:
            lines.append((n2, c2, width))
    return lines


def supported_both_sides(line, L, hm, H, W, matm=None):
    """The line must show where the mat is visible next to the hole: on both
    sides, or strongly on one side when the other side shows no mat (edge of
    the frame or an object in front)."""
    n, c, _ = line
    d = np.array([n[1], -n[0]])
    p0 = n * c
    t = np.arange(-1600, 1600, 1.0)
    P = p0[None] + t[:, None] * d[None]
    ok = (P[:, 0] >= 0) & (P[:, 0] < W) & (P[:, 1] >= 0) & (P[:, 1] < H)
    P, t = P[ok], t[ok]
    if len(P) == 0:
        return False
    xi, yi = P[:, 0].astype(int), P[:, 1].astype(int)
    inh = hm[yi, xi] > 0
    if not inh.any():
        return False
    ti = t[inh]
    lo, hi = ti.min(), ti.max()
    near = 45
    Ld = cv2.dilate(L.astype(np.uint8), np.ones((3, 3), np.uint8))
    vis = np.ones(L.shape, bool) if matm is None else cv2.dilate(
        matm.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    res = []
    for sel in ((t < lo) & (t > lo - near), (t > hi) & (t < hi + near)):
        v = vis[yi[sel], xi[sel]]
        k = int(v.sum())
        res.append((k, Ld[yi[sel], xi[sel]][v].mean() if k else 0.0))
    (nb, sb), (na, sa) = res
    if nb >= 8 and na >= 8:
        return sb > 0.6 and sa > 0.6
    # one side strong is enough unless the other side clearly shows bare mat
    if nb >= 15 and sb > 0.7:
        return not (na >= 30 and sa < 0.15)
    if na >= 15 and sa > 0.7:
        return not (nb >= 30 and sb < 0.15)
    return False


def family_filter(lines, tol=1.2):
    """Grid lines come in two families whose angle changes slowly across the
    frame (perspective).  A line whose angle disagrees with both of its
    nearest same-family neighbours is a false detection bridging two lines."""
    if len(lines) < 3:
        return lines
    ang = np.array([np.degrees(np.arctan2(n[1], n[0])) % 180 for n, _, _ in lines])
    ref = ang[0]
    fam = (np.abs(((ang - ref + 90) % 180) - 90) < 45).astype(int)
    keep = []
    for i, (n, c, w) in enumerate(lines):
        same = [j for j in range(len(lines)) if fam[j] == fam[i] and j != i]
        if len(same) < 2:
            keep.append(lines[i])
            continue
        offs = []
        for j in same:
            nj, cj, _ = lines[j]
            cj = cj if nj @ n >= 0 else -cj
            dang = abs(((ang[j] - ang[i] + 90) % 180) - 90)
            offs.append((abs(cj - c), dang))
        offs.sort()
        if any(d <= tol + 0.03 * dc for dc, d in offs[:2]):
            keep.append(lines[i])
    return keep


def synth(im, base, m):
    H, W = m.shape
    ys = np.nonzero(m)[0]
    y0, y1 = max(ys.min() - PAD, 0), min(ys.max() + PAD, H)
    img = im[y0:y1].copy()
    hm = m[y0:y1].astype(np.uint8)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    # pale grid lines are barely saturated: take the mat as the closed green area
    gr = green(hsv).astype(np.uint8)
    gr = cv2.morphologyEx(gr, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    matm = (gr > 0) & (hm == 0)
    L, _ = line_mask(img, matm)
    # mat background colour: lines and hole removed, smoothly filled
    Lw = cv2.dilate(L.astype(np.uint8), np.ones((5, 5), np.uint8))
    unknown = ((hm > 0) | (Lw > 0) | ~matm).astype(np.uint8)
    small = cv2.resize(img, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    us = (cv2.resize(unknown.astype(np.float32), None, fx=0.25, fy=0.25,
                     interpolation=cv2.INTER_AREA) > 0.15).astype(np.uint8)
    bgs = cv2.inpaint(small, us, 6, cv2.INPAINT_TELEA)
    bgs = cv2.GaussianBlur(bgs, (0, 0), 1.5)
    bg = cv2.resize(bgs, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    # line colour as a ratio to the mat beneath it
    ratio = np.ones(3, np.float32) * 1.5
    if L.sum() > 50:
        ratio = np.median(img[L].astype(np.float32) / np.maximum(bg[L], 1), axis=0)
    lines = [l for l in find_lines(L, hm) if supported_both_sides(l, L, hm, *hm.shape, matm=matm)]
    lines = family_filter(lines)
    cov = np.zeros(hm.shape, np.float32)
    yy, xx = np.mgrid[0:hm.shape[0], 0:hm.shape[1]].astype(np.float32)
    for n, c, w in lines:
        d = np.abs(xx * n[0] + yy * n[1] - c)
        cov = np.maximum(cov, np.clip(w / 2 + 0.5 - d, 0, 1))
    cov = cv2.GaussianBlur(cov, (0, 0), 0.5)
    mat = bg * (1 + (ratio[None, None] - 1) * cov[..., None])
    # grain like the render's
    mat += np.random.default_rng(0).normal(0, 1.2, mat.shape).astype(np.float32)
    b = base[y0:y1].astype(np.float32)
    bh = cv2.cvtColor(base[y0:y1], cv2.COLOR_BGR2HSV)
    gm = cv2.morphologyEx(green(bh).astype(np.uint8), cv2.MORPH_CLOSE,
                          cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))).astype(np.float32)
    gm = cv2.GaussianBlur(cv2.erode(gm, np.ones((3, 3), np.uint8)), (0, 0), 1.2)
    # a hole column is all mat when the mat shows right above and right below
    # it; when only one end is mat, the fill's own colour decides
    both = np.zeros_like(gm)
    one = np.zeros_like(gm)
    Hh = hm.shape[0]
    for x in range(hm.shape[1]):
        col = np.nonzero(hm[:, x])[0]
        if len(col) == 0:
            continue
        brk = np.nonzero(np.diff(col) > 1)[0]
        for a0, b0 in zip(np.r_[col[0], col[brk + 1]], np.r_[col[brk], col[-1]]):
            up = matm[max(a0 - 5, 0):a0, x].mean() > 0.6 if a0 > 0 else False
            dn = matm[b0 + 1:min(b0 + 6, Hh), x].mean() > 0.6 if b0 + 1 < Hh else False
            if up and dn:
                both[a0:b0 + 1, x] = 1
            elif up or dn:
                one[a0:b0 + 1, x] = 1
    both = cv2.morphologyEx(both, cv2.MORPH_OPEN, np.ones((1, 5), np.uint8))
    gm = np.maximum(both, one * gm)
    gm = cv2.GaussianBlur(gm, (0, 0), 1.0)
    w = cv2.GaussianBlur(hm.astype(np.float32), (0, 0), 1.2) * gm
    out = base.copy()
    out[y0:y1] = np.clip(mat * w[..., None] + b * (1 - w[..., None]), 0, 255).astype(np.uint8)
    return out, len(lines)


if __name__ == '__main__':
    fd, md, bd, od, a, b = sys.argv[1:7]
    for n in range(int(a), int(b) + 1):
        im = cv2.imread(os.path.join(fd, f'{n:04d}.png'))
        base = cv2.imread(os.path.join(bd, f'{n:04d}.png'))
        m = hole(cv2.imread(os.path.join(md, f'{n:04d}.png'), 0))
        if m.max() == 0:
            cv2.imwrite(os.path.join(od, f'{n:04d}.png'), base)
            continue
        out, k = synth(im, base, m)
        cv2.imwrite(os.path.join(od, f'{n:04d}.png'), out)
        print(n, k, flush=True)
