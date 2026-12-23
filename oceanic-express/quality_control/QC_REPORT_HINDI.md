# QC report: Hindi film, 2026-12-23

Master: `oceanic_express_hindi_final.mp4` (170 MB, sent to the user; too large for GitHub). Copy here: `final_output/oceanic_express_hindi_small.mp4` (6 Mbit/s, 56 MB).

| Check | Result |
|---|---|
| Picture | 1080×1920, 30 fps, 2,136 frames, 71.2 s, H.264: pass |
| Sound | AAC stream identical (MD5) to `reference/hindi_fitted.m4a`: pass |
| Full decode, black frames, frozen pictures of 0.3 s or more | none found: pass |
| Stills from every scene, Hindi captions legible | viewed: pass |
| Listening test | not done (no way to hear audio here) |

## How the pictures were made
The planned full render of every frame was stopped at the user's request for speed.
- About half the scenes have every 2nd frame rendered in Blender at 1080×1920, the rest every 4th; the frames between are optical-flow estimates (`scripts/interpolate.py`).
- Falling trams (frames 96–151 and 946–1034): every frame rendered; every 2nd one at 720×1280, 4 samples, enlarged.

## Known limits
- Brief double images on fast parts in the workshop (seen at film frame 771) and possibly on fast fish.
- `blender/film/render_final.sh` can still render the missing frames; it takes about 2 days on 4 CPU cores.

`scripts/build_hindi_final.sh` records the exact build steps (paths are from the original machine).

# Version with Just KnowIt signs, 2026-12-23
`oceanic_express_hindi_justknowit.mp4` (171 MB, sent to the user); copy here: `final_output/oceanic_express_hindi_justknowit_small.mp4`.
- 1080×1920, 30 fps, 2,136 frames, 71.2 s; sound stream identical (MD5) to `reference/hindi_fitted.m4a`; no decode errors, black or frozen pictures: pass.
- Signs on every heritage tram, sides and both ends; none on the steel trains or inside the carriage. Stills from every outdoor scene viewed; sign brightness follows the tram paint without flicker.
- Method: `blender/film/brand.py` renders exact sign masks from the real scenes, `scripts/brand_comp.py` paints them into the frames, `scripts/build_hindi_justknowit.sh` builds the film.
- Not done: listening test.
