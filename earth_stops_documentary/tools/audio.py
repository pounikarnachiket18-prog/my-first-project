"""Place VO pieces on the new timeline, synthesize a dark documentary score + SFX, duck, mix."""
import json, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
S = sys.argv[1]
SR = 44100
tl = json.load(open(f"{S}/src/timeline.json"))
TEMPO = tl["tempo"]; VEND = tl["video_out_end"]; CARD = 5.8
T = VEND + CARD
N = int(T * SR) + SR
rng = np.random.default_rng(3)

def out_of(v):
    for b in tl["blocks"]:
        if b["v0"] <= v < b["v1"]:
            return b["out"] + (v - b["v0"]) / b["speed"]
    return VEND

# ---------------- VO ----------------
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{S}/src/vo.mp3", "-af",
    f"atempo={TEMPO},highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.5:g=1.5,"
    "acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=3",
    "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
vo_src = np.frombuffer(raw, np.float32).astype(float)
vo = np.zeros(N)
def place(a, b, at):
    i0, i1 = max(int(a / TEMPO * SR), 0), int(b / TEMPO * SR) + int(0.06 * SR)
    seg = vo_src[i0:i1].copy()
    f = int(0.012 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    j = int(at * SR); vo[j:j + len(seg)] += seg
for k, b in enumerate(tl["blocks"]):
    if b["vo1"] - b["vo0"] > 0.05:
        place(b["vo0"] - 0.03, b["vo1"], b["out"] + (0.12 if k == 0 else 0.0))
FOLLOW_AT = VEND + 0.45
place(tl["follow"][0] - 0.03, tl["follow"][1], FOLLOW_AT)

# ---------------- helpers ----------------
t = np.arange(N) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def env_ad(n, a, d): e = np.ones(n); ai = max(int(a * SR), 1); e[:ai] = np.linspace(0, 1, ai); e *= np.exp(-np.arange(n) / SR / d) ** 1; return e
def saw(f, n, ph=0): x = (np.arange(n) / SR * f + ph) % 1; return 2 * x - 1
def seg_env(n, fi, fo):
    e = np.ones(n); a, b = int(fi * SR), int(fo * SR)
    if a: e[:a] = np.linspace(0, 1, a) ** 2
    if b: e[-b:] *= np.linspace(1, 0, b) ** 2
    return e

L = np.zeros(N); R = np.zeros(N)
def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); sig = sig[:max(N - i, 0)]
    L[i:i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 - pan)) * 1.414 / 2 * 2 ** 0.5
    R[i:i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 + pan)) * 1.414 / 2 * 2 ** 0.5

def pad(notes, start, dur, cutoff, gain, fi=1.5, fo=1.5):
    n = int(dur * SR); x = np.zeros(n); y = np.zeros(n)
    for m in notes:
        for d, p in ((-0.09, -0.6), (0.0, 0.0), (0.08, 0.6)):
            s = saw(hz(m + d), n, rng.random())
            x += s * (1 - p) / 2; y += s * (1 + p) / 2
    e = seg_env(n, fi, fo) * gain / len(notes)
    add(lp(x, cutoff, 4) * e, start, 1, -0.2); add(lp(y, cutoff, 4) * e, start, 1, 0.2)

def pluck(m, at, gain=0.25, dec=1.4, pan=0.0):
    n = int((dec * 4) * SR); f = hz(m); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.12 * np.sin(6 * np.pi * f * tt))
    add(s * env_ad(n, 0.004, dec) * gain, at, 1, pan)

def boom(at, gain=1.0, f0=55, dec=2.2):
    n = int(dec * 3 * SR); tt = np.arange(n) / SR
    f = f0 + 90 * np.exp(-tt * 18)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / dec)
    nz = lp(rng.normal(0, 1, n), 900) * np.exp(-tt / 0.25) * 0.5
    add(np.tanh((s + nz) * 1.6) * gain, at)

