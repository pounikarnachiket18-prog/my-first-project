# JUST KNOW IT — "Why do mosquitoes bite some people more?"

A 45-second, 1080×1920, 30 fps vertical 3D science docuseries reel (Hindi/Hinglish
narration, burned-in Hindi + English subtitles, channel logo on every frame), built with
**Remotion + three.js**. Every model, texture, particle system and sound is
generated procedurally and deterministically; nothing is downloaded at render time.

The existing HypoExplained reel (`src/index.ts`) is untouched. This project has
its own entry point: `src/mosquito/index.ts`.

## Outputs

- `out/jki-mosquito-final.mp4`: final, 1080×1920, 30 fps, 45.06 s, H.264 CRF 16 with AAC 48 kHz stereo (not committed, regenerate with `npm run mosquito:render`)
- `renders/jki-mosquito-preview.mp4`: preview, 540×960, downscaled from the final (committed)
- `renders/jki-mosquito-contact-sheet.png`: one frame per second, for review

## Render it again

```bash
cd video
npm install
npm run mosquito:audio      # (re)build public/jki/audio/{sfx,vo}.wav (recorded VO + sound design)
npm run mosquito:preview    # out/jki-mosquito-preview.mp4  (540×960 screenshot scale; 3D cost is the same as the final)
npm run mosquito:render     # out/jki-mosquito-final.mp4    (1080×1920, CRF 16)
npm run mosquito:studio     # interactive preview / scrubbing
```

Requirements: Node 18+, Chromium (Remotion's own, or a local headless shell; see
`remotion.config.ts`), ffmpeg, Python 3 with numpy, and espeak-ng (only for the
guide narration). No GPU is needed. WebGL runs on ANGLE/SwiftShader. A full 1080p
render takes roughly 45–50 minutes on 4 CPU cores.

## Narration, timing and subtitles

- The narration is the recorded ElevenLabs take, `assets/vo/elevenlabs_vo.mp3`
  (`timeline.json` → `voFile`, placed at `voOffset` = 0.25 s, used as-is).
- All animation is authored in **story time** (the original 35 s cut). The
  `timeline.json` → `warp` knots `[videoSec, storySec]` map the 45 s video
  onto that story through monotone cubic interpolation, so each visual beat
  lands on its spoken phrase (for example "WHY YOU?" → "फिर भी मच्छर…", and
  "CARBOXYLIC ACIDS" → "carboxylic acids"). The same warp is used by
  `core/anim.ts` (picture) and `scripts/generate_audio.py` (sound design).
  Sounds are re-timed, never pitch-shifted.
- Subtitles (`timeline.json` → `subtitles`, video seconds) hold the Hindi line
  as spoken plus an English translation. Turn them off with
  `--props='{"captions":false}'`.

**To use a new voice take:** replace `assets/vo/elevenlabs_vo.mp3` with the new take, find its
pauses with `ffmpeg -i take.mp3 -af silencedetect=noise=-38dB:d=0.18 -f null -`,
update `subtitles` start/end times and the `warp` knots so the beats land on
the new phrases, then run `npm run mosquito:audio` and re-render.
`python3 scripts/generate_audio.py --guide` rebuilds the espeak-ng timing guide instead.

## Branding and look

- Channel logo: `assets/justknowit-logo-source.png` → `scripts/extract_logo.py`
  (`npm run mosquito:logo`) → transparent white PNGs in `public/jki/logo/`.
  It appears top-left on every frame and in the end card's red light-streak reveal.
- Docuseries look (`ui/DocuStyle.tsx`): cold-open card, chapter cards 01–05,
  brand-red accents, filmic top/bottom gradients, and a series-wide grade
  (`docLook()` in `core/Stage.tsx`). The look is inspired by streaming documentaries,
  but no third-party logos, idents or sounds are used.

## How it is built

