# ATM cash-box security ink — Phase 3 (reference 00:12–00:18)

Phase 3 of 5 in the 25-second ATM-theft reel, recreated shot-for-shot from the reference's 12–18 s.
Blender 5.3 (Python module) and Cycles on CPU. Output: 6.000 s, 1080×1920, 30 fps, H.264, no audio,
no captions or text.

## Master scene (shared by all phases)
`scene/atm_cashbox_master.blend` is built by `tools/build_scene.py` and holds every shared asset and setting:
- charcoal powder-coated steel cash box, lid hinged at the back and opened past vertical
- ATM vault compartment: mustard-yellow walls with ribbed panels, charcoal frame, sill and plinth, open vault door, LED ceiling strip
- loose stylised ₹500 (stone grey) and ₹200 (yellow) notes over a packed bundle bed (`tools/make_note_textures.py`)
- tan pavement, bank brick wall, and the tow chain on the ground
- purple security ink (reference colour about sRGB 173,33,193), water, lighting, camera (30 mm, vertical 36 mm sensor), Cycles settings

The scene contains no truck or bank exterior yet. Phases 1, 2, 4 and 5 should add those to this same file so the materials and lights stay identical.

## Phase 3 timeline (`tools/render_phase3.py`)
| time (s) | reference time | action |
|---|---|---|
| 0.00–0.12 | 12.00 | clean open box (continuity with the end of Phase 2) |
| 0.12–1.05 | 12.1–13.0 | six dye packs fire: purple jets spray up out of the notes (metaball liquid, ballistic droplets) |
| 0.2–1.4 | 12.2–13.4 | droplets land, splat and soak in (world-space stain map with capillary spread) |
| 1.3–2.3 | 13.3–14.3 | camera pushed in close; dye wicks through every note from its edges |
| 2.3–3.4 | 14.3–15.4 | camera rises to the overhead view, then descends |
| 3.45–4.35 | 15.45–16.35 | water poured onto the notes; the ink does not wash off |
| 4.35–5.0 | 16.35–17.0 | pull back |
| 5.0–6.0 | 17.0–18.0 | cut low, then wide: stained notes lift and spill out; the box stays full of purple notes |

## Render
```
python tools/make_note_textures.py assets/textures
python tools/build_scene.py .
python tools/render_phase3.py -- --blend scene/atm_cashbox_master.blend --out renders/frames --samples 14 --skip-existing
tools/encode.sh
```
Outputs:
- `renders/phase3_security_ink_1080x1920.mp4`
- `renders/phase3_first_frame.png`
- `renders/phase3_final_frame_for_phase4.png` (the continuity reference for Phase 4)

`--frames 180 --no-render --save-blend scene/phase3_end_state.blend` saves the scene exactly as it stands on the last frame.
