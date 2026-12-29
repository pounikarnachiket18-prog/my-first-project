"""Stories-channel cut: hook, faster pace, on-screen lines and payoff. story_timeline.py VO_DIR OUT_DIR
-> OUT_DIR/P*.wav (each phrase at the new pace, long pauses in the narration shortened) and remotion/src/story.json (picture segments, subtitles)."""
import sys, os, json, subprocess, numpy as np, soundfile as sf, lipsync
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); vo, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
F = json.load(open(R+"/remotion/src/film.json")); TX = {l["id"]: l["text"] for l in F["lines"]}; L0 = {l["id"]: l["start"] for l in F["lines"]}; S0 = {s["id"]: (s["start"]/30, s["frames"]) for s in F["shots"]}; FPS = 30; K = 1.375
# id, line, words from..to, gap before (s), rate. A gap in brackets below is a beat without speech that carries an on-screen line.
P = [("P01a", "L01", 0, 13, .50, K), ("P01b", "L01", 13, 20, .55, K), ("P02", "L02", 0, 19, 1.95, K), ("P03", "L03", 0, 20, .10, K), ("P04", "L04", 0, 9, .10, K), ("P05", "L05", 0, 7, .20, K), ("P06", "L06", 0, 4, .08, K), ("P07", "L07", 0, 2, .12, 1.25), ("P08", "L08", 0, 9, .12, K), ("P09", "L09", 0, 15, .20, K), ("P10", "L10", 0, 8, .18, K), ("P11", "L11", 0, 13, .10, K),
     ("P12", "L12", 0, 13, .18, K), ("P13", "L13", 0, 8, .10, K), ("P14", "L14", 0, 10, .15, K), ("P15", "L15", 0, 15, .72, K), ("P16a", "L16", 0, 3, .18, K), ("P16b", "L16", 3, 10, .14, K), ("P16c", "L16", 10, 17, 1.30, K), ("P17", "L17", 0, 8, .22, K), ("P18", "L18", 0, 17, .22, 1.27)]
FIX = {"L11": [[.04, .5], [.9, 1.26], [1.70, 1.92], [1.92, 2.1], [2.1, 2.3], [2.3, 2.46], [2.96, 3.24], [3.24, 3.5], [3.92, 4.36], [4.36, 4.72], [4.72, 5.05], [5.05, 5.5], [5.5, 5.85]]}   # measured: the judge pauses inside "theek ... hai"
Q = {}; t = 0
for pid, l, a, b, gap, k in P:
    x, sr = sf.read(f"{vo}/{l}.wav"); x = x if x.ndim == 1 else x.mean(1); w = lipsync.line(TX[l], x, sr)["words"]; w = FIX.get(l, w); n = len(w); i0 = 0. if a == 0 else (w[a-1][1]+w[a][0])/2; i1 = len(x)/sr if b >= n else (w[b-1][1]+w[b][0])/2; ws = [[u-i0, v-i0] for u, v in w[a:b]]; x = x[int(i0*sr):int(i1*sr)].copy()
    if a or b < n:                                                      # cut phrases: trim to the sound
        nz = np.nonzero(np.abs(x) > .008)[0]; c0, c1 = max(0, nz[0]-int(.02*sr)), min(len(x), nz[-1]+int(.05*sr)); x = x[c0:c1]; ws = [[max(0, u-c0/sr), v-c0/sr] for u, v in ws]
    f = int(.008*sr); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    if l in ("L02", "L03", "L04", "L12", "L15"):                        # narrator only: no lips to keep
        keep = []; cut = 0.; ws2 = [ws[0]]; prev = 0
        for q, r in zip([list(z) for z in ws], [list(z) for z in ws[1:]]):
            g = r[0]-q[1]; d = max(0, g-.26) if g > .15 else 0
            if d: m = (q[1]+r[0])/2; keep.append(x[prev:int((m-d/2)*sr)]); prev = int((m+d/2)*sr)
            cut += d; ws2.append([r[0]-cut, r[1]-cut])
        keep.append(x[prev:]); y = keep[0]
        for z in keep[1:]: f = int(.006*sr); y = np.concatenate([y[:-f], y[-f:]*np.linspace(1, 0, f)+z[:f]*np.linspace(0, 1, f), z[f:]])
        x, ws = y, ws2
    sf.write(out+"/_t.wav", x, sr); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out+"/_t.wav", "-af", f"atempo={k}", "-ar", "48000", f"{out}/{pid}.wav"], check=True); d = sf.info(f"{out}/{pid}.wav").duration
    t += gap; Q[pid] = dict(id=pid, line=l, who=next(z["who"] for z in F["lines"] if z["id"] == l), start=t, dur=d, k=k, words=[[t+u/k, t+v/k] for u, v in ws], text=TX[l].replace("-", " ").split()[a:b]); t += d
