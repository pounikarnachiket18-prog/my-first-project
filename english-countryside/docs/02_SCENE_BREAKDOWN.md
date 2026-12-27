# 02 · Scene-by-scene plan, as built

Final length **1:40.0** (100 s), 9:16, 1080×1920. The scenes are animated on a 24 fps timeline (3,000 frames) and played at 30 fps, so every
rendered frame is used. Times come from `remotion/src/film.json`. The story beats follow the reference; every composition is new.
The user asked for the car, the flight between the trees, the grave with flowers, the new balloon and heart, and the valley opening on 2026-12-23.

| # | Time | Shots | What happens | Camera | Light |
|---|---|---|---|---|---|
| 1 | 0:00–0:11 | 01w, 01r | Valley with a waterfall, windmill, viaduct and stone bridge. A green estate car comes down the lane past a red phone box; between the tall oaks to Henry, alone in the empty place | Glide over the water; then one unbroken move: car, across the road, through the wood, out into the meadow | Clear morning |
| 2 | 0:11–0:18 | 01a, 02 | Old Henry walks the village street. Young Henry and Emily at the field gate; the wind takes her hat | Follow; then slow crane from behind them | Soft morning |
| 3 | 0:18–0:22 | 03 | Two cups of tea; she straightens his collar | Quarter orbit | Mid-morning |
| 4 | 0:22–0:31 | 04g, 04 | Henry lays daffodils at Emily's headstone. Then the kitchen, and one cup | Slow, low arc; then a still frame through the doorway | Grey day, cold window |
| 5 | 0:31–0:37 | 05 | The first oak, with Ben and Maeve | Hands in soil, up to faces | Pale sun |
| 6 | 0:37–0:41 | 06 | Rows on rows | Rising pull-back | Clearing sky |
| 7 | 0:41–0:48 | 07 | "Did we miss this bit?" "No, it is for someone." | Two-shot, then close on Henry | Low side sun |
| 8 | 0:48–0:56 | 08a, 08b | Daffodils planted; a palm along the bench | Low track; then close on the hand | Late gold |
| 9 | 0:56–1:03 | 09a–d | One oak in spring, autumn, snow and full summer; Henry ages with it | One continuous orbit; a passing trunk turns each page | Four seasons |
| 10 | 1:03–1:08 | 10 | From the lane, only a wood: a walker, her dog, the car | Side track, then up over the canopy | Clear day |
| 11 | 1:08–1:15 | 11a, 11 | 2012: the balloon; Imogen looks down | Wide on the balloon; then round the basket and over her shoulder | Early gold |
| 12 | 1:15–1:23 | 12 | Six thousand trees, one heart; its point finds Emily's hill | Top-down, turns with the point, tilts to the horizon. Motion blur added by `blender/heart_motion_blur.py` | Gold |
| 13 | 1:23–1:30 | test A, B, C | Old Henry walks in, sits, looks to the hill and smiles | Low track, over the shoulder, close-up | Golden hour |
| 14 | 1:30–1:40 | 14 | His hand on the empty seat beside her hat; the garden becomes the heart | Rise from the bench to the whole wood | Last gold |

**Sound:** the user's own voice recording is 1.16× quicker at its natural pitch and sits 20–30 dB above the rest. The score, air and foley are synthesised by
`audio/build_film_audio.py` and balanced by `audio/finish_mix.py`.

## The two-minute 16:9 cut (`remotion/src/film_long.json`, 3600 frames at 30 fps)

Same scenes as the 100-second film, dressed and framed for widescreen, plus five wordless chapters. The voice-over is unchanged; music and natural sound carry the new shots.

| Chapter | Shot | Frames | Picture | Idea |
|---|---|---|---|---|
| 3.5 | n1 | 120 | Henry and Emily hand in hand under cherry blossom | the last happy spring; dips to black |
| 4.5 | n2 | 100 | winter night, two cups on the garden table, his shape in the lit window | hers has filled with snow |
| 7.5 | n3 | 120 | Henry walks the new rows with a lantern | fireflies rise and become the stars |
| 10.5 | n4 | 130 | the opening valley again, a balloon lifting over the bridge | the world is about to find out |
| 13.5 | n5 | 130 | old Henry walks the blossom lane alone | his shadow and hers, side by side |

Build: `WIDE=1 film.py n1 ...`; audio with `FILM_JSON=film_long.json`; colour with `FILM_JSON=src/film_long.json`. Captions: `captions/burn_wide.sh`. Finished films: `renders/henry_and_emily_16x9_captions.mp4` and `..._no_captions.mp4`.
