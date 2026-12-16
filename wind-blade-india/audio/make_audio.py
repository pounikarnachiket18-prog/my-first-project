"""Synthesise the SFX bed (no music) and mix it under the reference narration.
Writes audio/sfx.wav and audio/mix.wav (48 kHz stereo, 53.73 s)."""
import numpy as np, scipy.io.wavfile as W
from scipy.signal import butter, sosfilt
SR = 48000; DUR = 53.73; N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)
def T(t): return int(t * SR)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def env(n, a, d):  # attack/decay seconds
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def add(t0, x, g=1.0, pan=0.0):
    i = T(t0); x = x[:max(0, N - i)]
    L[i:i + len(x)] += x * g * np.sqrt((1 - pan) / 2) * 1.41
    R[i:i + len(x)] += x * g * np.sqrt((1 + pan) / 2) * 1.41
def ramp(n, pts):  # pts [(t,val)] relative seconds
    tt = np.arange(n) / SR; xs, ys = zip(*pts); return np.interp(tt, xs, ys)
def noise(n): return rng.standard_normal(n)

# ---- shot-dependent levels (engine closeness) ----
SHOTS = [0,152,198,243,299,330,420,516,580,645,720,798,876,1080,1161,1219,1288,1322,1372,1500,1612]
ENG = [0.9,0.8,0.35,0.25,0.5,0.9,0.8,0.45,0.25,0.8,0.5,0.0,0.6,0.55,0.25,0.6,0.25,0.9,0.4,0.6]
lev = np.zeros(N)
for i in range(20):
    lev[T(SHOTS[i]/30):T(SHOTS[i+1]/30)] = ENG[i]
lev = lp(lp(lev, 3, 1), 3, 1)  # smooth between shots
# truck stopped / tipped 26.0-29.2: engine off, restart at 29.2
t = np.arange(N) / SR
run = np.clip(1 - (t - 25.9) * 3, 0, 1) + np.clip((t - 29.0) * 1.5, 0, 1) * (t > 29.0)
run = np.clip(run, 0, 1)

# ---- diesel engine: pulse train at firing rate + rumble ----
rpm_f = 34 + 6 * np.sin(t * 0.37) + 8 * ((t > 11.3) & (t < 14.0))  # firing Hz
ph = np.cumsum(rpm_f) / SR
pulse = np.sign(np.sin(2 * np.pi * ph)) * 0.3 + np.sin(2 * np.pi * ph * 0.5) * 0.6 + np.sin(4 * np.pi * ph) * 0.3
eng = lp(pulse, 260, 2) * 0.6 + lp(noise(N), 180, 2) * 0.9
eng += bp(noise(N), 900, 2600) * 0.05  # turbo hiss
tyre = lp(noise(N), 500, 2) * 0.5      # road roar
bed = (eng * 0.55 + tyre * 0.35) * lev * run * 0.30
L += bed; R += bed

# ---- ambience: breeze + birds ----
breeze = bp(noise(N), 250, 1800) * (0.5 + 0.5 * np.sin(t * 0.21)) * 0.012
L += breeze; R += bp(noise(N), 250, 1800) * 0.012
for k in range(26):
    tb = rng.uniform(0.5, 53)
    if 21.5 < tb < 36: continue
    n = T(0.09); f0 = rng.uniform(2800, 4600)
    for rep in range(rng.integers(2, 5)):
        tt = np.arange(n) / SR
        chirp = np.sin(2 * np.pi * (f0 * tt + 9000 * tt ** 2 * rng.choice([-1, 1]))) * env(n, 0.005, 0.03)
        add(tb + rep * 0.12, chirp, 0.012, pan=rng.uniform(-0.8, 0.8))

# ---- whooshes at cuts ----
def whoosh(dur=0.45, g=0.10, hi=True):
    n = T(dur); x = noise(n)
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    lo_f = bp(x, 300, 1400) ; hi_f = bp(x, 1400, 6000)
    sweep = np.linspace(0, 1, n)
    return (lo_f * (1 - sweep) + hi_f * sweep * (0.8 if hi else 0.3)) * e * g
for f in SHOTS[1:-1]:
    tc = f / 30
    if abs(tc - 17.2) < 0.1: continue  # hard cut in the reference
    add(tc - 0.25, whoosh(0.5, 0.09), pan=rng.uniform(-0.4, 0.4))

