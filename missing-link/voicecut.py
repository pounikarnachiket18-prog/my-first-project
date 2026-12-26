"""50 s cut that follows the voice-over: every shot starts on its own line. No title, no captions.
voicecut.py voice                      -> build/voice.wav
voicecut.py plan                       -> build/edl.json (read by sound.py --edl) and a table of speeds
voicecut.py frames SRC out.mp4 k0 k1   -> output frames k0..k1 from the rendered PNG frames
voicecut.py mix sfx.wav video.mp4 out.mp4"""
import os, sys, json, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/blender', D + '/../village-dam/blender']; import mlshots as S
B = D + '/build'; os.makedirs(B, exist_ok=True); T, FPS, SR = 50., 30, 48000; VEND = 58.33
#  pauses in the recording
P = [(2.36, 2.70), (5.42, 5.81), (6.50, 6.81), (9.14, 9.55), (10.78, 11.20), (11.99, 12.27), (14.94, 15.22), (18.52, 18.87), (20.45, 20.77), (21.22, 21.67), (24.10, 24.64), (27.22, 27.54), (29.73, 30.11), (30.86, 31.10), (31.68, 31.96), (33.14, 33.60), (36.73, 37.18), (38.66, 38.99), (40.11, 40.36), (42.29, 42.76), (43.54, 43.91), (46.17, 46.60), (47.29, 47.61), (48.85, 49.18), (49.68, 49.93), (51.55, 51.79), (53.12, 53.48), (55.57, 55.88)]
KEEP = .24; CUT = [((a + b) / 2 - (b - a - KEEP) / 2, (a + b) / 2 + (b - a - KEEP) / 2) for a, b in P if b - a > KEEP + .02]
START = .12; LEN = VEND - sum(b - a for a, b in CUT); V = LEN / (T - .30 - START)
out = lambda t: START + (t - sum(min(max(t - a, 0), b - a) for a, b in CUT)) / V
#  shot, time in the recording at which it starts, part of the shot to favour when it is too long (0 start .. 1 end)
CUES = [('A', 0, 0), ('B', 5.62, .5), ('C', 8.95, .6), ('D', 11.15, .6), ('E', 15.08, .5), ('F', 17.62, .5), ('G', 21.45, .5), ('H', 24.37, .5), ('I', 29.90, .5), ('J', 33.37, .4), ('K', 36.95, .5), ('L', 42.45, .7), ('M', 44.40, .35), ('N', 46.65, .5), ('O', 48.10, .5), ('S', 49.78, .5), ('R', 51.67, .4), ('P', 53.30, .5), ('Q', 55.62, 1.)]
def edl():
    t = [0.] + [out(c[1]) for c in CUES[1:]] + [T]; E = []
    for (k, _, w), a, b in zip(CUES, t, t[1:]):
        F = S.SH[k][0]; v = min(F / (b - a), 2.35 if k == 'C' else 2.0); E.append(dict(shot=k, t0=a, t1=b, speed=v, f0=(F - v * (b - a)) * w * S.OF))
    return E
ff = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error']
def voice():
    x = np.frombuffer(subprocess.run(ff + ['-i', f'{D}/audio/voiceover.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy(); q = int(.012 * SR); o = []; p = 0.
    for a, b in CUT + [(VEND, 0)]:
        s = x[int(p * SR):int(a * SR)].copy(); s[:q] *= np.linspace(0, 1, q); s[-q:] *= np.linspace(1, 0, q); o.append(s); p = b
    y = np.concatenate(o); subprocess.run(ff + ['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={V:.5f},adelay={int(START * 1000)},apad,atrim=0:{T}', '-ar', str(SR), f'{B}/voice.wav'], input=y.tobytes(), check=True); print('tempo', round(V, 3))
def frames(src, dst, k0, k1):
    import cv2, rain as R; cv2.setNumThreads(1); W, H = 1080, 1920; E = edl(); X = .10; cache = {}
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); small = lambda im: cv2.cvtColor(cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    def load(k, f):
        if (k, f) not in cache:
            if len(cache) > 5: cache.pop(next(iter(cache)))
            I = cv2.resize(cv2.imread(f'{src}/{k}_{f + 100:04d}.png'), (W, H), interpolation=cv2.INTER_LANCZOS4); I = cv2.addWeighted(I, 1.35, cv2.GaussianBlur(I, (0, 0), 1.6), -.35, 0).astype(np.float32); g = (I @ np.float32([.0722, .7152, .2126]))[..., None]; cache[k, f] = np.clip(g + (I - g) * 1.10 + .5, 0, 255).astype(np.uint8)
        return cache[k, f]
    def pic(e, t):
        k = e['shot']; x = min(max(e['f0'] + (t - e['t0']) * e['speed'] * S.OF, -4), round(S.SH[k][0] * S.OF) + 3); f = int(np.floor(x)); u = x - f; a = load(k, f)
        if u < .06: return a.astype(np.float32)
        b = load(k, f + 1)
        if u > .94: return b.astype(np.float32)
        sa, sb = small(a), small(b); F, G = (cv2.resize(dis.calc(p, q, None), (W, H)) * 2 for p, q in ((sa, sb), (sb, sa)))
        wa = cv2.remap(a, gx - u * F[..., 0], gy - u * F[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); wb = cv2.remap(b, gx - (1 - u) * G[..., 0], gy - (1 - u) * G[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        d = cv2.GaussianBlur(np.abs(wa - wb).max(2), (0, 0), 2); m = np.clip((d - 14) / 20, 0, 1); w = (u * (1 - m) + float(u > .5) * m)[..., None]; return wa * (1 - w) + wb * w
    p = subprocess.Popen(ff + ['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-threads', '1', '-preset', 'veryfast', '-crf', '13', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE); on = lambda e: float(e['shot'] in S.RAIN)
    for n in range(k0, k1):
        t = n / FPS; i = max(j for j, e in enumerate(E) if e['t0'] <= t + 1e-9); e = E[i]; I = pic(e, t); r = on(e)
        if t - e['t0'] < X: o = E[i - 1]; w = .5 + (t - e['t0']) / (2 * X); I = I * w + pic(o, (t if i else t + T)) * (1 - w); r = r * w + on(o) * (1 - w)
        elif e['t1'] - t < X: o = E[(i + 1) % len(E)]; w = .5 - (e['t1'] - t) / (2 * X); I = I * (1 - w) + pic(o, t if i + 1 < len(E) else t - T) * w; r = r * (1 - w) + on(o) * w
        p.stdin.write(np.clip(R.rain(I, t, r) + .5, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); assert p.wait() == 0
def mix(sfx, vid, dst):
    """sound effects dip under the voice and come up in its pauses"""
    fc = ('[1:a]highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,aformat=channel_layouts=stereo,asplit[v][k];[2:a]volume=-7dB[s];[s][k]sidechaincompress=threshold=0.03:ratio=3.5:attack=25:release=280[d];[v][d]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]')
    subprocess.run(ff + ['-i', vid, '-i', f'{B}/voice.wav', '-i', sfx, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(T), '-movflags', '+faststart', dst], check=True)
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'voice': voice()
    if c == 'plan': json.dump(edl(), open(f'{B}/edl.json', 'w')); [print(e['shot'], round(e['t0'], 2), round(e['t1'] - e['t0'], 2), 'x', round(e['speed'], 2), 'from', round(e['f0'], 1)) for e in edl()]
    if c == 'frames': frames(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
    if c == 'mix': mix(*sys.argv[2:5])
