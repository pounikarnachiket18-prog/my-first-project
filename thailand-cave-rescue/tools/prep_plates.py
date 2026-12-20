"""Turn finished Blender frame sequences (renders/SXX, 960x540 @12fps) into edit plates
(edit/public/shots/SXX.mp4, 1920x1080 @30fps, motion-interpolated, +1 s held tail).

Only shots whose frame count is complete are converted; a plate is rebuilt if any frame is newer.
Usage: python tools/prep_plates.py [S07 S08 ...]
"""
import glob, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "edit", "public", "shots"); os.makedirs(OUT, exist_ok=True)

def expected(sid):
    f = glob.glob(os.path.join(ROOT, "blender", "shots", sid.lower() + "_*.py"))
    if not f: return None
    m = re.search(r"^DUR\s*=\s*([\d.]+)", open(f[0]).read(), re.M)
    return round(float(m.group(1)) * 12) if m else None

ids = sys.argv[1:] or sorted(d for d in os.listdir(os.path.join(ROOT, "renders")) if re.fullmatch(r"S\d\d", d))
for sid in ids:
    src = os.path.join(ROOT, "renders", sid)
    frames = sorted(glob.glob(os.path.join(src, "f_*.jpg")))
    exp = expected(sid)
    if not frames or exp is None: continue
    nums = [int(os.path.basename(p)[2:6]) for p in frames if os.path.getsize(p) > 1000]
    if len(nums) < exp or nums[0] != 1 or nums[-1] != len(nums):
        print(f"{sid}: incomplete {len(nums)}/{exp}"); continue
    dst = os.path.join(OUT, sid + ".mp4")
    if os.path.exists(dst) and os.path.getmtime(dst) > max(os.path.getmtime(p) for p in frames):
        continue
    vf = ("hqdn3d=1.5:1.5:4:4,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
          "scale=1920:1080:flags=lanczos,unsharp=5:5:0.7:3:3:0.0,tpad=stop_mode=clone:stop_duration=1")
    print(f"{sid}: {len(nums)} frames -> plate", flush=True)
    subprocess.run(["nice", "-n", "15", "ffmpeg", "-loglevel", "error", "-y", "-framerate", "12", "-i", os.path.join(src, "f_%04d.jpg"),
                    "-vf", vf, "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", dst + ".tmp.mp4"], check=True)
    os.replace(dst + ".tmp.mp4", dst)
subprocess.run([sys.executable, os.path.join(ROOT, "tools", "edit_data.py")])
