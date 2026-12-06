"""Export per-frame screen-space anchors (0..1) for Remotion labels, without rendering."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from bpy_extras.object_utils import world_to_camera_view
import build_scene, anim
S = build_scene.build()
sc = bpy.context.scene
out = []
for f in range(anim.FRAMES):
    t = f / anim.FPS
    st, si = anim.apply(S, t)
    bpy.context.view_layer.update()
    an = {}
    for k, fn in anim.ANCHORS.items():
        co = world_to_camera_view(sc, S.cam, fn(S))
        if co.z > 0:
            an[k] = [round(co.x, 4), round(1 - co.y, 4)]
    out.append(an)
path = sys.argv[-1]
json.dump(out, open(path, 'w'))
print('anchors', len(out), path)
