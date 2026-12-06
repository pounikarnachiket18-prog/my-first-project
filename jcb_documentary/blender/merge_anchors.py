"""Merge anchors_<A-B>.json chunks into one per-frame array for Remotion: merge_anchors.py OUT.json DIR..."""
import sys, json, glob, os
out, dirs = sys.argv[1], sys.argv[2:]
m = {}
for d in dirs:
    for p in sorted(glob.glob(os.path.join(d, 'anchors_*-*.json'))):
        m.update({int(k): v for k, v in json.load(open(p)).items()})
n = max(m) + 1
missing = [i for i in range(n) if i not in m]
arr = [m.get(i) or m[max(k for k in m if k < i)] for i in range(n)]
json.dump(arr, open(out, 'w'), separators=(',', ':'))
print('frames', n, 'missing', len(missing))
