"""Sound for the 9 s timelapse that runs AFTER the narration (S15, from 63.80 s).

The original mix has ended by then, so this tail carries the shot on its own: a running clock,
a whoosh on every day/night turn, and sped-up versions of the job's own sounds (city traffic,
carriers, the crack, crane clanks, the set-down), all on the S15 beats in blender/sanyuan/shots.py.
It reuses the generators of tools/make_sfx.py.

  python tools/make_tail_sfx.py   -> public/audio/timelapse_tail.wav (48 kHz stereo, 9.0 s)
"""
import os, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
src = open(os.path.join(HERE, "make_sfx.py")).read()
ns = {"__file__": os.path.join(HERE, "make_sfx.py")}
exec(src[: src.index("# camera whips")], ns)          # generators only, nothing is written
SR = ns["SR"]
DUR = 9.0
N = int(SR * DUR)
ns["N"], ns["L"], ns["R"] = N, np.zeros(N), np.zeros(N)
ns["rng"] = np.random.default_rng(11)
add, whoosh, tick, rumble, hiss, crack, clank, thud, traffic_bed = (
    ns[k] for k in ("add", "whoosh", "tick", "rumble", "hiss", "crack", "clank", "thud", "traffic_bed"))

# running clock: 4 ticks a second, an accent each second
for k in range(int(DUR * 4)):
    t0 = k * 0.25
    add(tick(3000 if k % 4 == 0 else 2200, 0.04), t0, -20 if k % 4 == 0 else -27, pan=0.25 if k % 2 else -0.25)
# day / night turns (TL_LIGHT in shots.py)
for t0, up in ((0.0, True), (2.0, False), (4.2, True), (6.2, False), (7.1, True), (7.8, False)):
    add(whoosh(0.7, up), max(0.0, t0 - 0.15), -16, pan=0.3 if up else -0.3)
# city running fast before the closure and after the reopening
add(traffic_bed(2.6), 0.0, -17)
add(traffic_bed(1.0), 8.0, -15)
# the job, sped up
add(rumble(0.8), 2.75, -16, pan=0.2)                  # carriers in
add(hiss(0.4), 3.4, -20)                               # lift
add(crack(), 3.55, -13)                                # crack + V
for k in range(12):                                    # old deck lifted out piece by piece
    add(clank(), 4.35 + k * 0.085, -24, pan=-0.4 if k % 2 == 0 else 0.4)
add(rumble(1.3, base=34.0), 5.35, -17, pan=-0.2)       # new deck driven in
add(hiss(0.3), 6.35, -21)
add(thud(), 6.55, -14)                                 # set down
add(rumble(0.5, base=48.0), 6.75, -21)                 # paver

mix = np.stack([ns["L"], ns["R"]], axis=1)
mix *= 10 ** (-6 / 20) / np.abs(mix).max()             # peak -6 dBFS: it plays alone
fi, fo = int(0.05 * SR), int(0.9 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]
mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
out = os.path.join(ROOT, "public", "audio", "timelapse_tail.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print(out, f"peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS")
