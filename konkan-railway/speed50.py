"""50 s, 30 fps cut with the voice-over: every shot is timed to its own spoken line.
speed50.py audio                          builds audio/voiceover_50s.m4a and prints the shot plan
speed50.py frames framesdir out.mp4 i/n   renders slice i of n (motion-compensated in-betweens); join slices with ffmpeg concat"""
import sys, os, re, json, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); T, FPS, SR = 50., 30, 48000; SRC = f'{D}/audio/voiceover_original.mp3'; ff = ['ffmpeg', '-hide_banner']
TL = json.load(open(f'{D}/timeline.json')); N = {k: round(l * TL['fps']) for k, l in TL['shots']}; ORDER = [k for k, _ in TL['shots']]
#  spoken line starts in the recording, shots under it, and how the line's time is shared between them
LINES = [(0, 'ABCD', (1.8, 1.4, 1.5, 3.2)), (11.59, 'E', (1,)), (16.66, 'F', (1,)), (23.13, 'G', (1,)), (25.28, 'HI', (1, .9)), (29.55, 'JP', (1.2, 1)), (34.96, 'K', (1,)), (39.20, 'L', (1,)), (45.09, 'Q', (1,)), (48.71, 'W', (1,)), (51.19, 'R', (1,)), (54.03, 'U', (1,)), (57.44, 'M', (1,)), (61.64, 'N', (1,)), (67.07, 'O', (1,))]
OVER = None                                         # reel.py puts its text here
TRIM = dict(W=.78, R=.86, M=.92)                    # these end early rather than run too fast
GAP_LINE, GAP_IN, TAIL = .13, .045, .30             # pause between lines, inside a line, after the last word
def voice():
    e = subprocess.run(ff + ['-i', SRC, '-af', 'silencedetect=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
    a = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', e)]; b = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]; seg = [(s, t) for s, t in zip([0.] + b, a) if t - s > .05]
    st = [l[0] for l in LINES]; new = [any(abs(s - x) < .06 for x in st) for s, _ in seg]; assert sum(new) == len(LINES), [s for s, n in zip(seg, new) if n]
    P = .015; sp = sum(t - s + 2 * P for s, t in seg); gaps = sum(GAP_LINE if n else GAP_IN for n in new[1:]); V = sp / (T - TAIL - gaps); t = 0.; out = []
    for i, (s, u) in enumerate(seg):
        if i: t += GAP_LINE if new[i] else GAP_IN
        d = (u - s + 2 * P) / V; out.append((s - P, u + P, t, new[i])); t += d
    return V, out
def plan():
    V, seg = voice(); st = [0.] + [t - .10 for _, _, t, n in seg if n][1:] + [T]; cut = [0]; ks = ''
    for (_, k, w), a, b in zip(LINES, st, st[1:]):
        c = np.cumsum(w) / sum(w); cut += [round((a + (b - a) * x) * FPS) for x in c]; ks += k
    assert ks == ''.join(ORDER) and cut[-1] == T * FPS; return dict(zip(ks, zip(cut, cut[1:])))
def audio():
    V, seg = voice(); x = np.frombuffer(subprocess.run(ff + ['-loglevel', 'error', '-i', SRC, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); o = np.zeros(int(T * SR), np.float32); q = int(.012 * SR)
    for a, b, t, _ in seg:
        s = x[max(int(a * SR), 0):int(b * SR)].copy(); s[-q:] *= np.linspace(1, 0, q)
        if a > 0: s[:q] *= np.linspace(0, 1, q)
        s = np.frombuffer(subprocess.run(ff + ['-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={V}', '-f', 'f32le', '-'], input=s.tobytes(), capture_output=True, check=True).stdout, np.float32); k = int(t * SR); s = s[:len(o) - k]; o[k:k + len(s)] += s
    raw = ['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-']; L = 'loudnorm=I=-14:TP=-1.5:LRA=11'; r = subprocess.run(ff + raw + ['-af', L + ':print_format=json', '-f', 'null', '-'], input=o.tobytes(), capture_output=True).stderr.decode(); q = json.loads(r[r.rindex('{'):])
    L += f":measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true"
    subprocess.run(ff + ['-loglevel', 'error', '-y'] + raw + ['-af', L + ',aresample=48000', '-ac', '2', '-c:a', 'aac', '-b:a', '192k', '-t', str(T), f'{D}/audio/voiceover_50s.m4a'], input=o.tobytes(), check=True)
    print('voice speed', round(V, 3), 'last word ends', round(seg[-1][2] + (seg[-1][1] - seg[-1][0]) / V, 2))
    for k, (a, b) in plan().items(): print(k, '%6.2f %6.2f' % (a / FPS, b / FPS), 'x%.2f' % (N[k] * TRIM.get(k, 1) / 24 / ((b - a) / FPS)))
def frames(src, out, part):
    from scipy.interpolate import PchipInterpolator as Pch
    a, n = (0, 0) if ':' in part else map(int, part.split('/')); sys.argv = ['assemble.py', src, os.devnull]; txt = open(f'{D}/assemble.py').read(); ns = {'__file__': f'{D}/assemble.py'}; exec(txt[:txt.index('TOT = ')], ns); import cv2; cv2.setNumThreads(1); rain = ns['rain']; LIFT = ns['LIFT']; W, H = 1080, 1920; X = 4
    P = plan(); tot = int(T * FPS); lo, hi = map(int, part.split(':')) if ':' in part else (tot * (a - 1) // n, tot * a // n); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); w0, h0 = 648, 1152; gx, gy = np.meshgrid(np.arange(w0, dtype=np.float32), np.arange(h0, dtype=np.float32)); mem = {}
    ease = {'F': Pch([0, .35, .66, 1], [0, .46, .89, 1])}       # the map settles early so the 741 km sign can be read
    def get(k, f):
        if (k, f) not in mem:
            if len(mem) > 8: mem.pop(next(iter(mem)))
            mem[k, f] = cv2.imread(f'{src}/{k}_{f + 100:04d}.png')
        return mem[k, f]
    def shot(k, m, t):          # output frame m, counted from the shot's first frame
        s, e = P[k]; v = (m + X) / (e - s + 2 * X - 1); v = float(ease[k](v)) if k in ease else v; x = -X + v * ((N[k] + 2 * X) * TRIM.get(k, 1) - 1); f = int(np.floor(x)); u = x - f; A = get(k, f)
        if u > .05:
            B = get(k, f + 1)
            if u > .95: A = B
            else:
                p, q = (cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) for i in (A, B)); F, G = dis.calc(p, q, None), dis.calc(q, p, None); wa, wb = (cv2.remap(i, gx - c * M[..., 0], gy - c * M[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) for i, c, M in ((A, u, F), (B, 1 - u, G)))
                d = cv2.GaussianBlur(np.abs(wa - wb).max(2), (0, 0), 1.5); m_ = np.clip((d - 14) / 20, 0, 1); w = (u * (1 - m_) + (1. if u > .5 else 0.) * m_)[..., None]; A = np.clip(wa * (1 - w) + wb * w + .5, 0, 255).astype(np.uint8)      # where the two disagree, trust the nearer frame
        I = cv2.resize(A, (W, H), interpolation=cv2.INTER_LANCZOS4); I = cv2.addWeighted(I, 1.45, cv2.GaussianBlur(I, (0, 0), 1.5), -.45, 0).astype(np.float32)
        if k in LIFT: I = 255 * (I / 255) ** LIFT[k]
        g = I @ np.float32([.0722, .7152, .2126]); I = g[..., None] + (I - g[..., None]) * 1.06; return rain(I, t, 1.) if k in TL['rain'] else I
    w = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-threads', '1', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], stdin=subprocess.PIPE)
    for n_ in range(lo, hi):
        i = next(j for j, k in enumerate(ORDER) if P[k][0] <= n_ < P[k][1]); k = ORDER[i]; s, e = P[k]; t = n_ / FPS; I = shot(k, n_ - s, t)
        if i and n_ - s < X: c = (n_ - s + X + .5) / (2 * X); j = ORDER[i - 1]; I = I * c + shot(j, n_ - P[j][0], t) * (1 - c)
        elif i < len(ORDER) - 1 and n_ >= e - X: c = (n_ - e + X + .5) / (2 * X); I = I * (1 - c) + shot(ORDER[i + 1], n_ - e, t) * c
        I = np.clip(I + .5, 0, 255).astype(np.uint8); w.stdin.write((OVER(I, t) if OVER else I).tobytes())
    w.stdin.close(); assert w.wait() == 0
if __name__ == '__main__': audio() if sys.argv[1] == 'audio' else frames(*sys.argv[2:5])
