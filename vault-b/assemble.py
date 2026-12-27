"""assemble.py frames out.mp4 [--size 1080x1920 --any]   fills the frames between the rendered ones by optical flow, grades, dissolves between shots; the last frame runs into the first"""
import sys, os, re, ast, argparse, subprocess, glob, numpy as np, cv2; from multiprocessing import Pool
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); from grade import grade
SH = eval(re.search(r'^SH = (dict\(.*?\))', open(D + '/blender/film.py').read(), re.M).group(1)); FPS = 24; X = 8; CUT = dict(A=(0, 4.5), S=(0, 4), B=(0, 7), C=(0, 6), G=(0, 3.6), I=(0, 4), E=(3, 13), H=(0, 5), T=(0, 2.6), P=(0, 4.2), K=(0, 5), Y=(0, 4.2), V=(0, 3), R=(0, 9), Z=(2.9, 14.4))       # the film: shot -> in and out point in seconds
NM = list(CUT); IN = {k: round(CUT[k][0] * FPS) for k in NM}; N = {k: round(CUT[k][1] * FPS) - IN[k] for k in NM}
def starts():
    s = {}; p = 0
    for i, k in enumerate(NM): s[k] = p; p += N[k] - (X if i < len(NM) - 1 else 0)
    return s, p
def seq(j):
    k, src, size, tmp = j; cv2.setNumThreads(1); W, H = size; F = sorted(int(p[-8:-4]) for p in glob.glob(f'{src}/{k}_[0-9][0-9][0-9][0-9].png')); out = f'{tmp}/{k}.raw'; L = {}; G = dict(G=.80, B=.95, V=.80, Y=.74, P=.9, R=.95, S=.84, H=.82, K=.74).get(k, .8); lut = (np.arange(256) / 255.)**G * 255
    if os.path.exists(out) and os.path.getsize(out) == W * H * 3 * N[k]: return k
    def ld(i):
        if i not in L: len(L) > 3 and L.pop(min(L)); L[i] = cv2.imread(f'{src}/{k}_{i:04d}.png')
        return L[i]
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl = {}
    with open(out + '.part', 'wb') as o:
        for f in range(IN[k], IN[k] + N[k]):
            a = max([i for i in F if i <= f], default=F[0]); b = min([i for i in F if i >= f], default=F[-1])
            if a == b: I = ld(a).astype(np.float32)
            else:
                if (a, b) not in fl: ga, gb = (cv2.cvtColor(ld(i), cv2.COLOR_BGR2GRAY) for i in (a, b)); fl = {(a, b): (dis.calc(ga, gb, None), dis.calc(gb, ga, None))}
                A, B = fl[a, b]; t = (f - a) / (b - a); h, w = A.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); wp = lambda I, q, s: cv2.remap(I, x + q[..., 0] * s, y + q[..., 1] * s, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); ia, ib = wp(ld(a), B, t), wp(ld(b), A, 1 - t); I = ia * (1 - t) + ib * t; bad = cv2.GaussianBlur((np.abs(ia - ib).mean(2) > 45).astype(np.float32), (0, 0), 3)[..., None]; near = ld(a if t < .5 else b).astype(np.float32); I = I * (1 - bad) + near * bad
            I = cv2.resize(np.clip(I, 0, 255), (W, H), interpolation=cv2.INTER_LANCZOS4); o.write(grade(np.interp(np.clip(I, 0, 255), np.arange(256), lut).astype(np.uint8), k not in 'BVY', f + ord(k) * 1000).tobytes())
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
