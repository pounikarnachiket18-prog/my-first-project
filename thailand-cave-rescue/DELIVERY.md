# Thailand Cave Rescue: delivery notes

**Film:** `edit/out/thailand_cave_rescue_Doc_1080p30.mp4`
- 5:38, 1920×1080, 30 fps, H.264
- AAC 320 kbps stereo
- Loudness −15.6 LUFS integrated, −1.5 dBTP

The video file is not in git because of its size. To rebuild it, see "Re-render the film" below.

## What is in the film

The structure is 57 shots: 52 rendered in Blender and 5 full-screen graphics. They follow the story order of the reference, from the
23 June 2018 entry to the final rescue on 10 July, and end on a dedication to Saman Kunan.

**Facts:** every date, number and procedure is checked against `docs/02_FACT_SHEET.md`.

**Narration:** Hindi, with Devanagari captions. The script is in `docs/03_VO_SCRIPT_HINDI.md`.
- The voice in this version is a **temporary synthetic voice**. It is there only for timing.
- The two English lines ("How many of you?" / "Thirteen.") are kept in English, as spoken in the real footage.

**Music:** an original score, rendered with the FluidR3 GM soundfont (MIT).

**3D assets:** all CC0, from MakeHuman (people) and Poly Haven (rocks, plants, textures).

**Map data:** Natural Earth (public domain).

## Replacing the temporary voice with your own recording

1. Record the script in `docs/03_VO_SCRIPT_HINDI.md`. You can supply it either way:
   - **one continuous take**, read in order with a short pause between lines; or
   - **one file per line**, named by line id (`N00.wav`, `N01.wav`, …).
2. Fit it to the locked picture. Lines that run a little long are sped up by at most 12%, and anything still too long is reported:
   ```
   python tools/fit_user_vo.py --take my_take.wav      # or: --dir my_lines/
   #   add --skip-english if you did not record the two English lines
   python tools/audio/mix.py production/vo_timeline_user.json audio/vo_user
   python tools/edit_data.py production/vo_timeline_user.json
   ```
3. Re-render the film (next section).

## Re-render the film

```
tools/final_render.sh Doc
```
This takes about 40 minutes on 4 CPUs. Do not run it alongside Blender renders.

`DocClean` renders the same film with no captions.

## Known limitations

- **Faces:** they are stylised MakeHuman characters, not likenesses of the real people.
- **Cave and landscape:** the cave geometry, mountains and camera angles are artistic reconstructions. The credits say so.
- **Rendering quality:** everything was rendered at 960×540 and upscaled to 1080p, because the machine has no GPU. This makes fine detail softer than a native 1080p render.
- **Minor visual flaws:** the gloved hand in the visibility shot is blocky, and the foil blankets are speckled.
