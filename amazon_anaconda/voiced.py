"""The film re-cut to the voiceover: every line lands on its own scene. Frames are computed at their own moment, so changed speeds stay smooth.
usage: RIFE=<model.onnx> voiced.py picture <framedir> <midir> <out.mp4> <first frame> <last>
       voiced.py sound <stem prefix> <voice.wav 48k mono> <photo.wav> <out.wav>"""
import sys, os, numpy as np
CUT = [  # shot, from, to (seconds of the full film), start in this cut
 ("B7", 11.3, 13.2, 0.), ("B8", 13.2, 15.3, 1.9), ("C9", 15.3, 19.7, 4.0), ("C10", 19.7, 22.0, 8.2), ("C11", 22.0, 24.2, 10.4), ("C12", 24.2, 25.8, 12.6), ("D15", 25.8, 27.5, 14.4), ("D17", 27.5, 29.5, 16.1),
 ("D16", 29.5, 31.7, 18.0), ("D12", 31.7, 33.2, 19.7), ("D14", 34.8, 36.5, 20.8), ("E18", 40.0, 41.8, 22.0), ("E19", 43.3, 44.8, 23.2), ("E20", 44.8, 48.0, 24.0), ("F21", 48.0, 49.7, 25.9), ("F22", 50.4, 52.4, 27.0),
 ("F23", 52.4, 54.0, 28.7), ("F24", 54.4, 55.8, 29.9), ("F25", 56.5, 57.9, 31.0), ("G27", 60.2, 62.0, 31.9), ("G28", 62.0, 64.2, 33.1), ("G29", 64.2, 65.6, 34.6), ("F26", 58.4, 60.2, 35.7), ("G30", 65.6, 67.4, 36.9), ("G31", 67.7, 69.6, 37.9)]
DARK, PHOTO, END_ = 39.1, 39.3, 46.0; TO = [c[3] for c in CUT[1:]] + [DARK]
MUSIC = [(11.3, 15.3, 0., 4.), (15.3, 25.7, 4., 14.4), (25.8, 29.5, 14.4, 18.), (29.5, 33.5, 18., 22.), (42.8, 47.9, 22., 27.1), (50.44, 55.24, 27.1, 31.9), (60.2, 69.86, 31.9, 39.3)]
if sys.argv[1] == "sound":
    import subprocess, tempfile
    from scipy.io import wavfile
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    SR = 48000; N = int(END_ * SR); stem, voice, photo, out = sys.argv[2:6]
    def warp(x, a, b, d):
        """the piece a..b of a stem, fitted to d seconds without changing its pitch"""
        y = x[:, int(a * SR):int(b * SR)].T
        if abs((b - a) / d - 1) > .004:
            f = tempfile.mktemp(".wav"); wavfile.write(f, SR, y); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", f"rubberband=tempo={(b - a) / d:.6f}:pitchq=quality", "-c:a", "pcm_f32le", f + "o.wav"], check=True); y = wavfile.read(f + "o.wav")[1]
        return y
    bed = np.zeros((N, 2), np.float32)
    def lay(y, t, d, fd):
        n = min(int((d + fd) * SR), len(y)); i = int(t * SR); k = int(fd * SR); g = np.ones(n, np.float32); g[:k] *= np.sin(np.linspace(0, np.pi / 2, k)); g[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)); n = min(n, N - i); bed[i:i + n] += (y[:n] * g[:n, None])
    sfx, mus = np.load(stem + "_sfx.npy"), np.load(stem + "_mus.npy")
    for (n, a, b, t), e in zip(CUT, TO): d = e - t; r = (b - a) / d; lay(warp(sfx, a, min(b + .03 * r, 69.6), d + .03), t, d, .03)
    for a, b, t, e in MUSIC: r = (b - a) / (e - t); lay(warp(mus, a, b + .15 * r, e - t + .15), t, e - t, .15)
    p = wavfile.read(photo)[1].astype(np.float32) / 32768; i = int(PHOTO * SR); m = min(len(p), N - i); bed = np.tanh(bed / np.percentile(np.abs(bed), 99.8) * 1.05) * .8; bed[i:i + m] += p[:m]
    v = wavfile.read(voice)[1].astype(np.float32); v = v / 32768 if np.abs(v).max() > 2 else v; v = v[:N]; v = np.pad(v, (0, N - len(v)))
    talk = np.sqrt(gaussian_filter1d(v ** 2, .03 * SR)) > .02; talk = maximum_filter1d(talk.astype(np.float32), int(.34 * SR)); duck = gaussian_filter1d(talk, .07 * SR)
    mix = bed * (.62 * (1 - duck) + .235 * duck)[:, None] + v[:, None]; mix = np.where(np.abs(mix) > .8, np.sign(mix) * (.8 + .15 * np.tanh((np.abs(mix) - .8) / .15)), mix); wavfile.write(out, SR, (mix * 32767).astype(np.int16))
    q = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print("voice against bed while speaking, dB:", round(float(q(v[duck > .95]) - q((bed * .235)[duck > .95])), 1), "peak", round(float(np.abs(mix).max()), 3)); sys.exit()
raw, mid, out, k0, k1 = sys.argv[2:7]; k0, k1 = int(k0), int(k1)
_src = open(__file__.replace("voiced.py", "finish.py")).read().split("for n, a, b in EDL:")[0].replace('raw, mid, out = sys.argv[1:4]; only = sys.argv[4].split(",") if len(sys.argv) > 4 else None;', '').replace("os.makedirs(out, exist_ok=True)", "pass"); _src = _src.replace('\n f4 =', '\nf4 ='); exec(_src)
SHOT = []
for n, a, b in EDL:
    f0, f1 = round(a * 30), round(b * 30); have = [f for f in range(f0, f1) if os.path.exists(f"{raw}/{f:05d}.jpg")]; SHOT.append((n, f0, f1, have, lift(have)))
def picture(s, have):
    r = round(s)
    if abs(s - r) < .13:
        for d in (raw, mid):
            if os.path.exists(f"{d}/{r:05d}.jpg"): return cv2.imread(f"{d}/{r:05d}.jpg")
    i = max([h for h in have if h <= s], default=have[0]); j = min([h for h in have if h > s], default=have[-1])
    if i == j: return cv2.imread(f"{raw}/{i:05d}.jpg")
    A, h, w = ten(f"{raw}/{i:05d}.jpg"); B = ten(f"{raw}/{j:05d}.jpg")[0]; r = net.run(None, dict(img0=A, img1=B, timestep=np.array([(s - i) / (j - i)], f4)))[0][0][:, :h, :w]; return (r.clip(0, 1) * 255 + .5).astype(np.uint8).transpose(1, 2, 0)[..., ::-1]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out], stdin=subprocess.PIPE)
for k in range(k0, k1):
    if k >= round(DARK * 30): p.stdin.write(bytes(W * H * 3)); continue
    (n, a, b, _), e0, e1 = next((c, round(c[3] * 30), round(e * 30)) for c, e in zip(CUT, TO) if round(c[3] * 30) <= k < round(e * 30)); s = a * 30 + (k - e0) * (b - a) * 30 / (e1 - e0)
    _, f0, f1, have, gm = next(q for q in SHOT if q[0] == n); p.stdin.write(grade(picture(min(s, f1 - 1), have), k, gm).tobytes())
    if k % 50 == 0: print(k, n, flush=True)
p.stdin.close(); p.wait(); print("done", k1 - k0)
