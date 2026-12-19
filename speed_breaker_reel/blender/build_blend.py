"""Build the whole scene once (all shot cameras) and save it, so renders can start from the .blend.
Usage: python3 build_blend.py [out.blend]"""
import os
import sys
import time

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import world  # noqa
import shots  # noqa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "output", "scene.blend")
os.makedirs(os.path.dirname(out), exist_ok=True)
t0 = time.time()
W = world.build()
for shot in shots.SHOTS:
    shots.setup(shot, W)
sc = bpy.context.scene
# per-shot fill lights only light their own shot
for shot, (f0, f1) in shots.SHOTS.items():
    fo = bpy.data.objects.get(shot + "_fill")
    if fo is None:
        continue
    for f, hide in ((0, True), (f0, False), (f1 + 1, True)):
        fo.hide_render = hide
        fo.keyframe_insert("hide_render", frame=f)
sc["hit_t"] = W["hit_t"] or 0.0
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("saved", out, round(time.time() - t0, 1), "s")
