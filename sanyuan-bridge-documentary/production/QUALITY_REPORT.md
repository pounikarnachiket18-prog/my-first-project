# Quality Report

## Status: final rendered (`output/final.mp4`, kept out of git)

| Phase | State |
|---|---|
| 1 Reference analysis | ✅ done: `REFERENCE_ANALYSIS.md`, `captions.json`, card timings |
| 2 Visual development | ✅ day/night look approved |
| 3 Shot production | ✅ every shot rendered at final quality (scale 1.0, 12 samples): S01–S05, S06R road closing, S08R bend, S09–S14, S15 timelapse; 2,600 source frames |
| 4 Remotion assembly | ✅ mindset-style labels (no subtitles), JUST KNOW IT logo, timeline bar |
| 5–7 Preview / refine / final | ✅ re-cut retimed to the user's Hindi voiceover; final checked |

### Final check
- Output: 720 × 1280, 30 fps, H.264 + AAC, 2,953 frames, 98.5 s.
- Audio: the user's ElevenLabs Hindi voiceover (97.2 s) plus retimed SFX beds, no music. Mix: mean −25.9 dB, peak −6.7 dB.
- Picture: the edit is time-warped per segment to the voiceover's line starts (`production/edl.json`); fractional source frames are cross-blended in `tools/make_plate.py`.
- Contact sheet reviewed at 21 points across the film. Every label shows its full text once typed; the empty box seen on the first frame of a label is its designed entry before the text types in.
- The voiceover's line starts come from its pauses, not speech recognition, so a line may still land a little early or late. The warp knots can be adjusted if the user reports one.

## Test frame check (vs reference)

**S02 DAY @ 5.0 s**
- Match: the same composition idea (oblique aerial, park in the foreground, elevated deck crossing, skyline behind), traffic on the deck and below, warm low sun, soft shadows.
- Gaps still to close:
  - Towers are taller-looking and less ornate than the reference: fewer gold crowns and spires, a more repetitive window grid.
  - The parking lot behind the bridge is more visible than in the reference, which shows trees there.
  - The near retaining-wall face is smaller.
  - The park is missing its red-brick path in this framing.

**S07 NIGHT @ 30.0 s**
- Match: the same layout (deck band across the upper middle, road beneath, two orange carriers with steel support frames under the deck, skyline above), deep-blue sky that is never black, warm lit windows, floodlit work zone.
- Gaps still to close:
  - No foreground sidewalk or lamp post as in the reference.
  - The light towers and workers are out of frame.
  - No volumetric light beams yet (local volumes are confirmed to work here).
  - The deck top reads flat.

## Technical findings

- EEVEE works headless here through Mesa (software GL), at about 20–25 s per 720 × 1280 frame.
- A **world** volume renders black on this renderer, so atmospheric haze comes from a compositor mist pass instead. Local volume boxes (floodlight beams) render correctly.
- Narration, music and SFX are one pre-mixed track, so new SFX can only be layered on top.

## Not yet verifiable

Audio sync, caption fidelity in motion, transitions and animation quality can only be checked once shots render (Phases 3–5).
