"""Driver: build a shot and render it (Blender as a Python module).

  python main.py preview S02_notif_burst 30,120,160,230 [pct] [samples]  -> renders/preview/<shot>_<f>.png
  python main.py render  S02_notif_burst [pct] [samples]                  -> renders/frames/<shot>/####.png
  python main.py render  ALL [pct] [samples]                               (resumable: skips existing frames)
Tracks (screen positions of *_TRK empties) -> renders/frames/<shot>/track.json
"""
import json
import os
import sys
import time

import bpy

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from lib import core as C  # noqa: E402
from lib import shots as SH  # noqa: E402

TL = json.load(open(os.path.join(ROOT, "assets", "timeline.json")))
TWO_D = {"S15_mic_dot"}          # drawn entirely by the overlay renderer


def shot_info(name):
    s = next(x for x in TL["shots"] if x["name"] == name)
    ln = next(x for x in TL["lines"] if x["shot"] == name)
    ph = [int(round((p["start"] - s["start"]) * TL["fps"])) + 1 for p in ln["phrases"]]
    return s["frames"], ph


def build(name, pct, samples):
    N, PH = shot_info(name)
    sc = C.reset(name, N, pct, samples)
    trk = SH.SHOTS[name](N, PH)
    C.glow(sc, threshold=1.0, size=7, mix=-0.55)
    return sc, N, trk


def main():
    mode, name = sys.argv[1], sys.argv[2]
    names = [s["name"] for s in TL["shots"] if s["name"] not in TWO_D] if name == "ALL" else name.split(",")
    for nm in names:
        if mode == "preview":
            frames = [int(x) for x in sys.argv[3].split(",")]
            pct = int(sys.argv[4]) if len(sys.argv) > 4 else 25
            smp = int(sys.argv[5]) if len(sys.argv) > 5 else 8
            sc, N, trk = build(nm, pct, smp)
            out = os.path.join(ROOT, "renders", "preview")
            os.makedirs(out, exist_ok=True)
            for f in frames:
                sc.frame_set(min(f, N))
                sc.render.filepath = os.path.join(out, f"{nm}_{f:04d}.png")
                t = time.time()
                bpy.ops.render.render(write_still=True)
                print(f"PREVIEW {nm} f{f} {time.time() - t:.1f}s", flush=True)
        else:
            pct = int(sys.argv[3]) if len(sys.argv) > 3 else 50
            smp = int(sys.argv[4]) if len(sys.argv) > 4 else 12
            sc, N, trk = build(nm, pct, smp)
            out = os.path.join(ROOT, "renders", "frames", nm)
            os.makedirs(out, exist_ok=True)
            C.export_tracks(os.path.join(out, "track.json"), trk)
            t0 = time.time()
            for f in range(1, N + 1):
                fp = os.path.join(out, f"{f:04d}.png")
                if os.path.exists(fp):
                    continue
                sc.frame_set(f)
                sc.render.filepath = fp
                bpy.ops.render.render(write_still=True)
                if f % 10 == 0:
                    print(f"RENDER {nm} {f}/{N} {(time.time() - t0) / f:.1f}s/f", flush=True)
            print(f"DONE {nm} {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
