"""The short cut: the film from second 3, played faster, at a true 30 fps. Every output frame is computed at its own moment
between the two rendered frames beside it, so the speed-up stays smooth instead of skipping frames.
usage: RIFE=<model.onnx> short.py <framedir> <middir> <out.mp4> <seconds> <first output frame> <last>"""
import sys
raw, mid, out, secs, k0, k1 = sys.argv[1:7]; k0, k1 = int(k0), int(k1); START, STOP, BLACK = 90, 2100, 2088; N = round(float(secs) * 30); SPEED = (STOP - START) / N
_src = open(__file__.replace("short.py", "finish.py")).read().split("for n, a, b in EDL:")[0].replace('raw, mid, out = sys.argv[1:4]; only = sys.argv[4].split(",") if len(sys.argv) > 4 else None;', '').replace("os.makedirs(out, exist_ok=True)", "pass"); _src = _src.replace('\n f4 =', '\nf4 ='); exec(_src)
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
    s = START + k * SPEED
    if s >= BLACK: p.stdin.write(bytes(W * H * 3)); continue
    n, f0, f1, have, gm = next(q for q in SHOT if q[1] <= s < q[2]); p.stdin.write(grade(picture(s, have), k, gm).tobytes())
    if k % 50 == 0: print(k, n, flush=True)
p.stdin.close(); p.wait(); print("done", k1 - k0, "frames, speed %.3f" % SPEED)
