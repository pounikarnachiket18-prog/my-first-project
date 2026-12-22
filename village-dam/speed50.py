"""50-second, 30 fps cut.  speed50.py frames film65.mp4 part.mp4 k0 k1   renders output frames k0..k1 (motion-compensated in-betweens)
                          speed50.py audio                              builds audio/voiceover_50s.m4a (voice 1.2x, shorter pauses)"""
import sys, os, json, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); T, FPS, SR, V = 50., 30, 48000, 1.2
#  scene end in the 65 s film, playback speed (last one is solved so the total is exactly 50 s)
SP = [(15.8, 1.40), (27, 1.36), (34, 1.21), (40.2, 1.28), (46.7, 1.34), (49.2, 1.28), (56, 1.20)]
n = 65000; ts = (np.arange(n) + .5) / 1000; used = sum((b - a) / s for (a, _), (b, s) in zip([(0, 0)] + SP, SP)); last = (65 - 56) / (T - used)
sp = np.full(n, last)
for b, s in SP[::-1]: sp[ts < b] = s
g = np.exp(-.5 * (np.arange(-1500, 1501) / 450) ** 2); g /= g.sum(); sp = np.convolve(np.r_[sp[-1500:], sp, sp[:1500]], g, 'valid')   # speed eases between scenes, and across the loop
new = np.r_[0, np.cumsum(.001 / sp)]; new *= T / new[-1]; old = np.arange(n + 1) / 1000
to_new = lambda t: float(np.interp(t, old, new)); to_old = lambda t: float(np.interp(t, new, old))

def frames(src, out, k0, k1):
    import cv2; cv2.setNumThreads(1); W, H = 1080, 1920; N = 1560
    pos = [to_old(k / FPS) * 24 for k in range(k0, k1)]; f0 = int(pos[0])
    def reader(f):
        p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-threads', '1', '-ss', f'{max(f - .5, 0) / 24:.5f}', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
        while True:
            b = p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: return
            yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    rd = reader(f0); buf = {}; nxt = f0
    def get(f):
        nonlocal nxt
        if f >= N: return next(reader(0))
        while nxt <= f: buf[nxt] = next(rd); buf.pop(nxt - 4, None); nxt += 1
        return buf[f]
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    small = lambda im: cv2.cvtColor(cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    P = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-threads', '1', '-preset', 'veryfast', '-crf', '13', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for x in pos:
        f = int(x); u = x - f; a = get(f)
        if u < .06: im = a
        elif u > .94: im = get(f + 1)
        else:
            b = get(f + 1); sa, sb = small(a), small(b)
            F, B = (cv2.resize(dis.calc(p, q, None), (W, H)) * 2 for p, q in ((sa, sb), (sb, sa)))
            wa = cv2.remap(a, gx - u * F[..., 0], gy - u * F[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            wb = cv2.remap(b, gx - (1 - u) * B[..., 0], gy - (1 - u) * B[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            d = cv2.GaussianBlur(np.abs(wa - wb).max(2), (0, 0), 2); m = np.clip((d - 14) / 20, 0, 1)      # where the two disagree, trust the nearer frame instead of ghosting
            w = (u * (1 - m) + (1. if u > .5 else 0.) * m)[..., None]; im = np.clip(wa * (1 - w) + wb * w + .5, 0, 255).astype(np.uint8)
        P.stdin.write(im.tobytes())
    P.stdin.close(); P.wait()

def audio():
    sys.argv = ['x']; txt = open(f'{D}/sync_voiceover.py').read(); ns = {}; exec(txt[txt.index('CUTS = '):txt.index('ff = ')], ns); cuts = [(0,) + c for c in ns['CUTS']]
    i = next(k for k, c in enumerate(cuts) if c[1] == 53.30); cuts[i:i] = [(1, .15, 2.06, 52.6), (1, 2.68, 4.31, 54.6)]
    ff = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error']
    rd = lambda p: np.frombuffer(subprocess.run(ff + ['-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    X = [rd(f'{D}/audio/voiceover_original.mp3'), rd(f'{D}/audio/voiceover_line_bijli.mp3')]
    loud = lambda s: np.sqrt(np.mean(s[np.abs(s) > .01] ** 2)); X[1] = X[1] * loud(X[0]) / loud(X[1])
    o = np.zeros(int(T * SR), np.float32); end = 0.
    for w, a, b, t in cuts:
        x = X[w]; p = min(.04, a); s = x[int((a - p) * SR):int((b + .07) * SR)].copy(); q = int(.015 * SR); m = int(.05 * SR)
        if a > 0: s[:q] *= np.linspace(0, 1, q)
        s[-m:] *= np.linspace(1, 0, m)
        s = np.frombuffer(subprocess.run(ff + ['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={V}', '-f', 'f32le', '-'], input=s.tobytes(), capture_output=True, check=True).stdout, np.float32)
        want = to_new(t); st = max(want, end + .09) if end else 0; k = int(st * SR); assert k + len(s) <= len(o), (a, st); o[k:k + len(s)] += s; end = st + len(s) / SR
        print(f'{w} {a:6.2f} wanted {want:6.2f} placed {st:6.2f} ends {end:6.2f}  late {st - want:.2f}')
    raw = ['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-']; L = 'loudnorm=I=-14:TP=-1.5:LRA=11'
    r = subprocess.run(['ffmpeg', '-hide_banner'] + raw + ['-af', L + ':print_format=json', '-f', 'null', '-'], input=o.tobytes(), capture_output=True).stderr.decode(); q = json.loads(r[r.rindex('{'):])
    L += f":measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true"
    subprocess.run(ff + raw + ['-af', L + ',aresample=48000', '-ac', '2', '-c:a', 'aac', '-b:a', '192k', '-t', str(T), f'{D}/audio/voiceover_50s.m4a'], input=o.tobytes(), check=True)

if __name__ == '__main__':
    print('last speed', round(last, 3), 'range', sp.min().round(2), sp.max().round(2))
    audio() if sys.argv[1] == 'audio' else frames(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
