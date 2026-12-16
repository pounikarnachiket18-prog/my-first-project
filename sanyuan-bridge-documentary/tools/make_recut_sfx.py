"""Sound for the 16 Dec re-cut shots: S06R road closing (18 s) + S08R lift, crack, V (13 s).

These shots replace S06-S08, so the original mix does not cover them. Beats follow the RC_* and
S08R timings in blender/sanyuan/shots.py. Reuses the generators of tools/make_sfx.py.

  python tools/make_recut_sfx.py   -> public/audio/recut_sfx.wav (48 kHz stereo, 31.0 s)
"""
import os, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
src = open(os.path.join(HERE, "make_sfx.py")).read()
ns = {"__file__": os.path.join(HERE, "make_sfx.py")}
exec(src[: src.index("# camera whips")], ns)          # generators only, nothing is written
SR = ns["SR"]
RC, BD = 18.0, 13.0
DUR = RC + BD
N = int(SR * DUR)
ns["N"], ns["L"], ns["R"] = N, np.zeros(N), np.zeros(N)
ns["rng"] = np.random.default_rng(16)
add, whoosh, tick, rumble, hiss, crack, creak, clank, thud, traffic_bed = (
    ns[k] for k in ("add", "whoosh", "tick", "rumble", "hiss", "crack", "creak", "clank", "thud", "traffic_bed"))

# ---- S06R road closing (0-18 s)
add(traffic_bed(4.0), 0.0, -16)                        # the open bridge at dusk
add(traffic_bed(5.0), 4.0, -21)                        # thinning: the last cars drive off
for k in range(6):                                     # barriers drop into place, one after another
    add(clank(), 3.25 + k * 0.2, -20, pan=-0.5 + k * 0.2)
for k in range(int((RC - 3.6) / 0.53)):                # beacons (8-frame blink): soft ticks
    add(tick(1500, 0.03), 3.6 + k * 0.533, -34, pan=0.35 if k % 2 else -0.35)
for i in range(4):                                     # worklights switch on, one mast after another
    add(thud(), 7.0 + i * 0.45, -24, pan=-0.3 + i * 0.2)
    add(hiss(0.25), 7.02 + i * 0.45, -30)
add(rumble(8.4, base=34.0), 9.3, -15, pan=0.25)        # carriers crawl in
add(hiss(0.5), 17.3, -24)                              # carriers stop

# ---- S08R lift, crack, V (18-31 s)
t = RC
add(rumble(BD, base=30.0), t, -24)                     # engines idling under the load
add(hiss(1.8), t + 0.8, -20)                           # hydraulic lift
add(creak(1.5), t + 2.0, -20, pan=-0.2)                # the deck starts to strain
add(crack(), t + 3.0, -10)                             # crack across the deck
add(crack(), t + 4.0, -14, pan=0.3)
add(creak(4.5), t + 4.6, -17, pan=0.2)                 # bends into the V
add(thud(), t + 9.9, -15)                              # it settles
add(rumble(2.0, base=26.0), t + 4.0, -18)              # dust / debris

mix = np.stack([ns["L"], ns["R"]], axis=1)
mix *= 10 ** (-7 / 20) / np.abs(mix).max()             # peak -7 dBFS, under the voiceover to come
fi, fo = int(0.3 * SR), int(0.5 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]
mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
out = os.path.join(ROOT, "public", "audio", "recut_sfx.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print(out, f"peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS")
