"""Corrects the transcript's slips (checked against the reference captions), groups words into short phrases, writes remotion/src/captions.json."""
import json, os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); W = [dict(w=w['w'].strip(), s=w['s'], e=w['e']) for w in json.load(open(R+"/reference/timeline_analysis/words.json"))]; O = []
fix = {"Muscles": "Mussels", "ocean?": "ocean,", "40": "forty", "400": "400", "purpose,": "purpose?", "sea": "sea"}
for w in W:
    if w['w'] == ",500" and O[-1]['w'] == "2": O[-1].update(w="2,500", e=w['e']); continue
    if w['w'] == "-story": O[-1].update(w="eight-story", e=w['e']); continue
    if w['w'] == "floor" and O[-1]['w'] == "sea": O[-1].update(w="seafloor", e=w['e']); continue
    O.append(dict(w=fix.get(w['w'], w['w']), s=w['s'], e=w['e']))
import itertools
for a, b in zip(O, O[1:]):
    if a['w'][-1] in '.?!': b['w'] = b['w'][0].upper()+b['w'][1:]
C, c = [], []                                   # clauses, by punctuation or a real pause
for i, w in enumerate(O):
    c.append(w)
    if re.search(r"[.?!,]$", w['w']) or i+1 == len(O) or O[i+1]['s']-w['s'] > 1.3: C.append(c); c = []
length = lambda p: len(" ".join(x['w'] for x in p)); Q = []; weak = {"a", "the", "to", "of", "in", "at", "and", "by", "with", "for", "it", "that", "so", "about", "than", "an"}
for c in C:
    k = max(1, -(-length(c)//27)); best = None
    for cut in itertools.combinations(range(1, len(c)), min(k, len(c))-1):    # even lengths; never end a phrase on a weak word
        z = [0, *cut, len(c)]; parts = [c[i:j] for i, j in zip(z, z[1:])]; cost = max(map(length, parts))-min(map(length, parts))+7*sum(q[-1]['w'].lower() in weak for q in parts[:-1])
        if best is None or cost < best[0]: best = (cost, parts)
    Q += best[1]
out = [dict(start=p[0]['s'], end=min(max(p[-1]['e'], p[-1]['s']+.45)+.35, Q[i+1][0]['s'] if i+1 < len(Q) else 71.2), words=p) for i, p in enumerate(Q)]
json.dump(out, open(R+"/remotion/src/captions.json", "w"), indent=0); print(len(out)); print(" | ".join(" ".join(w['w'] for w in p['words']) for p in out))
