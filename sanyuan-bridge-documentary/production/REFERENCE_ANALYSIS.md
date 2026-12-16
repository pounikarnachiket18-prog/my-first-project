# Reference Analysis — Sanyuan Bridge (reference.mp4)

Source: `public/reference/reference.mp4` (uploaded by the user, "Daily Stories Real").

## 1. Technical metadata (ffprobe)

| Property | Value |
|---|---|
| Duration | **63.934 s** (1914 frames) |
| Resolution | **720 × 1280**, 9:16 |
| Frame rate | **30 fps** constant |
| Video codec | H.264 |
| Audio | AAC, 48 kHz, stereo, integrated level ≈ -18 dB RMS median; no silent gaps (a continuous music/ambience bed under the narration) |

Extracted assets:
- `public/audio/original_audio.wav`: the full original soundtrack (narration, music and ambience are pre-mixed, so they cannot be separated losslessly; the whole track is kept as is).
- `production/frames/`: 1 fps stills plus contact sheets `sheet_0..7.jpg`.
- `production/captions.json`: every caption with start/end times and per-word highlight times.

## 2. Editing structure: one continuous camera flight

Frame-difference analysis found **no hard cuts**. The whole video is one continuous 3D camera move through a single miniature city. The "shots" are joined by **fast camera whips/dives** (motion-blurred, about 0.5–2 s) at:

| Whip | Time | Move |
|---|---|---|
| W1 | 0.8 – 1.8 s | top-down aerial pushes and tilts into an oblique view of the bridge |
| W2 | 8.8 – 9.5 s | "REWIND": the same view plays the operation backwards at speed (8.83–8.97 a yellow crane and the red new-deck top; 9.00–9.27 orange carriers under the deck in dust; 9.27–9.40 empty closed deck; traffic back from ~9.45) |
| W3 | 14.5 – 16.3 s | whip right, from the bridge deck to the parking lot beside it |
| W4 | 22.9 – 25.1 s | long fast fly-across to the far side, settling under the bridge |
| W5 | 46.2 – 48.2 s | swing around to a big yellow mobile crane in the foreground |
| W6 | 52.3 – 54.0 s | dive past a lamp post onto the new deck at road level |
| — | 63.93 → 0.00 | **seamless loop**: the last frame matches the first (the same top-down aerial), and the last caption "BECAUSE" runs into "IN TWENTY FIFTEEN," |

## 3. Visual style

- Stylized "miniature city" 3D: blocky skyscrapers with tiled window textures (blue/grey glass, gold/orange accent bands), an obelisk-like tower, a "TV tower" spire, green park blocks with red-brick paths, low-poly round trees.
- Bridge: a **tan/khaki concrete** elevated deck (about 6 lanes plus a median) on box piers, crossing a lower road, with a beige retaining wall/abutment. Asphalt is dark grey with white dashed lanes and zebra crossings.
- Vehicles: small low-poly cars (white, silver, red, blue, black), white buses and box trucks.
- Construction: **orange cranes** (lattice booms), **red/orange scaffold towers** (temporary supports), a blue construction hoarding, a **terracotta/red-topped new deck**, **two orange multi-axle carriers** (SPMTs) with grey steel support frames, and a large **yellow mobile crane** with a black cab.
- Light: always **warm late-afternoon daylight** (golden key from the low left, long shadows, soft blue sky with a few clouds), mild bloom and haze, motion blur on fast moves.
- Highlight effects: a **yellow translucent overlay** on the bridge deck/lanes (0–3 s and 56.5–59 s), a **blue holographic grid** on the ground (18–21 s), a **red translucent band** marking the crack line (34.8–37.5 s), and dust puffs.

## 4. Typography

**Captions** (burned in): uppercase heavy geometric sans (Montserrat ExtraBold/Black class), ~44 px tall at 720 w, white with a thick black outline and soft drop shadow, centred at **y ≈ 925 px**. They show 1–3 words at a time. **Karaoke highlight**: the word being spoken turns yellow **#E5D056** (sampled 229,208,86), one word at a time.

