# ATM security-ink documentary (25 s, 9:16, 1080×1920, 30 fps)

A recreation of the reference reel, built in five phases. Each phase renders only its own time segment, so the five
clips can be joined into one seamless 25-second video.

| Phase | Reference time | Frames | Status |
|---|---|---|---|
| 1–4 | 00:00–00:24 | 720 | made in earlier sessions; their files are not in this repository |
| 5 — Final warning | 00:24.00–00:25.07 | 32 | `output/phase5_final_warning.mp4` |

## Shared asset library (use this for every phase)

- `blender/lib_assets.py`: Indian bank facade, ₹500/₹200 notes, purple security ink, red cross, daylight rig,
  camera (45.6 mm, vertical 36 mm sensor, focus object), and Cycles/colour settings. Import it; don't redefine objects.
- `tools/make_textures.py`: draws the stylised note textures and the brick texture into `blender/textures/`.
- `tools/encode_phase.sh`: frames → MP4, and saves the phase's last frame for continuity.

Palette constants (`PURPLE_INK`, `BANK_BLUE`, `MUSTARD`, `CHARCOAL`, `CROSS_RED`) live in `lib_assets.py`.

## Phase 5

```
pip install bpy==5.3.1            # Blender as a Python module (Python 3.13)
python3 tools/make_textures.py blender/textures
python blender/phase5_final_warning.py <frames_dir>           # 32 frames, Cycles 48 spp + denoise
python blender/phase5_final_warning.py <frames_dir> --preview # 540×960 check
bash tools/encode_phase.sh <frames_dir> p5 output/phase5_final_warning.mp4 output/phase5_final_frame.png
```

Shot: a slow push-in (0.88 m dolly) on the brick facade. The purple-ink ₹500 note floats in sharp focus (f/0.38
shallow depth of field). The red cross is already popping at 00:24.00, as in the reference: it overshoots to 110 % by
frame 3 and settles by frame 6. Clean ₹500/₹200 notes drift out of focus in the lower foreground. There are no
captions or added text. `output/phase5_final_frame.png` is the documentary's closing frame; there is no outro.
