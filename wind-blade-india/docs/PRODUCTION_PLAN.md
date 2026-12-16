# Blade Lifter — India (Sahyadri ghats) adaptation

Indian-context remake of the reference short (`reference/reference.mp4`, 720×1280, 30 fps, 53.73 s).
The concept, the narration, the shot order, the timing and the animation logic are kept. The environment,
the cab styling and the small story props change to Maharashtra.

## 1. Reference analysis

| Item | Reference | This version |
|---|---|---|
| Format | 9:16, 30 fps, 53.73 s, 20 shots | 9:16, **1080×1920**, 30 fps, 53.73 s (1612 frames), same 20 shots |
| Hero | white blade on a yellow hydraulic **blade lifter** with a turning ring at the root, multi-axle trailer | same mechanism and proportions (62 m blade, 5-line steerable trailer, lifter, clamshell turning ring, tip spinner) |
| Cab | generic European tractor | white Indian heavy-haul tractor, right-hand drive, yellow MH plate, nimbu-mirchi, tassels, garland |
| World | grassy hills, pines, rocky peaks | Sahyadri ghats: green slopes, flat-topped basalt mesas, teak/mango trees, laterite shoulders, Mangalore-tile houses, chai stalls, hairpin signs, W-beam rails, milestones, electric poles, wind farm on the ridge |
| Captions | phrase-by-phrase, words appear as spoken, white with yellow keywords, black outline, ~75 % height | same timings and highlights (`remotion/captions.json`) |
| Labels | dark box, cyan mono text, dashed leader to a dot | same, anchored on projected 3D points (`renders/labels/*.json`) |
| Transitions | whip/motion-blur pans, one hard cut at 17.2 s | 2D directional-smear whips at every cut, hard cut at 17.2 s |
| Audio | narration, no music bed | same narration track + synthesized SFX only (`audio/make_audio.py`) |

Narration (kept word for word): *If you haul a giant wind turbine blade up a mountain road, you have a blade lifter. But at the first
sharp turn, the tip swings out and smashes right through a house. So you put a hydraulic arm on the back that lifts the
blade up toward the sky. This is a blade lifter. Now the blade swings over the rooftops and you take the turn without
touching a thing. But standing up, the blade catches the wind like a sail and your whole truck tips over. So you add a
ring to the root that turns the blade so its thin edge faces the wind. Now the wind slips right past the blade and you
stay on your wheels. And that spinner on the tip? It's not a mistake. It measures the wind, so you know when to roll the
blade. Add a big horn, a sandwich and an oversize sign. Real trucks like this carry blades longer than seventy meters
through the mountains. Congratulations, you have built a blade lifter.*

## 2. Shot breakdown

| # | Frames | Time (s) | Shot | Action / beat |
|---|---|---|---|---|
| S01 | 0–152 | 0.0–5.1 | low chase behind the blade tip on the valley straight | rig heads toward the ghats; oncoming bike; village houses |
| S02 | 152–198 | 5.1–6.6 | low side view at the first sharp bend | tip swings out and smashes a tiled house (chunks, dust, camera shake) |
| S03 | 198–243 | 6.6–8.1 | high three-quarter over the wreck | truck carries on through the debris |
| S04 | 243–299 | 8.1–10.0 | cab interior, RHD driver | driver turns, mouth "O" |
| S05 | 299–330 | 10.0–11.0 | top-down over the trailer | trailer and lifter base |
| S06 | 330–420 | 11.0–14.0 | orbit round the lifter | hydraulic rams raise the blade toward the sky |
| S07 | 420–516 | 14.0–17.2 | low side view, blade raised | label **BLADE LIFTER** |
| S08 | 516–580 | 17.2–19.3 | hard cut: high view over hairpin 1 village | blade passes over the rooftops |
| S09 | 580–645 | 19.3–21.5 | wide orbit around the hairpin | the turn is taken without touching anything |
| S10 | 645–720 | 21.5–24.0 | low rear view, blade near vertical | wind streaks, blade acts as a sail |
| S11 | 720–798 | 24.0–26.6 | wide side view on the valley road | the rig rolls over and lands with dust |
| S12 | 798–876 | 26.6–29.2 | crane at the tipped rig | clamshell ring closes; label **TURNING RING** |
| S13 | 876–1080 | 29.2–36.0 | rising view along the raised blade | ring rolls the blade 90°, edge to the wind, streaks slip past |
| S14 | 1080–1161 | 36.0–38.7 | close-up of the blade tip | spinning anemometer |
| S15 | 1161–1219 | 38.7–40.6 | cab interior | wind gauge needle, driver checks it |
| S16 | 1219–1288 | 40.6–42.9 | front, escort jeep ahead | triple air horns pop up |
| S17 | 1288–1322 | 42.9–44.1 | cab interior | driver lifts a chutney sandwich |
| S18 | 1322–1372 | 44.1–45.7 | front low view | OVER DIMENSIONAL CONSIGNMENT board pops up |
| S19 | 1372–1500 | 45.7–50.0 | high aerial over the hairpins | label **70+ METERS**, oncoming bike |
| S20 | 1500–1612 | 50.0–53.7 | front three-quarter hero | "Congratulations…" |

## 3. Pipeline

1. `blender/build_scene.py -- renders/base.blend`: builds the world (`world.py`, `road.py`, `props.py`), the rig
   (`vehicle.py`), the driver and sandwich (`character.py`) and the animation logic (`motion.py`). Every shot uses this
   one scene, so the geometry stays the same from shot to shot.
2. `blender/render_shot.py SXX`: keys the rig and the camera for one shot (`shots.py`), writes the label anchors and renders
   EEVEE frames to `renders/frames/SXX/####.jpg`.
3. `audio/make_audio.py`: synthesizes the SFX (engine, tyres, crash, hydraulics, wind, tip-over, ring, spinner, horn,
   sign, whooshes, birds) and mixes them under the narration, giving `audio/mix.wav`.
4. `remotion/`: frames + whip transitions + captions + labels + audio → `out/blade-lifter-india.mp4`.

## 4. Mechanics checks

- The trailer follows the road with a steerable rear bogie (kingpin to bogie 17.3 m); the rig drives in the left lane.
- The blade tilt is driven only by the two hydraulic rams. They are aimed analytically each frame, so they never detach.
- The tip-over is a roll about the wheel line and stops at the terrain contact angle (91.2°). Nothing ends up under the ground.
- The blade orientation changes only through tilt (0.5° → 55° → 76–78°) and the 90° ring roll (29.7–31.4 s). Both are smooth.
