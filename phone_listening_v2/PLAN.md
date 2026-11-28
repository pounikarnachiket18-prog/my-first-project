# Phone Listening: creative overhaul plan (v2)

**Topic:** Do our phones listen to our conversations?

| | |
|---|---|
| Format | 9:16 reel, about 90 s, 1080 × 1920, 24 fps (film cadence) |
| Language | Hinglish narration, Roman-script subtitles |
| Style guide | The HypoExplained script skill: calm, authoritative tone; hook of 6 lines or fewer; clear sections; a one-line takeaway; ends with "Follow HypoExplained for more." |

---

## Phase 1: Creative audit of v1

All 18 rendered shots were inspected: S01–S10 as final frames and S11–S18 as preview stills. Contact sheets are in `qc/before/`.

| Problem | Where in v1 | Why it reads as cheap |
|---|---|---|
| **One camera for the whole film** | Every shot uses an orthographic isometric camera from about 35° above | No lens, no perspective, no depth of field and no camera language. It reads as a mobile-game screenshot, not cinema. |
| **Repeated set** | The chai stall diorama is reused in S01, S04, S11 and S18. The "night city" block set appears in S10 and S16. | A third of the film happens on the same tabletop. |
| **Primitive geometry** | People are lilac clay "beans" made from a sphere and a capsule with a torus scarf. Towers are boxes. The study is a flat grid of squares. Phones are rounded boxes. | Nothing has believable form, scale cues or surface detail. |
| **One background colour** | A plum/purple void sits behind almost every shot | No sense of place or time of day, and no atmosphere |
| **Excessive neon** | Pink rings, mint laser lines and glowing outlines in 12 of 18 shots | Glow stands in for lighting, and every scene feels the same. |
| **Flat materials** | Clay plus emission only: no wood, glass, metal, ceramic or fabric | No reflections, roughness variation or subsurface. Everything looks like matte plastic. |
| **Decorative UI clutter** | An 8-icon bar on top of every frame, plus caption bands | It competes with the image and hides what the film is about. |
| **Shots that tell nothing** | S08 (two boxes with crossed mics), S09 (a phone with lines), S13 (a web of lines) | Abstract diagrams where a visual demonstration was needed |
| **Repetitive motion** | Pop-in scale animations and slow push-ins on nearly every shot | There is no motivated camera move. |
| **Render quality** | 540 × 960, 10 samples, no motion blur | Soft, noisy and stroboscopic |

**Conclusion:** keep nothing visual from v1. Narration, subtitles, sound and every shot are rebuilt. Only the toolchain survives: Blender/Cycles, the text renderer and the TTS. The data, Goa and ad storyline carries over.

---

## Phase 2: Production approach (hybrid)

| Layer | Source | Notes |
|---|---|---|
| **People** | Realistic CC0 avatars (body, skin, hair, clothes) from the MakeHuman community assets. They are built with the open-source *VRM Avatar Maker* (`ffunch/vrm-avatar-maker`), run headless in a browser and exported as rigged GLB files with face shapes. | Two South Asian friends, posed seated and gesturing, with mouth shapes moving while they talk. Mostly seen with shallow depth of field. |
| **Set dressing** | Khronos glTF sample assets (CC0 / CC-BY): potted plants, a glass vase with flowers, a barn pendant lamp, a teacup, a candle holder, a fridge | Real PBR models with correct materials |
| **Lighting** | Real HDRI light probes (Poly Haven, CC0) via the three.js and pmndrs asset packs: venice sunset, spruit sunrise, san giuseppe bridge, studio and warehouse | Physically based light and believable reflections |
| **Textures** | Hardwood, brick, checkerboard floor and scratched-metal PBR maps (three.js examples). Everything else is high-detail procedural PBR: marble, terrazzo, brushed aluminium, silicon, solder mask, gold wire. | |
| **Hero models** | Built for this film at high detail: the phone (chamfered aluminium frame, glass back, camera module with coated lens stack, USB-C port, speaker grille, mic port, fictional OS screens), the Irani-café interior (bentwood chairs, marble-top tables, glass bun-maska jars, mirrors, ceiling fan, window light) and an **accurate MEMS microphone cutaway** (PCB with sound port, metal lid, silicon MEMS die with diaphragm and perforated backplate, ASIC, gold wire bonds) | |
| **Science and motion graphics** | 3D: air-pressure particles, diaphragm deflection, sampling and quantisation, a PDM bitstream, a wake-word ring buffer and an ad auction | Restrained, physically lit, minimal glow |
| **Compositing** | Rendered depth of field and motion blur, lens vignette, halation, film grain and a per-scene colour grade. Typography is limited to clean subtitles and small lower-third labels (Inter / Noto). | No icon bars |

### Honest limitations, and what I'm doing instead
- **No AI-generated footage.** Your Higgsfield account shows **0 credits** (free plan), so I can't generate photoreal live-action plates. If you add credits later, the café establishing shot is the one most worth replacing with a generated plate.
- **Main free asset libraries are blocked** from this machine (Poly Haven site, ambientCG, Sketchfab). I used the CC0 copies of Poly Haven HDRIs bundled in the three.js and pmndrs packages, which are reachable.
- **Avatars are good, not cinema-grade digital humans.** They are realistic MakeHuman bodies, so I frame them like a documentary: shallow focus, backlight, over-the-shoulder, partial framing. There are no long close-ups on faces.
- **CPU-only rendering** (4 cores, no GPU). To afford proper samples, depth of field and motion blur, I render at 720 × 1280 and upscale to 1080 × 1920 with sharpening and grain.

