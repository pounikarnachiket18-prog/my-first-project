"""v2 sound design + original score, driven by the v2 timeline (blender/anim2.py).

SFX: site ambience, diesel (crank -> catch -> idle, throttle rpm, hydraulic load), pump whine and
per-function flow hiss, slew rumble, track clank (link pitch), soil scrape on the dig, dump pour +
clump impacts (timed in slowed 'world time'), control clicks/clunks, display beeps, glove foley,
cab/exterior crossfade, slow-motion pitch drop.
Score: original procedural documentary music (pad, pulse, plucked motif, low hits), 96 bpm, in D minor,
building through the operation chapters and resolving under the end card. Licence-free: generated here.

Outputs (48 kHz stereo): audio/out/v2_sfx.wav, v2_music.wav, v2_mix.wav (sum, pre-loudnorm)."""
import os, sys, math, wave, json
import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'blender'))
import bpy  # noqa: E402,F401  (provides mathutils)
import anim2, machine  # noqa: E402
from anim import track  # noqa: E402

SR = 48000
DUR = anim2.DURATION
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(23)
FPS = anim2.FPS
F = anim2.FRAMES + 1


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), x)


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'lowpass', fs=SR, output='sos'), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'highpass', fs=SR, output='sos'), x)


def noise(n=N):
    return rng.standard_normal(n)


def per_sample(vals):
    return np.interp(t, np.arange(len(vals)) / FPS, vals)


class Bus:
    def __init__(self):
        self.x = np.zeros((N, 2))

    def add(self, sig, gain=1.0, pan=0.0, start=0):
        sig = np.asarray(sig, dtype=float) * gain
        if start < 0:
            sig, start = sig[-start:], 0
        L = math.cos((pan + 1) * math.pi / 4) * 1.414
        R = math.sin((pan + 1) * math.pi / 4) * 1.414
        end = min(N, start + len(sig))
        if end <= start:
            return
        self.x[start:end, 0] += sig[:end - start] * L
        self.x[start:end, 1] += sig[:end - start] * R


sfx, mus = Bus(), Bus()

# ------------------------------------------------------------------ timeline per frame
ft = np.arange(F) / FPS
MS = [anim2.machine_state(x) for x in ft]
g = lambda k: np.array([m[k] for m in MS])
sw_v, arm_v, boom_v, bkt_v, vL, vR, offL, offR = (g(k) for k in ('sw_v', 'arm_v', 'boom_v', 'bkt_v', 'vL', 'vR', 'offL', 'offR'))
thr = np.array([track(anim2.THROTTLE, x) for x in ft])
ts = np.array([anim2.tscale(x) for x in ft])
shot = [anim2.shot_at(min(x, DUR - 1e-3))[1] for x in ft]
INTERIOR = {'belt': 0.6, 'cabwide': 1, 'lock': 1, 'ljoy': 1, 'travel': 1, 'pedals': 1, 'rests': 1, 'thrstart': 1,
            'rjoy': 1, 'start1': 1, 'bootdisp': 1, 'start2': 1, 'throttle': 1, 'mistake': 0.6, 'lock2': 1,
            'swing': 0.6, 'arm': 0.6, 'travelpov': 1, 'pedals2': 1, 'boom': 0.6, 'curl': 0.6, 'speed': 1,
            'shut_thr': 1, 'shut_lock': 1, 'shut_start': 1}
interior = np.array([INTERIOR.get(s['name'], 0.0) for s in shot])
shot_i = np.array([anim2.shot_at(min(x, DUR - 1e-3))[0] for x in ft])
ins = lp(per_sample(interior), 10)
TS = per_sample(ts)

# ------------------------------------------------------------------ ambience (site)
wind = lp(noise(), 420) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t + 1.3)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.23 * t))
amb = 0.09 * wind + 0.045 * lp(noise(), 650) + 0.05 * bp(noise(), 60, 220) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 0.05 * t)))
# distant site: reversing alarm, far hammer
for at in (3.0, 47.0, 112.0):
    n = int(2.4 * SR); tt = np.arange(n) / SR
    beepr = np.sin(2 * np.pi * 1150 * tt) * ((tt % 0.8) < 0.4) * np.hanning(n)
    sfx.add(bp(beepr, 800, 1600), 0.006, 0.7, int(at * SR))
