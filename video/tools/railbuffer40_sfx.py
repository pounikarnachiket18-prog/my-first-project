"""Sound design for the native 40 s side-buffer cut (RailBuffer40).

Writes video/public/railbuffer/sfx40.wav (48 kHz stereo, 40 s). Event frames
come straight from src/railbuffer/cut40.ts: the time remaps are compiled with
esbuild and inverted, so every clank, slide and impact lands on the frame the
picture shows it. The recorded train layers are mixed in RailBuffer40.tsx.

    python3 tools/railbuffer40_sfx.py
"""
import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rb_synth import *  # noqa: E402,F401,F403

FPS = 30
DUR = 1200 / FPS
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)


def add(sig, at_frame, gain=1.0, pan=0.0):
    i = int(at_frame / FPS * SR)
    if i < 0:
        sig, i = sig[-i:], 0
    sig = sig[: max(0, N - i)]
    gl, gr = gain * np.sqrt(0.5 * (1 - pan)), gain * np.sqrt(0.5 * (1 + pan))
    L[i : i + len(sig)] += sig * gl
    R[i : i + len(sig)] += sig * gr


# ---------- event frames from the TS timeline ----------
JS = r"""
import * as c from './cut40.mjs';
const inv = (map, lo, hi, target) => { // monotone map → output frame where map(o) = target
  for (let k = 0; k < 60; k++) { const m = (lo + hi) / 2; if (map(m) < target) lo = m; else hi = m; }
  return +( (lo + hi) / 2 ).toFixed(2);
};
const S = c.S40;
const st = (a, b, F) => inv(c.storyMap, a, b, F);
// story beats: crash model has brake at E=50, impacts at E=60/65/70
const slowF = (E) => 1385 + (E - 52) / 38 * 180;
const out = {
  S,
  exInv: Array.from({ length: 241 }, (_, a) => inv(c.exLocal, S.explode, S.compare + 40, a)),
  xray: inv(c.railA, 150, 310, 240),
  label: inv(c.railA, 150, 310, 330),
  removeStart: st(S.question - 8, S.crash - 0.01, 1210),
  removeEnd: st(S.question - 8, S.crash - 0.01, 1232),
  brake: st(S.crash, S.slowmo - 0.01, 1325),
  impacts: [1335, 1340, 1345].map((F) => st(S.crash, S.slowmo - 0.01, F)),
  slowImpacts: [60, 65, 70].map((E) => st(S.slowmo, S.override - 0.01, slowF(E))),
  climbClanks: [1600, 1630].map((F) => st(S.override, S.freeze, F)),
  buffersBack: st(S.rewind, S.push - 0.01, 1735),
  gapPulse: inv(c.railB, S.push - 6, S.explode + 8, 786),
  splitBrake: inv(c.splitMap, S.compare, S.outro + 12, 1745 + 25 + 50),
  splitCrash: [60, 65, 70].map((E) => inv(c.splitMap, S.compare, S.outro + 12, 1745 + 25 + E)),
  splitBuffered: [52, 57, 62].map((E) => inv(c.splitMap, S.compare, S.outro + 12, 1745 + 25 + E)),
};
console.log(JSON.stringify(out));
"""


def events():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([str(ROOT / "node_modules/.bin/esbuild"), str(ROOT / "src/railbuffer/cut40.ts"), "--format=esm", f"--outfile={d}/cut40.mjs", "--log-level=warning"], check=True)
        Path(d, "ev.mjs").write_text(JS)
        res = subprocess.run(["node", f"{d}/ev.mjs"], check=True, capture_output=True, text=True)
        return json.loads(res.stdout)


# ---------- extra voices ----------
def mech_slide(dur=0.8, pitch=1.0):
    """steel part sliding on steel: rough noise through a few metal resonances"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    rough = bandnoise(dur, 500, 6000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 23 * t)))
    res = sum(a * np.sin(2 * np.pi * f * pitch * t) for f, a in [(640, 0.5), (1390, 0.35), (2270, 0.25)])
    y = rough * 0.55 + res * rough * 0.5
    y *= np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.2
    return y / (np.abs(y).max() + 1e-9)


def tick(freq=2600):
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * freq * t) * np.exp(-t * 70) + 0.4 * np.sin(2 * np.pi * freq * 1.5 * t) * np.exp(-t * 90)


def lock(base=1.5):
    y = metal_clank(0.7, base=base, body=0.35)
    n = len(y)
    t = np.arange(n) / SR
    y[: int(0.004 * SR)] += bandnoise(0.004, 2000, 12000)[: int(0.004 * SR)] * 0.8
    return y * np.exp(-t * 3)


def shimmer(dur=3.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.9 * t)) for f, a in [(220, 0.4), (329.6, 0.3), (440.4, 0.25), (659.3, 0.12), (880.6, 0.08)])
    return y * np.minimum(1, t / 0.02) * np.exp(-t / 1.1)


def swell(dur=1.2):
    """reverse-cymbal style swell into a hit"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = bandnoise(dur, 2500, 12000) * (t / dur) ** 3
    return y / (np.abs(y).max() + 1e-9)


