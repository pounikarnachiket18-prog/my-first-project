# Sanyuan Bridge: cinematic 3D recreation

Day/night recreation of the supplied reference (`public/reference/reference.mp4`).

- `production/`: reference analysis, shot list, quality report, caption timings, test-frame comparison.
- `blender/sanyuan/`: the shared master scene library (materials, city/bridge, vehicles, machinery, lighting states).
- `blender/scenes/test_frames.py`: Phase 2 DAY/NIGHT look-development frames.

Run (Blender 5.0 `bpy` module, Python 3.11):

    python blender/scenes/test_frames.py both 1.0