**Callout cards**: a dark translucent panel (≈ rgba(12,16,20,0.78)) with a 4 px **accent bar** on the left (blue/cyan ≈ #5FB8D6 for facts, red ≈ #C8402A for warnings). The title is off-white, bold, uppercase, ~30 px cap height (≈ 40–42 px font size); the subline is ~10 px cap height (≈ 14 px), uppercase, letter-spaced, light grey. Panels are up to ~510 px wide and sit at fixed positions per card (measured; see `src/data/cards.ts`). *(Corrected on re-measurement at 2×; the first pass under-read the size.)* A thin white **leader line** runs from the card to a small **ring marker** on a scene object. Cards **type on letter by letter**, numbers **scramble-count** ("BUILT 1835" → "BUILT 1984"), and they fade/glitch out.

## 5. Callout cards (approximate ±0.3 s)

| # | In – Out | Accent | Title / subline | Anchor |
|---|---|---|---|---|
| C1 | 0.5 – 5.9 | blue | 1,300 TONNE BRIDGE / SWAPPED IN 43 HOURS | bridge deck |
| C2 | 6.0 – 8.5 | blue | SANYUAN BRIDGE / BEIJING, 3RD RING ROAD | bridge |
| C3 | 8.6 – 9.8 | red | REWIND | — |
| C4 | 9.9 – 14.6 | blue | BUILT 1984 / 206,000 VEHICLES A DAY (digit scramble) | bridge deck |
| C5 | 15.0 – 17.9 | red | A NORMAL REBUILD / MONTHS OF CLOSURES | — |
| C6 | 18.9 – 22.9 | blue | THE NEW DECK / BUILT BESIDE THE ROAD | deck being built |
| C7 | 23.9 – 26.8 | red | FRIDAY, 11 PM / ROAD CLOSED | bridge |
| C8 | 27.0 – 32.8 | blue | 2 CARRIERS / 50 M LONG EACH | carrier under the bridge |
| C9 | 35.6 – 40.3 | red | THE OLD DECK CRACKS (no subline) | crack line |
| C10 | 42.8 – 47.4 | blue | CUT UP WHERE IT STANDS / PIECES UP TO 139 TONNES | deck pieces |
| C11 | 49.9 – 51.9 | blue | 6 METRES A MINUTE (no subline) | carrier |
| C12 | 51.9 – 53.9 | blue | SET DOWN / WITHIN 9 MM | new deck |
| C13 | 55.8 – 58.2 | blue | SUNDAY EVENING / OPEN AGAIN | road ahead |
| C14 | 58.8 – 62.9 | blue | 43 HOURS / OR MONTHS OF ROADWORKS? | bridge from above |

## 6. Narration (exact, from the captions)

> In twenty fifteen, Beijing swapped out a thirteen hundred tonne bridge in just forty-three hours. This is Sanyuan Bridge on the Third Ring Road. Built in nineteen eighty-four, it carries two hundred thousand cars a day, and it's wearing out. Now, a normal rebuild would shut this junction for months. So instead, they build the whole new deck right next to it, while the traffic keeps moving. Then on a Friday night at eleven, they close the road. Two giant carriers, each fifty metres long, crawl in under the old bridge to lift it out in one piece. And that's when it goes wrong. The old deck cracks and bends into a V. Keep lifting, and it could snap and trap the machines. So they change the plan on the spot. They cut the bridge up right where it stands, and cranes haul it away, piece by piece. Then the carriers come back with the new deck, creeping in at six metres a minute, and set it down within nine millimetres. Pave it, paint it, and by Sunday evening the traffic is back. So is one brutal weekend better than months of roadworks? Tell me what you think, because…

Note the reference's own small inconsistencies, kept as they are: the narration says "two hundred thousand cars", the card says "206,000 VEHICLES"; "eleven" plus the card "11 PM".

## 7. Caption timeline

The full list with per-word highlight times is in `captions.json` (69 caption groups). Its first and last entries:

```
0.00–1.13  IN TWENTY FIFTEEN,      1.13–2.13  BEIJING SWAPPED OUT
...
61.70–62.23 TELL ME WHAT           62.23–63.00 YOU THINK,      63.00–63.93 BECAUSE
```

Word times come from tracking the yellow karaoke highlight per frame. Groups that sit over yellow scene overlays (56.5–59 s) were timed by hand and their words spaced evenly, so they may be off by ±0.1 s.

## 8. Shot breakdown and day/night plan

DAY = golden daylight like the reference · SUNSET / NIGHT / SUNRISE = new lighting states.
"Enh." = where the user's enhancement layer (blueprint, wireframe, timeline, close-ups) adds the most and invents nothing.

| Shot | Time (s) | Original scene and camera | Main objects | Captions | Cards | Light | Enh. |
|---|---|---|---|---|---|---|---|
| S01 | 0.00–1.80 | Top-down aerial of the ring road through the city; a yellow overlay marks the bridge; pushes in and tilts (W1) | city grid, ring road, parks, traffic | IN TWENTY FIFTEEN, / BEIJING SWAPPED OUT | C1 | DAY | — |
| S02 | 1.80–8.80 | Oblique aerial settles toward the bridge crossing; grass park with a red path in the foreground; slow drift down/right to an elevated eye-line, skyline behind; yellow overlay fades ~3.2 s | bridge, cross road, park, skyline, traffic | A THIRTEEN HUNDRED … RING ROAD. | C1, C2 | DAY | 43-h timeline intro (small "0 → 43 h" ticker under C1) |
| S03 | 8.80–14.50 | "REWIND": same view, camera lowers and closes in, then tracks along the deck with cars passing close | bridge deck, traffic | BUILT IN NINETEEN … AND IT'S WEARING OUT. | C3, C4 | DAY (warm "archival" grade under REWIND) | low-angle tracking of traffic, wheel detail |
| S04 | 14.50–18.10 | Whip right (W3) to a high view of the parking lot beside the road | parking lot, cars, plaza | NOW, … MONTHS. | C5 | DAY | — |
| S05 | 18.10–22.90 | Same lot becomes a site: blue holo grid, red scaffold towers rise, orange crane lifts, dust, red-topped new deck assembles; blue hoarding | scaffold towers, crane, new deck, hoarding | SO INSTEAD, … KEEPS MOVING. | C6 | DAY → SUNSET from 21.5 | **blueprint grid → wireframe deck → rendered deck** |
| S06 | 22.90–25.10 | Long fly-across (W4) over the plaza and trees | plaza, trees, parked trucks | THEN ON A / FRIDAY NIGHT AT / ELEVEN, | C7 | **NIGHT** (windows light up during the whip) | timeline: FRI 23:00 · 0 h |
| S07 | 25.10–33.00 | Low view beside the bridge: road below, sidewalk, pedestrians; traffic on the deck stops; two orange carriers with steel frames crawl in from the right under the deck | bridge, carriers, pedestrians | THEY CLOSE THE ROAD. … OUT IN ONE PIECE. | C8 | NIGHT, floodlights | **macro on carrier wheels**, 50 m measure line on the carrier |
| S08 | 33.00–40.40 | Closer three-quarter view of the deck on the carriers; red crack band, dust bursts, deck sags into a V | old deck, carriers | AND THAT'S WHEN … THE MACHINES. | C9 | NIGHT | red stress-line wireframe pulse (no numbers) |
| S09 | 40.40–42.70 | Camera rises over the deck and looks along its length; a crane hook with a yellow block descends; tiny workers | deck top, crane hook, workers | SO THEY CHANGE … THE SPOT. | — | NIGHT → pre-dawn blue | — |
| S10 | 42.70–47.40 | Wide view down the road: several orange cranes, deck cut into segments, dust, pieces lifted out; camera glides forward and down | cranes, deck segments, workers | THEY CUT THE … PIECE BY PIECE. | C10 | **SUNRISE** | brief exploded view of segments lifting |
| S11 | 47.40–53.60 | Big yellow mobile crane in the foreground (W5); carriers return with the red-topped new deck, roll in, lower onto piers; dust | yellow crane, carriers, new deck | THEN THE CARRIERS … MILLIMETRES. | C11, C12 | DAY (Saturday) | **alignment guides** closing to a "9 MM" gap (number from C12 only) |
| S12 | 53.60–55.90 | Dive (W6) past a lamp post onto the deck; road-level glide along fresh asphalt toward the skyline | new road surface, skyline | PAVE IT, PAINT IT, AND BY SUNDAY | — | DAY | lane paint drawing itself on |
| S13 | 55.90–58.90 | Road-level glide; traffic returns; a yellow overlay sweeps the lanes | traffic, skyline | EVENING THE TRAFFIC IS BACK. SO IS ONE | C13 | **SUNSET** (Sunday evening) | timeline: SUN evening · 43 h ✓ |
| S14 | 58.90–63.93 | Camera rises back to the top-down aerial of the opening (loop) | city grid, bridge, traffic | BRUTAL WEEKEND … BECAUSE | C14 | **NIGHT** grand ending: illuminated bridge, light trails, aerial pull-back | light trails |

**Day/night share** (target 60–65 % / 35–40 %):
- Night: 22.9–40.4 and 58.9–63.93, ≈ 22.5 s, **35 %**.
- Sunset/sunrise twilight: ≈ 9 s.
- Day: ≈ 32 s.
- Day plus twilight: ≈ 65 %.

**Loop note:** the reference loops (the last frame equals the first). Your enhancement brief asks for a night ending, so the jump from 63.93 s back to 0 s will go from night to day. If you want the loop kept seamless, S14 can stay DAY instead. **This is your decision.**

## 9. Things that cannot be extracted exactly (reported, not invented)

- **Fonts**: the exact typefaces are not identifiable from pixels. Montserrat ExtraBold (captions) and Montserrat Bold/SemiBold (cards) are the closest open-licence match.
- **Separate stems**: narration, music and SFX are one mixed track, so new SFX can only be added on top of it.
- **Card in/out times**: approximate (±0.3 s), because cards fade and type on.
- **Real engineering data** beyond what is on screen (pier spacing, deck width, lane count): not in the reference. The 3D build matches the reference's look, not survey data.