# ---- 5.9 s: blade smashes the house ----
ti = 5.9
n = T(1.6)
crash = bp(noise(n), 200, 5000) * env(n, 0.002, 0.25) * 0.9
thump = np.sin(2 * np.pi * 55 * np.arange(n) / SR) * env(n, 0.002, 0.18) * 1.2
add(ti, crash + thump, 0.55)
for k in range(70):  # tiles and bricks clattering
    tk = ti + 0.05 + rng.exponential(0.35)
    m = T(0.06); f0 = rng.uniform(900, 3200)
    clk = bp(noise(m), f0, f0 * 1.6) * env(m, 0.001, 0.012)
    add(tk, clk, rng.uniform(0.15, 0.45), pan=rng.uniform(-0.7, 0.7))
for k in range(8):  # heavy chunks landing
    tk = ti + 0.4 + rng.uniform(0, 0.9); m = T(0.3)
    add(tk, lp(noise(m), 300) * env(m, 0.002, 0.07) * 1.2, 0.35)

# ---- hydraulics: 11.3-14.0 raise, 21.5-22.8 raise further ----
def hydraulic(t0, t1, f0, f1, g):
    n = T(t1 - t0 + 0.4); tt = np.arange(n) / SR
    fr = np.interp(tt, [0, t1 - t0], [f0, f1]); p = 2 * np.pi * np.cumsum(fr) / SR
    tone = np.sin(p) + 0.4 * np.sin(2 * p) + 0.2 * np.sin(3.01 * p)
    hiss = bp(noise(n), 2500, 7000) * 0.25
    e = ramp(n, [(0, 0), (0.15, 1), (t1 - t0, 0.9), (t1 - t0 + 0.4, 0)])
    add(t0, (tone * 0.35 + hiss) * e, g)
    # valve clack at start and end
    m = T(0.12); clack = bp(noise(m), 600, 3000) * env(m, 0.001, 0.02)
    add(t0, clack, 0.5); add(t1, clack, 0.5)
hydraulic(11.3, 14.0, 160, 290, 0.09)
hydraulic(21.5, 22.8, 230, 300, 0.08)

# ---- wind gusts ----
def gusts(t0, t1, g):
    n = T(t1 - t0); tt = np.arange(n) / SR
    x = bp(noise(n), 200, 2400)
    w = 0.55 + 0.45 * np.sin(tt * 1.9) * np.sin(tt * 0.7 + 1)
    e = ramp(n, [(0, 0), (0.6, 1), (t1 - t0 - 0.8, 1), (t1 - t0, 0)])
    hw = np.sin(2 * np.pi * np.cumsum(520 + 180 * np.sin(tt * 1.3)) / SR) * 0.08  # whistle
    add(t0, (x + hw) * w * e, g, pan=-0.3)
gusts(22.2, 26.2, 0.16)
gusts(29.3, 36.0, 0.10)

# ---- tip-over 24.9-26.0: creak, then crash at 26.0 ----
n = T(1.1); tt = np.arange(n) / SR
creak_f = 95 + 40 * tt + 15 * np.sin(tt * 37)
creak = np.sign(np.sin(2 * np.pi * np.cumsum(creak_f) / SR)) * bp(noise(n), 200, 2000) * 0.5
add(24.9, bp(creak, 150, 1600) * ramp(n, [(0, 0), (0.3, 1), (1.1, 1)]), 0.12)
n = T(2.2)
boom = (np.sin(2 * np.pi * 42 * np.arange(n) / SR) * env(n, 0.003, 0.35) * 1.4
        + lp(noise(n), 900) * env(n, 0.002, 0.4) * 1.0
        + bp(noise(n), 1500, 6000) * env(n, 0.001, 0.15) * 0.5)
add(26.0, boom, 0.6)
for k in range(30):  # metal clanks and glass
    tk = 26.0 + rng.exponential(0.25); m = T(0.25); f0 = rng.uniform(400, 2500)
    tt = np.arange(m) / SR
    clank = (np.sin(2 * np.pi * f0 * tt) + 0.6 * np.sin(2 * np.pi * f0 * 2.76 * tt)) * env(m, 0.001, 0.05)
    add(tk, clank, rng.uniform(0.04, 0.12), pan=rng.uniform(-0.6, 0.6))

