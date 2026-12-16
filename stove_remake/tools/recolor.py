"""Colour replacements: blue flames -> red/orange, yellow cutter -> graphite,
red pin -> black metal.  All work on BGR uint8 frames and keep the original
shading (luminance) so lighting, motion blur and anti-aliasing survive."""
import cv2
import numpy as np


def _smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def flames(im, lo=45.0, hi=90.0, amb=30.0):
    """Blue flame pixels (and the blue light they cast) become vivid red with
    orange toward the bright cores.  Weight = blue excess B - max(G, R): the
    rock's cool grey stays below `lo`, flame bodies are far above `hi`.  Near a
    flame (hysteresis zone) a lower threshold also takes the faint edges,
    white-blue cores and the blue light on the ground."""
    f = im.astype(np.float32)
    B, G, R = f[..., 0], f[..., 1], f[..., 2]
    ex = B - (0.62 * G + 0.38 * np.maximum(G, R))   # counts violet too
    strong = _smooth(ex, lo, hi)
    if strong.max() <= 0:
        return im
    # blue light cast near the flames: move the blue excess into red/orange
    # (keeps the rock's texture, only the cast colour changes)
    near = cv2.dilate((strong > 0.3).astype(np.uint8),
                      cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
    near = cv2.GaussianBlur(near.astype(np.float32), (0, 0), 12)
    e = np.maximum(ex - amb * (1 - _smooth(ex, amb, lo + 20)), 0) * near
    # move only the low-frequency part of the cast: per-pixel blue noise in
    # the rock would otherwise turn into orange speckles
    e = np.minimum(e, cv2.GaussianBlur(e, (0, 0), 6) * 0.8)
    base = np.stack([B - e, G + 0.12 * e, R + 0.85 * e], axis=2)
    w = cv2.GaussianBlur(strong, (0, 0), 0.8)
    V = f.max(axis=2)
    mn = f.min(axis=2)
    whiteness = mn / np.maximum(V, 1)
    # saturated body -> deep red, bright/whitish core -> orange/yellow
    g = 0.02 + 0.30 * _smooth(whiteness, 0.35, 0.95) + 0.25 * _smooth(whiteness, 0.75, 1.0)
    Rn = np.minimum(255, V * 1.03 + 6)
    Gn = mn * 0.9 + (Rn - mn * 0.9) * g
    Bn = mn * 0.70
    new = np.stack([Bn, Gn, Rn], axis=2)
    f = base
    out = f * (1 - w[..., None]) + new * w[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


def graphite(im, mask, glow=0.0):
    """Yellow plastic -> dark metallic graphite.  Brightness of the yellow drives
    the body shading (kept in a dark range); the blue channel, which is near
    zero on yellow except in white specular highlights, drives a bright metallic
    sheen, so the knife's reflections stay where the renderer put them.
    The weight is soft (hue/saturation ramps inside the dilated mask), so the
    knife edge stays anti-aliased and yellow-green halo pixels of the original
    highlight effect are left alone.  glow > 0 re-applies that effect's yellow
    tint over the converted knife (the explanatory highlight shots)."""
    if mask is None or not mask.any():
        return im
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
    H, S = h[..., 0], h[..., 1]
    region = cv2.dilate((mask > 0).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32)
    w = region * _smooth(S, 45, 100) * _smooth(H, 11, 15) * (1 - _smooth(H, 28, 34))
    w = np.maximum(w, (mask > 0) * 0.0)
    a = cv2.GaussianBlur(w, (0, 0), 0.9)[..., None]
    f = im.astype(np.float32)
    L = f.max(axis=2) / 255.0
    mn = f.min(axis=2) / 255.0
    base = 0.07 + 0.26 * L ** 2.0                     # dark graphite body
    sheen = 0.10 * np.clip(L - 0.6, 0, 1)            # soft brushed-metal lift
    spec = _smooth(mn, 0.35, 0.9) * 0.65             # specular highlights
    v = np.clip(base + sheen + spec, 0, 1) * 255
    tint = np.array([1.07, 1.02, 0.96], np.float32)  # slightly cool steel
    new = v[..., None] * tint
    if glow > 0:
        # the original's highlight effect: yellow glow along the object's edge
        solid = (a[..., 0] > 0.5).astype(np.uint8)
        dist = cv2.distanceTransform(solid, cv2.DIST_L2, 5)
        rim = np.exp(-dist / 6.0)[..., None]
        yel = np.array([40, 235, 255], np.float32)
        lift = glow * (0.85 * rim + 0.10)
        new = 255 - (255 - new) * (1 - lift * yel / 255)   # screen yellow on
    out = f * (1 - a) + new * a
    return np.clip(out, 0, 255).astype(np.uint8)


def black_metal(im, mask):
    """Red plastic pin -> glossy metallic black (dark body, neutral highlights).
    Edge pixels next to the mask that still carry red (anti-aliasing, motion
    blur) are converted in proportion to their redness so no red fringe stays."""
    if mask is None or not mask.any():
        return im
    f = im.astype(np.float32)
    B, G, R = f[..., 0], f[..., 1], f[..., 2]
    red = _smooth(R - np.maximum(G, B), 15, 80)
    near = cv2.dilate((mask > 0).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    a = np.maximum(cv2.GaussianBlur((mask > 0).astype(np.float32), (0, 0), 0.8), red * near)
    a = a[..., None]
    L = f.max(axis=2) / 255.0
    mn = f.min(axis=2) / 255.0
    base = 0.035 + 0.26 * L ** 3.0                   # near-black body, keeps form shading
    spec = _smooth(mn, 0.40, 0.92) * 0.85            # crisp white reflections
    v = np.clip(base + spec, 0, 1) * 255
    new = v[..., None] * np.array([1.05, 1.0, 0.96], np.float32)
    out = f * (1 - a) + new * a
    return np.clip(out, 0, 255).astype(np.uint8)
