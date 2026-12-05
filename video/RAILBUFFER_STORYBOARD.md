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
