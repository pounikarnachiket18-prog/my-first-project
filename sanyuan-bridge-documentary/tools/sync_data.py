"""Copy captions and merged card anchors into src/data for the Remotion assembly."""
import glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
caps = json.load(open(os.path.join(ROOT, "production", "captions.json")))
json.dump(caps, open(os.path.join(ROOT, "src", "data", "captions.json"), "w"))
anchors = {}
for p in sorted(glob.glob(os.path.join(ROOT, "production", "anchors", "S*.json"))):
    for card, frames in json.load(open(p)).items():
        anchors.setdefault(card, {}).update(frames)
json.dump(anchors, open(os.path.join(ROOT, "src", "data", "anchors.json"), "w"))
print(len(caps), "caption groups;", {k: len(v) for k, v in anchors.items()})