def whoosh(at, dur=1.2, gain=0.35, f0=300, f1=3000, rev=False):
    n = int(dur * SR); x = rng.normal(0, 1, n); out = np.zeros(n); k = 2048
    fr = np.geomspace(f0, f1, n // k + 1)
    if rev: fr = fr[::-1]
    for i in range(0, n, k):
        c = fr[i // k]; out[i:i + k] = bp(x[max(i - 4096, 0):i + k], c * 0.6, min(c * 1.6, 20000))[-len(out[i:i + k]):]
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    add(out * e * gain, at - dur * 0.6, 1, -0.3); add(out[::-1] * e * gain * 0.5, at - dur * 0.6, 1, 0.3)

def riser(end, dur=2.5, gain=0.25):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = hp(rng.normal(0, 1, n), 400) * (tt / dur) ** 2.5
    tone = saw(1, n) * 0
    f = np.geomspace(110, 880, n); sw = np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / dur) ** 3 * 0.4
    add((x * 0.6 + sw) * gain, end - dur)

def wind(start, dur, gain=0.3):
    n = int(dur * SR); x = rng.normal(0, 1, n)
    mod = 0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * np.arange(n) / SR + 1) * np.sin(2 * np.pi * 0.11 * np.arange(n) / SR)
    s = bp(x, 250, 1800) * (0.4 + 0.6 * mod)
    add(s * seg_env(n, dur * 0.4, dur * 0.25) * gain, start, 1, 0)

def shimmer(at, dur=3.0, gain=0.08, base=86):
    for i, m in enumerate([base, base + 7, base + 12, base + 3]):
        pluck(m, at + i * 0.09, gain, dec=dur / 3, pan=(-0.6 + i * 0.4))

# ---------------- score ----------------
o = out_of
tA, tB, tC, tD = 0.0, o(12.0), o(28.25), o(44.0)
D2, A2, F2, Bb1, C2, G1 = 38, 45, 41, 34, 36, 31
# drone throughout video part
n = int((VEND + 0.5) * SR); dr = (np.sin(2 * np.pi * hz(26) * t[:n]) * 0.6 + np.sin(2 * np.pi * hz(38) * t[:n]) * 0.3)
dr *= (0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t[:n])) * seg_env(n, 2.5, 1.5)
add(dr * 0.22, 0)
# A: mystery
chords_A = [[50, 53, 57], [46, 50, 53], [50, 53, 57], [45, 49, 52]]
seglen = (tB - tA) / 4
for i, c in enumerate(chords_A): pad(c, tA + i * seglen, seglen + 1.2, 900 + i * 150, 0.16, 1.2, 1.2)
for i, m in enumerate([62, 65, 69, 65, 62, 69, 67, 64]):
    pluck(m, 0.4 + i * (tB - 0.6) / 8, 0.10, 1.6, pan=0.3 * (-1) ** i)
# B: tension ostinato (16ths), building
bpm = 104; step = 60 / bpm / 4
chords_B = [[D2, D2 + 12], [Bb1, Bb1 + 12], [F2 - 12, F2], [A2 - 12, A2]]
tt0 = tB; k = 0
while tt0 < tC - 0.3:
    prog = (tt0 - tB) / (tC - tB)
    c = chords_B[int((tt0 - tB) / (step * 16)) % 4]
    m = c[k % 2]
    nn = int(step * 1.6 * SR); s = lp(saw(hz(m), nn) + saw(hz(m + 0.07), nn), 500 + 2200 * prog, 2)
    add(s * env_ad(nn, 0.003, 0.12) * (0.05 + 0.10 * prog) * (1.3 if k % 4 == 0 else 1), tt0, 1, 0.25 * (-1) ** k)
    if k % 8 == 0: boom(tt0, 0.10 + 0.25 * prog, 48, 0.6)
    tt0 += step; k += 1
for i, c in enumerate([[50, 53, 57], [46, 50, 53], [41, 45, 48, 53], [45, 49, 52, 57]]):
    sl = (tC - tB) / 4; pad(c, tB + i * sl, sl + 0.8, 1200 + i * 700, 0.13 + 0.04 * i, 0.6, 0.8)
