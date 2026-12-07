# Render notes

## Requirements

- Python 3.11+ with `pip install bpy==5.3.* numpy scipy pillow` (Blender as a Python module, Cycles CPU).
- Node 22 + Remotion 4.0.469. `remotion/node_modules` is a symlink to the repo's `video/node_modules`;
  elsewhere run `npm install` inside `remotion/`.
- Chromium for Remotion: `remotion.config.ts` points at the pre-installed headless shell; override with
  `REMOTION_CHROME=/path/to/chrome-headless-shell`.

## 1. Livery textures (only when the branding changes)

```bash
python3 blender/scripts/textures.py
```

Writes `blender/textures/coach_livery.png` (flag, वन्दे भारत · VANDE BHARAT, Just KnowIt badge),
`nose_livery.png` and the roughness masks. Hindi is shaped with PIL + raqm using Hind Bold.

## 2. Blender shots

```bash
cd blender/scripts
# one shot, any size; also saves blender/scenes/<shot>.blend and remotion/public/data/<shot>.json
python3 render_shot.py sh03 --pct 50 --samples 16 --save-blend --out ../renders/sh03
# everything (args: pct samples outdir step "shots" threads)
./render_all.sh 30 10 renders_preview 3          # quick preview, every 3rd frame
./render_all.sh 50 16 renders 1 "sh01 sh03 sh05 sh06r sh08" 2 &   # final, two halves in parallel
./render_all.sh 50 16 renders 1 "sh02 sh04 sh06g sh07" 2 &
```

Existing frames are skipped, so an interrupted render resumes where it stopped.
`--pct 100` gives native 1080x1920; 50 % is upscaled in Remotion.

Shots: `sh01` cabinet + train pass, `sh02` cable at the cabinet base, `sh03` detector macro,
`sh04` bogie tracking + slow-motion detection, `sh05` monitored section A→B, `sh06g/sh06r` signal
green/red, `sh07` passenger interior, `sh08` golden-hour aerial.

Every run also exports per-frame screen positions of the labelled 3D points (cabinet, cable, detector,
Point A, Point B) and the axle counts at A and B (computed from the real axle positions of the 8-car
rake) to `remotion/public/data/<shot>.json`. The Remotion labels and counters read these files.

## 3. Audio

```bash
python3 audio/tools/build_audio.py
```

Builds `remotion/public/audio/music.wav` (original score) and `sfx.wav` (the user's three train
recordings placed per scene + designed effects).

**Narration:** record `audio/narration/VO_SCRIPT_elevenlabs.txt` in ElevenLabs, save it as
`remotion/public/audio/vo.mp3`, and re-render. The composition detects the file, plays it, and ducks the
music.

## 4. Remotion

```bash
cd remotion
# preview from the preview frames (half resolution)
npx remotion render src/index.ts AxleCounter ../output/previews/preview.mp4 \
  --props='{"frames":"renders_preview","step":3}' --scale=0.5
# final
npx remotion render src/index.ts AxleCounter ../output/final/Indian_Railways_Axle_Counter_Documentary.mp4 \
  --props='{"frames":"renders","step":1}' --codec=h264 --crf=16 --audio-codec=aac --audio-bitrate=256k
```

The edit (EDL) is in `remotion/src/compositions/AxleCounter.tsx`. It must stay in step with the
timeline in `audio/tools/build_audio.py`.

## Timing

Cycles CPU (4 cores): about 4–6 s per frame at 30 % and about 10–14 s at 50 %, 16 samples + OIDN.
1,380 Blender frames in total.
