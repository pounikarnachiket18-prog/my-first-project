"""Score + sound design for SMS reel v2. Every cue comes from src/sms2/cues.json,
so sound lands on the exact frame the picture does.

Usage: python3 tools/make_audio2.py out/sms2_audio.wav
All music is synthesised here; impacts also use the user's own Flow clips.
"""
import json
import subprocess
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
DUR = 2372 / 30  # 79.07 s: outro holds until the meme line finishes
N = int(SR * DUR)
rng = np.random.default_rng(11)
C = json.load(open("src/sms2/cues.json"))
F = lambda fr: fr / 30.0  # frame -> seconds

MUS_L, MUS_R = np.zeros(N), np.zeros(N)
SFX_L, SFX_R = np.zeros(N), np.zeros(N)


def t_(d):
    return np.arange(int(SR * d)) / SR


def lp(x, hz, o=2):
    return sosfilt(butter(o, hz, "low", fs=SR, output="sos"), x)


def hp(x, hz, o=2):
    return sosfilt(butter(o, hz, "high", fs=SR, output="sos"), x)


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)


def env(n, a, r=None):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    if r:
        nr = max(1, int(r * SR))
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def put(sig, at, gain=1.0, pan=0.0, bus="sfx"):
    i = int(at * SR)
    if i >= N or i < 0:
        return
    sig = sig[: N - i]
    L, R = (SFX_L, SFX_R) if bus == "sfx" else (MUS_L, MUS_R)
    L[i : i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 - pan))
    R[i : i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 + pan))


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def tone(f, d, harm=6, det=0.003, a=0.8, r=1.2, vib=0.0):
    t = t_(d)
    s = np.zeros_like(t)
    for v in (-1, 1):
        ph = 2 * np.pi * f * (1 + v * det) * t + vib * np.sin(2 * np.pi * 5 * t)
        for k in range(1, harm + 1):
            s += np.sin(k * ph + rng.uniform(0, 6.28)) / k
    return s * env(len(t), a, r) / (harm * 1.5)


def noise(d):
    return rng.standard_normal(int(SR * d))


# ---------------- SFX library ----------------
def buzz(d=0.4):
    t = t_(d)
    s = np.sign(np.sin(2 * np.pi * 165 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * t)))
    return lp(s, 900) * env(len(t), 0.01, 0.05)


def ding(f1=1318.5, f2=1760.0, d=0.9, muffled=False):
    t = t_(d)
    s = np.sin(2 * np.pi * f1 * t) * np.exp(-t * 6)
    s2 = np.zeros_like(t)
    o = int(0.085 * SR)
    s2[o:] = (np.sin(2 * np.pi * f2 * t) * np.exp(-t * 5))[: len(t) - o]
    out = (s + s2) * env(len(t), 0.003)
    return lp(out, 1200) if muffled else out


def whoosh(d=0.7, lo=300, hi=4000, up=True):
    t = t_(d)
    nz = noise(d)
    out = np.zeros_like(t)
    steps = 24
    for k in range(steps):
        a, b = k * len(t) // steps, (k + 1) * len(t) // steps
        p = k / steps if up else 1 - k / steps
        c = lo + (hi - lo) * p
        out[a:b] = bp(nz[a:b], c * 0.6, min(c * 1.6, 20000))
    return out * np.sin(np.pi * np.linspace(0, 1, len(t))) ** 1.5


def boom(d=1.8, depth=1.0):
    t = t_(d)
    f = 34 + 70 * np.exp(-t * 16)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.4)
    s += 0.3 * lp(noise(d), 260) * np.exp(-t * 7)
    return s * depth


def thunk(pitch=1.0):
    t = t_(0.5)
    f = (60 + 150 * np.exp(-t * 25)) * pitch
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    s += 0.45 * hp(noise(0.5), 2500) * np.exp(-t * 110)
    return s


def clank(pitch=1.0):
    t = t_(0.6)
    s = sum(np.sin(2 * np.pi * f * pitch * t) * np.exp(-t * (8 + k * 3)) / (k + 1) for k, f in enumerate([523, 1187, 1879, 2640]))
    th = thunk(pitch)
    s[: len(th)] += 0.6 * th[: len(s)]
    return s


