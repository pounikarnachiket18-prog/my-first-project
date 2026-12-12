"""Hinglish kinetic captions for v6: reads the timing table of docs/voiceover_script_v5_hinglish.md,
splits every line into short phrases (typed on one at a time, mindset-mode style) and marks one key word
per phrase (red box / hand-drawn circle / strike).  Re-time with vo timings once the user's recording lands."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
END = 3178 / 30
rows = []
for ln in open(os.path.join(ROOT, 'docs/voiceover_script_v5_hinglish.md'), encoding='utf-8'):
    m = re.match(r'\|\s*(\d+):(\d\d)\s*\|[^|]*\|\s*(.+?)\s*\|\s*$', ln)
    if m:
        rows.append((int(m[1]) * 60 + int(m[2]), m[3]))
# the table rounds to whole seconds; use the exact picture beats where we know them
EXACT = {3: 3.45, 5: 5.3, 8: 8.4, 13: 13.35, 18: 18.35, 22: 22.5, 30: 30.55, 33: 33.45, 35: 35.4}
rows = [(EXACT.get(a, a), t) for a, t in rows]
HL = [  # (phrase, style) checked in order, first hit wins inside a chunk
    ('abhi nahi.', 'circle'), ('chaabi', 'strike'), ('safety lock lever', 'box'), ('left control lever', 'box'),
    ('right control lever', 'box'), ('travel controls', 'box'), ('throttle dial', 'box'), ('push-button starter', 'box'),
    ('start button', 'box'), ('foot pedals', 'box'), ('nabbe degree', 'box'), ('teen se paanch second', 'box'),
    ('ek baar', 'box'), ('clockwise', 'box'), ('high speed', 'box'), ('low speed', 'box'), ('khargosh', 'circle'),
    ('kachhue', 'circle'), ('basics', 'circle'), ('boom', 'box'), ('arm', 'box'), ('bucket', 'box'), ('skills', 'box'),
    ('excavator', 'red'), ('pair', 'red'), ('tracks', 'red'), ('cab', 'red'), ('reverse', 'red'), ('aage', 'red'),
    ('peeche', 'red'), ('upar', 'red'), ('neeche', 'red'), ('left', 'red'), ('right', 'red'), ('engine', 'red'),
]
MAXC = 26

def chunks(text):
    """clauses first (. ? , ...), then pack clauses into phrases of at most MAXC chars, never splitting a key term"""
    text = text.lower().replace('...', '… ')
    clauses = [c.strip() for c in re.findall(r'[^.?,…]+[.?,…]*', text) if c.strip()]
    keep = [p for p, _ in HL if ' ' in p or '-' in p]
    def words(c):
        for k in keep:
            c = c.replace(k, k.replace(' ', ' '))
        return [w for w in c.split(' ') if w]
    out = []
    for cl in clauses:
        cur = ''
        for w in words(cl):
            if cur and len(cur) + 1 + len(w) > MAXC:
                out.append(cur); cur = w
            else:
                cur = (cur + ' ' + w).strip()
        if out and len(out[-1]) + 1 + len(cur) <= MAXC and out[-1][-1] in ',':
            out[-1] += ' ' + cur
        else:
            out.append(cur)
    m = []  # glue short tails onto the phrase before
    for c in out:
        if m and len(c) < 11 and len(m[-1]) + len(c) < 33:
            m[-1] += ' ' + c
        else:
            m.append(c)
    return [c.replace('…', '...').replace(' ', ' ') for c in m]

def runs(c):
    for p, s in HL:
        m = re.search(r'(?<![a-z])' + re.escape(p) + r'(?![a-z])', c)
        if m:
            r = [{'t': c[:m.start()]}, {'t': c[m.start():m.end()], 'hl': s}, {'t': c[m.end():]}]
            return [x for x in r if x['t']]
    return [{'t': c}]

if __name__ == '__main__':
    out = []
    for i, (a, t) in enumerate(rows):
        b = (rows[i + 1][0] if i + 1 < len(rows) else END) - 0.08
        cs = chunks(t)
        w = [len(c) + 6 for c in cs]
        s, x = sum(w), a
        for c, wi in zip(cs, w):
            d = (b - a) * wi / s
            out.append({'a': round(x, 3), 'b': round(x + d, 3), 'runs': runs(c)})
            x += d
    json.dump(out, open(os.path.join(ROOT, '../video/public/jcb6/captions_hi.json'), 'w'), ensure_ascii=False, indent=0)
    print(len(rows), 'lines ->', len(out), 'phrases')
    for o in out[:8]: print(o)
