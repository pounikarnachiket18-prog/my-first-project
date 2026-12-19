# Production status — महाराष्ट्र एक्सप्रेस — पत्थर 418

## Decisions (user, 2026-12-19)
- **Our own film, realistic look.** The reference (cartoon "Part 1" reel, 126.7 s, 720×1280) guides pacing and storytelling devices only.
- **New train and assets** built from scratch (the user's earlier VCD reel is not reused).
- **People: faceless cinematic.** Silhouettes, back views, hands, feet, doorways, figures in mist; no sharp face close-ups (no AI-video credits available).
- **Voices:** the user records the Hindi narration and Marathi dialogue in ElevenLabs from `03_VO_SCRIPT_ELEVENLABS.md`; the picture is timed to those MP3s.
- **On-screen text:** Hindi word-by-word captions (key word in yellow) plus subtitles for the Marathi lines.
- **No channel logo** in this film.
- Format: vertical 1080×1920, 30 fps, about 3:00.

## Phases
| Phase | State |
|---|---|
| 1 Reference analysis | done — `01_REFERENCE_ANALYSIS.md` |
| 2 Storyboard | done, awaiting approval — `02_STORYBOARD.md` |
| 3 Visual development | look-dev v1 sent (`docs/lookdev/`): night tunnel, golden valley, loco model check |
| 4 Asset creation | partly (train, track, terrain, trees, tunnel); still to build: Konkan house, station, clock, milestone, diya, characters (silhouette rigs), viaduct, waterfall |
| 5 Scene production | not started |
| 6 Editing + sound | waiting for the user's VO MP3s; score and SFX to be sourced/licensed |
| 7 Final render | — |
| 8 QC | — |

## Pipeline
- `blender/lib/` — `core` (scene, render, materials), `track` (broad-gauge track, OHE), `train` (loco + coaches + path following), `terrain` (heightfields, trees with leaf cards, tunnel portal, far ridges), `sky` (night / blue / monsoon / gold + volumetric mist).
- `blender/shots/` — one script per shot or shared set (`scene_ghat_tunnel.py`).
- `tools/make_decals.py` — Devanagari signage and foliage textures (PIL + raqm; Blender text cannot shape Devanagari).
- Blender 5.3 (pip `bpy`), Cycles CPU. Look-dev cost: ~1.5–2.5 min per 540×960 frame with mist; memory peak ~7 GB.

## Render budget (measured)
- Ghat set build: about 8 min per shot (terrain, tree baking, scatter). Cycles render: 90–110 s per 540×960 frame at 48 samples with mist; peak memory about 4 GB after tree baking.
- 720×1280 frames come to about 3 min each, so the whole film as full animation (about 5,400 frames) would take about 270 h of CPU. Plan: full animation only where things move (train shots, about 25–35 s in total). Slower shots (landscapes, house, clock, milestone, diya) are rendered as stills or depth layers and moved in Remotion (push-ins, parallax, drifting mist, rain, diya flicker). Final output upscaled to 1080×1920.