def click(d=0.02, hpf=3000):
    return hp(noise(d), hpf) * np.exp(-t_(d) * 250)


def thock():  # keycap
    t = t_(0.12)
    return lp(noise(0.12), 2200) * np.exp(-t * 60) + 0.5 * np.sin(2 * np.pi * 320 * t) * np.exp(-t * 50)


def flap():  # split-flap clack + rattle
    out = np.zeros(int(0.25 * SR))
    for k in range(5):
        c = click(0.015, 1800) * (1 - k * 0.15)
        i = int(k * 0.028 * SR)
        out[i : i + len(c)] += c
    return out


def servo(d=0.6, f0=180, f1=420):
    t = t_(d)
    f = np.linspace(f0, f1, len(t))
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR)
    return bp(s, 200, 3000) * env(len(t), 0.05, 0.12) * 0.5


def ting(f=2637, d=1.2):
    t = t_(d)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 4) * env(len(t), 0.002)


def zip_(d=0.4, f0=600, f1=3200):  # line draw
    t = t_(d)
    f = np.geomspace(f0, f1, len(t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.02, 0.1) * 0.4 + 0.2 * bp(noise(d), 2000, 7000) * env(len(t), 0.02, 0.1)


def neon_buzz(d=0.12):
    t = t_(d)
    s = np.sign(np.sin(2 * np.pi * 120 * t)) + 0.5 * (rng.random(len(t)) > 0.97)
    return bp(s, 100, 5000) * env(len(t), 0.002, 0.02)


def pop(f=600):
    t = t_(0.18)
    fr = f * (1 + 2 * np.exp(-t * 40))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 22)


def glitch():
    d = rng.uniform(0.07, 0.16)
    t = t_(d)
    s = np.sign(np.sin(2 * np.pi * rng.uniform(200, 1400) * t)) * (rng.random(len(t)) > 0.5)
    return bp(s.astype(float), 400, 7000) * env(len(t), 0.002, 0.01)


def braam(d=3.0):  # low brassy hit for the reveal
    t = t_(d)
    s = np.zeros_like(t)
    for m in (26, 38, 45, 50):
        f = hz(m)
        for v in (-1, 0, 1):
            s += np.sign(np.sin(2 * np.pi * f * (1 + v * 0.004) * t)) * 0.3
    s = lp(s, 700) * np.exp(-t * 0.9) * env(len(t), 0.02)
    return s / np.abs(s).max()


def load_audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)


TONE = load_audio("public/sfx/message_tone.mp3").mean(1)
TONE /= np.abs(TONE).max()
MEME = load_audio("public/sfx/meme_outro.mp3")
MEME /= np.abs(MEME).max()


def msg_tone(muffled=False):
    """The user's message-alert tone, used for every notification."""
    return lp(TONE, 1400) * 1.6 if muffled else TONE.copy()


def clip_audio(name, start, dur, fade=0.4):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", f"public/clips/{name}.mp4", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
    return a * env(len(a), 0.02, fade)[:, None]


def put_clip(name, start, dur, at, g):
    a = clip_audio(name, start, dur)
    i = int(at * SR)
    n = min(len(a), N - i)
    SFX_L[i : i + n] += a[:n, 0] * g
    SFX_R[i : i + n] += a[:n, 1] * g


# ---------------- MUSIC ----------------
BEAT = 0.6
CH = {"Dm": [50, 53, 57, 62], "Bb": [46, 50, 53, 58], "F": [41, 48, 53, 57], "C": [48, 52, 55, 60], "Gm": [43, 50, 55, 58]}
prog_ = [("Dm", 5.0), ("Bb", 9.8), ("F", 14.6), ("C", 19.4), ("Dm", 24.2), ("Bb", 29.0), ("F", 33.8), ("C", 38.6), ("Dm", 43.4), ("Gm", 48.2), ("Bb", 52.0), ("C", 56.0)]

