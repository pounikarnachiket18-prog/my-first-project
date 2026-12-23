"""Hindi lip-sync: turns each spoken line into mouth-shape weights at film rate.
Pauses in the recording are matched to the punctuation, the sounds of each phrase are laid between them, and loudness scales the opening.
Rerun after replacing the voices. lipsync.py VO_DIR -> assets/build/lips.json"""
import sys, os, json, re, numpy as np, soundfile as sf
from scipy.ndimage import gaussian_filter1d as gf
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); FS = 200; FPS = 30; KEYS = ["A", "a", "E", "I", "O", "U", "M", "F", "S", "T"]
MAT = {"ा": ("A", 1.5), "ि": ("I", .8), "ी": ("I", 1.3), "ु": ("U", .8), "ू": ("U", 1.3), "े": ("E", 1.3), "ै": ("E", 1.4), "ो": ("O", 1.4), "ौ": ("O", 1.4), "ॉ": ("O", 1.4), "ृ": ("I", .8)}
IND = {"अ": ("a", .9), "आ": ("A", 1.5), "इ": ("I", .8), "ई": ("I", 1.3), "उ": ("U", .8), "ऊ": ("U", 1.3), "ए": ("E", 1.3), "ऐ": ("E", 1.4), "ओ": ("O", 1.4), "औ": ("O", 1.4), "ऑ": ("O", 1.4)}
def cons(c): return "M" if c in "पबभम" else "F" if c in "फव" else "S" if c in "सशषचछजझय" else "T"
def phones(w):
    o = []; i = 0; w = [c for c in w if c not in "ंँः़"]
    while i < len(w):
        c = w[i]; n = w[i+1] if i+1 < len(w) else ""
        if c in IND: o.append(IND[c])
        elif c in MAT: o.append(MAT[c])
        elif "क" <= c <= "ह":
            o.append((cons(c), .75 if c in "पबभम" else .6))
            if n and n not in MAT and n != "्": o.append(("a", .75))   # inherent vowel, silent at a word's end
        i += 1
    return o
def line(text, a, sr):
    n = int(len(a)/sr*FS); e = np.sqrt(np.array([np.mean(a[int(i*sr/FS):int((i+1)*sr/FS)+1]**2) for i in range(n)])+1e-12); e = gf(e, 2); e /= np.percentile(e, 95); quiet = e < .07
    runs = []; s = None
    for i, q in enumerate(np.r_[quiet, False]):
        if q and s is None: s = i
        if not q and s is not None: runs.append((s, i)); s = None
    lead = runs[0][1] if runs and runs[0][0] == 0 else 0; tail = runs[-1][0] if runs and runs[-1][1] >= n else n; inner = [r for r in runs if r[0] > lead and r[1] < tail and r[1]-r[0] > .07*FS]
    ph = [[phones(w) for w in p.split()] for p in re.split(r"[।,?.…!]+", text.replace("-", " ")) if p.strip()]; wt = [sum(d for w in p for _, d in w) for p in ph]; cut = np.cumsum(wt)[:-1]/sum(wt)*(tail-lead)+lead; used = []; lo = 0
    for k, c in enumerate(cut):   # each comma or full stop takes the nearest long pause
        cand = [j for j in range(lo, len(inner)-(len(cut)-k-1))] or list(range(lo, len(inner)))
        if not cand: used.append((int(c), int(c))); continue
        j = max(cand, key=lambda j: (inner[j][1]-inner[j][0])/FS-1.1*abs((inner[j][0]+inner[j][1])/2-c)/FS); used.append(inner[j]); lo = j+1
    b = [lead]+[x for r in used for x in r]+[tail]; W = np.zeros((n, len(KEYS))); words = []
    for p, w8, s0, s1 in zip(ph, wt, b[::2], b[1::2]):
        t = s0; k = (s1-s0)/w8
        for w in p:
            t0 = t
            for v, d in w: W[int(t):max(int(t)+1, int(t+d*k)), KEYS.index(v)] = 1; t += d*k
            words.append([round(t0/FS, 3), round(t/FS, 3)])
    amp = np.clip(e, 0, 1.25)**.45; amp[quiet] *= .3; amp = gf(amp, 5); W = gf(W, 5, axis=0); W[:, [i for i, q in enumerate(KEYS) if q not in "MF"]] *= amp[:, None]
    f = np.arange(int(np.ceil(n/FS*FPS))+1)/FPS*FS; ix = np.clip(f.astype(int), 0, n-1)
    return dict(w=np.round(W[ix], 3).tolist(), e=np.round(gf(np.clip(e, 0, 1.3), 14)[ix], 3).tolist(), words=words)
if __name__ == "__main__":
    F = json.load(open(R+"/film_script.json")); D = {}
    for i, who, tx in F["lines"]:
        if who != "N": a, sr = sf.read(f"{sys.argv[1]}/{i}.wav"); D[i] = line(tx, a if a.ndim == 1 else a.mean(1), sr); print(i, len(D[i]["w"]), D[i]["words"])
    json.dump(dict(keys=KEYS, lines=D), open(R+"/assets/build/lips.json", "w"))