ev = events()
S = ev["S"]
EXI = ev["exInv"]


def EX(a):
    """output frame of exploded-view local frame a (the studio scene is eased slower)"""
    i = min(int(a), 239)
    return EXI[i] + (EXI[i + 1] - EXI[i]) * (a - i)


print("events:", json.dumps({k: v for k, v in ev.items() if k not in ("S", "exInv")}))

# ---------- MACRO + HOOK + BUFFER ----------
add(drone(3.6) * 0.9, 0, 0.12)  # low bed under the opening macro
add(boom(2.2), 2, 0.1)
add(swell(0.9), 100 - 27, 0.16)  # riser into the cut to the train
add(whoosh(0.7, rising=False, lo=200, hi=9000), 98, 0.28)
add(whoosh(1.4, rising=True, lo=150, hi=5000), 112, 0.26, -0.2)  # dive into the gap
add(metal_clank(1.2, base=1.3, body=0.3), 150, 0.12)
add(scan_tone(2.0), ev["xray"] - 6, 0.07)  # X-ray highlight
add(whoosh(0.6, rising=True, lo=800, hi=9000), 244, 0.16)  # callout lands
add(tick(), 258, 0.05)

# ---------- WHAT IF ----------
add(whoosh(0.9, rising=True, lo=400, hi=8000), S["question"] - 12, 0.2)
add(drone(2.4) * 0.6, S["question"], 0.1)
add(glitch(0.6), ev["removeStart"], 0.16)
add(glitch(0.4), ev["removeEnd"] - 4, 0.11, 0.3)
# cut on action to the wide: air rush, brake squeal, three impacts down the train
add(whoosh(0.5, rising=False, lo=300, hi=6000), S["crash"] - 4, 0.18)
sq_t = np.arange(int(1.3 * SR)) / SR
squeal = (np.sin(2 * np.pi * 2870 * sq_t + 3 * np.sin(2 * np.pi * 7 * sq_t)) * 0.4 + bandnoise(1.3, 2000, 5000) * 0.3) * np.sin(np.pi * sq_t / 1.3) ** 1.5
add(squeal, ev["brake"] - 6, 0.08)
for j, (at, pan) in enumerate(zip(ev["impacts"], [0.5, 0.0, -0.5])):
    add(crash(2.0), at, 0.78 - 0.12 * j, pan)
    add(sparks_crackle(0.8), at, 0.17, pan)
add(groan(1.6, 52), ev["impacts"][1] + 12, 0.2)
# slow-motion replay: time drops, the hero impact stretched and pitched down
add(whoosh(1.0, rising=False, lo=80, hi=2000), S["slowmo"] - 2, 0.3)
add(boom(1.2), S["slowmo"], 0.16)
add(crash(3.0, slow=2.2), ev["slowImpacts"][1], 0.82)
add(metal_clank(1.6, base=0.6, body=0.8), ev["slowImpacts"][0], 0.22, 0.4)
add(metal_clank(1.6, base=0.62, body=0.8), ev["slowImpacts"][2], 0.2, -0.4)
add(sparks_crackle(2.0), ev["slowImpacts"][1], 0.12)
add(groan(2.6, 38), ev["slowImpacts"][1] + 18, 0.2)
# overriding: steel groans as the coach climbs → freeze
add(groan(3.0, 44), S["override"], 0.3)
for at, pan in zip(ev["climbClanks"], [0.3, -0.3]):
    add(metal_clank(1.4, base=0.7, body=1.0), at, 0.24, pan)