T_ALL = t_(DUR)
# drone with level automation: present, then near-silence before the warning reveal
REV = F(C["warning"]["reveal"])
OFF = F(C["recap"]["off"][3])
drone = np.sin(2 * np.pi * hz(38) * T_ALL) + 0.5 * np.sin(2 * np.pi * hz(45) * T_ALL) + 0.25 * np.sin(2 * np.pi * hz(50) * 1.002 * T_ALL)
dauto = np.interp(T_ALL, [0, 2, 5, OFF - 0.6, OFF + 0.1, REV - 0.05, REV, 67, 70, 75], [0.15, 0.4, 0.5, 0.55, 0.06, 0.06, 1.0, 0.7, 0.3, 0.0])
put(lp(drone * dauto, 380), 0, 0.15, bus="mus")

# pads per chord (stop at power-down)
for name, at in prog_:
    for i, m in enumerate(CH[name]):
        d = min(5.6, OFF - at + 0.3)
        if d > 0.5:
            put(lp(tone(hz(m), d, a=1.2, r=min(1.6, d / 2)), 1700), at, 0.05, pan=-0.5 + i / 3, bus="mus")
# G chapter: airy high "strings" layer with vibrato
for m, pan in [(74, -0.4), (77, 0.0), (81, 0.4)]:
    put(lp(tone(hz(m), 6.0, harm=4, a=1.5, r=2.0, vib=0.6), 4000), F(C["G"]["hall"]), 0.035, pan=pan, bus="mus")


def kick(g=1.0):
    t = t_(0.35)
    f = 45 + 85 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * g


k = 15.0
while k < OFF - 0.2:
    put(kick(0.85 if k > 27 else 0.6), k, 0.3, bus="mus")
    k += BEAT
# clock ticks 15..52, shaker in P, mechanical groove in S
k, i = 15.0, 0
while k < 52.0:
    put(hp(noise(0.03), 5000) * np.exp(-t_(0.03) * 160), k, 0.05 if i % 2 else 0.08, pan=0.4 if i % 2 else -0.4, bus="mus")
    k += BEAT / 2
    i += 1
for j in range(int(5.0 / (BEAT / 4))):
    tt = 36.0 + j * BEAT / 4
    put(bp(noise(0.05), 4000, 12000) * np.exp(-t_(0.05) * 70), tt, 0.06 * (1.3 if j % 2 else 0.7), pan=0.3, bus="mus")


def pluck(f, d=0.5):
    t = t_(d)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 7) * env(len(t), 0.004)


for name, at in prog_:
    if at < 24:
        continue
    notes = [m + 12 for m in CH[name]]
    for j in range(8):
        tt = at + j * BEAT
        if tt >= OFF - 0.3:
            break
        put(pluck(hz(notes[[0, 2, 1, 3, 2, 1, 3, 2][j]])), tt, 0.05, pan=0.3 * np.sin(j), bus="mus")
# T chapter: sub bass pulse
for j in range(8):
    put(lp(tone(hz(31), 0.55, harm=3, a=0.01, r=0.3), 200), 47.0 + j * BEAT, 0.16, bus="mus")

# warning: quiet heartbeat + tinnitus before the reveal, tense cluster after
for hb in np.arange(60.2, REV - 0.2, 1.05):
    put(kick(0.5), hb, 0.22, bus="mus")
    put(kick(0.3), hb + 0.22, 0.22, bus="mus")
tin = np.sin(2 * np.pi * 5200 * t_(REV - 60.0)) * env(int((REV - 60.0) * SR), 1.0, 0.3)
put(tin, 60.0, 0.006, bus="mus")
wt = t_(67.0 - REV)
clus = (np.sin(2 * np.pi * hz(62) * wt) + np.sin(2 * np.pi * hz(63) * wt) + 0.6 * np.sin(2 * np.pi * hz(57) * wt)) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * wt))
put(lp(clus * env(len(wt), 0.05, 1.0), 1200), REV, 0.05, bus="mus")
for hb in np.arange(REV + 0.6, 66.8, 0.85):
    put(kick(1.0), hb, 0.36, bus="mus")
    put(kick(0.6), hb + 0.2, 0.36, bus="mus")
# warm ending
for name, at, d in [("F", 67.0, 3.8), ("C", 70.6, 4.4)]:
    for i, m in enumerate(CH[name]):
        put(lp(tone(hz(m), d, a=0.9, r=2.5), 2400), at, 0.09, pan=-0.5 + i / 3, bus="mus")
