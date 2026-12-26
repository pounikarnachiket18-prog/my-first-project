"""Plays the finished film faster so it lasts exactly 50 s at 30 fps, with motion-compensated in-betweens (same method as village-dam/speed50.py).
usage: speedup.py film.mp4 part.mp4 k0 k1      renders output frames k0..k1; run four parts in parallel and concatenate"""
import sys, subprocess, numpy as np, rain as R, retime, title
T, FPS = 50., 30
NF = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', sys.argv[1]], capture_output=True, text=True, check=True).stdout.strip(' ,\n'))

def frames(src, out, k0, k1):
    import cv2; cv2.setNumThreads(1); W, H = 1080, 1920; N = NF
    pos = [float(retime.maps(T)[0](k / FPS)) * 24 for k in range(k0, k1)]; f0 = int(pos[0])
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
    for n, x in enumerate(pos):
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
        P.stdin.write(np.clip(title.title(R.rain(im.astype(np.float32), (k0 + n) / FPS, R.amount(x)), (k0 + n) / FPS) + .5, 0, 255).astype(np.uint8).tobytes())
    P.stdin.close(); P.wait()

if __name__ == '__main__': frames(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
