"""Synthesised sound design for the Indian Railways side-buffer video.

Writes video/public/railbuffer/sfx.wav (48 kHz stereo, 38.5 s). The recorded
train layers (pass-by clatter + running ambience) are mixed in Remotion; this
file adds whooshes, the X-ray scan, buffer impacts, spring compression and a
low drone under the cutaway. Event frames mirror src/railbuffer/timeline.ts
and cutaway.tsx (30 fps).

    python3 tools/railbuffer_sfx.py
"""
import wave
from pathlib import Path

import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rb_synth import *  # noqa: E402,F401,F403  (voices + shared rng)

FPS = 30
DUR = 2400 / FPS
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)


def t_of(frames):
    return frames / FPS


def add(sig, at_frame, gain=1.0, pan=0.0):
    i = int(t_of(at_frame) * SR)
    sig = sig[: max(0, N - i)]
    gl, gr = gain * np.sqrt(0.5 * (1 - pan)), gain * np.sqrt(0.5 * (1 + pan))
    L[i : i + len(sig)] += sig * gl
    R[i : i + len(sig)] += sig * gr


# ---------------- placement ----------------
# S2: push-in whoosh towards the coach gap
add(whoosh(1.9, rising=True, lo=150, hi=5000), 92, 0.32, -0.2)
add(metal_clank(1.2, base=1.3, body=0.3), 150, 0.12)
# B: X-ray scan
add(scan_tone(2.8), 242, 0.08)
# C: label reveal
add(whoosh(0.6, rising=True, lo=800, hi=9000), 322, 0.18)
add(metal_clank(0.8, base=2.4, body=0.0), 340, 0.07)
# D: pull out
add(whoosh(2.2, rising=False, lo=120, hi=4000), 452, 0.28, 0.2)
# E: brake squeal + clanks rippling down the train, then rebounds
sq_t = np.arange(int(1.7 * SR)) / SR
squeal = (np.sin(2 * np.pi * 2870 * sq_t + 3 * np.sin(2 * np.pi * 7 * sq_t)) * 0.4 + bandnoise(1.7, 2000, 5000) * 0.3) * np.sin(np.pi * sq_t / 1.7) ** 1.5
add(squeal, 618, 0.06)
for j, pan in enumerate([0.5, 0.0, -0.5]):
    add(metal_clank(1.6, base=1.0 - 0.06 * j, body=1.0), 632 + 4 * j, 0.55 - 0.1 * j, pan)
    add(metal_clank(1.0, base=1.08, body=0.5), 632 + 4 * j + 24, 0.2, pan)
# F: swing whoosh, slow-motion compressions at the hero joint
add(whoosh(1.8, rising=False, lo=150, hi=4500), 680, 0.25, -0.3)
for a in (716, 786):
    add(metal_clank(1.4, base=0.9, body=1.0), a, 0.38)
    add(spring_compress(0.55), a + 2, 0.16)
    add(spring_compress(0.6, release=True), a + 18, 0.12)
# into the cut: riser + boom
add(whoosh(1.3, rising=True, lo=200, hi=9000), 802, 0.4)
add(boom(2.6), 838, 0.5)
# G: drone bed + three compression cycles (cutaway local 58/150/232)
add(drone(DUR - t_of(840)), 840, 0.13)
for lf in (58, 150, 232):
    a = 840 + lf
    add(metal_clank(1.2, base=0.95, body=0.8), a, 0.3)
    add(spring_compress(1.0), a + 2, 0.22)
    add(spring_compress(1.05, release=True), a + 40, 0.18)
add(boom(2.0), 1140, 0.18)

# X1: question riser, buffers glitched out of existence
add(whoosh(1.0, rising=True, lo=400, hi=8000), 1160, 0.22)
add(scan_tone(2.0), 1175, 0.07)
add(glitch(0.8), 1208, 0.18)
add(glitch(0.5), 1222, 0.12, 0.3)
# X2: real-time crash ripple + overriding groan
add(squeal, 1318, 0.09)
for j, pan in enumerate([0.5, 0.0, -0.5]):
    add(crash(2.2), 1335 + 5 * j, 0.75 - 0.12 * j, pan)
    add(sparks_crackle(0.9), 1335 + 5 * j, 0.18, pan)
add(groan(2.0, 52), 1356, 0.22)
# X3: slow-motion replay of the hero impact (pitched down, stretched)
add(whoosh(1.2, rising=True, lo=80, hi=1800), 1395, 0.25)
add(crash(3.2, slow=2.2), 1446, 0.8)
add(sparks_crackle(2.2), 1446, 0.12)
add(groan(3.5, 38), 1470, 0.2)
# X4: coach climbs, metal groans; freeze
add(groan(3.4, 44), 1565, 0.3)
add(metal_clank(1.6, base=0.7, body=1.0), 1600, 0.25, 0.3)
add(metal_clank(1.6, base=0.75, body=1.0), 1630, 0.2, -0.3)
add(tape_stop(0.7), 1664, 0.35)
add(boom(1.8), 1665, 0.35)
# X5: rewind, buffers snap back
add(rewind(2.0), 1685, 0.3)
add(metal_clank(0.9, base=1.6, body=0.2), 1735, 0.2)
# X6: split — crash (top) vs soft buffered thunk (bottom), same brake
add(whoosh(0.6, rising=True, lo=500, hi=9000), 1740, 0.2)
add(squeal, 1808, 0.07)
for j in range(3):
    add(metal_clank(1.3, base=0.95, body=0.9), 1822 + 5 * j, 0.3 - 0.06 * j, 0.4)
    add(crash(2.2), 1830 + 5 * j, 0.55 - 0.1 * j, -0.4)
    add(sparks_crackle(0.8), 1830 + 5 * j, 0.12, -0.4)
add(spring_compress(0.6), 1824, 0.12, 0.4)
add(groan(3.0, 50), 1852, 0.18, -0.4)
# X7: couplings stretch, departure, end card
add(metal_clank(1.2, base=1.1, body=0.6), 2070, 0.22)
add(metal_clank(1.2, base=1.15, body=0.5), 2078, 0.15)
add(whoosh(2.4, rising=False, lo=120, hi=5000), 2150, 0.25)
add(boom(3.0), 2286, 0.3)
add(drone(4.0), 2280, 0.1)

mix = np.stack([L, R], 1)
# level is set by the original 38.5 s so that section sounds unchanged;
# the louder story crashes are soft-limited instead of turning everything down
peak = np.abs(mix[: int(t_of(1155) * SR)]).max()
mix = mix / peak * 0.89
mix = np.where(np.abs(mix) > 0.8, np.sign(mix) * (0.8 + 0.19 * np.tanh((np.abs(mix) - 0.8) / 0.19)), mix)
out = Path(__file__).resolve().parents[1] / "public" / "railbuffer" / "sfx.wav"
with wave.open(str(out), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("wrote", out, f"{DUR:.2f}s")
