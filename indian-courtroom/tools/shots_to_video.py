"""Packs finished frames into full-size clips for Remotion. shots_to_video.py [SHOT ...] -> remotion/public/shots/"""
import sys, os, json, subprocess
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); F = json.load(open(R+"/remotion/src/film.json")); N = {s["id"]: s["frames"] for s in F["shots"]}; N["fam"] = N["S07"]; O = R+"/remotion/public/shots"; os.makedirs(O, exist_ok=True); miss = []
def go(src, dst, n, vf, extra=()): subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", f"{R}/frames/{src}/%04d.jpg", "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-g", "15", *extra, f"{O}/{dst}.mp4"], check=True)
for k in sys.argv[1:] or [*N, "bubw"]:
    if k == "bubw": go("fw08", "bubw", 117, "split[a][b];[b]trim=end_frame=47,reverse,setpts=PTS-STARTPTS[c];[a]trim=end_frame=47[d];[d][c]concat=n=2:v=1,loop=2:94,setpts=N/30/TB,scale=960:-2:flags=lanczos"); continue
    have = len([q for q in os.listdir(f"{R}/frames/{k}") if q.endswith(".jpg")]) if os.path.isdir(f"{R}/frames/{k}") else 0
    if have < N[k]: miss.append(f"{k} {have}/{N[k]}"); continue
    go(k, k, N[k], "scale=1080:1920:flags=lanczos,unsharp=5:5:.35,setsar=1" if k != "fam" else "scale=1140:-2:flags=lanczos")
print("missing:", miss or "none")
