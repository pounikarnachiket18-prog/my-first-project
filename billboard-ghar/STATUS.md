# सपनों का घर (Billboard Ghar)
Original 58 s vertical film. A tipsy young man gets dropped off a bike at night, mistakes a builder's hoarding for his home, wakes up on it and decides to build one behind it.

| Time | Scene |
|---|---|
| 0-7.6 | Night: dropped off a friend's bike, sees "सपनों का घर, सिर्फ ₹85 लाख" |
| 7.6-14 | Climbs, slips, sleeps under the price until sunrise |
| 14-17.6 | Wakes up 9 m in the air, finds the gap behind the ad |
| 17.6-26 | Planks by pulley, floor, monsoon, old film flex becomes the roof |
| 26-31 | Chai arrives by bucket |
| 31-41 | The home opened like a dolls' house; a painted window becomes real |
| 41-50 | One window glows; the poster man finds him; chai settles it |
| 50-58 | Two windows, then one in every hoarding down the highway |

Build: `people.py NAME` (x4), `node art/art.js`, `node art/art2.js`, `blender/film.py`, `blender/render.py OUT 1 1740`, `sound.py`, then the Remotion composition `BillboardGhar` in `../video` (needs `public/billboard-ghar/picture.mp4`).

Downloads not in git: textures (`fetch_assets.py`), Poly Haven HDRI `kloofendal_48d_partly_cloudy_puresky` 4k EXR as `assets/hdr/sky.exr`, and the vidIQ library sounds named in `assets/sfx/SOURCES.md`.
