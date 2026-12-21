# Phase 1: Reference analysis

## Verified source specifications
| Property | Value |
|---|---|
| Picture | H.264 High, 720x1280 (9:16 vertical), yuv420p, 30 fps, 2,136 frames, 71.200 s |
| Audio | HE-AAC, 48 kHz stereo, ~53.5 kb/s, 71.316 s |
| Container | MP4, 71.316 s, 15.5 MB |
| Burned-in text | Word-by-word captions throughout, plus an "80 ft" marker at 35.7-41 s |

## Timeline
Hard cuts come from frame-difference peaks. "Soft" transitions are camera moves or wipes inside a continuous shot.
Narration is a machine transcript, corrected by eye against the burned-in captions (word timings in `reference/timeline_analysis/words.json`).

| # | Time (s) | Frames | Narration | Reference picture and camera |
|---|---|---|---|---|
| 1a | 0.00-1.30 | 0-38 | "Why did New York throw more than..." | Car tips off a barge nose-first; splash whites out the frame (soft transition) |
| 1b | 1.30-11.70 | 39-350 | "...2,500 subway cars into the ocean? On purpose, it looks like the biggest littering job ever. It was actually a housing project." | Cars sink and stack five high; at ~10-11 s windows light up warm and fish move in. Slow drift, then push-in |
| 2 | 11.70-18.00 | 351-539 | "Off the coast of Delaware, the sea floor is mostly bare sand, with nowhere for a fish to hide." | Empty sand, one lone fish; a shark enters at ~17 s. Side tracking |
| 3 | 18.00-22.97 | 540-688 | "And in 2001, New York had hundreds of old red trains to get rid of." | Dusk yard, headlights; camera rises to reveal rows; lights go out at ~22 s |
| 4 | 22.97-29.37 | 689-880 | "So workers tore out the seats, the doors, the windows, and the wheels, and washed off the grease." | Workshop; each part leaves on its word, then a water wash. Slow side track |
| 5 | 29.37-34.50 | 881-1034 | "Then barges hauled them out to sea and pushed them over the side, one by one." | Aerial of the loaded barge, descends to deck height; cars go over; splash |
| 6 | 34.50-~41 | 1035-1230 | "Each one sank about 80 feet, as deep as an eight-story building is tall. And then, life moved in." | Sinking car beside an 8-storey building, "80 ft" marker; car settles in silt; building fades |
| 7 | ~41-52.57 | 1231-1576 | "Mussels and sponges covered the walls, making up to 400 times more food than the bare sand. Sea bass settled inside the cars, and tuna came by to hunt." | Growth spreads over the car; push-in to the doorway at 48.3-50.5; pull-back as hunters pass |
| 8 | 52.57-~59.4 | 1577-1781 | "It worked so well that they tried it with newer, shiny steel trains. Those started falling apart in just months." | Stainless car settles, glints at ~55 s, collapses at 57.6-59 |
| 9 | ~59.4-62.33 | 1782-1869 | "But the old red ones held on for years." | Pan back to the thriving old car |
| 10a | 62.33-~66.5 | 1870-1994 | "For about 40 years, they were packed with New Yorkers at rush hour." | Crowded carriage interior, slow dolly in |
| 10b | ~66.5-68.73 | 1995-2061 | "Now, they're packed with fish." | Water rises up the frame; same framing, now full of fish |
| 11 | 68.73-71.20 | 2062-2135 | "Share this and hit like." | Fish gather into a heart above the reef; pullback, hold |

## What the reference does not contain
- **No shops, market or commercial district.** The only building is the 8-storey one used as a depth ruler in shot 6. Following Part 2 ("the actual footage must determine the final timeline"), Part 10's shops are left out.
- **No river.** The narration names New York, the ocean, Delaware, sea bass and tuna. See the decision below.

## Audio preservation
1. `reference/reference_audio.m4a` is a stream copy. Its packet MD5 equals the source's: `0fcdb85b84ea7c240b75075e205e0141`.
2. Remotion renders picture only (muted). FFmpeg then muxes the original stream with `-c:a copy`.
3. Final gate: the delivered file's audio packet MD5 must equal the value above. No decode, gain, resample or re-encode at any point.
4. Picture is 2,136 frames; the source audio runs 0.116 s longer, and that relationship is kept.
