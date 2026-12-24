"""What keeps a character alive between poses: breath, blinks, eye darts, head drift, speech."""
import math, json, os, random
from mathutils import Vector
from . import stage
from .anim import ss, ease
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
