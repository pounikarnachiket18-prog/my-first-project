# How a small river dam can power an Indian village: scene timings

Film: `output/village_dam_film_1080x1920.mp4`: 65 s, 1080x1920, 24 fps, silent audio track, no on-screen text.

| Time | On screen |
|---|---|
| 0-5 s | Sahyadri river valley, fishermen casting a net, floating diya |
| 5-12 s | Three boulders placed across the river, then the overhead view |
| 12-16 s | Water rushing through the gaps, then underwater |
| 16-21 s | Small stones, clay and stone layers; the water rises |
| 21-23 s | Water overtops the loose wall and washes it away |
| 23-27 s | Stone block wall on bedrock, side spillway |
| 27-31 s | Side cutaway: pressure grows with depth and cracks the thin wall |
| 31-34 s | Wide, stepped concrete dam |
| 34-40 s | Reservoir fills, tricolour raised, fishermen return, spillway flows |
| 40-47 s | Pipe and valve installed, side view, turbine placed, valve opened |
| 47-49 s | Riding with one water drop through intake, pipe, valve and nozzle |
| 49-56 s | Wheel turns, generator with marigold garland, needle rises |
| 56-64 s | Dusk: diyas, then the village lights come on pole by pole |
| 64-65 s | Dissolve to the morning river; the last frame leads into the first (seamless loop) |

## Rebuild
1. `blender/fetch_assets.py` downloads the CC0 textures and models (Poly Haven); set `DAM_ASSETS` and `DAM_FLOW` to the asset and simulation folders.
2. `blender/flow.py <DAM_FLOW>` runs the river simulation.
3. `blender/render.py <SHOT> <frames> --w 720 --spp 4` for shots A B C D E F G H J W I.
4. `assemble.py <frames> film.mp4` joins, upscales from 720x1280 and adds the silent track.