for k in range(40):
    at = 2 + k * 4.3 + rng.uniform(0, 2)
    n = int(0.15 * SR); tt = np.arange(n) / SR
    sfx.add(bp(rng.standard_normal(n), 600, 3000) * np.exp(-tt * 40), 0.01, -0.7, int(at * SR))
for bt in (0.9, 2.4, 10.5, 12.1, 170.0, 171.4):
    n = int(0.12 * SR); tt = np.arange(n) / SR
    sfx.add(np.sin(2 * np.pi * (3200 + 1800 * np.sin(tt * 60)) * tt) * np.hanning(n), 0.008, 0.6, int(bt * SR))
sfx.add(amb * (1 - 0.75 * ins), 1.0)

# ------------------------------------------------------------------ engine
ENG_ON, ENG_OFF, CRANK0 = anim2.ENGINE_ON, anim2.ENGINE_OFF, anim2.CRANK_T0
run = ((t >= ENG_ON) & (t < ENG_OFF)).astype(float)
spin_down = np.exp(-np.clip(t - ENG_OFF, 0, None) / 0.5) * (t >= ENG_OFF) * (t < ENG_OFF + 2.5)
rpm = run * (800 + 1000 * per_sample(thr)) + spin_down * 800 * (1 - np.clip((t - ENG_OFF) / 1.6, 0, 1))
flare = np.exp(-np.clip(t - ENG_ON, 0, None) / 0.6) * (t >= ENG_ON) * run
rpm = rpm + 900 * flare
load = per_sample(np.clip(np.abs(sw_v) / 0.42 + np.abs(arm_v) / 0.42 + np.abs(boom_v) / 0.16 +
                          np.abs(bkt_v) / 0.95 + (np.abs(vL) + np.abs(vR)) / 1.1, 0, 1.5))
rpm = rpm * (1 - 0.06 * load) * (0.55 + 0.45 * TS)       # slow-mo drops the pitch
fire = rpm / 60 * 3
phase = 2 * np.pi * np.cumsum(fire) / SR
eng = np.zeros(N)
for h, a in ((0.5, 0.5), (1, 1.0), (2, 0.55), (3, 0.35), (4, 0.22), (6, 0.12), (8, 0.06)):
    eng += a * np.sin(h * phase + rng.uniform(0, 6))
pul = 0.5 + 0.5 * np.sin(phase)
eng += 0.9 * bp(noise(), 80, 900) * pul ** 3 + 0.25 * bp(noise(), 1500, 5000) * pul ** 4
on = np.clip((t - ENG_ON) / 0.15, 0, 1) * (run + spin_down)
lvl = on * (0.55 + 0.25 * flare + 0.25 * load + 0.2 * per_sample(thr))
eng *= lvl
turbo = np.sin(2 * np.pi * np.cumsum(2600 + 3.0 * np.maximum(rpm - 800, 0)) / SR) * on * 0.04 * (0.5 + load)
eng_ext = eng + turbo
eng_int = lp(eng, 520) * 1.25 + lp(bp(noise(), 30, 90), 120) * on * 0.25
cm = ((t >= CRANK0) & (t < ENG_ON)).astype(float)
crank = ((np.sin(2 * np.pi * 7.5 * t) > 0.2) * bp(noise(), 120, 700) * 0.9 + 0.3 * np.sin(2 * np.pi * 1100 * t)) * cm
display_hum = ((t >= anim2.DISPLAY_ON) & (t < ENG_OFF + 0.2)) * 0.015 * np.sin(2 * np.pi * 120 * t)

# ------------------------------------------------------------------ hydraulics
fl = lambda v, ref: per_sample(np.clip(np.abs(v) / ref, 0, 1))
hy = np.zeros(N)
wf = 420 + 140 * load
hy += (0.35 * np.sin(2 * np.pi * np.cumsum(wf) / SR) + 0.15 * np.sin(2 * np.pi * np.cumsum(wf * 2.01) / SR)) * np.minimum(load, 1)
for v, ref, lo, hi, gg in ((arm_v, 0.42, 900, 3200, 0.5), (boom_v, 0.16, 700, 2600, 0.55), (bkt_v, 0.95, 1200, 4200, 0.45),
                           (sw_v, 0.42, 500, 1800, 0.35)):
    hy += gg * bp(noise(), lo, hi) * fl(v, ref)
swe = fl(sw_v, 0.42)
slew = (0.5 * np.sin(2 * np.pi * np.cumsum(90 + 60 * swe) / SR) + 0.6 * bp(noise(), 40, 160)) * swe


