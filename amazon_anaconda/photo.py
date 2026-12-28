"""The last four seconds: the photograph the user supplied, after the cut to black. usage: photo.py <photo> <outdir> [seconds]"""
import sys, subprocess, numpy as np, cv2
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
src, out = sys.argv[1:3]; D = float(sys.argv[3]) if len(sys.argv) > 3 else 4.; W, H, N = 1080, 1920, round(D * 30); im = cv2.imread(src)[14:].astype(np.float32); h, w = im.shape[:2]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", f"{out}/e.mp4"], stdin=subprocess.PIPE)
yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; vg = (1 - .30 * np.clip(xx ** 2 * .6 + yy ** 2 * .6 - .4, 0, 1))[..., None]
for k in range(N):
    u = k / (N - 1); e = 1 - (1 - u) ** 2.6; z = np.exp(np.log(2.4) * e); vh = h / z; vw = vh * W / H; g = (z - 1) / 1.4 * 2.4 / z      # g: how far the view has moved to the snake
    cx = 392 * (1 - g) + 386 * g; cy = h / 2 * (1 - g) + 863 * g; cx = np.clip(cx, vw / 2, w - vw / 2); cy = np.clip(cy, vh / 2, h - vh / 2); s = H / vh
    f = cv2.warpAffine(im, np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    fl = np.exp(-k / 3.2); f = f * vg * (1 + 1.1 * fl) + 150 * fl; f = f + np.random.default_rng(k).normal(0, 3.2, (H, W, 1)); p.stdin.write(f.clip(0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
SR = 48000; n = int(D * SR); t = np.arange(n) / SR; r = np.random.default_rng(3); f = lambda x, a, b: sosfilt(butter(2, [a, b], 'bp', fs=SR, output='sos'), x)
click = sum(g * f(r.normal(size=n) * np.exp(-np.clip(t - d, 0, None) * q) * (t >= d), a, b) for d, q, g, a, b in ((0, 260, 1.3, 900, 9000), (.062, 170, 1.0, 500, 6000), (.085, 60, .25, 2500, 9000)))
low = np.sin(2 * np.pi * (46 * t - 9 * (1 - np.exp(-t * 3)))) * np.exp(-t * 1.5) * .42 * np.minimum(t * 60, 1)
bed = sum(np.sin(2 * np.pi * q * t + i) for i, q in enumerate((55, 55.3, 82.4, 110.2, 116.5))) * .035 * np.minimum(t / 1.2, 1); x = click * .55 + low + bed; x *= np.interp(t, [0, D - .55, D - .05, D], [1, 1, 0, 0])
d = (.011 * SR); y = np.stack([x, np.roll(x, int(d)) * .35 + x * .65], 1); print("peak", np.abs(y).max()); wavfile.write(f"{out}/photo.wav", SR, (y / max(np.abs(y).max() / .8, 1) * 32767).astype(np.int16))
