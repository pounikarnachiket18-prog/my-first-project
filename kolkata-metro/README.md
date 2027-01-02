# NADI KE NEECHE METRO! (Kolkata underwater metro, 70 s, 9:16)
1. `pip install bpy==5.2.6 scipy numpy pillow`
2. `python blender/fetch_assets.py <assets>` (CC0, Poly Haven), `export DAM_ASSETS=<assets> KM_TMP=<temp folder>`
3. Still: `python blender/render.py section out --w 480 --spp 8 --at .5`. Whole shot: `python blender/render.py section frames/section --w 720 --spp 6` (about 10 s a frame on 4 cores, 1842 frames)

Shots and lengths are in `blender/timeline.py`, the script in `voiceover.txt`. The channel records the voice; set the shot lengths to that recording before the full render.
Still to do: full render, edit with dissolves, Hindi subtitles, labels (520 METRE, 30 METRE NEECHE, 66 DIN, 45 SECOND, 33 METRE GEHRA), hook text, cover, sound effects.