def knock_events(v, ref):
    e = np.clip(np.abs(v) / ref, 0, 1)
    up = np.where((e[1:] > 0.15) & (e[:-1] <= 0.15))[0]
    dn = np.where((e[1:] < 0.15) & (e[:-1] >= 0.15))[0]
    return list(up) + list(dn)


for v, ref in ((arm_v, 0.42), (boom_v, 0.16), (bkt_v, 0.95), (sw_v, 0.42)):
    for fi in knock_events(v, ref):
        n = int(0.25 * SR); tt = np.arange(n) / SR
        k = (np.sin(2 * np.pi * 95 * tt) * 0.8 + bp(rng.standard_normal(n), 300, 2500) * 0.4) * np.exp(-tt * 18)
        sfx.add(k, 0.05 * (0.45 if interior[fi] else 1.0), 0.1, int(fi / FPS * SR))

# ------------------------------------------------------------------ tracks
PITCH = machine.LOOP_LEN / machine.N_SHOES
for off, pan in ((offL, -0.4), (offR, 0.4)):
    o = per_sample(off)
    links = np.floor(o / PITCH)
    hits = np.where(np.diff(links) != 0)[0]
    n = int(0.09 * SR); tt = np.arange(n) / SR
    for h in hits:
        clank = (bp(rng.standard_normal(n), 900, 4200) * 0.7 + np.sin(2 * np.pi * rng.uniform(380, 520) * tt) * 0.5) * np.exp(-tt * 55)
        fi = min(int(h / SR * FPS), F - 1)
        sfx.add(clank, 0.11 * (0.4 if interior[fi] else 1.0), pan, h)
    spd = np.clip(np.abs(np.gradient(o) * SR) / 0.8, 0, 1)
    sfx.add((lp(noise(), 350) * 0.12 + bp(noise(), 150, 600) * 0.08) * spd * (1 - 0.5 * ins), 1.0, pan)

# ------------------------------------------------------------------ digging: bucket into soil, scrape, load
def soil_scrape(t0, t1, gain):
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR
    envl = np.sin(np.pi * tt / (t1 - t0)) ** 0.6
    grit = bp(rng.standard_normal(n), 250, 2500) * envl
    crunch = np.zeros(n)
    for _ in range(int((t1 - t0) * 45)):
        p = rng.integers(0, max(1, n - 2000)); m = int(rng.uniform(0.01, 0.04) * SR)
        crunch[p:p + m] += bp(rng.standard_normal(m), 800, 5000) * np.exp(-np.arange(m) / SR * 90) * rng.uniform(0.3, 1)
    rumble = lp(rng.standard_normal(n), 140) * envl * 1.5
    sfx.add(grit * 0.5 + crunch * 0.6 + rumble, gain, 0.0, int(t0 * SR))


soil_scrape(135.3, 136.3, 0.12)    # teeth meet the ground
soil_scrape(137.6, 139.1, 0.3)     # curl + drag = the dig
soil_scrape(159.9, 162.3, 0.05)    # bucket set down at shutdown (light)
# soil trickle as the loaded bucket lifts
n = int(1.6 * SR); tt = np.arange(n) / SR
sfx.add(bp(rng.standard_normal(n), 1500, 6000) * np.exp(-tt * 2.5) * (rng.random(n) > 0.85), 0.08, 0.1, int(139.2 * SR))

# ------------------------------------------------------------------ dump: pour + clump impacts in slowed world time
REL = anim2.dump_release()
WT = np.array([anim2.world_time(x) for x in ft])
w_of = lambda tf: np.interp(tf, ft, WT)
tf_of = lambda w: float(np.interp(w, WT, ft))
w0 = w_of(REL)
pour_t1 = tf_of(w0 + 0.9)
n = int((pour_t1 - REL) * SR); tt = np.arange(n) / SR
pour = lp(rng.standard_normal(n), 700) * np.sin(np.pi * tt / (pour_t1 - REL)) ** 0.7
sfx.add(pour, 0.32, -0.1, int(REL * SR))
for i in range(24):
    land = tf_of(w0 + 0.04 * i + rng.uniform(0.62, 0.85))
    m = int(0.5 * SR); t2 = np.arange(m) / SR
    slow = float(np.interp(land, ft, ts))
    f0 = rng.uniform(55, 90) * (0.65 + 0.35 * slow)
    thud = (np.sin(2 * np.pi * f0 * t2) * 0.9 + lp(rng.standard_normal(m), 700 * (0.5 + 0.5 * slow)) * 0.8) * np.exp(-t2 * 14 * slow)
    splat = bp(rng.standard_normal(m), 300, 2200) * np.exp(-t2 * 28) * 0.5
    sfx.add(thud + splat, 0.2 if i < 14 else 0.08, rng.uniform(-0.3, 0.3), int(land * SR))

