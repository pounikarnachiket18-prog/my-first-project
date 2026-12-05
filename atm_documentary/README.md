# Just KnowIt — "Why every ATM room has an AC" (3D documentary)

A recreation of the reference explainer: same story, same ATM explanation and the same character style, with the Just KnowIt identity (the channel's own logo and red #C0010F), a Netflix-style documentary finish (dark grade, cold-open title card, channel ident, logo on every frame) and new cinematography.
The 3D is made in Blender (procedural Python, Cycles). The edit, typography and sound are assembled in Remotion, and FFmpeg does the final encode.

**Status: Phase 5.** The Scene 01 preview is waiting for visual-direction approval. Scenes 2–6 start after sign-off.

```
atm_documentary/
  docs/01_reference_breakdown.md   Phase 1: shot-by-shot analysis + scene plan
  blender/
    make_textures.py               brand textures (logo, ATM screen UI, header, AC badge)
    textures/                      generated PNGs
    lib/                           reusable assets (procedural, parametric)
      common.py                    render setup, materials (brushed alu, powder-coat…), helpers
      room.py                      ATM lobby (panelled wall, graphite band, terrazzo, LED skirting)
      atm.py                       Just KnowIt ATM (hinged safe door, tilted head, keypad, card reader)
      ac.py                        split AC (animated louver, badge, display)
      airflow.py                   animated blue airflow streams (shader-driven dashes + reveal)
      character.py                 customer: body, garments, sculpted head, goggles, rig, IK posing
    scenes/
      scene01_ac_cold_open.py      Scene 01 (8 s): AC macro -> crane down to ATM + customer
      lookdev_stills.py            review stills (ATM hero, goggles POV, top-down, character)
    blend/scene01_ac_cold_open.blend
  tools/
    sound_scene01.py               procedural sound design synced to scene events
    assemble_scene01.sh            frames -> Remotion -> FFmpeg master
  renders/previews/                preview MP4 + look-dev stills
video/src/atm/                     Remotion project (own entry: src/atm/index.ts)
```

## Rebuild Scene 01
```bash
pip install bpy==5.3.0                       # Blender as a Python module
cd atm_documentary/blender && python3 make_textures.py
cd scenes && python3 scene01_ac_cold_open.py --render --scale 67 --samples 16   # preview plates
python3 lookdev_stills.py
bash ../../tools/assemble_scene01.sh
```
The preview plates are rendered at 1286×723 with 16 samples and upscaled to 1080p, to keep the review loop fast on a 4-core CPU. The final production renders natively at 1920×1080 with more samples (`--scale 100 --samples 48`).
