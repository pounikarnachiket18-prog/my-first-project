"""precompute figures into the cache: cast.py 'mason(3)' ..."""
import sys, os, time; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'village-dam', 'blender')]; os.environ.setdefault('DAM_FLOW', '/x'); import bpy, human as H
bpy.ops.wm.read_factory_settings(use_empty=True)
for e in sys.argv[1:]: t = time.time(); r = eval('H.' + e); print(e, len(r), round(time.time() - t, 1), flush=True)
