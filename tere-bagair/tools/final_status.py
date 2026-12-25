"""final_status.py: how many final frames exist, which shots are complete, and the pace of the last hour"""
import json, math, os, time
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); D = f"{R}/tmp/frames/720_15"; c = lambda s: math.ceil(s*15-1e-6); f = json.load(open(f"{R}/remotion/src/film.json")); done = tot = 0; full = []; bad = []; now = time.time(); ts = []
for s in f["shots"]:
    a, b = s["src"], s["src"]+s["b"]-s["a"]; w = [f"{D}/{s['id']}_{n:04d}.jpg" for n in range(max(0, c(a)-4), c(b)+4)]; h = [p for p in w if os.path.exists(p)]; tot += len(w); done += len(h); ts += [os.path.getmtime(p) for p in h]
    for p in h:
        with open(p, "rb") as q: q.seek(0, 2); n = q.tell(); q.seek(max(0, n-2)); ok = n > 5000 and q.read() == b"\xff\xd9"
        if not ok and now-os.path.getmtime(p) > 60: bad.append(os.path.basename(p))
    if len(h) == len(w): full.append(s["id"])
k = sum(t > now-3600 for t in ts); print(f"{done}/{tot} frames, last hour {k}, about {(tot-done)/max(k, 1):.1f} h left; {len(full)}/{len(f['shots'])} shots complete; cut-off files: {bad}"); print(" ".join(full))