for j, m in enumerate([65, 69, 72, 76, 72, 69, 64, 67, 72, 76]):
    put(pluck(hz(m), 0.8), 67.3 + j * 0.6, 0.075, pan=0.3 * np.sin(j), bus="mus")

# ---------------- SFX timeline ----------------
h = C["hook"]
amb = lp(noise(5.2), 500) * env(int(5.2 * SR), 0.5, 0.6)
put(amb, 0, 0.05)  # bedroom room tone
put(buzz(), F(h["wake"]), 0.32)
put(msg_tone(), F(h["notif"]) + 0.03, 0.5)
for k in range(11):
    put(click(), F(h["type"] + k * 13 / 11), 0.08)
put(ting(2637, 0.8), F(h["snap"]), 0.1)
sh = sum(np.sin(2 * np.pi * f * t_(1.6)) for f in (2093, 2637, 3136)) * np.exp(-t_(1.6) * 2.2) * env(int(1.6 * SR), 0.05)
put(sh, F(h["flare"]), 0.05)
rz = whoosh(3.0, 300, 6000) * np.linspace(0, 1, int(3 * SR)) ** 2
put(rz, 1.6, 0.14)
put(whoosh(0.9, 300, 5000), F(h["lift"]), 0.3)
put(thunk(1.4), 5.0, 0.25)

i_ = C["inbox"]
for k, key in enumerate(["P", "S", "G"]):
    tt = F(i_[key])
    put(buzz(0.22), tt, 0.15)
    put(msg_tone(), tt + 0.05, 0.42, pan=0.3 * (k - 1))
    put(ting(3136, 0.6), tt + 0.5, 0.05)
put(whoosh(2.0, 800, 3000), F(i_["sweep"]), 0.11)
put(zip_(0.65), F(i_["capsule"]), 0.12)
put(whoosh(1.3, 200, 1800), F(i_["push"]), 0.2)

l = C["letters"]
put(whoosh(0.9, 400, 5000), F(l["lift"]), 0.28)
for k, tt in enumerate(l["land"]):
    put(clank(1.0 + 0.1 * k), F(tt), 0.32, pan=-0.45 + 0.3 * k)
put(whoosh(1.1, 300, 2000), F(l["q"]), 0.12)
for k, tt in enumerate(l["tilt"]):
    put(servo(0.4, 260, 380), F(tt), 0.12, pan=-0.45 + 0.3 * k)
for tt in l["glitch"]:
    put(glitch(), F(tt), 0.18, pan=rng.uniform(-0.6, 0.6))

a = C["anatomy"]
put(whoosh(0.7, 400, 4000), F(a["tFly"]), 0.25)
put(clank(1.3), F(a["tLand"]), 0.3)
for k in range(10):
    put(thock(), F(a["type"] + k * 3), 0.3, pan=-0.5 + k / 10)
put(servo(0.4, 300, 160), F(a["sink"]), 0.18)
put(zip_(0.45, 400, 1600), F(a["company"]), 0.1)
put(servo(0.4, 200, 520), F(a["rise"]), 0.2)
put(ting(2093, 0.9), F(a["label"]), 0.08)
for k, tt in enumerate(a["flaps"]):
    put(flap(), F(tt), 0.45, pan=0.4)
    put(ting(1046.5 * 2 ** (k * 2 / 12), 0.4), F(tt) + 0.12, 0.03)
put(whoosh(0.5, 500, 8000), F(a["dive"]), 0.3)

g = C["G"]
put_clip("stamp", 0, F(g["hall"] - 810), 27.0, 0.55)
put(boom(), F(g["impact"]), 0.5)
put(whoosh(0.4, 3000, 9000, up=False), F(g["hall"]) - 0.1, 0.18)
hall = lp(noise(5.8), 700) * env(int(5.8 * SR), 0.6, 1.0)
put(hall, F(g["hall"]), 0.05)  # big room tone
put(msg_tone(), F(g["card"]) + 0.05, 0.42)
for k in range(11):
    put(click(), F(g["card"] + 5 + k * 13 / 11), 0.06)
put(zip_(0.5), F(g["connector"]), 0.14)
put(ting(2349, 1.0), F(g["label"]), 0.1)
put(whoosh(0.6, 500, 7000), F(g["exit"]), 0.3)

