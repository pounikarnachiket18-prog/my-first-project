"""Procedural sound design, driven by the same timeline as the animation (blender/anim.py).

Layers: site ambience + wind, low documentary drone, diesel engine (start crank -> catch -> idle,
throttle-dependent RPM, load under hydraulics), hydraulic pump whine + flow hiss per function,
slew gear rumble, track clank rate = travel speed / shoe pitch, control clicks/clunks, display
beeps, bucket dump mud slide + clump impacts. Interior shots get a muffled cab filter.

Output: audio/out/sfx_mix.wav (48 kHz stereo)."""
import os, sys, math, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'blender'))
import bpy  # noqa: E402,F401  (provides mathutils)
import anim, machine  # noqa: E402

SR = 48000
DUR = anim.DURATION
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(11)


def onepole_lp(x, fc):
    a = math.exp(-2 * math.pi * fc / SR)
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)


try:
    from scipy.signal import butter, sosfilt, lfilter
except ImportError:  # pragma: no cover
    raise SystemExit('pip install scipy')


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), x)


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'lowpass', fs=SR, output='sos'), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'highpass', fs=SR, output='sos'), x)


def env_from_frames(vals):
    """per-frame values -> per-sample (linear interp)."""
    fr = np.arange(len(vals)) / anim.FPS
    return np.interp(t, fr, vals)


def noise(n=N):
    return rng.standard_normal(n)


# ------------------------------------------------------------------ timeline data per frame
F = anim.FRAMES + 1
frames_t = np.arange(F) / anim.FPS
MS = [anim.machine_state(ft) for ft in frames_t]
sw_v = np.array([m['sw_v'] for m in MS])
arm_v = np.array([m['arm_v'] for m in MS])
boom_v = np.array([m['boom_v'] for m in MS])
bkt_v = np.array([m['bkt_v'] for m in MS])
vL = np.array([m['vL'] for m in MS])
vR = np.array([m['vR'] for m in MS])
offL = np.array([m['offL'] for m in MS])
offR = np.array([m['offR'] for m in MS])
thr = np.array([anim.track(anim.THROTTLE, ft) for ft in frames_t])
interior = np.array([1.0 if anim.camera(ft)[0] == 'U' else 0.0 for ft in frames_t])
shot_idx = np.array([anim.camera(ft)[5] for ft in frames_t])

out = np.zeros((N, 2))


def add(sig, gain=1.0, pan=0.0, start=0):
    sig = np.asarray(sig) * gain
    L = math.cos((pan + 1) * math.pi / 4)
    R = math.sin((pan + 1) * math.pi / 4)
    end = min(N, start + len(sig))
    out[start:end, 0] += sig[:end - start] * L * 1.414
    out[start:end, 1] += sig[:end - start] * R * 1.414


# ------------------------------------------------------------------ ambience
wind = lp(noise(), 400) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t + 1.3)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.23 * t))
add(wind, 0.09, -0.2)
add(lp(noise(), 600), 0.05, 0.3)
site = bp(noise(), 60, 220) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 0.05 * t)))  # distant machinery
add(site, 0.05)
# a couple of distant birds early
for bt in (0.6, 2.2, 13.5, 24.0):
    n = int(0.12 * SR)
    tt = np.arange(n) / SR
    chirp = np.sin(2 * np.pi * (3200 + 1800 * np.sin(tt * 60)) * tt) * np.hanning(n)
    add(chirp, 0.008, 0.6, int(bt * SR))

# documentary drone (very subtle, swells at section starts)
drone = (np.sin(2 * np.pi * 55 * t) * 0.6 + np.sin(2 * np.pi * 82.4 * t + 1) * 0.35 + np.sin(2 * np.pi * 110.2 * t) * 0.2)
drone *= 0.55 + 0.45 * np.sin(2 * np.pi * t / 19.0) ** 2
drone = lp(drone + 0.15 * lp(noise(), 200), 300)
fadein = np.clip(t / 2.0, 0, 1) * np.clip((DUR - t) / 2.5, 0, 1)
add(drone * fadein, 0.05)

# ------------------------------------------------------------------ engine
eng_on = anim.ENGINE_ON
rpm = np.where(t < eng_on, 0.0, 800 + 900 * env_from_frames(thr))
# catch + rev flare on start
flare = np.exp(-np.clip(t - eng_on, 0, None) / 0.6) * (t >= eng_on)
rpm = rpm + 900 * flare
hyd_load = env_from_frames(np.clip(np.abs(sw_v) / 0.42 + np.abs(arm_v) / 0.42 + np.abs(boom_v) / 0.16 +
                                   np.abs(bkt_v) / 0.95 + (np.abs(vL) + np.abs(vR)) / 1.1, 0, 1.5))
rpm = rpm * (1 - 0.06 * hyd_load * (rpm > 0))
fire = rpm / 60 * 3  # 6-cyl four-stroke firing frequency
phase = 2 * np.pi * np.cumsum(fire) / SR
eng = np.zeros(N)
for h, a in ((0.5, 0.5), (1, 1.0), (2, 0.55), (3, 0.35), (4, 0.22), (6, 0.12), (8, 0.06)):
    eng += a * np.sin(h * phase + rng.uniform(0, 6))
