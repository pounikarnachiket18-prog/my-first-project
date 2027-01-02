# Billboard Ghar
62.2 s vertical film (1866 frames, 30 fps). Up to 56 s it follows the reference reel's beats and cameras with new characters, Indian set dressing and the hoarding "हाइट बढ़ाओ के लिए कॉल करें".

Build: `blender/people.py NAME` for Veer, Sandeep and Raju, `node art/art.js`, `blender/film.py`, `blender/render.py OUT 1 1866`, `sound.py`, then `npx remotion render src/billboard-ghar.tsx BillboardGhar out.mp4` in `../video` (own entry file, so the other videos' online fonts are not loaded; needs `public/billboard-ghar/picture.mp4`).

Not in git: textures (`fetch_assets.py`), the Poly Haven HDRI `kloofendal_48d_partly_cloudy_puresky` 4k EXR as `assets/hdr/sky.exr`, and the library sounds named in `assets/sfx/SOURCES.md`.

The alternative story version, "सपनों का घर", is kept in git at commit `61d7b26`.

Original additions: the eyes on the hoarding look around, sleep, blink and wink, and in the last four seconds the "height" hoarding itself grows taller with both men on it.

## Delivered

Full 62.2 s film rendered on 2027-01-02: 1866 frames at 720x1280, 8 samples, scaled to 1080x1920 in the final encode. Music and effects only; the Hindi voice-over in `docs/VO_SCRIPT_HI.md` is still to be recorded and mixed in.
