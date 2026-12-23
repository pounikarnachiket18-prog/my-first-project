"""Lays the voice lines on the clock and derives every shot boundary from them. timing.py VO_DIR -> remotion/src/film.json"""
import sys, json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); D = json.load(open(sys.argv[1]+"/dur.json")); F = json.load(open(R+"/film_script.json")); fps = 30
GAP = dict(L01=.15, L05=.35, L07=.20, L08=.15, L09=.35, L10=.30, L12=.30, L14=.25, L15=.92, L16=.30, L17=.35, L18=.35); t = 0; L = {}
for i, w, s in F["lines"]: t += GAP.get(i, .10); L[i] = (t, D[i]); t += D[i]
END = t+1.25
A = [("S01", "L01", None), ("S02", "L01", .41), ("S03", "L01", .71), ("S04", "L02", 0), ("S05", "L02", .65), ("S06", "L03", 0), ("S07", "L03", .47), ("S08", "L04", 0), ("S09", "L05", 0), ("S10", "L06", 0), ("S11", "L07", 0), ("S12", "L08", 0), ("S13", "L09", 0), ("S14", "L10", 0), ("S15", "L11", 0), ("S16", "L12", -.06), ("S17", "L12", .47), ("S18", "L13", 0), ("S19", "L14", 0), ("S20", "L15", -.22), ("S21", "L15", .43), ("S22", "L16", 0), ("S23", "L16", .28), ("S24", "L16", .635), ("S25", "L17", -.08), ("S26", "L18", -.04), ("S27", "L18", .60)]
st = [0 if f is None else round((L[l][0]-.08+max(f, -9)*L[l][1])*fps) for _, l, f in A]+[round(END*fps)]
shots = [dict(id=a[0], start=st[i], frames=st[i+1]-st[i]) for i, a in enumerate(A)]
# The acting was timed against the first voice track (choreography.json). `map` converts seconds in the new shot to seconds of that acting.
import lipsync, soundfile as sf
C = json.load(open(R+"/audio/choreography.json")); C0 = {s["id"]: s for s in C["shots"]}; CL = {l["id"]: l for l in C["lines"]}; TX = {i: (w, s) for i, w, s in F["lines"]}; REAL = {"S10", "S11", "S20", "S22", "S24"}
SAY = dict(S09="L05", S12="L08", S13="L09", S14="L10", S15="L11", S19="L14", S25="L17", S26="L18", S27="L18")
for s in shots:
    k = s["id"]; d1 = s["frames"]/fps; d0 = C0[k]["frames"]/fps; m = [[0, 0], [d1, d0]]
    if k in REAL: m = [[0, 0], [d1, d1]]
    elif k in SAY:
        l = SAY[k]; a, sr = sf.read(f"{sys.argv[1]}/{l}.wav"); w1 = lipsync.line(TX[l][1], a, sr)["words"]; w0 = CL[l]["words"]; q0, q1 = CL[l]["start"]-C0[k]["start"]/fps, L[l][0]-s["start"]/fps; P = [(q1+x[0], q0+y[0]) for x, y in zip(w1, w0)]+[(q1+w1[-1][1], q0+w0[-1][1])]; m = [[0, 0]]
        for x, y in P:
            if x > m[-1][0]+.45 and y > m[-1][1]+.30 and x < d1-.25 and y < d0-.15: m.append([round(x, 3), round(y, 3)])
        m.append([round(d1, 3), round(d0, 3)])
        while len(m) > 2:                                                       # no sudden slow or fast patches: drop the knot behind the worst one
            r = [(b[1]-a[1])/(b[0]-a[0]) for a, b in zip(m, m[1:])]; e = [max(q/1.45, .62/q) for q in r]; i = max(range(len(e)), key=e.__getitem__)
            if e[i] <= 1: break
            m.pop(min(max(i if i == len(e)-1 else i+1, 1), len(m)-2))
    s["map"] = m
lines = [dict(id=i, who=w, text=s, start=round(L[i][0], 3), dur=L[i][1]) for i, w, s in F["lines"]]
json.dump(dict(fps=fps, frames=st[-1], shots=shots, lines=lines), open(R+"/remotion/src/film.json", "w"), ensure_ascii=False, indent=1); print("TOTAL", st[-1]/fps); [print(s["id"], round(s["start"]/fps, 2), round(s["frames"]/fps, 2)) for s in shots]
