"""Cuts the stories-channel version from finished frames: every segment of remotion/src/story.json -> remotion/public/story/ID.mp4 at the new pace (frames are picked, never blended). story_shots.py [ID ...]; DRAFT=1 holds the nearest finished frame where some are missing"""
import sys, os, json, subprocess, shutil
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); J = json.load(open(R+"/remotion/src/story.json")); O = R+"/remotion/public/story"; os.makedirs(O, exist_ok=True)
for s in J["segs"]:
    k = s["id"]
    if sys.argv[1:] and k not in sys.argv[1:]: continue
    d = f"{R}/frames/{k}"; ok = sorted(int(q[:4]) for q in os.listdir(d) if q.endswith(".jpg")) if os.path.isdir(d) else []; pick = [max(1, round((s["off"]+i/30*s["rate"])*30)+1) for i in range(s["frames"])]; have = ok[-1] if ok else 0
    if not ok or ((ok != list(range(1, have+1)) or have < max(pick)-6) and not os.environ.get("DRAFT")): print("not rendered yet:", k, len(ok), "of", max(pick)); continue
    t = f"{R}/tmp/pick_{k}"; shutil.rmtree(t, ignore_errors=True); os.makedirs(t)
    for i, p in enumerate(pick): os.symlink(os.path.abspath(f"{d}/{min(ok, key=lambda q: abs(q-p)):04d}.jpg"), f"{t}/{i+1:04d}.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", t+"/%04d.jpg", "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:.35,setsar=1", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-g", "15", f"{O}/{k}.mp4"], check=True); shutil.rmtree(t); print(k, s["frames"], "held at the end:", sum(p > have for p in pick))
