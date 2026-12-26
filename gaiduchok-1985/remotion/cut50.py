"""Picture of the 50 s cut, straight from renders/frames (needs opencv-python-headless).  python3 remotion/cut50.py OUT.mp4 first last   (frames at 30 fps, last excluded)
The nearest rendered frame is moved along the camera's path to the exact moment, so the faster film stays smooth and the film grain stays even."""
import json, os, subprocess, sys, numpy as np, cv2
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); cv2.setNumThreads(1); FPS, W, H = 30, 1080, 1920
S = [s for s in json.load(open('docs/shots_50.json')) if s['id'] != 'END']; N = {s['id']: len(os.listdir('renders/frames/' + s['id'])) for s in S}
C, MC = {}, {}
def load(k, i):
    if (k, i) not in C:
        if len(C) > 8: C.pop(next(iter(C)))
        im = cv2.imread(f'renders/frames/{k}/{i:04d}.png'); C[k, i] = im, cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 1.6)
    return C[k, i]
def camera(k, i, j):
    """Camera movement from frame i to j as one rigid warp of the whole picture, so nothing in it can bend. Calendar shots: none, the turning page would mislead it."""
    if k[0] == 'Y': return None
    if (k, i, j) not in MC:
        a, b = load(k, i)[1], load(k, j)[1]; p = cv2.goodFeaturesToTrack(a, 500, .004, 14); M = None
        if p is not None and len(p) > 30:
            q, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(25, 25)); ok = ok[:, 0] == 1; M, inl = cv2.estimateAffinePartial2D(p[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=.8)
            if M is not None: M = np.vstack([M, [0, 0, 1]]) if inl.mean() > .35 and np.abs(M[:, 2]).max() < 60 else None
        MC[k, i, j] = M
    return MC[k, i, j]
def at(s, t):
    n = N[s['id']]; p = min(max((t - s['t0']) * s['rate'] * 24, 0), n - 1); i = int(p + .5); f = p - i; im, g = load(s['id'], i); j = i + (1 if f > 0 else -1)
    if abs(f) < .04 or not 0 <= j < n: return im
    M = camera(s['id'], i, j)
    if M is None: return im
    M = np.eye(3) + (M - np.eye(3)) * abs(f)                                         # part of the way to the neighbouring frame
    return cv2.warpPerspective(im, M, (720, 1280), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def film(t):
    out = None
    for k, s in enumerate(S):                                                        # each shot fades out over the next one
        if not s['t0'] <= t < s['t1'] + (s['xs'] if k < len(S) - 1 else 0): continue
        q = 1. if t < s['t1'] or not s['xs'] else .5 + .5 * np.cos(np.pi * (t - s['t1']) / s['xs'])
        x = at(s, t).astype('f4'); out = x if out is None else out_mix(out, x, q_prev); q_prev = q
    return np.zeros((1280, 720, 3), 'f4') if out is None else out
out_mix = lambda old, new, q: old * q + new * (1 - q)
o, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp+bicubic,format=yuv420p',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-maxrate', '16M', '-bufsize', '32M', '-threads', '2', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', o], stdin=subprocess.PIPE)
for i in range(a, b): p.stdin.write(cv2.resize(np.clip(film(i / FPS) + .5, 0, 255).astype('u1'), (W, H), interpolation=cv2.INTER_LANCZOS4).tobytes())
p.stdin.close(); sys.exit(p.wait())
