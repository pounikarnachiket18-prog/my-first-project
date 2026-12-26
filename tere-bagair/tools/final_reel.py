"""final_reel.py out.mp4: every complete final shot in film order, hard cuts, each with its own piece of the song"""
import json, math, os, subprocess, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); D = f"{R}/tmp/frames/720_15"; T = f"{R}/tmp/reel"; os.makedirs(T, exist_ok=True); c = lambda s: math.ceil(s*15-1e-6); L = []; t = 0
for s in json.load(open(f"{R}/remotion/src/film.json"))["shots"]:
    a, n = c(s["src"]), c(s["src"]+s["b"]-s["a"])-c(s["src"])
    if not all(os.path.exists(f"{D}/{s['id']}_{k:04d}.jpg") for k in range(a, a+n)): continue
    o = f"{T}/{s['id']}.mkv"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-framerate", "15", "-start_number", str(a), "-i", f"{D}/{s['id']}_%04d.jpg", "-ss", str(s["a"]), "-t", str(n/15), "-i", f"{R}/remotion/public/song_cut.wav", "-frames:v", str(n), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", o], check=True); L.append(f"file '{os.path.abspath(o)}'"); print(s["id"], f"film {s['a']:.1f}-{s['b']:.1f}s, reel {t:.1f}s"); t += n/15
open(f"{T}/l.txt", "w").write("\n".join(L)); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{T}/l.txt", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sys.argv[1]], check=True)
