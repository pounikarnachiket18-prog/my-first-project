"""Builds each character once and caches it as a .blend in assets/build (not committed)."""
import bpy, os, sys
from . import cast, characters as ch
B = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "build")); os.makedirs(B, exist_ok=True)
def build(who):
    bpy.ops.wm.read_factory_settings(use_empty=True); ch.build(getattr(cast, who)); bpy.ops.wm.save_as_mainfile(filepath=f"{B}/chr_{who}.blend", compress=False); print("SAVED", who)
if __name__ == "__main__": build(sys.argv[1])
