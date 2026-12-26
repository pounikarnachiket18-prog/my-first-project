"""Opening title: MISSING and LINK arrive from the two sides like the two halves of the deck, and a line closes the gap between them.   title(img, t): img float BGR"""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); T_IN, T_JOIN, T_OUT, T_END = .95, 1.55, 3.20, 3.52
_c = {}
def word(s, font, size, track=0):
    if (s, size) not in _c:
        F = ImageFont.truetype(f'{D}/assets/fonts/{font}.ttf', size); w = int(sum(F.getlength(c) + track for c in s) - track); im = Image.new('L', (w + 8, int(size * 1.6))); d = ImageDraw.Draw(im); x = 4
        for c in s: d.text((x, size * 1.25), c, 255, F, anchor='ls'); x += F.getlength(c) + track
        a = np.asarray(im); r = np.flatnonzero(a.max(1)); _c[s, size] = a[r[0]:r[-1] + 1]
    return _c[s, size]
E3 = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 4
def title(img, t):
    if not T_IN - .1 < t < T_END: return img
    H, W = img.shape[:2]; A = np.zeros((1920, 1080), np.float32); Y = np.zeros_like(A)
    m, l, the = word('MISSING', 'anton', 178, 3), word('LINK', 'anton', 178, 3), word('THE', 'anton', 84, 30); gap = 42; tw = m.shape[1] + gap + l.shape[1]; x0 = (1080 - tw) // 2; y0 = 1225
    p = E3((t - T_IN) / (T_JOIN - T_IN)); o = np.clip((T_END - t) / (T_END - T_OUT), 0, 1); o = o * o * (3 - 2 * o); a = np.clip((t - T_IN) / .22, 0, 1)
    def put(B, w, x, y, k, blur=0.):
        w = w.astype(np.float32) / 255 * k
        if blur > 1: n = int(blur) | 1; w = cv2.blur(cv2.copyMakeBorder(w, 0, 0, n, n, cv2.BORDER_CONSTANT), (n, 1)); x -= n
        M = np.float32([[1, 0, x], [0, 1, y]]); np.maximum(B, cv2.warpAffine(w, M, (1080, 1920), flags=cv2.INTER_LINEAR), out=B)
    off = 520 * (1 - p); v = 520 * 4 * (1 - np.clip((t - T_IN) / (T_JOIN - T_IN), 0, 1)) ** 3 / (T_JOIN - T_IN) / 60
    put(A, m, x0 - off, y0, a, v); put(A, l, x0 + m.shape[1] + gap + off, y0, a, v)
    q = E3((t - T_IN - .25) / .5); put(A, the, (1080 - the.shape[1]) / 2, y0 - 118 + 26 * (1 - q), np.clip((t - T_IN - .25) / .3, 0, 1))
    #  the closing line under the words
    b = np.clip((t - T_IN - .12) / (T_JOIN - T_IN + .02), 0, 1); b = b * b * (3 - 2 * b); hw = tw / 2 * b; yb = y0 + m.shape[0] + 34
    for s in (0, 1): xa, xb = (x0, x0 + hw) if s == 0 else (x0 + tw - hw, x0 + tw); cv2.line(Y, (int(xa * 16), yb * 16), (int(xb * 16), yb * 16), 1., 13, cv2.LINE_AA, 4) if b > .01 else None
    f = max(0, 1 - abs(t - T_JOIN - .16) / .22); z = 1 + .022 * np.clip((t - T_IN) / 2.6, 0, 1); M = cv2.getRotationMatrix2D((540, y0 + 100), 0, z * W / 1080); M[0, 2] += W / 2 - 540; M[1, 2] += (y0 + 100) * (H / 1920 - 1)
    A, Y = (cv2.warpAffine(k, M, (W, H), flags=cv2.INTER_LINEAR) * o for k in (A, Y)); K = np.maximum(A, Y); s = W / 1080
    sh = np.clip(cv2.GaussianBlur(K, (0, 0), 26 * s) * .75 + cv2.GaussianBlur(np.roll(K, int(7 * s), 0), (0, 0), 7 * s) * .55, 0, .72); img = img * (1 - sh[..., None])
    img = img * (1 - A[..., None]) + 252. * A[..., None]; img = img * (1 - Y[..., None]) + np.float32([28, 190, 255]) * Y[..., None]
    if f > 0: X_, Y_ = np.meshgrid((np.arange(W) / W * 1080 - 540) / 170, (np.arange(H) / H * 1920 - yb) / 16); img = img + (np.exp(-X_**2 - Y_**2) * f * o * 150)[..., None] * np.float32([.55, .85, 1.])
    return np.clip(img, 0, 255).astype(np.float32)