pulse = 0.5 + 0.5 * np.sin(phase)
eng += 0.9 * bp(noise(), 80, 900) * pulse ** 3
eng += 0.25 * bp(noise(), 1500, 5000) * pulse ** 4  # injector / valve tick
on = np.clip((t - eng_on) / 0.15, 0, 1)
level = on * (0.55 + 0.25 * flare + 0.25 * hyd_load + 0.2 * env_from_frames(thr))
eng = eng * level
# turbo whistle rises with rpm
turbo = np.sin(2 * np.pi * np.cumsum(2600 + 3.0 * (rpm - 800)) / SR) * on * (rpm > 0) * 0.04 * (0.5 + hyd_load)
eng_ext = eng + turbo
eng_int = lp(eng, 520, 2) * 1.25 + lp(bp(noise(), 30, 90), 120) * on * 0.25  # cab boom
# crank (starter motor) during the long press until catch
crank_t0, crank_t1 = 32.75, eng_on
cm = (t >= crank_t0) & (t < crank_t1)
crank = (np.sin(2 * np.pi * 7.5 * t) > 0.2).astype(float) * bp(noise(), 120, 700) * 0.9
crank += 0.3 * np.sin(2 * np.pi * np.cumsum(np.full(N, 1100.0)) / SR)
crank = crank * cm * np.clip((t - crank_t0) / 0.1, 0, 1)
power_on_hum = (t >= anim.POWER_ON) * 0.02 * np.sin(2 * np.pi * 120 * t)

# ------------------------------------------------------------------ hydraulics
def flow_env(v, ref):
    return env_from_frames(np.clip(np.abs(v) / ref, 0, 1))

hy = np.zeros(N)
whine_f = 420 + 140 * hyd_load
hy += 0.35 * np.sin(2 * np.pi * np.cumsum(whine_f) / SR) * hyd_load
hy += 0.15 * np.sin(2 * np.pi * np.cumsum(whine_f * 2.01) / SR) * hyd_load
for v, ref, lo, hi, g in ((arm_v, 0.42, 900, 3200, 0.5), (boom_v, 0.16, 700, 2600, 0.55),
                          (bkt_v, 0.95, 1200, 4200, 0.45), (sw_v, 0.42, 500, 1800, 0.35)):
    e = flow_env(v, ref)
    hy += g * bp(noise(), lo, hi) * e
# slew motor + gear rumble
sw = flow_env(sw_v, 0.42)
slew = (0.5 * np.sin(2 * np.pi * np.cumsum(90 + 60 * sw) / SR) + 0.6 * bp(noise(), 40, 160)) * sw
# cylinder end/start knocks when a function starts/stops (derivative of flow)
def knocks(v, ref, gain):
    e = np.clip(np.abs(v) / ref, 0, 1)
    d = np.diff(e, prepend=0)
    idx = np.where((np.abs(d) > 0.06) & (np.abs(np.diff(e, prepend=0, n=1)) > 0))[0]
    last = -99
    for fi in idx:
        if fi - last < 12:
            continue
        last = fi
        n = int(0.25 * SR)
        tt = np.arange(n) / SR
        k = (np.sin(2 * np.pi * 95 * tt) * 0.8 + bp(rng.standard_normal(n), 300, 2500) * 0.4) * np.exp(-tt * 18)
        add(k, gain * (0.4 if interior[fi] else 1.0), 0.1, int(fi / anim.FPS * SR))

for v, ref in ((arm_v, 0.42), (boom_v, 0.16), (bkt_v, 0.95), (sw_v, 0.42)):
    knocks(v, ref, 0.06)

# ------------------------------------------------------------------ tracks
PITCH = machine.LOOP_LEN / machine.N_SHOES
for off, pan in ((offL, -0.4), (offR, 0.4)):
    o = env_from_frames(off)
    links = np.floor(o / PITCH)
    hits = np.where(np.diff(links) != 0)[0]
    n = int(0.09 * SR)
    tt = np.arange(n) / SR
    for hi_ in hits:
        clank = (bp(rng.standard_normal(n), 900, 4200) * 0.7 + np.sin(2 * np.pi * rng.uniform(380, 520) * tt) * 0.5) * np.exp(-tt * 55)
        fi = int(hi_ / SR * anim.FPS)
        g = 0.12 * (0.45 if interior[min(fi, F - 1)] else 1.0)
        add(clank, g, pan, hi_)
    spd = np.abs(np.gradient(o) * SR)
    squelch = lp(noise(), 350) * np.clip(spd / 0.8, 0, 1)
    add(squelch, 0.12, pan)
    grind = bp(noise(), 150, 600) * np.clip(spd / 0.8, 0, 1)
    add(grind, 0.08, pan)