| Folder | What lives there |
|---|---|
| `config/timeline.json` | Scene ranges, VO phrase times and text cues. It is the single source of timing for both the video and `scripts/generate_audio.py` |
| `core/Stage.tsx` | One 3D shot: `ThreeCanvas`, virtual camera, and the `useTick` animation registry (everything animates as a pure function of time) |
| `core/postfx.ts` | Camera pipeline: MSAA HDR render; sub-frame accumulation **motion blur**; thin-lens **depth of field** (CoC ∝ \|1/focus − 1/distance\|, gathered at half resolution); bloom; ACES grade with lift/gain, vignette, chromatic aberration and deterministic grain |
| `core/environment.ts` | Image-based lighting built from emissive panels (night room, lab, skin, studio) |
| `core/textures.ts` | Procedural maps: compound-eye ommatidia normal map, wing venation and fringe scales, *Aedes* lyre-patterned scutum, scale micro-normals, skin micro-relief (furrows, pores, flakes) → normal, albedo and roughness |
| `models/Mosquito.tsx` | Female *Aedes aegypti*: compound eyes, proboscis and labella, short white-tipped maxillary palps, antennae (pedicel plus 13 whorls of setae), lyre-marked thorax, two veined thin-film wings with stroke kinematics (≈42° amplitude, pronation/supination) and motion-blur fan, two halteres, six legs (coxa, femur, tibia, five banded tarsomeres), eight-segment abdomen with cerci. Also includes a low-detail LOD for wide shots |
| `models/Skin.tsx` | Macro skin in millimetres: displaced micro-relief, PBR with a wrap-lighting subsurface term, transmissive sweat droplets (IOR 1.33) that swell over time, vellus hairs |
| `models/Molecule.tsx` | Ball-and-stick molecules with real bond orders and approximate geometry: CO₂, NH₃, lactic acid, and long-chain carboxylic acids with the –COOH group taggable for highlighting |
| `models/Human.tsx`, `Bedroom.tsx` | Seated figures and the night bedroom (moonlight shaft with motivated dust, warm practical lamp) |
| `fx/FlowParticles.tsx` | Closed-form GPU particles (plume, rise, drift, orbit), deterministic per frame |
| `scenes/` | S1/S2 one continuous world, S3 skin signals, S4 molecular reveal and comparison, S5 split screen (the logo end card lives in `ui/DocuStyle.tsx`) |
| `ui/Typography.tsx`, `ui/Subtitles.tsx`, `ui/DocuStyle.tsx` | Headlines, 3D-anchored scientific labels (projected through the same camera function as the renderer), study chip, subtitles, docuseries layer |
| `scripts/generate_audio.py` | Synthesized sound design (buzz with Doppler and slow-motion pitch ramp, night ambience, drones, whooshes, risers, impacts, scientific pulses), warp-aware placement, narration, ducking |

Dev compositions in the same entry point: `Lookdev` (mosquito turntable),
`SkinLook`, `RoomLook`.

## Scientific notes and honest simplifications

- **CO₂ sensing** is shown on the **maxillary palps** (capitate-peg sensilla). The
  **antennae** are labelled for odour and heat. The antennae are not shown as the CO₂ organ.
- **Carboxylic acids:** De Obaldia et al., *Cell* (2022) found that people who were
  highly attractive to *Aedes aegypti* had higher levels of certain skin carboxylic acids.
  On-screen text says *"Linked to higher attraction — one factor among several"*.
  No specific acid is named, and the molecule shown is a generic saturated carboxylic acid.
- Molecules are magnified symbolically so they can be seen next to skin; their sizes relative
  to skin features are not to scale.
- In the split screen (Scene 5), mosquitoes are drawn at 2.6× true size and given faint
  flight trails so they read at half-frame width. The swarm in Scene 1 is 1.25×. The hero
  mosquito in Scenes 1, 2 and 4 is true scale (≈5.5 mm).
- Wing beats run at real frequency (~620 Hz, so they render as a motion-blurred stroke fan)
  and ramp into visible slow motion for the macro.
- The human figures are stylized and deliberately kept low-key, as silhouettes or out of
  focus. Procedural geometry cannot produce photoreal faces, so the camera never lingers on them.