# ------------------------------------------------------------------ controls, UI, foley
def click(at, gain=0.2, f=2200, dec=120, pan=0.0):
    n = int(0.06 * SR); tt = np.arange(n) / SR
    sfx.add((np.sin(2 * np.pi * f * tt) * 0.5 + bp(rng.standard_normal(n), 1500, 8000) * 0.6) * np.exp(-tt * dec), gain, pan, int(at * SR))


def clunk(at, gain=0.35):
    n = int(0.3 * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 140 * tt) + 0.5 * np.sin(2 * np.pi * 410 * tt) + bp(rng.standard_normal(n), 300, 3000) * 0.5) * np.exp(-tt * 22)
    sfx.add(s, gain, -0.2, int(at * SR))


def beep(at, f=1800, dur=0.12, gain=0.07):
    n = int(dur * SR); tt = np.arange(n) / SR
    sfx.add(np.sin(2 * np.pi * f * tt) * np.minimum(1, np.minimum(tt / 0.005, (dur - tt) / 0.01)), gain, 0.3, int(at * SR))


def glove(at, gain=0.05, dur=0.35):
    n = int(dur * SR); tt = np.arange(n) / SR
    sfx.add(bp(rng.standard_normal(n), 500, 4000) * np.sin(np.pi * tt / dur) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt)), gain, 0.0, int(at * SR))


# door + belt
clunk(20.45, 0.25); clunk(23.95, 0.45)
click(22.6, 0.22, 1400, 90); click(22.66, 0.18, 2600, 140)   # buckle
# hands reaching for controls (glove rustle)
for t0, t1, side, ctrl, _ in anim2.HANDS:
    glove(t0 + 0.05, 0.045 if INTERIOR.get(anim2.shot_at(t0 + 0.1)[1]['name'], 0) else 0.0)
# start sequence
for at in (58.55, 61.55, 167.4):
    click(at, 0.25, 1600)
beep(anim2.DISPLAY_ON + 0.05, 1500, 0.1); beep(anim2.DISPLAY_ON + 0.2, 2000, 0.14)
beep(anim2.DISPLAY_MAIN, 2400, 0.08, 0.05)
# throttle detents (up and down)
for k in range(8):
    click(66.4 + k * 0.24, 0.06, 3200, 200, 0.3)
for k in range(6):
    click(164.05 + k * 0.15, 0.05, 3000, 200, 0.3)
# isolation lever: down (live) and up (isolated)
clunk(76.55, 0.42); beep(76.75, 2400, 0.08, 0.05)
clunk(166.55, 0.38)
# mistake: lever push with no response -> dry rattle only
glove(71.05, 0.07, 0.5)
# display tap (rabbit)
click(anim2.RABBIT_AT - 0.05, 0.12, 2600); beep(anim2.RABBIT_AT, 2200, 0.09); beep(anim2.RABBIT_AT + 0.15, 2900, 0.12)
# joystick rubber boot creaks at movement starts
for keys in (anim2.L_STICK_X, anim2.L_STICK_Y, anim2.R_STICK_X, anim2.R_STICK_Y, anim2.TRAVEL_L, anim2.TRAVEL_R):
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if abs(vb - va) > 0.4 and tb - ta < 0.6:
            n = int(0.18 * SR); tt = np.arange(n) / SR
            cr = bp(rng.standard_normal(n), 400, 1800) * np.exp(-tt * 25) * (0.5 + 0.5 * np.sin(2 * np.pi * 37 * tt))
            fi = min(int(ta * FPS), F - 1)
            sfx.add(cr, 0.05 * interior[fi] + 0.008, 0.0, int(ta * SR))

