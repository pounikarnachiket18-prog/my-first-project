"""Takes the tremble out of a rendered shot: tracks the whole picture, keeps the slow camera move, removes the fast shake.
usage: steady.py <frames_dir> <out.json>   -> per shot a 2x3 correction per frame, in 576-wide pixels"""
import sys, os, re, json, cv2, numpy as np
from multiprocessing import Pool
W0, H0 = 576, 1024; K = .5
def track(d, s, F):
    cv2.setNumThreads(1); p = None; P = [np.zeros(4)]
    for i in F:
        g = cv2.resize(cv2.imread(f"{d}/{s}_{i:04d}.png", 0), (int(W0 * K), int(H0 * K)), interpolation=cv2.INTER_AREA)
        if p is not None:
            a = cv2.goodFeaturesToTrack(p, 500, .006, 7); m = np.zeros(4)
            if a is not None and len(a) > 12:
                b, k, _ = cv2.calcOpticalFlowPyrLK(p, g, a, None, winSize=(25, 25), maxLevel=4); c, k2, _ = cv2.calcOpticalFlowPyrLK(g, p, b, None, winSize=(25, 25), maxLevel=4)
                ok = (k[:, 0] == 1) & (k2[:, 0] == 1) & (np.linalg.norm(a - c, axis=2)[:, 0] < 1.); a, b = a[ok][:, 0], b[ok][:, 0]
                if len(a) > 10:
                    o = np.array([W0 * K / 2, H0 * K / 2]); M, _ = cv2.estimateAffinePartial2D(a - o, b - o, method=cv2.RANSAC, ransacReprojThreshold=2.5, maxIters=3000)
                    if M is not None: m = np.array([M[0, 2] / K, M[1, 2] / K, np.arctan2(M[1, 0], M[0, 0]), np.log(np.hypot(M[0, 0], M[1, 0]))])
            P.append(P[-1] + m)
        p = g
    return np.array(P)
def low(P, sg):                                          # gaussian along time; ends continue in a straight line
    n = int(sg * 3); x = np.arange(-n, n + 1); k = np.exp(-x ** 2 / (2 * sg * sg)); k /= k.sum(); n = min(n, len(P) - 1); k = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * sg * sg)); k /= k.sum()
    Q = np.vstack([2 * P[0] - P[n:0:-1], P, 2 * P[-1] - P[-2:-n - 2:-1]]); return np.stack([np.convolve(Q[:, j], k, "valid") for j in range(4)], 1)
def go(a):
    d, s, F = a; P = track(d, s, F); C = low(P, 6.) - P; lim = np.array([21, 36, .025, .02]); C = np.tanh(C / lim) * lim; return s, F[0], C.round(5).tolist()
def zoom(C):
    """just enough enlargement to keep the picture's edges out of view for this shot"""
    C = np.abs(np.array(C)); return float(1.004 + max((2 * C[:, 0] / W0 + C[:, 2] * H0 / W0 + C[:, 3]).max(), (2 * C[:, 1] / H0 + C[:, 2] * W0 / H0 + C[:, 3]).max()))
def matrix(c, z, w, h):
    k = w / W0; z = np.exp(c[3]) * z; co, si = np.cos(c[2]) * z, np.sin(c[2]) * z; X, Y = w / 2, h / 2
    return np.array([[co, -si, X - co * X + si * Y + c[0] * k], [si, co, Y - si * X - co * Y + c[1] * k]])
if __name__ == "__main__":
    d, out = sys.argv[1:3]; F = {}
    for n in os.listdir(d):
        m = re.match(r"([a-zA-Z]+)_(\d{4})\.png$", n)
        if m: F.setdefault(m[1], []).append(int(m[2]))
    R = {}
    with Pool(2) as p:
        for s, f0, C in p.imap_unordered(go, [(d, s, sorted(f)) for s, f in F.items()]): R[s] = dict(first=f0, c=C); print(s, np.abs(C).max(0).round(3), flush=True)
    json.dump(R, open(out, "w"))