# C: wonder / quiet
chords_C = [[50, 57, 62, 65], [46, 53, 58, 62], [43, 50, 55, 58], [45, 52, 57, 61]]
sl = (tD - tC) / 4
for i, c in enumerate(chords_C): pad(c, tC + i * sl, sl + 1.5, 1400, 0.12, 1.5, 1.5)
for i in range(16):
    c = chords_C[min(int(i / 4), 3)]; pluck(c[i % 4] + 12, tC + 0.5 + i * (tD - tC - 0.8) / 16, 0.07, 1.8, pan=0.5 * np.sin(i))
# D: warm resolution (F - C - Dm - Bb - F)
chords_D = [[53, 57, 60, 65], [48, 55, 60, 64], [50, 57, 62, 65], [46, 53, 58, 62], [53, 57, 60, 65]]
sl = (VEND - tD) / 5
for i, c in enumerate(chords_D): pad(c, tD + i * sl, sl + 1.4, 2000, 0.15, 1.2, 1.2)
for i in range(20):
    c = chords_D[min(int(i / 4), 4)]; pluck(c[(i * 3) % 4] + 12, tD + 0.2 + i * (VEND - tD - 0.4) / 20, 0.09, 1.5, pan=0.4 * np.cos(i))
# end card: hit + sustained chord
pad([38, 50, 57, 62, 64, 65], VEND, CARD + 0.5, 1800, 0.20, 0.4, 2.0)
boom(VEND + 0.3, 0.9, 42, 2.8)
shimmer(VEND + 2.85, 3.0, 0.07, 86)
whoosh(VEND + 0.3, 1.0, 0.3)

# ---------------- SFX ----------------
boom(0.15, 0.45, 40, 3.0)
for v in (4.9, 30.9, 40.4, 42.4, 46.57): whoosh(o(v), 1.1, 0.22)
whoosh(o(8.4), 1.4, 0.3, 500, 6000); shimmer(o(8.6), 2.0, 0.05, 81)
riser(o(13.25), 2.2, 0.22); boom(o(13.25), 1.0, 45, 2.5)
wind(o(20.2), o(25.4) - o(20.2), 0.32)
riser(o(25.25), 3.0, 0.28); boom(o(25.25), 1.1, 38, 3.2)
n = int(3.5 * SR); rum = lp(rng.normal(0, 1, n), 120, 4) * seg_env(n, 0.05, 2.5) * 1.6; add(rum, o(25.3))
boom(o(34.6), 0.7, 44, 2.6); shimmer(o(34.7), 3.0, 0.06, 81)
n = int(2.5 * SR); add(bp(rng.normal(0, 1, n), 2500, 9000) * seg_env(n, 0.3, 1.5) * 0.12, o(42.4))  # icy air

# ---------------- reverb on music ----------------
irn = int(2.8 * SR); ir = rng.normal(0, 1, irn) * np.exp(-np.arange(irn) / SR / 0.7); ir = lp(ir, 5000); ir /= np.abs(ir).sum() ** 0.5 * 4
L = L + fftconvolve(L, ir)[:N] * 0.45; R = R + fftconvolve(R, ir[::-1] * 0.98)[:N] * 0.45

# ---------------- duck music under VO ----------------
venv = np.sqrt(lp(vo ** 2, 8, 2).clip(0)) ; venv /= venv.max() + 1e-9
duck = 1 - 0.55 * np.clip(venv * 4, 0, 1); duck = lp(duck, 4, 1)
L *= duck; R *= duck
mus_peak = max(np.abs(L).max(), np.abs(R).max()); L /= mus_peak; R /= mus_peak
vo /= np.abs(vo).max()
# light room on VO
virn = int(0.6 * SR); vir = rng.normal(0, 1, virn) * np.exp(-np.arange(virn) / SR / 0.12); vir = lp(vir, 6000); vir /= np.abs(vir).sum() ** 0.5 * 10
vov = vo + fftconvolve(vo, vir)[:N] * 0.18
mixL = vov * 0.95 + L * 0.5; mixR = vov * 0.95 + R * 0.5
mix = np.stack([mixL, mixR], 1)[:int(T * SR)]
fade = int(0.8 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix /= np.abs(mix).max() * 1.12
import wave
with wave.open(f"{S}/src/mix_raw.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("mix", T, "s; follow VO at", round(FOLLOW_AT, 2))