# ------------------------------------------------------------------ transitions: air whoosh at interior/exterior cuts, slow-mo drop
cuts = np.where(np.diff(shot_i) != 0)[0]
for fi in cuts:
    if abs(interior[fi] - interior[fi + 1]) < 0.3:
        continue
    n = int(0.6 * SR); tt = np.arange(n) / SR
    sfx.add(bp(rng.standard_normal(n), 300, 3000) * np.sin(np.pi * tt / 0.6) ** 2, 0.03, 0.0, int((fi + 1) / FPS * SR) - n // 2)
for a, b, _ in anim2.SLOWMO:
    n = int(1.4 * SR); tt = np.arange(n) / SR
    sweep = np.sin(2 * np.pi * np.cumsum(np.linspace(160, 40, n)) / SR) * np.exp(-tt * 2.2)
    sfx.add(sweep + 0.3 * lp(rng.standard_normal(n), 300) * np.exp(-tt * 4), 0.12, 0.0, int(a * SR))
    sfx.add(bp(rng.standard_normal(int(0.8 * SR)), 400, 4000)[::-1] * np.linspace(0, 1, int(0.8 * SR)) ** 2, 0.04, 0.0, int((b - 0.6) * SR))

# ------------------------------------------------------------------ machine bus with cab filter + slow-mo muffle
mech_ext = eng_ext + 0.55 * hy + slew + crank * 0.6
mech_int = eng_int + 0.35 * lp(hy, 1800) + 0.8 * lp(slew, 400) + lp(crank, 900) * 0.7
mech = mech_ext * (1 - ins) * 0.085 + mech_int * ins * 0.1 + display_hum * ins
slow_amt = 1 - TS
mech = mech * (1 - slow_amt) + lp(mech, 500) * slow_amt * 1.3
sfx.add(mech, 1.0)

# ================================================================== SCORE (original, procedural)
BPM = 96
BEAT = 60 / BPM
midi = lambda m: 440 * 2 ** ((m - 69) / 12)


def pad_voice(f, t0, t1, gain, bright=1.0, att=1.2, rel=1.6):
    n = int((t1 - t0 + rel) * SR); tt = np.arange(n) / SR
    env = np.minimum(1, tt / att) * np.clip((t1 - t0 + rel - tt) / rel, 0, 1)
    s = np.zeros(n)
    for det in (-0.004, 0.0, 0.0045):
        ph = rng.uniform(0, 6)
        for h in range(1, 9):
            s += np.sin(2 * np.pi * f * (1 + det) * h * tt + ph * h) / h * (bright ** (h - 1))
    s = lp(s, 900 + 1400 * bright)
    mus.add(s * env, gain, rng.uniform(-0.35, 0.35), int(t0 * SR))


def pluck(f, at, gain, dec=2.2, pan=0.0):
    n = int(2.5 * SR); tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * h * tt) * a * np.exp(-tt * dec * h ** 0.7) for h, a in ((1, 1), (2, 0.45), (3, 0.22), (4, 0.12), (6, 0.05)))
    s *= np.minimum(1, tt / 0.004)
    mus.add(s, gain, pan, int(at * SR))


def lf_hit(at, gain=0.5):
    n = int(2.2 * SR); tt = np.arange(n) / SR
    f = 62 * np.exp(-tt * 1.4) + 30
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.8) + lp(rng.standard_normal(n), 220) * np.exp(-tt * 9) * 0.5
    mus.add(s, gain, 0.0, int(at * SR))


def riser(t_hit, dur=1.6, gain=0.06):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 500, 6000) * (tt / dur) ** 2.5
    mus.add(s, gain, 0.0, int((t_hit - dur) * SR))


def bass_pulse(f, t0, t1, gain, sub=8):
    """8th-note (sub=2 per beat) or 16th pulse, filtered saw."""
    step = BEAT / (sub / 4)
    k = int(math.ceil(t0 / step))
    while k * step < t1:
        at = k * step
        n = int(step * 0.9 * SR); tt = np.arange(n) / SR
        s = sum(np.sin(2 * np.pi * f * h * tt) / h for h in range(1, 7)) * np.exp(-tt * 7)
        accent = 1.0 if k % 2 == 0 else 0.7
        mus.add(lp(s, 500), gain * accent, 0.0, int(at * SR))
        k += 1


def kick(at, gain):
    n = int(0.5 * SR); tt = np.arange(n) / SR
    f = 110 * np.exp(-tt * 25) + 45
    mus.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7), gain, 0.0, int(at * SR))


def tick(at, gain):
    n = int(0.05 * SR); tt = np.arange(n) / SR
    mus.add(hp(rng.standard_normal(n), 6000) * np.exp(-tt * 90), gain, 0.3, int(at * SR))


