"""speed.py film.mp4 out.mp4 seconds [fps]   plays the film faster; every new frame is the average of the old frames it covers (natural motion blur, no judder), or the main one where they differ a lot"""
import sys, subprocess, cv2, numpy as np
a, out, T = sys.argv[1], sys.argv[2], float(sys.argv[3]); fps = int(sys.argv[4]) if len(sys.argv) > 4 else 30; W, H, N = 1080, 1920, 1920; M = round(T * fps); r = N / M; z = W * H * 3 // 2
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', a, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-b:v', '10M', '-maxrate', '15M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
B = {}; n = 0; first = None
for m in range(M):
    s, e = m * r, (m + 1) * r; i0 = int(s + 1e-6); i1 = int(np.ceil(e - 1e-6))
    while n < i1: B[n] = np.frombuffer(rd.stdout.read(z), np.uint8).reshape(-1, W); n += 1
    ws = [(min(e, i + 1) - max(s, i)) / r for i in range(i0, i1)]; best = B[i0 + int(np.argmax(ws))]; Y = lambda q: q[:H:4, ::4].astype(np.int16)
    if max(np.abs(Y(B[i]) - Y(best)).mean() for i in range(i0, i1)) > 7: I = best      # page turns, lightning: one clean frame, no double image
    else:
        I = B[i0].astype(np.float32) * ws[0]
        for i, w in zip(range(i0 + 1, i1), ws[1:]): I = cv2.scaleAdd(B[i].astype(np.float32), w, I)
        I = np.rint(I).astype(np.uint8)
    for i in [i for i in B if i < i1 - 1]: del B[i]
    wr.stdin.write(I.tobytes())
wr.stdin.close(); assert wr.wait() == 0 and n == N; print('frames', M, 'from', n)
