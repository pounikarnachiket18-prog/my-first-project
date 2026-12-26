# 11 Remotion project structure

```
remotion/
  src/index.ts        entry
  src/Root.tsx        composition "Gaiduchok", 1080x1920, 24 fps, 1920 frames
  src/Film.tsx        shot sequence with dissolves, black at the end
  src/shots.json      written by docs/build_plan.py
  public/shots/ID/    graded frames per shot (when rendered)
  public/audio/       seven stems (when made)
```

- **Branding:** none in Remotion. The JUST KNOW IT logo exists only inside the 3D town, as a painted shop signboard on the five-storey block. No watermark, overlay or logo card. It is the one deliberate anachronism in the street.
- **Unbuilt shots** show a plain card with the shot number, so timing can be reviewed early.
- Blender makes every picture. Remotion only cuts and places audio. No fake camera shake. The only transition is a plain dissolve.
- The skeleton is separate from the existing `video/` project, which is untouched.

## Render commands
```
blender/render_all.sh draft            # 360x640, 24 fps, whole film, for checking
blender/render_all.sh final            # 720x1280, 24 fps, resumes where it stopped
python3 audio/build_audio.py narration_48k.wav   # score, effects and mix follow docs/shots.json
sh remotion/export_final.sh              # assemble and write the final upload file
```
Copy `renders/draft` or `renders/frames` to `remotion/public/shots` and the mix to `remotion/public/audio/mix.wav`. Props: `step` 2 for the draft, 1 for the final.

`audio/guide_voice.py` makes a temporary offline voice for checking timing. It must never be released: its voice model is licensed for non-commercial use only.

## 50 s cut
```
python3 audio/fit_vo.py 50 && python3 audio/retime50.py          # voice at 1.78x, then shot timing from the same words
CUT=50 python3 audio/build_audio.py audio/cut50/vo_fit.wav
for i in 0 1 2 3; do python3 remotion/cut50.py renders/tmp/c50/$i.mp4 $((i*375)) $((i*375+375)) & done; wait   # 30 fps picture from renders/frames
```
Then join the four parts and add the mix at about -14.5 LUFS. No new Blender render is needed.
