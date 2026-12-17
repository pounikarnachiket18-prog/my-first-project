"""QC: for each shot, reference (9:16) and our render (16:9) side by side at start / middle / end of the shot."""
import os, subprocess, sys
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUTS = [0, 117, 186, 247, 393, 504, 611, 690, 770, 852, 939, 1023, 1068, 1145, 1209, 1260, 1317, 1422, 1539, 1642, 1761,
        1860, 1956, 2056, 2109, 2172, 2205, 2256, 2362, 2427, 2583, 2736, 2852, 2991, 3148, 3210, 3270, 3315, 3372, 3468,
        3576, 3735, 3817, 3918, 4017]
out = os.path.join(ROOT, "output", "qc"); os.makedirs(out, exist_ok=True)
tmp = os.path.join(out, "_ref"); os.makedirs(tmp, exist_ok=True)
shots = [int(a) for a in sys.argv[1:]] or range(1, 45)
for n in shots:
    f0, f1 = CUTS[n - 1], CUTS[n] - 1
    row = Image.new("RGB", (3 * (152 + 480) + 20, 290), (20, 20, 20))
    d = ImageDraw.Draw(row)
    for k, f in enumerate((f0 + 3, (f0 + f1) // 2, f1 - 3)):
        rf = os.path.join(tmp, f"{f:04d}.jpg")
        if not os.path.exists(rf):
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{f / 30:.3f}", "-i",
                            os.path.join(ROOT, "reference", "reference.mp4"), "-frames:v", "1", "-q:v", "3", rf])
        x = k * (152 + 480 + 10)
        if os.path.exists(rf):
            row.paste(Image.open(rf).resize((152, 270)), (x, 20))
        mf = os.path.join(ROOT, "renders", f"S{n:02d}", f"{f:04d}.png")
        if os.path.exists(mf) and os.path.getsize(mf):
            row.paste(Image.open(mf).convert("RGB").resize((480, 270)), (x + 152, 20))
        d.text((x + 4, 3), f"S{n:02d}  frame {f}", fill=(255, 220, 0))
    row.save(os.path.join(out, f"S{n:02d}.jpg"), quality=82)
print("ok")
