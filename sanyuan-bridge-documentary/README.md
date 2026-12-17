# Sanyuan Bridge: cinematic 3D recreation

Day/night recreation of the supplied reference (`public/reference/reference.mp4`).

- `production/`: reference analysis, shot list, quality report, caption timings, test-frame comparison.
- `blender/sanyuan/`: the shared master scene library (materials, city/bridge, vehicles, machinery, lighting states).
- `blender/scenes/test_frames.py`: Phase 2 DAY/NIGHT look-development frames.

Run (Blender 5.0 `bpy` module, Python 3.11):

    python blender/scenes/test_frames.py both 1.0

Final render and assembly:

    bash tools/render_final.sh          # all shots, final quality (resumable)
    python3 tools/sync_data.py          # captions/EDL/label anchors -> src/data
    python3 tools/make_edit_sfx.py      # SFX retimed to the Hindi VO edit
    python3 tools/make_plate.py final   # time-warped picture plate
    npx remotion render Final output/final.mp4 --codec=h264 --audio-codec=aac
