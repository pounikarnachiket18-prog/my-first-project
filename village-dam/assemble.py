"""usage: assemble.py framedir out.mp4 [--step N] [--h 1920]   Joins the shots with short dissolves, loops the ending into the opening, adds a silent audio track."""
import sys, os, json, subprocess, argparse, numpy as np, cv2
ap = argparse.ArgumentParser(); ap.add_argument('dir'); ap.add_argument('out'); ap.add_argument('--step', type=int, default=1); ap.add_argument('--h', type=int, default=1920); ap.add_argument('--crf', default='15'); ap.add_argument('--range'); ap.add_argument('--signs'); a = ap.parse_args()
OF, N = 24, 1560
SH = [('A', 0, 288), ('B', 288, 346), ('C', 346, 379), ('D', 379, 647), ('E', 647, 816), ('F', 816, 965), ('G', 965, 1026), ('H', 1026, 1085), ('J', 1085, 1121), ('W', 1121, 1181), ('I', 1181, 1560)]
HALF, LOOP = 6, 24          # half-length of a dissolve, length of the closing dissolve into the opening (frames)
W, H = a.h * 9 // 16, a.h; miss = []
def fr(s, f):
    f = round(f / a.step) * a.step; p = f'{a.dir}/{s}_{f:04d}.png'
    for d in ((0,) if a.step == 1 else (0, a.step, -a.step, 2 * a.step, -2 * a.step)):
        q = f'{a.dir}/{s}_{f + d:04d}.png'
        if os.path.exists(q): im = cv2.imread(q); break
    else:
        miss.append(p); return np.zeros((H, W, 3), np.float32)
    if im.shape[0] != H: im = np.clip(cv2.resize(im.astype(np.float32), (W, H), interpolation=cv2.INTER_LANCZOS4), 0, 255)
    im = im.astype(np.float32)
    if s == 'I' and a.signs and os.path.exists(f'{a.signs}/I_{f:04d}.png'):      # lay the rendered logo signs into the frame
        j = json.load(open(f'{a.signs}/I_{f:04d}.json')); x0, y0, x1, y1 = j['box']; g = cv2.imread(f'{a.signs}/I_{f:04d}.png').astype(np.float32); assert g.shape[:2] == (y1 - y0, x1 - x0) and H == 1920
        m = np.zeros((H, W), np.uint8)
        for q in j['hulls']:
            q = np.float32(q); k = max(2, int(.03 * np.ptp(q[:, 0]))); n = np.zeros_like(m); cv2.fillConvexPoly(n, np.int32(np.round(cv2.convexHull(q))), 255); m |= cv2.dilate(n, np.ones((2 * k + 1, 2 * k + 1), np.uint8))
        m = cv2.GaussianBlur(m, (0, 0), 1.2)[y0:y1, x0:x1, None] / 255.
        im[y0:y1, x0:x1] = m * g + (1 - m) * im[y0:y1, x0:x1]
    if s == 'I' and f > 1350: g = 1 - .20 * min((f - 1350) / 90, 1); im = 255 * (im / 255) ** g      # lift the dusk scenes for phone screens
    if a.step == 1: b = cv2.GaussianBlur(im, (0, 0), 1.3); im = np.clip(im + .38 * (im - b), 0, 255)
    return im
sm = lambda u: u * u * (3 - 2 * u)
fps = OF // a.step if a.step > 1 else OF; r0, r1 = (int(x) for x in a.range.split(':')) if a.range else (0, N)
dur = (r1 - r0) / OF
P = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-f', 'lavfi', '-t', str(dur), '-i', 'anullsrc=r=48000:cl=stereo', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', a.crf, '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-r', '24', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
for f in range(r0, r1, a.step):
    i = next(k for k, s in enumerate(SH) if s[1] <= f < s[2]); s, f0, f1 = SH[i]; im = fr(s, f)
    if i and f < f0 + HALF: u = sm((f - f0 + HALF + .5) / (2 * HALF)); im = u * im + (1 - u) * fr(SH[i - 1][0], f)
    elif i < len(SH) - 1 and f >= f1 - HALF: u = sm((f - f1 + HALF + .5) / (2 * HALF)); im = (1 - u) * im + u * fr(SH[i + 1][0], f)
    if f >= N - LOOP: u = sm((f - N + LOOP + .5) / LOOP); im = (1 - u) * im + u * fr('A', f - N)
    P.stdin.write(np.clip(im + .5, 0, 255).astype(np.uint8).tobytes())
P.stdin.close(); P.wait(); print('done', a.out, 'missing', sorted(set(miss))[:20], len(set(miss)))
