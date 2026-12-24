import json, os; from timeline import *
out = []
for i, (a, b, t) in enumerate(CAP): nx = v(CAP[i+1][0]) if i+1 < len(CAP) else END-.6; a, b = v(a), v(b); out.append(dict(a=round(max(0, a-.04), 3), b=round(min(nx-.04, b+.28), 3), t=t, top=t.startswith('हर एक sailor')))      # keep the WELCOME HOME banner clear
json.dump(dict(frames=round(END*FPS), caps=out), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src', 'captions.json'), 'w'), ensure_ascii=False, indent=0)
