"""Time-warp the 60fps interpolated source so burned-in captions follow the new VO.
Output: 30fps 720x1280 lossless-ish H.264, length = timeline video_out_end."""
import json, subprocess, sys, numpy as np
S = sys.argv[1]
tl = json.load(open(f"{S}/src/timeline.json"))
W, H, FPS, SRC_FPS = 720, 1280, 30, 60
end = tl["video_out_end"]
n_out = int(round(end * FPS))

def src_time(t):
    for b in tl["blocks"]:
        if b["out"] <= t < b["out"] + b["L"] or b is tl["blocks"][-1]:
            return min(b["v0"] + (t - b["out"]) * b["speed"], b["v1"])

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{S}/src/src60.mp4", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12",
                        "-preset", "medium", "-pix_fmt", "yuv420p", f"{S}/src/warped.mp4"],
                       stdin=subprocess.PIPE)
fs = W * H * 3
CH_START=[0,397,761,1212]; CH_LEN=[791,725,899,567]; CH_OFF=[0,791,1516,2415]
cur_idx, cur = -1, None
for i in range(n_out):
    st = src_time(i / FPS)
    k = max(j for j in range(4) if CH_START[j] <= st * 30 + 1e-6)
    want = CH_OFF[k] + min(int(round((st - CH_START[k] / 30) * SRC_FPS)), CH_LEN[k] - 1)
    while cur_idx < want:
        buf = dec.stdout.read(fs)
        if len(buf) < fs:
            break
        cur, cur_idx = buf, cur_idx + 1
    enc.stdin.write(cur)
enc.stdin.close(); enc.wait(); dec.kill()
print("frames", n_out, "last src idx", cur_idx)