# ---- turning ring: crane hum 26.6-29.2, clamp ratchet 26.9-27.9, clunk 27.9 ----
n = T(2.6); tt = np.arange(n) / SR
crane = (lp(np.sign(np.sin(2 * np.pi * 28 * tt)), 200) * 0.4 + lp(noise(n), 150) * 0.6)
add(26.6, crane * ramp(n, [(0, 0), (0.3, 1), (2.3, 1), (2.6, 0)]), 0.12)
for k in range(14):
    m = T(0.04); add(26.9 + k * 0.07, bp(noise(m), 1800, 5000) * env(m, 0.0005, 0.008), 0.35)
m = T(0.4); add(27.9, (lp(noise(m), 600) + np.sin(2 * np.pi * 90 * np.arange(m) / SR)) * env(m, 0.001, 0.08), 0.5)
# ring motor rotating blade 29.7-31.4
n = T(1.9); tt = np.arange(n) / SR
mot = np.sin(2 * np.pi * np.cumsum(np.interp(tt, [0, 0.4, 1.5, 1.9], [80, 140, 140, 60])) / SR)
gear = np.sign(np.sin(2 * np.pi * 34 * tt)) * bp(noise(n), 1500, 4000) * 0.3
add(29.7, (mot * 0.6 + gear) * ramp(n, [(0, 0), (0.2, 1), (1.6, 1), (1.9, 0)]), 0.09)
m = T(0.3); add(31.4, bp(noise(m), 300, 2500) * env(m, 0.001, 0.05), 0.4)

# ---- spinner whirr 35.8-38.6 ----
n = T(2.8); tt = np.arange(n) / SR
wh = bp(noise(n), 1200, 3800) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt)) ** 2
add(35.8, wh * ramp(n, [(0, 0), (0.3, 1), (2.4, 1), (2.8, 0)]), 0.05, pan=0.3)
# gauge ticks in the cab 38.8-40.4
for k in range(9):
    m = T(0.03); add(38.8 + k * 0.18, bp(noise(m), 3000, 7000) * env(m, 0.0005, 0.005), 0.08)

# ---- 42.35 s: the big horn (Indian truck triple air horn) ----
def horn(t0, dur, g):
    n = T(dur); tt = np.arange(n) / SR; x = np.zeros(n)
    for f in (311.1, 392.0, 466.2):
        p = 2 * np.pi * f * (tt + 0.002 * np.sin(2 * np.pi * 5.5 * tt))
        saw = sum(np.sin(k * p) / k for k in range(1, 12))
        x += saw
    x = lp(x, 3500) * ramp(n, [(0, 0), (0.03, 1), (dur - 0.08, 1), (dur, 0)])
    add(t0, x, g)
horn(42.40, 0.32, 0.075); horn(42.85, 0.55, 0.075)
# sandwich bite ~43.6
for k in range(6):
    m = T(0.03); add(43.62 + k * 0.025, bp(noise(m), 1500, 6000) * env(m, 0.0005, 0.01), 0.1)
# oversize sign pops up 44.35: spring + thunk
n = T(0.35); tt = np.arange(n) / SR
boing = np.sin(2 * np.pi * np.cumsum(220 + 160 * np.exp(-tt * 12) * np.sin(tt * 60)) / SR) * env(n, 0.002, 0.12)
add(44.35, boing, 0.12)
m = T(0.2); add(44.35, lp(noise(m), 500) * env(m, 0.001, 0.04), 0.4)

# fade in/out
fade = np.clip(t / 0.25, 0, 1) * np.clip((DUR - t) / 0.6, 0, 1)
L *= fade; R *= fade
sfx = np.stack([L, R], 1)
pk = np.abs(sfx).max(); print("sfx peak", pk)
W.write("audio/sfx.wav", SR, (np.clip(sfx / max(1, pk / 0.97), -1, 1) * 32767).astype(np.int16))

sr, v = W.read("reference/ref48.wav"); v = v.astype(float) / 32768
v = v[:N] if len(v) >= N else np.pad(v, ((0, N - len(v)), (0, 0)))
mix = v * 1.0 + np.tanh(sfx * 1.1) * 0.75
mix /= max(1.0, np.abs(mix).max() / 0.97)
W.write("audio/mix.wav", SR, (mix * 32767).astype(np.int16))
print("written")
