"""The edit's time map (production/edl.json): segments of plate source frames, each retimed by
its 'warp' knots [source s, edit s] (piecewise linear) to fit the voiceover.

  ORDER: list of (edit frame -> float source frame), N edit frames in all
  src_to_edit(f): source frame -> edit frame (float) or None if not in the cut
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDL = json.load(open(os.path.join(ROOT, "production", "edl.json")))
SEGS = []
_o = 0
for s in EDL["segments"]:
    w = s.get("warp") or [[0, 0], [(s["to"] - s["from"] + 1) / 30, (s["to"] - s["from"] + 1) / 30]]
    n = round(w[-1][1] * 30)
    SEGS.append(dict(s, warp=w, out=_o, n=n))
    _o += n
N = _o


def _interp(x, xs, ys):
    for i in range(1, len(xs)):
        if x <= xs[i] or i == len(xs) - 1:
            u = (x - xs[i - 1]) / (xs[i] - xs[i - 1])
            return ys[i - 1] + (ys[i] - ys[i - 1]) * u
    return ys[-1]


def edit_to_src(e):
    for s in SEGS:
        if s["out"] <= e < s["out"] + s["n"]:
            t = (e - s["out"]) / 30.0
            src = _interp(t, [k[1] for k in s["warp"]], [k[0] for k in s["warp"]])
            return min(s["to"], max(s["from"], s["from"] + src * 30.0))
    s = SEGS[-1]
    return float(s["to"])


def src_to_edit(f):
    for s in SEGS:
        if s["from"] <= f <= s["to"]:
            t = (f - s["from"]) / 30.0
            return s["out"] + 30.0 * _interp(t, [k[0] for k in s["warp"]], [k[1] for k in s["warp"]])
    return None


ORDER = [edit_to_src(e) for e in range(N)]
