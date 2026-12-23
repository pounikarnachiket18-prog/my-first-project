"""Joins rendered shots with their own stretch of the sound mix. motion_test.py OUT.mp4 S09 S14 ..."""
import sys, json, os, subprocess, tempfile
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); F = json.load(open(R+"/remotion/src/film.json")); S = {s["id"]: s for s in F["shots"]}; fps = F["fps"]; out, ids = sys.argv[1], sys.argv[2:]; inp = []; fl = ""
for i, k in enumerate(ids):
    s = S[k]; have = len(os.listdir(f"{R}/frames/{k}")); assert have == s["frames"], f"{k}: {have} of {s['frames']} frames"
    inp += ["-framerate", str(fps), "-i", f"{R}/frames/{k}/%04d.jpg", "-ss", str(s["start"]/fps), "-t", str(s["frames"]/fps), "-i", R+"/remotion/public/audio/animatic.wav"]; d = s["frames"]/fps
    fl += f"[{2*i}:v]scale=1080:1920:flags=lanczos,unsharp=5:5:.35,format=yuv420p,setsar=1[v{i}];[{2*i+1}:a]afade=t=in:d=0.03,afade=t=out:st={d-.04:.3f}:d=0.04[a{i}];"
fl += "".join(f"[v{i}][a{i}]" for i in range(len(ids)))+f"concat=n={len(ids)}:v=1:a=1[v][a]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", fl, "-map", "[v]", "-map", "[a]", "-r", str(fps), "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
