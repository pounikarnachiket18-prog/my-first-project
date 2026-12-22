# The Fall of the Space Station: India Edition
Vertical 9:16, about 79 s, Blender (Cycles) + Remotion. Current phase: asset validation, before full production.

- `docs/01_REFERENCE_AND_SHOT_PLAN.md`: reference breakdown, 19-shot plan, sources, known approximations
- `docs/02_VOICEOVER_OPTIONS.md`: three Hinglish scripts
- `output/`: docking, match and traffic previews; `output/lookdev/`: city stills

## Code
| File | Purpose |
|---|---|
| `blender/space.py`, `dock_anim.py` | NASA ISS, crew capsule, Earth, docking animation |
| `blender/city.py` | Real-footprint cities, moving traffic, street-level road detail |
| `blender/landmarks.py` | Stadium, Sea Link, Zero Mile, India Gate and the other landmarks |
| `blender/live.py`, `human.py` | Cricket match, crowd, skinned players |
| `blender/vehicles.py` | Indian vehicles |
| `blender/live_anim.py` | Moving previews: `live_anim.py match OUT 450 20 15 5` |

Run with the pip `bpy` 5.3.1 module (Python 3.13). Source data (NASA models, Overture, Sentinel-2, MakeHuman) is downloaded separately and is not in git.
