"""What keeps a character alive between poses: breath, blinks, eye darts, head drift, speech."""
import math, json, os, random
from mathutils import Vector
from . import stage
from .anim import ss, ease
_L = None; FILM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "remotion", "src", "film.json"))); FPS = FILM["fps"]; START = {s["id"]: s["start"]/FPS for s in FILM["shots"]}; LEN = {s["id"]: s["frames"] for s in FILM["shots"]}; LINE = {l["id"]: l for l in FILM["lines"]}
MAP = {s["id"]: s["map"] for s in FILM["shots"]}; NOW = [0.]      # NOW: real seconds into the shot being posed
def acted(k, t):
    """real seconds in a shot -> seconds of the original acting (smooth monotone curve through the knots of film.json)"""
    m = MAP.get(k)
    if not m: return t
    h = [b[0]-a[0] for a, b in zip(m, m[1:])]; s = [(b[1]-a[1])/q for a, b, q in zip(m, m[1:], h)]; g = [s[0]]+[2*a*b/(a+b) for a, b in zip(s, s[1:])]+[s[-1]]; t = min(max(t, 0), m[-1][0]); i = next(j for j in range(len(h)) if t <= m[j+1][0]+1e-9); u = (t-m[i][0])/h[i]
    return m[i][1]*(1+2*u)*(1-u)**2+h[i]*g[i]*u*(1-u)**2+m[i+1][1]*u*u*(3-2*u)+h[i]*g[i+1]*u*u*(u-1)
def lips():
    global _L
    if _L is None: _L = json.load(open(os.path.join(stage.B, "lips.json")))
    return _L
def wob(t, seed, f=.35): return math.sin(6.283*f*t+seed*1.7)*.55+math.sin(6.283*f*1.83*t+seed*4.1)*.3+math.sin(6.283*f*3.1*t+seed*2.3)*.15
def breath(t, seed=0, T=3.6): p = ((t+seed)/T) % 1; return ss(0, .4, p) if p < .4 else 1-ss(.4, 1, p)     # 0 out .. 1 in
def blink(t, times):
    b = 0
    for q in times:
        d = t-q
        if -.07 < d < 0: b = max(b, ss(-.07, 0, d))
        elif 0 <= d < .035: b = 1
        elif d < .20 and d > 0: b = max(b, 1-ss(.035, .20, d))
    return b
def path(t, keys, tm=.35):
    """hold each value, ease to the next one starting at its time. keys: [(time, value), ...]; tm: seconds to travel"""
    v = keys[0][1]
    for q, x in keys[1:]:
        k = ease((t-q)/tm); v = v+(x-v)*k if not isinstance(v, Vector) else v.lerp(x, k)
    return v
def dart(t, seed, amp=.012, every=.9):
    """small eye jumps around the point of attention"""
    i = int(t/every+seed*.37); r = random.Random(i*977+int(seed*31)); p = random.Random((i-1)*977+int(seed*31)); a, b = [Vector((q.uniform(-1, 1), 0, q.uniform(-.6, .6)))*amp for q in (p, r)]; return a.lerp(b, ss(0, .05, (t/every+seed*.37-i)*every))
def speak(line, T):
    """mouth weights, loudness and phrase nod for a line at film time T"""
    L = lips(); d = L["lines"][line]; x = (T-LINE[line]["start"])*FPS; i = math.floor(x); n = len(d["w"])
    if i < 0 or i+1 >= n: return {}, 0.
    k = x-i; w = dict(zip(L["keys"], [a+(b-a)*k for a, b in zip(d["w"][i], d["w"][i+1])])); c = ss(.30, .62, w["M"]); w = {q: x*(1-.75*c) for q, x in w.items()} | {"M": max(w["M"], c)}     # lips really meet on m, b, p
    return w, d["e"][i]+(d["e"][i+1]-d["e"][i])*k