# chords (D minor world): Dm, Bb, F, C, Gm, A
CH = {'Dm': (50, 57, 62, 65), 'Bb': (46, 53, 58, 62), 'F': (41, 53, 57, 60), 'C': (48, 55, 60, 64),
      'Gm': (43, 55, 58, 62), 'A': (45, 57, 61, 64), 'D': (50, 57, 62, 66)}
PROG = ['Dm', 'Bb', 'F', 'C']
SEG = 8 * BEAT    # 2 bars per chord = 5 s
# sections: (t0, t1, intensity 0..1)
SECTIONS = [(0.0, 24.0, 0.25), (24.0, 57.5, 0.4), (57.5, 70.0, 0.5), (70.0, 101.0, 0.7), (101.0, 125.5, 0.75),
            (125.5, 153.5, 0.9), (153.5, 168.5, 0.55), (168.5, 178.0, 1.0), (178.0, 180.5, 0.4)]


def intensity(x):
    for a, b, v in SECTIONS:
        if a <= x < b:
            return v
    return 0.3


ci = 0
x = 0.5
while x < 168.5:
    name = PROG[ci % 4]
    it = intensity(x)
    for m in CH[name]:
        pad_voice(midi(m), x, x + SEG, 0.016 * (0.7 + 0.5 * it), bright=0.45 + 0.35 * it)
    pad_voice(midi(CH[name][0] - 12), x, x + SEG, 0.02 * it)                       # sub
    if x >= 24:
        bass_pulse(midi(CH[name][0] - 12), max(x, 24.5), x + SEG, 0.03 * it, sub=8 if it < 0.85 else 16)
    if x >= 70:
        for b in range(8):
            kick(x + b * BEAT, 0.07 * it)
            tick(x + b * BEAT + BEAT / 2, 0.012 * it)
    # plucked motif (D minor pentatonic arpeggio), sparse early, denser later
    motif = [62, 65, 69, 72, 69, 65, 67, 64]
    root_shift = CH[name][0] - 50
    every = 2 if it < 0.5 else 1
    for b in range(0, 8, every):
        pluck(midi(motif[b] + root_shift + 12), x + b * BEAT, 0.02 * (0.5 + it), pan=0.4 if b % 2 else -0.4)
    x += SEG
    ci += 1
# finale: resolve Bb -> C -> D major, swelling under recap, then sustained under disclaimer/end card
fin = [('Bb', 168.5, 172.0), ('C', 172.0, 174.5), ('D', 174.5, 180.5)]
for name, a, b in fin:
    for m in CH[name]:
        pad_voice(midi(m), a, b, 0.024, bright=0.75, att=0.8, rel=1.2)
        pad_voice(midi(m + 12), a, b, 0.01, bright=0.6, att=1.0, rel=1.2)
    pad_voice(midi(CH[name][0] - 12), a, b, 0.03, bright=0.4)
for k, m in enumerate([74, 78, 81, 86]):
    pluck(midi(m), 178.3 + k * 0.32, 0.03, dec=1.2)
# hits + risers at the big moments
for h, gn in ((4.9, 0.4), (24.0, 0.25), (57.5, 0.25), (62.6, 0.45), (70.0, 0.35), (101.0, 0.3), (125.5, 0.4), (168.5, 0.5)):
    riser(h, 1.4, 0.05)
    lf_hit(h, gn)
lf_hit(96.5, 0.3); lf_hit(145.5, 0.3)     # slow-mo
# score dips: silence under the mistake beat (tension), duck under engine start
duck = np.ones(N)
for a, b, d in ((71.0, 73.2, 0.35), (61.5, 63.4, 0.5)):
    m = (t >= a) & (t < b)
    duck[m] = d
duck = lp(duck, 3)
mus.x *= duck[:, None]
music_fade = np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)
mus.x *= music_fade[:, None]
sfx.x *= np.clip((DUR - t) / 2.5, 0, 1)[:, None]


def write(path, x):
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
# normalise stems (soft limiter), then mix with the music sitting under the sound design
def soft(x, drive=1.5):
    p = np.max(np.abs(x)) + 1e-9
    return np.tanh(x / p * drive) / math.tanh(drive) * 0.89


S_ = soft(sfx.x); M_ = soft(mus.x, 1.2)
write(os.path.join(HERE, 'out', 'v2_sfx.wav'), S_)
write(os.path.join(HERE, 'out', 'v2_music.wav'), M_)
mix = soft(S_ * 0.85 + M_ * 0.42, 1.3)
write(os.path.join(HERE, 'out', 'v2_mix.wav'), mix)
print('wrote v2 stems', N / SR, 's')
