"""Lays the voice lines on the clock and derives every shot boundary from them. timing.py VO_DIR -> remotion/src/film.json"""
import sys, json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); D = json.load(open(sys.argv[1]+"/dur.json")); F = json.load(open(R+"/film_script.json")); fps = 30
GAP = dict(L01=.15, L05=.35, L07=.20, L08=.15, L09=.35, L10=.30, L12=.30, L14=.25, L15=.92, L16=.30, L17=.35, L18=.35); t = 0; L = {}
for i, w, s in F["lines"]: t += GAP.get(i, .10); L[i] = (t, D[i]); t += D[i]
END = t+1.25
A = [("S01", "L01", None), ("S02", "L01", .36), ("S03", "L01", .70), ("S04", "L02", 0), ("S05", "L02", .56), ("S06", "L03", 0), ("S07", "L03", .52), ("S08", "L04", 0), ("S09", "L05", 0), ("S10", "L06", 0), ("S11", "L07", 0), ("S12", "L08", 0), ("S13", "L09", 0), ("S14", "L10", 0), ("S15", "L11", 0), ("S16", "L12", -.06), ("S17", "L12", .48), ("S18", "L13", 0), ("S19", "L14", 0), ("S20", "L15", -.22), ("S21", "L15", .42), ("S22", "L16", 0), ("S23", "L16", .34), ("S24", "L16", .72), ("S25", "L17", -.08), ("S26", "L18", -.04), ("S27", "L18", .52)]
st = [0 if f is None else round((L[l][0]-.08+max(f, -9)*L[l][1])*fps) for _, l, f in A]+[round(END*fps)]
shots = [dict(id=a[0], start=st[i], frames=st[i+1]-st[i]) for i, a in enumerate(A)]; lines = [dict(id=i, who=w, text=s, start=round(L[i][0], 3), dur=L[i][1]) for i, w, s in F["lines"]]
json.dump(dict(fps=fps, frames=st[-1], shots=shots, lines=lines), open(R+"/remotion/src/film.json", "w"), ensure_ascii=False, indent=1); print("TOTAL", st[-1]/fps); [print(s["id"], round(s["start"]/fps, 2), round(s["frames"]/fps, 2)) for s in shots]