p = C["P"]
put_clip("sale", 0, 5.0, 36.0, 0.4)
for tt in p["flicker"]:
    put(neon_buzz(0.1 if tt != p["flicker"][-1] else 0.3), F(tt), 0.25)
put(lp(np.sign(np.sin(2 * np.pi * 120 * t_(4.4))), 600) * env(int(4.4 * SR), 0.05, 0.5), F(p["flicker"][-1]), 0.02)
for k, tt in enumerate(p["cards"]):
    put(msg_tone(), F(tt) + 0.05, 0.36, pan=0.25 * (k - 1))
    put(whoosh(0.3, 800, 4000), F(tt) - 0.05, 0.12)
put(whoosh(0.7, 4000, 300, up=False), F(p["exit"]), 0.25)

s = C["S"]
put_clip("sewing", 0, 6.0, F(1230), 0.55)  # user's sewing-machine clip: real machine rhythm
put(whoosh(0.6, 3000, 400, up=False), F(1230), 0.18)
put(zip_(F(s["stop"] - s["arrive"]), 900, 2600) * 0.5, F(s["arrive"]), 0.07)  # thread being stitched
put(pop(520), F(s["stop"]), 0.28)
put(ting(2349, 1.0), F(s["stop"]) + 0.03, 0.09)
put(sum(np.sin(2 * np.pi * fq * t_(1.0)) for fq in (2637, 3136, 3951)) * np.exp(-t_(1.0) * 3) * env(int(SR), 0.05), F(s["scan"]), 0.035)
put(zip_(2.7, 200, 500) * 0.4, F(s["line"]), 0.06)
for k, tt in enumerate(s["cards"]):
    put(pop(700 + 120 * k), F(tt), 0.2)
    put(msg_tone(), F(tt) + 0.08, 0.36)
put(whoosh(0.5, 400, 6000), F(s["exit"]), 0.3)

T = C["T"]
put_clip("vault", 0.5, 5.0, 47.0, 0.32)
put(servo(0.85, 120, 300), F(T["rise"]), 0.25)
put(clank(0.55), F(T["lock"]), 0.45)
put(boom(1.4, 0.8), F(T["lock"]), 0.4)
tt = F(T["lock"])
while tt < 51.9:
    put(click(0.025, 1500), tt, 0.25, pan=0.3)
    tt += 8 / 30
for k, c in enumerate(T["cards"]):
    put(msg_tone(), F(c) + 0.05, 0.38, pan=0.2 * (k - 1))
for j in range(16):
    put(click(0.012, 4000), F(T["otp"]) + j * 0.035, 0.1)
put(ding(1568.0, 2093.0), F(T["check"]), 0.15)

r = C["recap"]
put(whoosh(0.8, 500, 3000, up=False), F(r["start"]), 0.2)
for k, c in enumerate(r["fly"]):
    put(whoosh(0.5, 400, 5000), F(c), 0.18, pan=[-0.5, 0.5, -0.3][k])
    put(thunk(1.1), F(c + 16), 0.3, pan=[-0.5, 0.5, -0.3][k])
put(msg_tone(), F(r["sms"]) + 0.05, 0.42)
put(whoosh(0.6, 500, 5000), F(r["sFly"]), 0.2)
put(ding(1568, 2093), F(r["check"]), 0.2)
put(whoosh(1.2, 200, 1500), F(r["glow"]), 0.1)
for k, c in enumerate(r["off"]):
    rel = click(0.03, 800) * 1.5
    dn = np.sin(2 * np.pi * np.cumsum(np.linspace(600 - k * 80, 90, int(0.35 * SR))) / SR) * np.exp(-t_(0.35) * 6)
    put(rel, F(c), 0.35, pan=[-0.4, 0.4, -0.4, 0.4][k])
    put(dn, F(c), 0.06)

w = C["warning"]
put_clip("hook", 0, 7.0, 60.0, 0.05)
put(msg_tone(muffled=True), F(w["card1"]) + 0.1, 0.3)
put(msg_tone(muffled=True), F(w["card2"]) + 0.1, 0.3)
for c in w["box"]:
    put(zip_(0.3, 500, 1500) * 0.6, F(c), 0.08)
