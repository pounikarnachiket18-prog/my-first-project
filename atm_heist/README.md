# ATM heist — five-phase 25 s vertical film (1080×1920, 30 fps)

One Blender project for every phase. Each phase renders only its own time range
and starts from the previous phase's final frame.

| Phase | Time | Status |
|---|---|---|
| 1 | 00:00–00:06 | exterior: truck chains the ATM, pulls it away (not in this folder) |
| 2 | 00:06–00:12 | inside the ATM: cash box, X-ray reveal, crowbar, lid opens (`blender/phase2.py`) |
| 3–5 | 00:12–00:25 | to do; start from `renders/phase2/phase2_final_frame.png` |

## Shared look (do not redesign between phases)
- ATM: charcoal grey with subtle mustard-yellow trim (`assets.build_atm_interior`).
- Cash box: orange painted steel (changed from charcoal at the user's request, 2026-12-16), 0.48 × 0.30 × 0.25 m, lid hinged at the back (`assets.build_cash_box`).
- Currency: procedural ₹500 (stone grey, Red Fort back) and ₹200 (bright yellow, Sanchi Stupa back), `blender/textures.py`.
- Purple security ink: glossy metaball goo, `assets.ink_material`.
- Lighting, AgX Medium High Contrast, Cycles: `assets.build_lighting`, `assets.render_settings`.
- No captions, subtitles, logos or watermarks.

## Phase 2 timing (frame 0 = 00:06.000)
| Frames | Time | Action |
|---|---|---|
| 0–3 | 6.00–6.10 | closed box inside the compartment, slow push-in |
| 4–14 | 6.13–6.47 | X-ray wipe left→right shows the bundles |
| 14–45 | 6.47–7.50 | hold on the see-through box |
| 45–56 | 7.50–7.87 | wipe back right→left, box solid again |
| 68–85 | 8.27–8.83 | crowbar enters from the top right, hooks the lid front |
| 85–101 | 8.83–9.37 | pry: lid front lifts ~20° |
| 101–113 | 9.37–9.77 | lid flies open to ~104°, crowbar leaves; camera pulls back and up |
| 114–179 | 9.80–11.97 | push-in over the open box of notes |
| 137–179 | 10.57–11.97 | purple ink starts squirting (reference timing; `noink` variant without it) |

## Build / render
```
pip install bpy pillow numpy        # Blender 5.3 as a Python module
python blender/textures.py          # note textures
python blender/phase2.py build      # writes blender/atm_heist_phase2.blend
python blender/phase2.py render OUT 0 179 samples=12
python blender/phase2.py render OUT 137 179 noink samples=12
```
