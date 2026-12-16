# Can-stove reel: edited remake

`output/stove_toofan_desi_daru.mp4` is the reference clip ("In Plain Motion",
25.108 s, 748 frames at 30 fps) with only the requested changes, edited frame by frame:

- **Captions removed.** The fill method is chosen per section, see `tools/decap_combine.py`.
- **Cans relabelled.** They carry an original energy-drink design, TOOFAN / तूफ़ान, in place of the cola branding.
- **Glass fuel bottle.** The squeeze bottle becomes a glass bottle labelled "देसी दारू", with an amber liquid, a red cap and a pour stream.
- **Flames.** All flames, and the light they cast, are red with orange cores instead of blue.
- **Pushpin** is now metallic black.
- **Utility cutter** is now dark graphite metal.

The output is 1080×1920, 30 fps, H.264, and uses the reference's own audio track.

## Pipeline (`tools/`)

1. **Caption masks and the first temporal fill:** `capmask.py`, `decaption.py` (output `clean2/`).
2. **Other fills, compared side by side and chosen per frame range in `decap_combine.py`:**
   - `decap_shift.py`: shift-map patch fill, used for rock and the red can wall.
   - `mat_synth.py`: rebuilds the cutting-mat grid lines straight through the caption band.
   - `decap_vert.py`: table legs.
   - `pin_fill.py`: pin close-up.
   - `pin_rock.py`: the pin lying on the rock, warped in from its one clear view in frame 701.
3. **Bottle plates and bottle:**
   - Clean plates where the old bottle stood: `bottle_plate.py`.
   - Hand-tracked bottle poses: `bottle_track.py`.
   - The glass bottle sprite and pour stream: `bottle.py`.
4. **Cans:** `track_pin.py` and `cans.py` (can homographies and the label).
5. **Recolours:** `masks.py` and `recolor.py` (cutter, pin, flames).
6. **Final composite:** `edit.py` composites everything and upscales to 1080×1920.

Fonts are read from `$FONTS`: Anton, Yatra One and Noto Sans Devanagari, all under the SIL OFL licence.
