# nepal-flood: "वही पत्थर"
Original 9:16 Blender film. Script, shot list and facts: `docs/SCRIPT.md`. Stills: `stills/`.
1. `python sim/terrain.py OUT && python sim/flow.py OUT && python sim/pick.py OUT` (numba): gorge, rock-ice slide, debris dam, lake, breach
2. `SIM=OUT python blender/shots.py s07 out.png 60 28` (bpy 5.3): one still per shot
Status: stills done, animation not started.

## Shot 5 data credits
Relief: AWS Terrain Tiles (Tilezen/Mapzen terrarium; SRTM and other public sources, https://registry.opendata.aws/terrain-tiles/). Colour: NASA Blue Marble.
Vertical scale is exaggerated about 3x; the dam and the rivers are drawn larger than life. River courses are traced on the elevation data (`sim/geo.py`, `sim/geo2.py`).

## Build
`f4all.sh "1 2 3 4 5 6 8"` renders, `blender/anim_slide.py` is shot 7, `sim/sound*.py` make the sound, `assemble.sh OUT.mp4` joins everything.