add(tape_stop(0.6), S["freeze"] - 4, 0.32)
add(boom(1.6), S["freeze"], 0.32)
add(tick(1800), S["freeze"] + 2, 0.08)
# rewind, buffers snap back
add(rewind(0.9), S["rewind"], 0.3)
add(lock(1.6), ev["buffersBack"], 0.2)

# ---------- EXPLANATION ----------
add(whoosh(1.3, rising=False, lo=150, hi=4500), S["push"] - 2, 0.24, -0.3)
add(metal_clank(1.3, base=0.9, body=1.0), ev["gapPulse"], 0.34)
add(spring_compress(0.5), ev["gapPulse"] + 2, 0.15)
add(spring_compress(0.55, release=True), ev["gapPulse"] + 16, 0.11)
X = S["explode"]
add(swell(0.5), X - 15, 0.14)
add(boom(2.2), EX(2), 0.32)  # match dissolve into the section
add(drone(DUR - (EX(2)) / FPS - 2.0), EX(2), 0.11)  # studio bed under the explainer
add(whoosh(1.2, rising=False, lo=120, hi=3000), EX(8), 0.16)  # assembly turns upright
add(mech_slide(0.9, 0.8), EX(12), 0.12, 0.3)  # next buffer withdraws
for k, (a, pitch, pan) in enumerate([(50, 1.0, 0.25), (58, 1.25, -0.2), (66, 0.8, 0.1)]):
    add(mech_slide(0.6, pitch), EX(a), 0.2, pan)  # parts slide apart
    add(lock(1.1 + 0.25 * k), EX(a + 16), 0.12, pan)
for a in (70, 80, 90, 100):
    add(tick(2300 + 150 * (a - 70) / 10), EX(a + 4), 0.06)  # labels land
add(mech_slide(0.8, 1.1), EX(142), 0.2)  # reassemble
add(lock(1.25), EX(166), 0.3)
add(mech_slide(0.6, 0.9), EX(156), 0.12, -0.3)  # next buffer returns
add(metal_clank(0.9, base=1.2, body=0.4), EX(176), 0.14)
for a, press, hold in [(178, 14, 6), (212, 10, 2)]:  # spring demo, synced to exploded.tsx cycles
    add(metal_clank(1.3, base=0.92, body=1.0), EX(a), 0.36)
    add(spring_compress(press / FPS + 0.08), EX(a + 1), 0.24)
    add(spring_compress((press + 4) / FPS, release=True), EX(a + press + hold), 0.2)

# ---------- WITH vs WITHOUT ----------
add(whoosh(0.5, rising=True, lo=500, hi=9000), S["compare"] - 12, 0.2)
add(tick(1500), S["compare"] + 2, 0.08)
add(squeal, ev["splitBrake"] - 6, 0.07)
for j, at in enumerate(ev["splitBuffered"]):  # bottom half: soft buffered thunks
    add(metal_clank(1.2, base=0.95, body=0.9), at, 0.26 - 0.05 * j, 0.35)
add(spring_compress(0.5), ev["splitBuffered"][0] + 1, 0.12, 0.35)
for j, at in enumerate(ev["splitCrash"]):  # top half: steel on steel
    add(crash(2.0), at, 0.55 - 0.1 * j, -0.35)
    add(sparks_crackle(0.7), at, 0.11, -0.35)
add(groan(2.6, 50), ev["splitCrash"][1] + 16, 0.17, -0.35)

# ---------- END CARD ----------
O = S["outro"]
add(whoosh(1.2, rising=True, lo=200, hi=7000), O - 30, 0.22)
add(swell(0.7), O + 22 - 21, 0.14)
add(boom(3.0), O + 22, 0.42)  # buffer press = brand hit
add(metal_clank(1.2, base=1.0, body=0.6), O + 22, 0.24)
add(shimmer(3.0), O + 24, 0.1)
add(drone(3.6), O + 20, 0.08)

mix = np.stack([L, R], 1)
# level: loudest crash just below full scale, then a soft knee above 0.8
peak = np.abs(mix).max()
mix = mix / max(peak, 1e-9) * 1.05
mix = np.where(np.abs(mix) > 0.8, np.sign(mix) * (0.8 + 0.19 * np.tanh((np.abs(mix) - 0.8) / 0.19)), mix)
fade = np.minimum(1, (N - np.arange(N)) / (0.4 * SR))[:, None]
mix *= fade
out = ROOT / "public" / "railbuffer" / "sfx40.wav"
with wave.open(str(out), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
print("wrote", out, f"{DUR:.2f}s")
