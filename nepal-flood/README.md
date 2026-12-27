# nepal-flood: "वही पत्थर"
Original 9:16 Blender film. Script, shot list and facts: `docs/SCRIPT.md`. Stills: `stills/`.
1. `python sim/terrain.py OUT && python sim/flow.py OUT && python sim/pick.py OUT` (numba): gorge, rock-ice slide, debris dam, lake, breach
2. `SIM=OUT python blender/shots.py s07 out.png 60 28` (bpy 5.3): one still per shot
Status: stills done, animation not started.
