# Indian Railways — Side Buffer (reference recreation)

Vertical 1080×1920, 30 fps, 1155 frames (38.5 s). Remotion + three.js, every
model procedural and editable in `src/railbuffer/`.

## Reference analysis (33.4 s, Hindi explainer, blue coaches)

| Ref time | What happens |
|---|---|
| 0.0–3.0 s | **A** Close-up across the gap between two blue coaches, camera above buffer height: near buffer pair large, far pair behind it, ballast and rail below, grid floor + hills behind. Slow drift. |
| 3.0–6.0 s | **B** Both buffer pairs flash as red wireframe "X-ray" ghosts. |
| 6.0–10.0 s | **C** Closer; red script title **"Side Buffer"** with white leader lines to the buffer heads. |
| 10.0–16.0 s | **D** Wide side view of the coaches running on the track. |
| 16.0–17.0 s | **E** Coach jolts into the next one; buffers take the impact. |
| 17.0–23.0 s | **F** Camera swings around and pushes into the gap; buffers compress. |
| 23.0–33.4 s | **G** Technical cutaway diagram on an off-white background, title "TRAIN BUFFER", labels **PISTON ROD, COMPRESSION SPRING, CYLINDER (BUFFER BODY), MOUNTING BRACKET**. The opposing buffer head (dark, right) pushes in; the spring compresses and returns. Slow push-in. |

The narration could not be transcribed in this environment (speech models
unreachable). Text and visuals were analysed frame by frame.

## Recreation

| Frames | Scene |
|---|---|
| 0–90 | **NEW S1** WAP-7-style red loco + red coaches at ~110 km/h; low-angle tracking, 3/4 front, then sweep back along the train. Camera motion blur. |
| 90–150 | **NEW S2** Continuous push-in to the gap between coach A and B, landing on the near side buffer. |
| 150–240 | **A** Same framing as the reference: both pairs visible, train crawling, ballast moving below, edge depth of field. |
| 240–330 | **B** Red wireframe X-ray pulse on the buffers (two pulses). |
| 330–450 | **C** Push closer; "Side Buffer / साइड बफर" with leader lines to both heads. |
| 450–630 | **D** Pull out to a wide side view of the moving red coaches. |
| 630–675 | **E** Brake jolt ripples down the train; buffers compress ~100 mm and rebound; coach sway + camera shake. |
| 675–840 | **F** Camera swings into the gap; two slow bunch-ups compress the buffers; final push into the buffer head. |
| 840–1155 | **G** White flash cut to a true 3D half-section of the buffer on an off-white studio backdrop, red IR headstock. Labels (EN + हिंदी). The next coach's buffer head pushes in three times: piston rod slides back, spring compresses and returns. |

No captions (per request). Persistent: small "RAIL TECH EXPLAINED" tag; a
fan-made disclaimer for the first 5 s and last 2.5 s.

## Mechanism model (`parts.tsx → SideBuffer`)
Mounting plate + 4 bolts → cast casing (flange, guide lip) → sliding plunger with
buffer head → coil compression spring from casing base to the head → piston rod
fixed to the head, sliding back through the base. Compression shortens the
spring and pushes the rod rearward. Broad gauge 1676 mm, buffer centres
1956 mm, buffer height 1105 mm.

## Sound
`public/railbuffer/train_passby_clatter.mp3` (hook), `train_inside_ambience.mp3`
(running bed), `sfx.wav` from `tools/railbuffer_sfx.py` (whooshes, scan, brake
squeal, buffer clanks, spring compression, cutaway drone). Levels leave room for
a voiceover.

## Render
```
cd video
npx remotion render src/railbuffer/index.ts RailBuffer out/railbuffer.mp4 --gl=angle
```

## 40 s premium cut (`RailBuffer40`)

A native Remotion composition (`src/railbuffer/RailBuffer40.tsx`). It replaces the
ffmpeg re-edit of the 1:20 master. Each shot plays a stretch of the master
timelines through a monotone-cubic time remap (`cut40.ts`), so speed-ups ease in
and out.

| frames | beat | source |
|---|---|---|
| 0–150 | train at speed → push-in to the gap | rail world |
| 150–310 | close-up, X-ray, "SIDE BUFFER" callout | rail world |
| 310–375 | "बफर न हों तो? / What if…" — buffers removed | story world |
| 375–445 | brake, coaches slam (closer 3/4 tracking angle) | story world |
| 445–520 | slow-motion replay at the gap | story world |
| 520–615 | overriding → freeze verdict | story world |
| 615–640 | rewind | story world |
| 640–684 | back in the gap, camera dives at the buffer | rail world |
| 676–910 | match dissolve → section turns upright → exploded view (4 numbered labels, part highlights) → reassembly → spring demo (spring glows with stored energy) | `exploded.tsx` |
| 904–1080 | split reveal: without vs with buffers | story world ×2 |
| 1074–1200 | JUST KNOW IT end card over a hero buffer shot | `exploded.tsx` |

Look: an outdoor reflection probe (sky dome, sun disc and ground), late-afternoon
sun, aerial-perspective hills, and weathered metal roughness. The buffer heads are
polished. The track carries rail seats and clips, and the bogies have brake blocks
and dampers. A bounce fill comes in on close shots. There is a filmic CSS grade
(split tone, vignette and grain) and edge depth of field on the macro shots.

Branding: the JUST KNOW IT logo appears as a livery decal on the loco and as a
badge on every coach (`brand.ts`, `tex.ts`), as the corner bug and on the end
card. The logo is a stand-in drawn from the channel's description: a white brain
icon and "Just KnowIt" on #C0010F. To use the real artwork, replace
`BRAIN_PATHS` / `drawBrandLogo`.

Sound: `tools/railbuffer40_sfx.py` → `public/railbuffer/sfx40.wav`. It compiles
`cut40.ts` with esbuild and inverts the remaps, so the impacts, slides, locks
and spring sounds land on the frames the picture shows. It uses the shared voices
in `tools/rb_synth.py`. The recorded train beds are mixed and ducked per scene in
the composition.

    python3 tools/railbuffer40_sfx.py
    npx remotion render src/railbuffer/index.ts RailBuffer40 out/railbuffer_40s.mp4 --gl=angle --concurrency=2

## 56 s cut (RailBuffer60)

`src/railbuffer/cut60.ts`, `RailBuffer60.tsx`, `ui60.tsx`. 1680 frames.

| Frames | Beat |
|---|---|
| 0–180 | Cold open: macro on the buffer pair, letterbox, lens reticle locks on, "HAVE YOU EVER WONDERED / WHY IS THIS ON EVERY TRAIN?" + Hindi |
| 180 | Light-flash smash cut to the train at speed |
| 180–1406 | The 40 s cut replayed through a time-warp (`<Freeze>` with a fractional frame): real time up to the exploded view, exploded view ×0.71, split screen ×0.74. Chapter markers 01–04 top right |
| 1406–1530 | "NOW YOU KNOW." over the hero buffer |
| 1530–1680 | JUST KNOW IT end card |

Sound: `python3 tools/railbuffer40_sfx.py --cut60` writes `public/railbuffer/sfx60.wav` (40 s events pushed through the same warp, plus the hook and takeaway).
