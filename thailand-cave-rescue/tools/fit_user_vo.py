"""Fit the user's own narration (e.g. an ElevenLabs take) onto the fixed picture timeline.

The picture is locked: each VO line keeps its start time from production/vo_timeline.json
(each shot starts on its line). A line that is longer than its slot is sped up slightly
(atempo, at most MAX_TEMPO); anything still too long is reported.

Input, either:
  --take take.wav|mp3     one continuous take of the whole script, in order
                          (split automatically at pauses, matched to the expected line lengths)
  --dir folder            one file per line, named by line id (N00.wav, N01.mp3, ...)
Options:
  --skip-english          the take does not contain the two English lines (N23a, N23b);
                          the temporary voices are kept for those
Then:  python tools/audio/mix.py production/vo_timeline_user.json audio/vo_user
       python tools/edit_data.py production/vo_timeline_user.json
"""
import argparse, json, os, subprocess, sys, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
MAX_TEMPO = 1.12
GAP = 0.12            # minimum breathing room before the next line starts


def load(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def save(p, x):
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def trim(x, thr=0.01):
    idx = np.where(np.abs(x) > thr * max(1e-6, np.max(np.abs(x))))[0]
    return x[max(0, idx[0] - int(0.03 * SR)): idx[-1] + int(0.08 * SR)] if len(idx) else x


def tempo(x, r):
    if abs(r - 1) < 0.005: return x
    tmp = os.path.join(ROOT, "audio", "_t.wav"); save(tmp, x)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", tmp, "-af", f"atempo={r:.4f}", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    os.remove(tmp)
    return np.frombuffer(raw, np.float32).copy()


def split_take(x, expected):
    """Split one take into len(expected) pieces at pauses, matching expected relative lengths (DP)."""
    hop = int(0.01 * SR)
    fr = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, "same")[::hop])
    thr = max(np.percentile(fr, 30) * 2.0, np.max(fr) * 0.02)
    silent = fr < thr
    gaps = []  # (center_s, length_s)
    i = 0
    while i < len(silent):
        if silent[i]:
            j = i
            while j < len(silent) and silent[j]: j += 1
            if (j - i) * 0.01 >= 0.15 and i > 0 and j < len(silent): gaps.append(((i + j) / 2 * 0.01, (j - i) * 0.01))
            i = j
        else:
            i += 1
    total = len(x) / SR
    cuts = [0.0] + [g[0] for g in gaps] + [total]
    glen = [1.0] + [g[1] for g in gaps] + [1.0]
    n, G = len(expected), len(cuts)
    if G - 1 < n: raise SystemExit(f"only {G-1} pause-separated pieces found for {n} lines")
    exp = np.array(expected) * (total / sum(expected))
    INF = 1e18
    cost = np.full((n + 1, G), INF); back = np.zeros((n + 1, G), int)
    cost[0][0] = 0
    for k in range(1, n + 1):
        for j in range(k, G - (n - k)):
            best, arg = INF, -1
            for i in range(k - 1, j):
                if cost[k - 1][i] >= INF: continue
                d = cuts[j] - cuts[i]
                c = cost[k - 1][i] + np.log(max(d, 0.05) / exp[k - 1]) ** 2 - (1.2 * min(glen[j], 1.0) if j < G - 1 else 0)
                if c < best: best, arg = c, i
            cost[k][j], back[k][j] = best, arg
    js = [G - 1]
    for k in range(n, 0, -1): js.append(back[k][js[-1]])
    js = js[::-1]
    return [trim(x[int(cuts[a] * SR): int(cuts[b] * SR)]) for a, b in zip(js, js[1:])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--take"); ap.add_argument("--dir"); ap.add_argument("--skip-english", action="store_true")
    a = ap.parse_args()
    tl = json.load(open(os.path.join(ROOT, "production", "vo_timeline.json")))
    lines = tl["lines"]
    eng = {"N23a", "N23b"}
    use = [l for l in lines if not (a.skip_english and l["id"] in eng)]
    if a.take:
        pieces = split_take(load(a.take), [l["dur"] for l in use])
        got = {l["id"]: p for l, p in zip(use, pieces)}
    elif a.dir:
        got = {}
        for l in use:
            fs = [f for f in os.listdir(a.dir) if os.path.splitext(f)[0] == l["id"]]
            if not fs: raise SystemExit("missing " + l["id"])
            got[l["id"]] = trim(load(os.path.join(a.dir, fs[0])))
    else:
        raise SystemExit(__doc__)
    for l in lines:
        if l["id"] not in got: got[l["id"]] = trim(load(os.path.join(ROOT, "audio", "vo_temp", l["id"] + ".wav")))
    out = os.path.join(ROOT, "audio", "vo_user"); os.makedirs(out, exist_ok=True)
    new, report = [], []
    for i, l in enumerate(lines):
        x = got[l["id"]]
        slot = (lines[i + 1]["start"] if i + 1 < len(lines) else tl["total"] - 2.0) - l["start"] - GAP
        d = len(x) / SR; r = 1.0
        if d > slot: r = min(MAX_TEMPO, d / slot); x = tempo(x, r)
        d2 = len(x) / SR
        flag = "  OVER by %.2fs" % (d2 - slot) if d2 > slot + 0.01 else ""
        save(os.path.join(out, l["id"] + ".wav"), x)
        new.append({**l, "dur": round(d2, 2)})
        report.append(f"{l['id']:5s} start {l['start']:7.2f}  take {d:5.2f}s  slot {slot:5.2f}s  tempo {r:.3f}{flag}  | {l['text'][:40]}")
    json.dump({**tl, "lines": new}, open(os.path.join(ROOT, "production", "vo_timeline_user.json"), "w"), ensure_ascii=False, indent=1)
    open(os.path.join(out, "report.txt"), "w").write("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