# ------------------------------------------------------------------ controls / UI
def click(at, gain=0.2, f=2200, dec=120, pan=0.0):
    n = int(0.06 * SR)
    tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * tt) * 0.5 + bp(rng.standard_normal(n), 1500, 8000) * 0.6) * np.exp(-tt * dec)
    add(s, gain, pan, int(at * SR))


def clunk(at, gain=0.35):
    n = int(0.3 * SR)
    tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 140 * tt) + 0.5 * np.sin(2 * np.pi * 410 * tt) + bp(rng.standard_normal(n), 300, 3000) * 0.5) * np.exp(-tt * 22)
    add(s, gain, -0.2, int(at * SR))


def beep(at, f=1800, dur=0.12, gain=0.08):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * tt) * np.minimum(1, np.minimum(tt / 0.005, (dur - tt) / 0.01))
    add(s, gain, 0.3, int(at * SR))


for a in (31.12, 32.72):
    click(a, 0.25, 1600)
click(31.52, 0.15, 1300)
click(36.02, 0.18, 1300)
beep(anim.POWER_ON + 0.05, 1500, 0.1)
beep(anim.POWER_ON + 0.2, 2000, 0.14)
# throttle detent ticks
for k in range(8):
    click(39.7 + k * 0.24, 0.07, 3200, 200, 0.3)
clunk(48.35, 0.4)          # safety lock lever seats
beep(48.5, 2400, 0.08, 0.05)
click(96.95, 0.12, 2600)   # screen tap
beep(97.0, 2200, 0.09)
beep(97.15, 2900, 0.12)
# joystick / lever rubber boot creaks at movement starts
for keys in (anim.L_STICK_X, anim.L_STICK_Y, anim.R_STICK_X, anim.R_STICK_Y, anim.TRAVEL_L):
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if abs(vb - va) > 0.4 and tb - ta < 0.6:
            n = int(0.18 * SR)
            tt = np.arange(n) / SR
            cr = bp(rng.standard_normal(n), 400, 1800) * np.exp(-tt * 25) * (0.5 + 0.5 * np.sin(2 * np.pi * 37 * tt))
            fi = min(int(ta * anim.FPS), F - 1)
            add(cr, 0.05 if interior[fi] else 0.015, 0.0, int(ta * SR))

# ------------------------------------------------------------------ bucket dump: mud slide + clump impacts
d0 = anim.DUMP_T0
n = int(0.9 * SR)
tt = np.arange(n) / SR
slide = lp(rng.standard_normal(n), 900) * np.sin(np.pi * tt / 0.9) ** 0.7
add(slide, 0.35, -0.1, int(d0 * SR))
for i in range(14):
    msr = anim.machine_state(d0 + 0.05 * i)
    kr = machine.kinematics(msr['boom'], msr['arm'], msr['arm'] + msr['rel'])
    mouth_v = (kr['K'][1] + kr['tip'][1]) / 2
    z0 = machine.FOOT[1] + machine.SLEW_Z + mouth_v
    a, b, c = -4.9, 0.3, z0 - 0.02
    tl = (-b - math.sqrt(b * b - 4 * a * c)) / (2 * a)
    at = d0 + 0.05 * i + tl
    m = int(0.35 * SR)
    t2 = np.arange(m) / SR
    thud = (np.sin(2 * np.pi * rng.uniform(55, 90) * t2) * 0.9 + lp(rng.standard_normal(m), 700) * 0.8) * np.exp(-t2 * 16)
    splat = bp(rng.standard_normal(m), 300, 2200) * np.exp(-t2 * 30) * 0.5
    add(thud + splat, 0.22, rng.uniform(-0.3, 0.3), int(at * SR))

# ------------------------------------------------------------------ shot transitions: soft air whoosh at cuts
cuts = np.where(np.diff(shot_idx) != 0)[0]
for fi in cuts:
    if interior[fi] == interior[fi + 1]:
        continue
    n = int(0.6 * SR)
    tt = np.arange(n) / SR
    w = bp(rng.standard_normal(n), 300, 3000) * np.sin(np.pi * tt / 0.6) ** 2
    add(w, 0.035, 0.0, max(0, int((fi + 1) / anim.FPS * SR) - n // 2))

# ------------------------------------------------------------------ engine + hydraulics with cab filter
ins = env_from_frames(interior)
ins = lp(ins, 8)  # smooth crossfade at cuts
mech_ext = eng_ext + 0.55 * hy + slew + crank * 0.6
mech_int = eng_int + 0.35 * lp(hy, 1800) + 0.8 * lp(slew, 400) + lp(crank, 900) * 0.7
mech = mech_ext * (1 - ins) * 0.085 + mech_int * ins * 0.1 + power_on_hum
add(mech, 1.0)

# end: let everything decay under the end card
fade = np.clip((DUR - t) / 1.8, 0, 1)
out *= fade[:, None]
# gentle bus compression + limiter
peak = np.max(np.abs(out))
out = np.tanh(out / max(peak, 1e-6) * 1.6) / math.tanh(1.6) * 0.8
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
path = os.path.join(HERE, 'out', 'sfx_mix.wav')
with wave.open(path, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
print('wrote', path, out.shape[0] / SR, 's')
