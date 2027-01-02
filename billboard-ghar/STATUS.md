# Billboard Ghar: status
- World, hoarding, home props, cast (Veer, Sandeep, Raju), IK performance engine, baking and resumable renderer all work.
- `blender/film.py` holds a first test choreography that followed a reference video closely. The user asked for an ORIGINAL film instead (no shot matching, no eye ad, no contest ending). Replace it with the new story; do not release the test.
- Rebuild: `fetch_assets.py`, Poly Haven HDRI `kloofendal_48d_partly_cloudy_puresky` 4k EXR to `assets/hdr/sky.exr`, `node art/art.js`, `people.py NAME`, `film.py`, `render.py OUT START END`.
- Render cost: about 7-12 s per 720x1280 frame on 4 cores.
