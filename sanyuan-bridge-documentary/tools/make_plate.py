"""Encode a rendered frame folder into a 720x1280 30 fps plate for Remotion.

  python tools/make_plate.py preview      # renders/frames_preview -> public/plates/plate_preview.mp4
Frames follow the edit's time map (tools/warp.py: cut list + voiceover retiming). An edit frame
that falls between two source frames is a cross-blend of the two, so slowed-down passages stay
smooth. Missing frames (step renders, unfinished shots) hold the previous one; before the first, black.
"""
import os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from warp import ORDER, N, ROOT  # noqa: E402

tag = sys.argv[1]
src = os.path.join(ROOT, "renders", f"frames_{tag}")
out = os.path.join(ROOT, "public", "plates", f"plate_{tag}.mp4")
os.makedirs(os.path.dirname(out), exist_ok=True)
W, H = 720, 1280
_cache = {}


def frame(f):
    """source frame f (int) as float RGB array, or None if not rendered"""
    if f in _cache:
        return _cache[f]
    p = os.path.join(src, f"f{f:04d}.png")
    im = None
    if os.path.exists(p):
        try:
            im = np.asarray(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), dtype=np.float32)
        except OSError:            # a frame being written right now
            im = None
    if len(_cache) > 8:
        _cache.pop(next(iter(_cache)))
    _cache[f] = im
    return im


crf = "12" if tag == "final" else "18"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", "30", "-i", "-", "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "medium",
                        "-crf", crf, "-g", "30", out], stdin=subprocess.PIPE)
last = np.zeros((H, W, 3), np.float32)
have = 0
for x in ORDER:
    a, u = int(np.floor(x)), x - np.floor(x)
    fa = frame(a)
    fb = frame(a + 1) if u > 0.02 else None
    if fa is not None and fb is not None:
        img = fa * (1 - u) + fb * u
    elif fa is not None:
        img = fa
    else:
        img = last
    if fa is not None:
        have += 1
    last = img
    enc.stdin.write(np.clip(img + 0.5, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close()
enc.wait()
print(f"{out}: {have}/{N} edit frames from rendered frames")
