# Architecture, stages and limits

## Architecture
Blender 5.3 (Python module, Cycles) builds each shot from the shared library in `blender/lib` -> EXR with depth -> `comp_water.py` / `comp_yard.py`
add light shafts, particles and grade -> numbered frames -> Remotion assembles the 2,136-frame timeline (muted) -> FFmpeg muxes the untouched source audio.

## Stages
1. Reference analysis: done (`01_REFERENCE_ANALYSIS.md`)
2. Asset bible: done (`02_ASSET_BIBLE.md`); planned items are built with their scenes
3. Three-shot approval: done; sea setting and red band chosen
4. Remaining assets and all eleven scenes: built
5. **In progress:** low-resolution moving preview of the full 71.2 s against the original audio, for approval
6. Final render, shot by shot, resumable
7. Assembly, audio check, QC report

## Rendering limits (measured on this machine: 4 CPU cores, no GPU)
| Measured | Result |
|---|---|
| Shot A, 1080x1920, 72 samples | 182 s |
| Shot B, 1080x1920, 56 samples | 178 s |
| Shot C, 1080x1920, 56 samples | 229 s |

Estimate from those figures: 720x1280 at 24 samples is about 45 s a frame, so 2,136 frames is roughly 27 hours of continuous rendering.
1080x1920 at the still quality above would be over 100 hours. Work must be saved to the repository as it goes, because this machine is temporary.

## Known limits
- Photoreal close-up human faces are the hardest item. The crowd shot (62.3-66.5 s) is best staged with varied people in partial light and backs of heads.
- Splash and silt are planned as layered particle and volume effects, not a full fluid simulation.


## Opening revised at the client's request
0-51 s00a avenue, 52-95 s00b bridge, 96-147 s01a barge splash, 148-350 s01b underwater. Narration timing is unchanged.