os.remove(out+"/_t.wav"); s = {k: v["start"] for k, v in Q.items()}; e = {k: v["start"]+v["dur"] for k, v in Q.items()}; W = lambda p, i: Q[p]["words"][i][0]
arrest = e["P18"]+.10; safe = arrest+1.40; END = safe+3.70
# picture: (name, source shot, start, how). sync = lips: source time follows the voice; fit = the whole source shot fills the slot; (a, rate) = from second a at that rate
CUT = [("HOOK", "HOOK", 0, (0, 1)), ("S02", "S02", W("P01a", 9)+.12, (.26, 1.15)), ("S01", "S01", e["P01a"]+.10, (.4, 1.3)), ("N03", "N03", s["P01b"]+.45, (0, 1)), ("S04", "S04", s["P02"]-.06, "fit"), ("S05", "S05", W("P02", 14)-.10, "fit"), ("S06", "S06", s["P03"]-.05, "fit"), ("S07", "S07", W("P03", 9)-.05, "fit"), ("S08", "S08", s["P04"]-.05, "fit")]
CUT += [(k, k, s[p]-.08, ("sync", p)) for k, p in (("S09", "P05"), ("S10", "P06"), ("S11", "P07"), ("S12", "P08"), ("S13", "P09"), ("S14", "P10"), ("S15", "P11"))]
CUT += [("S16", "S16", s["P12"]-.17, "fit"), ("S17", "S17", W("P12", 5), "fit"), ("S18", "S18", s["P13"]-.05, "fit"), ("S19", "S19", s["P14"]-.08, ("sync", "P14")), ("S20", "S20", s["P15"]-.88, (0, 1.2)), ("S21", "S21", W("P15", 5)-.05, "fit"), ("S22", "S22", s["P16a"]-.06, (0, 1.35)), ("N23", "N23", s["P16b"]-.06, (0, 1)), ("N24", "N24", s["P16c"]-.06, (0, 1)), ("S25", "S25", s["P17"]-.10, ("sync", "P17")), ("S26", "S26", s["P18"]-.10, ("sync", "P18")), ("S27", "S27", W("P18", 8)-.05, ("sync", "P18")), ("ARREST", "ARREST", arrest, (0, 1)), ("SAFE", "SAFE", safe, (0, 1))]
seg = []; N = round(END*FPS)
for i, (nm, src, a, how) in enumerate(CUT):
    f0 = round(a*FPS); f1 = round(CUT[i+1][2]*FPS) if i+1 < len(CUT) else N; n = f1-f0; have = S0[src][1] if src in S0 else n
    if how == "fit": r = have/n; o = 0.
    elif how[0] == "sync": p = Q[how[1]]; r = p["k"]; o = (L0[p["line"]]-S0[src][0])-(p["start"]-f0/FPS)*r; o = max(0., o)
    else: o, r = how
    last = (o+(n-1)/FPS*r)*FPS; seg.append(dict(id=nm, start=f0, frames=n, off=round(o, 4), rate=round(r, 4)))
    if nm != src or src in S0: 
        if o < -.02 or last > have-.5: print("  !! outside the source:", nm, round(o, 3), round(last, 1), have)
# subtitles: | new card, * key word
SUB = dict(P01a="एक जज ने वीडियो कॉल पर | एक औरत को | चुपके से म्यूट किया...", P01b="और फिर उसी से | बोलने को कहा।", P02="वो बोलती रही, | और जज ने अपनी | क्लर्क की तरफ़ | एक पर्ची सरका दी। | इनके घर *पुलिस* भेजो। | *चुपचाप।*", P03="औरत चाहती थी कि | वो ऑर्डर रद्द हो जाए, | जो उसके पति को | उससे और बच्चों से | दूर रखता था।", P04="और पति? | दूसरी स्क्रीन पर। | ठीक उसके बगल में।", P05="मैडम, आज आप | कहाँ से जुड़ी हैं?", P06="घर से, योर ऑनर।", P07="और आप?", P08="भाई के घर से। | यहाँ से | चालीस मिनट दूर।",
    P09="मैडम, ये ऑर्डर | आपने ही माँगा था। | पिछले महीने। | अब इन्हें वापस | बुलाना चाहती हैं?", P10="जी, योर ऑनर। | मैंने अपना मन | बदल लिया।", P11="ठीक है, | रद्द कर देता हूँ। | लेकिन पहले, | पूरा ऑर्डर | पढ़कर सुनाना होगा।", P12="उन्होंने मोटी फ़ाइल उठाई, | और पहले पन्ने से | पढ़ना शुरू किया। | धीरे धीरे।", P13="कुछ पन्नों बाद, | पति कैमरे की तरफ़ झुका।", P14="सर, और कितना | टाइम लगेगा? | वो मान तो गई है।", P15="तभी दरवाज़े पर | दस्तक हुई। | और दोनों ने, | एक ही पल में, | पीछे मुड़कर देखा।", P16a="*पुलिस* अंदर घुसी।", P16b="वो दोनों | एक ही कमरे में थे।", P16c="और पति के हाथ में | बंदूक थी।", P17="आपको कैसे पता चला, | कि मैं यहाँ हूँ?", P18="मैंने आपकी पत्नी की | आवाज़ म्यूट की थी। | पर वो मुझे फिर भी | सुनाई दे रही थी।")
