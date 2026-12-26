"""Extra colour for the exported film, shot by shot (timings come from film.json).
usage: colour_grade.py IN.mp4 OUT.mp4 [crf] [maxrate_k]     sound is copied untouched"""
import json, os, subprocess, sys
LOOK = {"vivid": (1.06, 1.16, .98, .70), "people": (1.03, 1.07, 1.0, .45), "soft": (1.02, 1.03, 1.0, .20)}      # contrast, saturation, gamma, vibrance
SHOT = {"01w": "vivid", "01r": "vivid", "06": "vivid", "08a": "people", "09a": "vivid", "09b": "people", "09c": "soft", "09d": "vivid", "10": "vivid", "11a": "vivid", "12": "vivid", "14": "vivid", "n1": "vivid", "n2": "soft", "n3": "people", "n4": "vivid", "n5": "vivid", "04g": "soft", "04": "soft"}      # everything else: people
src, dst = sys.argv[1:3]; crf = sys.argv[3] if len(sys.argv) > 3 else "20"; mr = sys.argv[4] if len(sys.argv) > 4 else "9000"
F = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get("FILM_JSON", "src/film.json")))); fps = F["fps"]; spans = {k: [] for k in LOOK}; t0 = 0
for s in F["film"]["scenes"]:
    d = round(s["seconds"]*fps); t = 0; marks = []
    for q in s["shots"]: marks.append((t-q["fade"], q["id"])); t += q["frames"]-q["fade"]
    for i, (a, i_) in enumerate(marks): b = marks[i+1][0] if i+1 < len(marks) else d; spans[SHOT.get(i_, "people")].append((t0+a, t0+b-1))
    t0 += d
fl = []
for k, (c, s, g, v) in LOOK.items():
    en = "+".join(f"between(n,{a},{b})" for a, b in spans[k]); fl += [f"eq=contrast={c}:saturation={s}:gamma={g}:enable='{en}'", f"vibrance=intensity={v}:enable='{en}'"]
print("frames", t0, {k: sum(b-a+1 for a, b in v) for k, v in spans.items()})
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", ",".join(fl)+",format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-maxrate", mr+"k", "-bufsize", str(2*int(mr))+"k", "-c:a", "copy", "-movflags", "+faststart", dst], check=True)
