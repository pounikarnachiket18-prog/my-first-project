"""assemble.py frames out.mp4 [--size 1080x1920 --any]   fills the frames between the rendered ones by optical flow, grades, dissolves between shots; the last frame runs into the first"""
import sys, os, re, ast, argparse, subprocess, glob, numpy as np, cv2; from multiprocessing import Pool
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); from grade import grade
SH = eval(re.search(r'^SH = (dict\(.*?\))', open(D + '/blender/film.py').read(), re.M).group(1)); FPS = 24; X = 8; T = 80.; VO = .15        # length of the film; when the voice starts
#  the cut follows the voice-over: shot, second at which it starts, second inside the shot (or points (film second, shot second) where the speed changes)
CUTS = [('A', 0, 0), ('S', 4.30, 0), ('B', 7.97, 0), ('C', 15.45, 0), ('I', 20.90, 0), ('G', 24.50, 0), ('N', 27.77, .3), ('E', 30.90, [(30.90, .9), (35.35, 5.1), (38.05, 8.95), (39.20, 10.25), (40.40, 11.2)]), ('H', 39.90, 0), ('T', 43.40, 0), ('P', 45.40, 0), ('K', 49.05, 0), ('V', 53.55, 0), ('Y', 55.55, 0), ('R', 57.65, 0), ('Q', 66.30, 0), ('Z', 71.00, 130 / 24)]
NM = [c[0] for c in CUTS]; S0 = {k: round(t * FPS) for k, t, _ in CUTS}; _e = [S0[k] for k in NM[1:]] + [round(T * FPS)]; N = {k: e - S0[k] + (X if k != NM[-1] else 0) for k, e in zip(NM, _e)}
def src(k, j):
    """frame of shot k shown at its j-th film frame"""
    c = next(c for c in CUTS if c[0] == k)[2]; f = (np.interp((S0[k] + np.asarray(j)) / FPS, *zip(*c)) if isinstance(c, list) else c + np.asarray(j) / FPS) * FPS; return np.round(f * 4) / 4
def when(k, t):
    """film second at which second t of shot k is shown"""
    j = np.arange(-2 * FPS, N[k] + 2 * FPS); return (S0[k] + np.interp(t * FPS, src(k, j), j)) / FPS
def starts():
    return dict(S0), round(T * FPS)
def seq(j):
    k, fr, size, tmp = j; cv2.setNumThreads(1); W, H = size; F = sorted(int(p[-8:-4]) for p in glob.glob(f'{fr}/{k}_[0-9][0-9][0-9][0-9].png')); out = f'{tmp}/{k}.raw'; L = {}; G = dict(G=.80, N=.8, Q=.82, B=.95, V=.80, Y=.74, P=.9, R=.95, S=.84, H=.82, K=.74).get(k, .8); lut = (np.arange(256) / 255.)**G * 255
    if os.path.exists(out) and os.path.getsize(out) == W * H * 3 * N[k]: return k
    def ld(i):
        if i not in L: len(L) > 3 and L.pop(min(L)); L[i] = cv2.imread(f'{fr}/{k}_{i:04d}.png')
        return L[i]
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl = {}
    with open(out + '.part', 'wb') as o:
        for f in map(float, src(k, np.arange(N[k]))):
            a = max([i for i in F if i <= f], default=F[0]); b = min([i for i in F if i >= f], default=F[-1])
            if a == b: I = ld(a).astype(np.float32)
            else:
                if (a, b) not in fl: ga, gb = (cv2.cvtColor(ld(i), cv2.COLOR_BGR2GRAY) for i in (a, b)); fl = {(a, b): (dis.calc(ga, gb, None), dis.calc(gb, ga, None))}
                A, B = fl[a, b]; t = (f - a) / (b - a); h, w = A.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); wp = lambda I, q, s: cv2.remap(I, x + q[..., 0] * s, y + q[..., 1] * s, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); ia, ib = wp(ld(a), B, t), wp(ld(b), A, 1 - t); I = ia * (1 - t) + ib * t; bad = cv2.GaussianBlur((np.abs(ia - ib).mean(2) > 45).astype(np.float32), (0, 0), 3)[..., None]; near = ld(a if t < .5 else b).astype(np.float32); I = I * (1 - bad) + near * bad
            I = cv2.resize(np.clip(I, 0, 255), (W, H), interpolation=cv2.INTER_LANCZOS4); o.write(grade(np.interp(np.clip(I, 0, 255), np.arange(256), lut).astype(np.uint8), k not in 'BVYQ', int(f * 4) + ord(k) * 1000).tobytes())
    os.replace(out + '.part', out); return k
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--size', default='1080x1920'); ap.add_argument('--crf', default='16'); ap.add_argument('--procs', type=int, default=4); ap.add_argument('--only'); a = ap.parse_args(); W, H = map(int, a.size.split('x')); tmp = os.path.dirname(os.path.abspath(a.out)); z = W * H * 3; st, tot = starts()
    if a.only:
        with Pool(a.procs) as p: print(p.map(seq, [(k, a.src, (W, H), tmp) for k in a.only], 1)); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', a.size, '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', a.crf, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE); tail = None
    with Pool(a.procs) as p:
        for i, k in enumerate(p.imap(seq, [(k, a.src, (W, H), tmp) for k in NM])):
            f = open(f'{tmp}/{k}.raw', 'rb'); last = i == len(NM) - 1; n = N[k]; new = []
            for j in range(n):
                I = np.frombuffer(f.read(z), np.uint8)
                if tail is not None and j < X: w = (j + .5) / X; w = w * w * (3 - 2 * w); I = (tail[j] * (1 - w) + I * w + .5).astype(np.uint8)
                if j >= n - X and not last: new.append(I.astype(np.float32))
                else: ff.stdin.write(I.tobytes())
            tail = new; f.close(); os.remove(f.name); print(k, flush=True)
    ff.stdin.close(); assert ff.wait() == 0; print('frames', tot, 'seconds', round(tot / FPS, 2))