subs = []
def words(c):
    hot = False; o = []
    for w in c.split(): st = w.startswith("*"); hot = hot or st; o.append([w.strip("*"), hot]); hot = hot and not w.endswith("*")
    return o
for pid, tx in SUB.items():
    q = Q[pid]; i = 0; C = []
    for c in tx.split("|"): ww = words(c); assert [z[0] for z in ww] == q["text"][i:i+len(ww)], (pid, ww, q["text"][i:i+len(ww)]); C.append([q["words"][i][0]-.03, q["words"][i+len(ww)-1][1]+.12, ww]); i += len(ww)
    assert i == len(q["text"]), pid
    for a, b in zip(C, C[1:]): a[1] = b[0] if b[0]-a[1] < .3 else a[1]
    subs += C
def beat(a, b, tx, kind): subs.append([a, b, words(tx), kind])
j = e["P01b"]+.05; je = s["P02"]-.06; beat(j, j+.62, "जज समझ गया —", "line"); beat(j+.62, j+1.0, "वो खुलकर", "line"); beat(j+1.0, je, "बोल नहीं पा रही थी।", "line")
beat(e["P16b"]+.04, s["P16c"]-.06, "पति-पत्नी *एक ही घर* में थे!", "big"); beat(arrest+.04, arrest+.62, "*पुलिस* ने पति को", "line"); beat(arrest+.62, safe, "गिरफ़्तार कर लिया।", "line"); beat(safe+.35, END, "एक छोटी सी पर्ची ने | एक ज़िंदगी बचा ली।".replace("| ", ""), "end")
subs = [dict(a=max(0, round(x[0]*FPS)), b=round(x[1]*FPS), w=x[2], kind=x[3] if len(x) > 3 else "sub") for x in sorted(subs, key=lambda z: z[0])]
for a, b in zip(subs, subs[1:]): a["b"] = b["a"] if b["a"]-a["b"] < 11 else min(a["b"], b["a"])   # no flicker between cards
bad = [("".join(z[0]+" " for z in x["w"]), x["b"]-x["a"]) for x in subs if x["b"]-x["a"] < 9 or len(x["w"]) > 7]; print("short or long cards:", bad)
json.dump(dict(fps=FPS, frames=N, hook=seg[1]["start"], card=N-FPS, segs=seg, subs=subs, voice=[{k: v for k, v in q.items() if k in ("id", "line", "who", "start", "dur")} for q in Q.values()], arrest=arrest, safe=safe), open(R+"/remotion/src/story.json", "w"), ensure_ascii=False, indent=1)
print("TOTAL", N/FPS); print(" | ".join(f"{x['id']} {x['start']/30:.2f} n{x['frames']} r{x['rate']:.2f}" for x in seg))
X = {{"N03": "S03", "N23": "S23", "N24": "S24"}.get(x["id"], x["id"]): x for x in seg}; M0 = {z["id"]: z for z in F["shots"]}; sh = []
for z in F["shots"]:
    x = X[z["id"]]; own = x["id"][0] == "N"; r = z["frames"]/x["frames"] if own else x["rate"]; o = 0 if own else x["off"]; sh.append(dict(id=z["id"], start=x["start"], frames=x["frames"], map=[[(a-o)/r, b] for a, b in z["map"]]))
sh[0]["start"] = 0
json.dump(dict(fps=FPS, frames=N, shots=sh, payoff=safe, lines=[dict(id=k, who=q["who"], start=q["start"]) for k, q in Q.items()]), open(out+"/timeline.json", "w"))
