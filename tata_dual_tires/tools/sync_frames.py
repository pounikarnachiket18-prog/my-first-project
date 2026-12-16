"""Link Blender frames into the Remotion public dir and write the frame manifest.

usage: python3 tools/sync_frames.py [--preview DIR ...]
  Real renders (tata_dual_tires/renders/{shot}/fNNNN.jpg) always win. --preview dirs (each holding
  {shot}/fNNNN.jpg test stills) fill shots/frames that have not been rendered yet, for layout checks.
"""
import json, os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO = os.path.join(os.path.dirname(ROOT), "video")
DST = os.path.join(VIDEO, "public", "tata", "renders")
sources = [os.path.join(ROOT, "renders")]
if "--preview" in sys.argv:
    sources += sys.argv[sys.argv.index("--preview") + 1:]

manifest = {}
for shot in "ABCDEFG":
    d = os.path.join(DST, shot)
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.unlink(os.path.join(d, f))
    have = {}
    for src in sources:
        sd = os.path.join(src, shot)
        if not os.path.isdir(sd):
            continue
        for f in sorted(os.listdir(sd)):
            if f.startswith("f") and f.endswith(".jpg") and f not in have and os.path.getsize(os.path.join(sd, f)) > 0:
                have[f] = os.path.join(sd, f)
        if have and src == sources[0]:
            break  # real renders exist for this shot: don't mix in stills
    for f, p in have.items():
        try:  # hardlink (Remotion won't serve symlinks out of public/)
            os.link(p, os.path.join(d, f))
        except OSError:
            shutil.copy2(p, os.path.join(d, f))
    manifest[shot] = sorted(int(f[1:5]) for f in have)
with open(os.path.join(VIDEO, "src", "tata", "frames.json"), "w") as fh:
    json.dump(manifest, fh)
print({k: len(v) for k, v in manifest.items()})
