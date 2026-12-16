"""Copy captions, the cut list and merged card anchors (in edit frames) into src/data for Remotion."""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from warp import ORDER, ROOT  # noqa: E402

caps = json.load(open(os.path.join(ROOT, "production", "captions.json")))
json.dump(caps, open(os.path.join(ROOT, "src", "data", "captions.json"), "w"))
edl = json.load(open(os.path.join(ROOT, "production", "edl.json")))
json.dump(edl, open(os.path.join(ROOT, "src", "data", "edl.json"), "w"), indent=1, ensure_ascii=False)
src = {}
for p in sorted(glob.glob(os.path.join(ROOT, "production", "anchors", "S*.json"))):
    for card, frames in json.load(open(p)).items():
        for f, v in frames.items():
            src.setdefault(card, {})[int(f)] = v
anchors = {}
for e, x in enumerate(ORDER):               # every edit frame takes the anchor of its nearest source frame
    f = round(x)
    for card, fr in src.items():
        for d in (0, -1, 1, -2, 2):
            if f + d in fr:
                anchors.setdefault(card, {})[str(e)] = fr[f + d]
                break
json.dump(anchors, open(os.path.join(ROOT, "src", "data", "anchors.json"), "w"))
print(len(caps), "caption groups;", {k: len(v) for k, v in anchors.items()})
