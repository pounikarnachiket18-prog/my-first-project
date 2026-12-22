# How to render

1. `python3 scripts/fetch_polyhaven.py`, then `python3 blender/lib/people.py` (needs MPFB, see the asset bible).
2. `blender/film/render_all.sh PCT SAMPLES STEP OUT_DIR` renders all scenes. PCT is a percentage of 720x1280. It skips finished frames, so it can be stopped and restarted.
3. `python3 scripts/assemble.py FRAMES_DIR remotion/public/plates 1080 1920` joins scenes: cuts, the 41-42 s dissolve, the rising-water wipe at 66.5 s.
4. `python3 scripts/build_captions.py` and `python3 scripts/marker.py` refresh caption and depth-rule data.
5. In `remotion/`: `npm install`, `npm run render` (silent picture).
6. `ffmpeg -i picture.mp4 -i reference/reference_audio.m4a -map 0:v -map 1:a -c copy out.mp4` adds the untouched original audio.

One scene: `python3 blender/film/shots.py s07 --frames 1300,1480 --out DIR`. A Blender file: add `--save DIR`.
