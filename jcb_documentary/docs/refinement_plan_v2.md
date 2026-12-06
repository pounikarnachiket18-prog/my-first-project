# JUST KNOW IT — JCB Excavator Documentary · v2 refinement plan

Source inspected: `final/JCB_Excavator_JustKnowIt.mp4` (v1, 1080×1080, 30 fps, 1:47.8, 82 MB),
the Blender project (`blender/*.py`), the Remotion layer (`video/src/jcb/`) and the sound design
(`audio/build_audio.py`).

## Phase 1 — Inspection

### What v1 does well (keep)
- Teaching order from the reference: cab tour → start-up → safety lever → left stick (slew, arm)
  → travel levers/pedals → right stick (boom, bucket) → travel speed → close.
- Mechanically correct, input-driven animation. Every stick move drives the machine through a
  hydraulic-lag integrator, the bucket 4-bar linkage is solved, and cylinders follow their pins.
- Yellow JCB tracked excavator with JCB lettering, black cab, grime and mud.
- Amber highlight on the active control, labels with leader lines, input → result chips.
- JUST KNOW IT logo watermark, title and "Curiosity starts here." end card.

### Weak points found
| # | Area | Problem |
|---|---|---|
| 1 | Accuracy | **Start-up**: "press once, then hold 3–5 s" came from the reference (a non-JCB mini excavator). JCB X-series docs describe a Start/Stop button that wakes the display, with an optional 4-digit PIN, then starting. |
| 2 | Accuracy | **Safety lever**: JCB calls it the *controls isolation lever*. v1 animates a 90° rotation copied from the reference; JCB levers lift/lower. The exact motion needs the model's manual. |
| 3 | Accuracy | The machine is a generic JCB-branded ~20 t tracked excavator, not one specific model. ISO control pattern is assumed and never stated on screen. |
| 4 | Teaching | **Travel section (65–77 s) has no exterior result shot.** It is 12 s of windshield POV only, so you never see tracks counter-rotate in a turn. |
| 5 | Teaching | No safety content: walk-around, seat belt, keeping people clear, travel direction when the cab is slewed, safe shutdown. |
| 6 | Teaching | No recap, no "Remember" takeaways, no disclaimer that this is not operator training. |
| 7 | Teaching | No operator hands or feet, so controls move by themselves. |
| 8 | Look | Exterior ground is a featureless plain with an empty horizon: no site structures, no haze depth, flat midday light. |
| 9 | Look | Joystick grips read as bowling pins. Mud clumps from the bucket read as black balls. |
| 10 | Camera | 21 of 30 shots are near-static interior close-ups. Exteriors repeat the same side-on framing. No low-angle hero, overhead, orbit, macro cylinder or split-screen shots. |
| 11 | Sound | No music. Transitions are plain whooshes. There is no narration track to mix against. |
| 12 | Delivery | 82 MB, but the target is < 30 MB. Heavy grain makes compression harder. |

## Phase 2 — Improvement plan (scene by scene)

Target runtime ≈ 2:40, 1:1, 1080², 30 fps. Shots marked **KEEP** reuse v1 frames (time-remapped), which saves render time.

| New | Scene | Treatment | v1 source |
|---|---|---|---|
| 0:00 | Cold open | NEW: low-angle hero push-in past the tracks to the boom at golden-hour sun, haze, dust. Title "HOW A JCB EXCAVATOR WORKS". | — |
| 0:08 | Site establishing | NEW: high crane shot over a populated site (cabins, barriers, cones, fencing, stacked pipes, spoil). | — |
| 0:14 | **Safety first** | NEW: walk-around orbit with numbered callouts: tracks, hoses/leaks, cylinders, "keep people clear" zone ring, three-point climb, seat belt. | — |
| 0:28 | Cab tour 1–6 | KEEP framing, re-graded. Numbered callouts ①–⑥, an outline highlight, and a gloved hand reaching for each control. Grips reshaped. | 3–22 s |
| 0:50 | Boom / arm / bucket | IMPROVE: orbit plus labels, adding the hydraulic cylinders. | 22–28 s |
| 0:58 | Start-up | REWORK to the documented JCB sequence: seat belt → Start/Stop (display wakes, PIN if prompted) → engine start → throttle to mid. | 28–45 s |
| 1:12 | Isolation lever | REWORK: lower to unlock. "COMMON BEGINNER MISTAKE: lever up = no hydraulics." | 45–52 s |
| 1:20 | Left stick: slew | SPLIT-SCREEN, stick + hand on the left and the machine on the right, then an overhead crane shot showing the tracks staying still. REMEMBER card. | 52–59 s |
| 1:32 | Left stick: arm | SPLIT-SCREEN, plus a slow-motion macro of the arm cylinder rod. | 59–62 s |
| 1:40 | Travel | NEW exterior result shots: side-tracking of the tracks moving, overhead of a counter-rotation turn. SAFETY: check the drive sprocket position, because levers reverse if the cab is slewed 180°. | 65–77 s |
| 1:56 | Pedals | KEEP + boot on pedal. | 77–80 s |
| 2:00 | Right stick: boom, bucket | SPLIT-SCREEN, bucket digs into soil and loads, dump with better mud chunks and soil falling. | 81–91 s |
| 2:14 | Travel speed | KEEP display shots, tap with a gloved finger. | 94–102 s |
| 2:22 | Safe shutdown | NEW: bucket on the ground → isolation lever up → idle → stop. | — |
| 2:30 | Recap | Grid of the 6 controls with icons and one line each. | — |
| 2:36 | Disclaimer + end card | "An introduction, not operator training. Get supervised training and read your machine's operator manual." Then the logo and "Curiosity starts here." | 105–108 s |

