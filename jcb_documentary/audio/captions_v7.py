"""v7 captions: the v6 phrase chunks + key-word highlights, timed to where each line of the user's take is
placed in the 1:20 cut (video/public/jcb7/edl.json), phrases spread by syllables inside the line."""
import json, os, re
from captions_v6 import chunks, runs
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '../../video/public/jcb7')
E7 = json.load(open(os.path.join(P, 'edl.json')))
syl = lambda t: len(re.findall(r'[aeiouy]+', t.lower())) + 1.2
out = []
for l in E7['lines']:
    cs = chunks(l['text']); w = [syl(c) for c in cs]; s = sum(w); x = l['out_a']
    span = l['out_b'] - l['out_a']
    for k, (c, wi) in enumerate(zip(cs, w)):
        d = span * wi / s
        b = x + d + (0.18 if k == len(cs) - 1 else 0)
        out.append({'a': round(x, 3), 'b': round(b, 3), 'runs': runs(c)}); x += d
json.dump(out, open(os.path.join(P, 'captions_hi.json'), 'w'), ensure_ascii=False, indent=0)
print(len(out), 'phrases')
