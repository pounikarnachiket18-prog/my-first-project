# Why you should never push your fridge against the wall

Vertical 9:16 film for JUST KNOW IT, original 3D made in Blender. About 67 s; script in `script.txt`.

- `blender/scene.py SHOT out.png` renders one shot; `fridge.py` is the fridge, `mats.py` the materials.
- `blender/fetch_assets.py DIR` downloads the CC0 Poly Haven models and textures; set `DAM_ASSETS=DIR`.
- `henry/` is Henry from the English Countryside film (same design files). He needs the MPFB add-on
  (https://files.makehumancommunity.org/plugins/mpfb2-latest.zip) in Blender's `user_default` extensions,
  and the Poly Haven texture `poly_wool_herringbone` in `assets/textures`.

- `henry/lib/south.py` is his look here (shirt, tilak); `blender/henry_act.py` poses him and drapes the lungi for every pose.
- `desi.py` dresses the Indian kitchen, `story.py` the accident shots, `bill_art.py` paints the bill, notes and lungi cloth.

## Film
`blender/timeline.py` is the running order (clip, seconds, line). Motion lives in `anim.py`.
1. `python henry/build.py DIR/henry.blend`, then `python scene.py CLIP frames/CLIP --w 576 --spp 4 --frames 0:N` for every clip (N = seconds x 24 + 8; finished frames are skipped on a restart).
2. `python edit.py frames film.mp4 [voice.mp3]` adds captions and the synthesised sound effects.

## Paused on 2026-12-29
`clips/` holds the frames rendered so far (near-lossless, 24 fps, numbered from 0). Complete: `0_push`, `0_push@b`, `3_ice`, `3_ice@b`, `4_blast`, `5_story`; any others there are only partly rendered.
To go on: unpack each clip to `film/CLIP/CLIP_%04d.png` (`ffmpeg -i clips/CLIP.mp4 -start_number 0 ...`), rebuild `henry.blend` and the assets, correct the paths in `blender/render_all.sh` and run it; it skips frames that exist. The recorded voiceover is still to come.
