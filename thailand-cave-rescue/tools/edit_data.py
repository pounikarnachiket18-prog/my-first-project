"""Sync production data into the Remotion project (edit/src/data).

shots.json    – shot list (timings, transitions, gfx tags)
captions.json – Hindi caption chunks from the VO timeline
avail.json    – which shots have a prepared 1080p30 plate in edit/public/shots
Usage: python tools/edit_data.py [path/to/vo_timeline.json]
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "edit", "src", "data"); os.makedirs(OUT, exist_ok=True)
shots = json.load(open(os.path.join(ROOT, "production", "shots.json")))
vo = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "production", "vo_timeline.json")))
MAXC = 46
DIALOGUE = {"N23a", "N23b"}            # shown by the SUBS graphic instead

def chunks(text):
    parts = [p.strip() for p in re.split(r"(?<=[।?!,])\s+", text) if p.strip()]
    out, cur = [], ""
    for p in parts:
        if cur and len(cur) + 1 + len(p) > MAXC: out.append(cur); cur = p
        else: cur = (cur + " " + p).strip()
    if cur: out.append(cur)
    return out

caps = []
for ln in vo["lines"]:
    if ln["id"] in DIALOGUE: continue
    cs = chunks(ln["text"]); tot = sum(len(c) for c in cs); t = ln["start"]
    for c in cs:
        d = ln["dur"] * len(c) / tot
        caps.append({"id": ln["id"], "start": round(t, 3), "end": round(t + d, 3), "text": c.rstrip(",")})
        t += d
# hold each caption a little past its end, but never into the next one
for a, b in zip(caps, caps[1:]): a["end"] = round(min(a["end"] + 0.35, b["start"] - 0.05), 3)
caps[-1]["end"] += 0.4

pub = os.path.join(ROOT, "edit", "public", "shots")
avail = sorted(f[:-4] for f in os.listdir(pub) if f.endswith(".mp4")) if os.path.isdir(pub) else []
json.dump(shots, open(os.path.join(OUT, "shots.json"), "w"), ensure_ascii=False, indent=1)
json.dump(caps, open(os.path.join(OUT, "captions.json"), "w"), ensure_ascii=False, indent=1)
json.dump(avail, open(os.path.join(OUT, "avail.json"), "w"))
json.dump([{k: l[k] for k in ("id", "start", "dur", "text")} for l in vo["lines"]], open(os.path.join(OUT, "vo.json"), "w"), ensure_ascii=False)
meta = {"total": vo["total"]}
if os.path.exists(os.path.join(ROOT, "edit", "public", "audio", "mix.wav")): meta["audio"] = "audio/mix.wav"
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"))
print(len(shots), "shots,", len(caps), "captions,", len(avail), "plates; longest caption", max(len(c["text"]) for c in caps))