### Look upgrades
- Golden-hour sun + sky, a mist pass for depth haze, dust sprites, a warmer filmic grade.
- Lighter grain in the final, to protect compression.
- Site props: welfare cabins, Heras fencing, barriers, cones, pipe stacks, a distant tower crane.
- New grips, mud chunks with real displaced geometry.

### Sound upgrades
- Original licence-free documentary score generated in code: a low pulse that builds and resolves on the recap.
- Low-frequency hits on title and chapter cards.
- Bucket-into-soil dig, soil pour, glove/lever foley.
- Ducking under the narration.

### Delivery
- Two-pass x264 at ≈ 1.3 Mbps video + 96 kbps AAC → ≈ 27 MB for 2:40.
- Output: `JUST_KNOW_IT_JCB_DOCUMENTARY_FINAL.mp4`.

## Accuracy record (verified vs flagged)

| Claim in the film | Status | Source / how it is shown |
|---|---|---|
| A controls isolation lever isolates the hydraulic controls; operating it is required before the controls work | Verified | JCB quick reference guides (370X, 131X); 150X operator manual |
| X-series Start/Stop button: first press wakes the display, a 4-digit PIN may be requested, then the engine is started | Verified for X-series | JCB 370X / 131X quick reference guides; KHL article on the JCB immobiliser |
| Display shows isolation locked/unlocked and low/high travel speed (turtle/rabbit) | Verified | JCB quick reference guides |
| Joystick functions (left: swing + arm, right: boom + bucket) | ISO pattern, **flagged on screen** ("check which pattern your machine uses") | JCB machines can be set to other patterns; JS220 manual |
| Exact start sequence | **Flagged on screen** ("varies by model — follow your operator's manual") | — |
| Exact lever motion of the isolation lever | **Not verified**: shown generically (up = isolated, down = live) | — |
| Sprocket at the front reverses the travel controls; low speed on slopes | General operator guidance, not model-specific | Standard excavator operator training |
| Machine model | Generic JCB-style ~20 t tracked excavator, not a specific model | — |

Sources:
- https://www.jcb.com/globalassets/digizuite/78565-mobile-quick-reference-guide----370x
- https://www.jcb.com/globalassets/digizuite/78562-mobile-quick-reference-guide----131x
- https://www.notice-facile.com/en/manual/1738394/jcb+150x
- https://www.manualslib.com/products/Jcb-Js220-12299476.html
- https://khl.com/1078325.article

The film ends with a disclaimer: an introduction, not training or certification; operate only after supervised training and follow the official operator's manual.

## Phase 3–5 — as built
- Graphics: `video/src/jcb/JcbDocV2.tsx` (composition `JcbDocumentaryV2`).
- Sound: `audio/build_audio2.py` (SFX + original procedural score, licence-free); `audio/mix_vo_v2.py` mixes the narration when supplied.
- Narration: `docs/voiceover_script_v2.md`.
- Render: `blender/run_v2.sh` → `renders/frames_v2`; finish: `finalize_v2.sh` (two-pass H.264 sized below 30 MB).
- Runtime 3:00.5 (longer than the 2:40 target: the full teaching formula for every control needed the time).