put(boom(2.6, 1.3), REV, 0.6)
put(braam(3.2), REV, 0.22)
put(thunk(0.8), REV, 0.5)
put(boom(1.2, 0.9), F(w["stamp2"]), 0.45)
put(thunk(0.8), F(w["stamp2"]), 0.45)
for tt in np.arange(REV + 0.4, 66.8, 0.8):
    put(np.sin(2 * np.pi * 740 * t_(0.3)) * np.exp(-t_(0.3) * 6) * env(int(0.3 * SR), 0.01), tt, 0.022, pan=0.5 if int(tt * 10) % 2 else -0.5)

c = C["cta"]
put(whoosh(1.2, 200, 2500), F(c["start"]) + 0.1, 0.18)
put(whoosh(0.9, 300, 5000), F(c["converge"]), 0.2)
put(ting(1760, 1.0), F(c["icon"]), 0.12)
put(pop(500), F(c["icon"]), 0.2)
for k, tt in enumerate(c["avatars"]):
    put(pop(650 + 130 * k), F(tt), 0.22, pan=[-0.5, 0, 0.5][k])
put(whoosh(0.6, 400, 3000), F(c["text"]), 0.12)
put(boom(2.4, 0.5), F(c["end"]), 0.3)
put(ting(1318.5, 1.6), F(c["end"]) + 0.1, 0.08)

# ---------------- brand outro (Just KnowIt) ----------------
O = F(2196)
for k in range(5):
    put(whoosh(0.55, 300, 5000), O + k * 0.06, 0.12, pan=-0.6 + 0.3 * k)
put(boom(2.6, 0.9), O + F(22), 0.45)
for i, m in enumerate([50, 57, 62, 64, 69]):  # warm brand chord
    put(lp(tone(hz(m), 4.4, a=0.4, r=2.2), 2600), O + F(22), 0.07, pan=-0.5 + i / 4, bus="mus")
put(sum(np.sin(2 * np.pi * fq * t_(1.4)) for fq in (2093, 2637, 3136)) * np.exp(-t_(1.4) * 2.5) * env(int(1.4 * SR), 0.05), O + F(40), 0.05)
put(whoosh(0.5, 600, 3000), O + F(58), 0.08)
put(pop(560), O + F(72), 0.25, pan=-0.3)
put(pop(700), O + F(78), 0.25, pan=0.3)
put(click(0.03, 1500), O + F(96), 0.4, pan=-0.3)
# (no chime on the Follow tap: the meme line plays there)
put(click(0.03, 1500), O + F(112), 0.4, pan=0.3)
bell = sum(np.sin(2 * np.pi * fq * t_(1.6)) * np.exp(-t_(1.6) * dk) for fq, dk in ((1180, 3), (2830, 5), (4120, 7)))
put(bell * env(int(1.6 * SR), 0.003), O + F(113), 0.09, pan=0.3)

# ---------------- mix ----------------
mus = np.stack([MUS_L, MUS_R], 1)
sfx = np.stack([SFX_L, SFX_R], 1)
# meme line when the Follow button appears; duck everything else under it
MEME_AT = F(2196 + 72)
m0, m1 = int(MEME_AT * SR), int(MEME_AT * SR) + len(MEME)
dk = np.ones(N)
ramp = int(0.15 * SR)
dk[m0 - ramp : m0] = np.linspace(1, 0.22, ramp)
dk[m0:] = 0.22
dk[min(N, m1) :] = 0.22
mus *= dk[:, None]
sfx *= (0.45 + 0.55 * dk)[:, None]
# duck music a little under dense SFX
level = np.sqrt(np.maximum(lp(sfx[:, 0] ** 2 + sfx[:, 1] ** 2, 3), 0))
duck = 1 - 0.35 * np.clip(level / (level.max() + 1e-9) * 3, 0, 1)
mix = mus * duck[:, None] + sfx
mix *= env(N, 0.02, 0.5)[:, None]
n = min(len(MEME), N - m0)
mix[m0 : m0 + n] += MEME[:n] * 0.62
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
mix /= np.abs(mix).max() / 0.89
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
print("wrote", sys.argv[1])
