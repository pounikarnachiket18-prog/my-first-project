"""Copy captions, the cut list and merged card anchors (in edit frames) into src/data for Remotion."""
import glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
caps = json.load(open(os.path.join(ROOT, "production", "captions.json")))
json.dump(caps, open(os.path.join(ROOT, "src", "data", "captions.json"), "w"))
edl = json.load(open(os.path.join(ROOT, "production", "edl.json")))
json.dump(edl, open(os.path.join(ROOT, "src", "data", "edl.json"), "w"), indent=1)
out_of = {}
o = 0
for seg in edl["segments"]:
    for f in range(seg["from"], seg["to"] + 1):
        out_of[f] = o
        o += 1
anchors = {}
for p in sorted(glob.glob(os.path.join(ROOT, "production", "anchors", "S*.json"))):
    for card, frames in json.load(open(p)).items():
        for f, v in frames.items():           # source frame -> frame in the edit
            if int(f) in out_of:
                anchors.setdefault(card, {})[str(out_of[int(f)])] = v
json.dump(anchors, open(os.path.join(ROOT, "src", "data", "anchors.json"), "w"))
print(len(caps), "caption groups;", {k: len(v) for k, v in anchors.items()})
