# 12 Render and export plan

> **As rendered:** 2,319 frames at 720x1280, 14 samples, denoised, upscaled to 1080x1920. 14 samples was chosen after comparing 12, 18 and 32: no visible difference when zoomed in. The tables below are the original plan.

## Machine
Four CPU cores, no graphics card, Cycles only. No paid AI video credits are available, and the plan does not need any.

## Measured
| Test | Setting | Time |
|---|---|---|
| Street still | 1080x1920, 72 samples | about 3 min including scene build |
| Museum still | 1080x1920, 64 samples | about 3 min including scene build |
| Street motion test | 453x806, 14 samples | about 11 s per frame |

## Options for the full film (107 s of picture, 2,568 frames)
These are extrapolations from the tests above, not promises. Scenes that are not built yet may be slower.

| Option | Setting | Machine time | Result |
|---|---|---|---|
| Full master | 1080x1920, 72 samples | roughly 110 h | Best, not practical in this session |
| **Recommended** | 720x1280, 40 samples, denoised, upscaled | roughly 30 h | Close to the look-dev frames |
| Draft | 453x806, 14 samples | roughly 8 h | For approving motion and edit only |

Rendering only runs while a session is open. Frames on disk are skipped on restart, but the machine is temporary, so finished shots are encoded and pushed shot by shot. A rented graphics card, or your own computer with one, would cut this sharply.

## Order and gates
1. **You approve** look, narration option and this plan.
2. Narration recorded, timing locked to it.
3. Remaining sets built, one still per shot approved.
4. Draft render and rough cut with sound.
5. **You approve** the cut.
6. Final render, grade, mix, export.

## Export
H.264, 1080x1920, 24 fps, yuv420p, about 16 Mbit/s, AAC 48 kHz stereo at 320 kbit/s, -14 LUFS. Also the seven audio stems and a high-bitrate master.

## Checks before delivery
Frame count, no black or duplicate frames, no missing textures, feet on the ground, signs spelled correctly, no modern objects, audio peaks, and a full watch-through at normal speed.
