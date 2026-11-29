"""Driver.

  bvenv/bin/python main.py preview <SHOT> <f1,f2,..> [w] [samples]   -> renders/preview/<SHOT>_<f>.png
  bvenv/bin/python main.py render <SHOT|ALL|list> [w] [samples]       -> renders/frames/<SHOT>/####.png (resumable)
"""
import importlib
import json
import os
import sys
import time

import bpy

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from lib import core as C  # noqa: E402

TL = json.load(open(os.path.join(ROOT, "assets", "timeline.json")))
MODULES = ["lib.shots_a", "lib.shots_b", "lib.shots_c"]
TWO_D = {"S7c_endcard"}
SAMPLES = {}          # per-shot sample overrides


def builder(name):
    for m in MODULES:
        try:
            mod = importlib.import_module(m)
        except ModuleNotFoundError:
            continue
        if hasattr(mod, name):
            return getattr(mod, name)
    raise KeyError(name)


def shot_info(name):
    sh = next(s for s in TL["shots"] if s["name"] == name)
    ln = next(l for l in TL["lines"] if l["shot"] == name)
    ph = [int(round((p["start"] - sh["start"]) * TL["fps"])) + 1 for p in ln["phrases"]]
    if not ph:   # silent cut: no narration cues, so space the beats evenly through the shot
        n = sh["frames"]
        ph = [1, int(n * 0.25), int(n * 0.45), int(n * 0.65), int(n * 0.8)]
    return sh["frames"], ph


def build(name, w=720, samples=48):
    N, ph = shot_info(name)
    h = int(round(w * 16 / 9))
    C.reset(name, N, res=(w, h), samples=SAMPLES.get(name, samples), fps=TL["fps"])
    extra = builder(name)(N, ph) or {}
    extra["tracks"] = tracks(N)
    json.dump(extra, open(os.path.join(ROOT, "renders", f"{name}_extra.json"), "w"))
    return N


def tracks(N):
    """Screen positions (0..1, y down) of TRK_* empties on every frame, for 2D labels."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    names = [o.name for o in bpy.data.objects if o.name.startswith("TRK_")]
    if not names or not sc.camera:
        return {}
    out = {n: [] for n in names}
    for f in range(1, N + 1):
        sc.frame_set(f)
        for n in names:
            v = world_to_camera_view(sc, sc.camera, bpy.data.objects[n].matrix_world.translation)
            out[n].append([round(v.x, 4), round(1 - v.y, 4), round(v.z, 4)])
    sc.frame_set(1)
    return out


def preview(name, frames, w, samples):
    build(name, w, samples)
    sc = bpy.context.scene
    os.makedirs(os.path.join(ROOT, "renders", "preview"), exist_ok=True)
    for f in frames:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(ROOT, "renders", "preview", f"{name}_{f:04d}.png")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"PREVIEW {name} f{f} {time.time() - t:.1f}s", flush=True)


def render(name, w, samples):
    N = build(name, w, samples)
    sc = bpy.context.scene
    out = os.path.join(ROOT, "renders", "frames", name)
    os.makedirs(out, exist_ok=True)
    for f in range(1, N + 1):
        p = os.path.join(out, f"{f:04d}.png")
        if os.path.exists(p) and os.path.getsize(p) > 1000:
            continue
        sc.frame_set(f)
        sc.render.filepath = p
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {name} {f}/{N} {time.time() - t:.1f}s", flush=True)
    print(f"DONE {name}", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "preview":
        preview(a[1], [int(x) for x in a[2].split(",")], int(a[3]) if len(a) > 3 else 540,
                int(a[4]) if len(a) > 4 else 24)
    elif a[0] == "render":
        names = [s["name"] for s in TL["shots"]] if a[1] == "ALL" else a[1].split(",")
        for n in names:
            if n in TWO_D:
                continue
            render(n, int(a[2]) if len(a) > 2 else 720, int(a[3]) if len(a) > 3 else 48)