---

## Phase 3/4: Story and shot list (every shot has its own intent)

| # | Scene | Shot | Camera / lens | Intent |
|---|---|---|---|---|
| 1a | Café | Low-angle **dolly** past bentwood chair legs over a checkered floor. Two friends at a marble table by the window in late-afternoon light. | 24 mm, 25 cm off the floor | Establish a real place and the time of day |
| 1b | Café | **Macro rack focus**: steam from a cutting-chai glass, then focus pulls to the phone face-down on the marble while the friends talk out of focus behind | 100 mm macro, f/2 | The phone is "present" in the conversation |
| 1c | Café | **Overhead** of the table. The light shifts from golden afternoon to cool morning (time passes); the phone lights up with a fictional "Goa flights" ad. | Top-down 50 mm, locked off | The uncanny moment |
| 1d | Café | **Extreme close-up** of the notification on the glass, with a slow orbit | 100 mm, f/2.8 | The question lands |
| 2a | Into the phone | **Tracking shot** along the bottom edge: USB-C port, speaker holes, mic hole, then dolly into the dark mic port | 100 mm macro, tiny depth of field | Curiosity, a physical journey |
| 2b | Micro world | **Orbit** around the MEMS microphone cutaway. Label: *MEMS microphone · ~3 mm* | 50 mm "micro" scale | Reveal what actually hears |
| 3a | Micro world | **Low-angle ECU** of the diaphragm. Air-pressure particles compress and spread out, and the membrane flexes against the backplate. | 35 mm | The science, shown accurately |
| 3b | Signal lab | **Tracking shot** along a 3D waveform as thin light gates sample it into stems, snap them to steps, and turn them into a stream of 1s and 0s | 35 mm, dolly | Voice becomes numbers |
| 4a | Night desk | **Low-angle dolly** to a phone on a desk at night. A fictional permission dialog appears ("Allow *Pathfinder* to use the microphone?"), the user taps "Only while using the app" and the status-bar dot lights. | 50 mm, f/2 | Control and visibility |
| 4b | Logic board | **Macro orbit** over the phone's logic board, then a glass **ring buffer** of about 2 s of audio being written and erased. When the wake word matches, a gate opens. | 85 mm then 35 mm | How wake-word detection actually works |
| 5a | Data hall | **Crane down** into a vast, hazy archive hall. Streams of data cards (location, searches, browsing, a nearby device) flow toward a central chamber. | 18 mm wide | Scale |
| 5b | Data hall | **Tracking with rack focus** across cards: "Searched: Goa hotels", "Location: Café, 6:40 pm", "Device nearby" | 85 mm | Specifics |
| 5c | Auction | **Overhead** of a round auction table: bidder tokens rise, a 0.1 s timer runs, and the winning ad card shoots off toward the phone | 35 mm top-down | How the ad is chosen |
| 6a | Test lab | **Low-angle wide** of two identical phones in sealed glass chambers. One is exposed to speech; the other is silent. Both traffic meters stay flat. Card: *17,000+ apps tested · 2018*. | 28 mm | The experiment |
| 6b | Memory gallery | **Dolly** down a corridor of hundreds of dim ads. Only one (the Goa ad) is lit. | 35 mm | Selective memory |
| 7a | Café (reveal) | **Crane up** from the table: the friend's phone shows "Goa hotels" search results, and a quiet line links both phones: *Same place · Same Wi-Fi* | 35 mm, slow | The real answer |
| 7b | Café | Final wide with golden light; closing line typography, then end card *Follow HypoExplained for more.* | 50 mm | A memorable close |

**Environments (each appears once, except the café bookends):** café (warm), product macro (neutral studio), micro world (cool clean-room grey), signal lab (graphite), night desk (lamp-lit), logic board (macro), data hall (industrial haze), test lab (cold white), memory gallery (dark).

---

## Phase 5: Finish
- Cycles with real HDRIs and area lights: true reflections, glass, subsurface skin, depth of field and motion blur.
- Grade per scene: a warm café, cool science, neutral lab. Plus halation, vignette, light grain and an AgX filmic tone curve.
- Typography: one subtitle style (Inter SemiBold, white, soft shadow, no band); thin-rule lower thirds for labels and numbers.
- **Sound design, in layers:**
  - café room tone, cup clinks, spoon stir, ceiling-fan hum and a distant street
  - a whoosh into the mic port, then micro-world low rumble and membrane flutter
  - sampling ticks
  - UI taps
  - ring-buffer hum
  - data-hall air and conveyor rattle
  - the auction tick
  - muffled speech in the test chamber
  - the memory-gallery tone
  - café again at the end
  - a restrained piano and strings score, ducked under the voice
  - loudness normalised to −14 LUFS

## Phase 6: Quality control (mandatory loop)
1. Preview stills of every shot go onto a contact sheet. I check them against this plan and replace weak or repetitive shots.
2. Full render, then the MP4.
3. Frames from every scene go onto a contact sheet, and I inspect it again.
4. Any shot that fails is fixed and re-rendered.
5. I verify that the MP4 plays: ffprobe, a full decode, audio and video durations, and loudness.
6. I build the before/after comparison (`qc/before_after.png` and a side-by-side MP4).
