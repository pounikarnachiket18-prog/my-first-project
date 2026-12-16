# Shot List: Production Specification

Timing, captions and cards come from `REFERENCE_ANALYSIS.md` and `captions.json`. All shots use the one master scene (`blender/sanyuan/assemble.py`). Only lighting states, animation and cameras change between shots.

The reference is one continuous camera flight. Each shot renders separately (about 5–6 s segments) and the segments are joined in Remotion with the reference's whip moves as motion-blurred camera moves, so the joins read as one flight.

Legend: Cam = camera move · Light = `lighting.apply_state` state · SFX = layered **under** the original mix.

| ID | Src (s) | Dur | Light | Cam | Main animation | Enhancement (from your brief) | Transition out | SFX |
|---|---|---|---|---|---|---|---|---|
| S01 | 0.00–1.80 | 1.8 | DAY | top-down aerial over the ring road (same as the 63.9 s end frame), pushes and tilts to oblique | traffic flow; yellow deck highlight pulses | — | push/tilt into S02 (W1) | city air, distant traffic |
| S02 | 1.80–8.80 | 7.0 | DAY | slow descending drift toward the bridge, park in the foreground, skyline behind | traffic; highlight fades at 3.2 s | small 43-h timeline ticker under C1 ("0 h … 43 h") | settle + "REWIND" flicker (W2) | traffic bed |
| S03 | 8.80–14.50 | 5.7 | DAY (tape-rewind texture 8.8–9.5 s) | REWIND reverse montage in the same view (crane + red deck top → carriers in dust → empty deck → traffic back), then lowers onto the deck, low-angle tracking alongside traffic | dense traffic, wheel spin on the near cars | low tracking shot | whip right (W3) | whoosh, car pass-bys |
| S04 | 14.50–18.10 | 3.6 | DAY | high view over the parking lot beside the road, slow push | parked cars, lot traffic | — | hold | — |
| S05 | 18.10–22.90 | 4.8 | DAY → SUNSET (21.5–22.9) | slow orbit around the site | blue holo grid → red scaffold towers rise → orange crane lifts → new deck assembles; dust | **blueprint grid → wireframe deck → rendered deck** | long fly-across (W4) | crane hum, steel clanks |
| S06 | 22.90–25.10 | 2.2 | SUNSET → NIGHT during the whip | fast fly-across over the plaza | windows light up in a wave; headlights on | 43-h timeline starts: FRI 23:00 · 0 h | settles beside the bridge | whoosh |
| S07 | 25.10–33.00 | 7.9 | NIGHT | elevated view beside the bridge (test frame), slow push-in; one cut-in macro on the carrier wheels | last cars leave the deck; barriers; 2 carriers crab in sideways under the deck | **wheel macro**, 50 m measure line on the carrier (from C8) | push closer | SPMT engine drone, hydraulics |
| S08 | 33.00–40.40 | 7.4 | NIGHT (floodlights, volumetric beams) | closer three-quarter view, slight orbit | deck lifts, red crack band, dust bursts, deck sags into a V | red stress-line pulse on the wireframe (no numbers) | rise | concrete crack, groan |
| S09 | 40.40–42.70 | 2.3 | NIGHT → pre-dawn | rises over the deck, looks along it | crane hook descends; workers | — | glide forward | radio chatter (subtle) |
| S10 | 42.70–47.40 | 4.7 | SUNRISE | wide glide down the road | cranes lift cut segments away, dust | brief exploded view of the segments | swing to the yellow crane (W5) | cutting saw, crane |
| S11 | 47.40–53.60 | 6.2 | DAY | big yellow crane in the foreground, tracking the carriers | carriers return with the new deck at a creeping pace, lower it onto the piers | **alignment guides close to "9 MM"** (from C12) | dive past the lamp post (W6) | hydraulics, beep |
| S12 | 53.60–55.90 | 2.3 | DAY | road-level glide along the new deck | paver / lane paint draws on | lane-paint draw-on | continuous | roller hum |
| S13 | 55.90–58.90 | 3.0 | SUNSET (Sunday evening) | road-level glide toward the skyline | traffic returns; yellow lane sweep | 43-h timeline completes: SUN evening · 43 h ✓ | rise | traffic swell |
| S14 | 58.90–63.93 | 5.0 | NIGHT (grand ending), or DAY if you want the loop kept seamless | close on the finished deck, then a long aerial pull-back to the top-down framing | illuminated bridge, light trails, city lights | light trails | (loop to S01) | soft swell |

## Render settings (all shots)

- EEVEE (Blender 5.0.1 bpy), 720 × 1280, 30 fps, 24 TAA samples, motion blur shutter 0.5, AgX Medium High Contrast.
- Compositor: mist-pass aerial haze plus bloom (`lighting.setup_compositor`).
- Measured speed: about 20–25 s per frame on this machine. 1,918 frames is about 11–13 h of rendering, run in the background per shot.


## Additions requested during shot production

- **Branded buildings (user request).** The channel's own JUST KNOW IT brand only, no third-party brands: a roof logo on the tower SE of the bridge (seen in the S01 top-down opening and the S14 night ending), rooftop wordmark signs facing the junction on the east and north-east towers (S02/S03/S05/S07), red LED facade screens on the north (S12/S13) and east (S07) towers. Signs glow at night through the shared LightState. Code: `blender/sanyuan/branding.py`.
- **Chinese national flags (user request).** Flag drawn from the official construction sheet (`tools/make_flag.py`); a trio of waving flags in the south-west park in the S02/S03 eye-line (two trees moved out for them), and flags on two tower roofs. Wave modifier, deterministic per frame.
- **Bend shot rebuilt like the reference (user request, after the preview).** S08 is now framed as in the reference 33.0–40.4 s: raised camera beside the bridge, about 10 m above the deck, looking down across it. The deck's side face, the carriers underneath, the thin red crack line with dust, and the V-sag all read. S09 starts from S08's last frame.
- **S13 lane sweep (fix).** As in the reference: a light yellow wash over the carriageways plus yellow lane lines, running forward in 10 m steps. The earlier full-strength wash turned the road beige.
- **S15 TIMELAPSE (user request: "at the last add a timelapse of making of bridge").** 63.80–72.80 s, 270 frames, after the narration ends. One fixed high south-west corner looks along the bridge → parking-lot site line, with a slow push. Day and night cycle about every 2 s. Traffic runs at 10× (streaks by day, light trails at night). It contains only steps the film already shows:

  | Local time | Light | What happens |
  |---|---|---|
  | 0–2 s | DAY | New deck built in the lot (scaffold towers, then the deck segment by segment). |
  | 2.6 s | Friday 11 PM | Road closed: barriers and work lights appear, the closed zone empties. |
  | 2.8–4.2 s | NIGHT | Carriers crab in, lift, crack, V. |
  | 4.2–5.4 s | Saturday dawn | Two crawler cranes lift the old deck out piece by piece. |
  | 5.4–6.6 s | DAY | New deck carried out of the lot along the cross road and set down. |
  | 6.7–7.1 s | Saturday night | Paved. |
  | 7.4–7.8 s | Sunday | Lane paint. |
  | 8.2 s | Sunday evening | Barriers gone, traffic back. |
  | 8.4–9 s | NIGHT | Trails. |

  Overlay: logo, and the existing 43-HOURS bar (FRI 11 PM → SUN EVENING), which fills over the closure. No captions or cards. Sound: `tools/make_tail_sfx.py` (clock ticks, a whoosh at each day/night turn, sped-up job sounds). The original narration ends before it and is untouched.

## 16 Dec re-cut: road closure and bend, slower, framed as in the reference

The user asked for the road closure and the bend to read properly and slowly, as in the reference, and said a new Hindi voiceover will follow the picture (the edit is no longer timed to the original narration). Two new shots, rendered in their own frame ranges after the timelapse, replace S06+S07 and S08 in the cut list `production/edl.json` (used by `tools/make_plate.py`, `tools/sync_data.py` and `src/edl.ts`). Edit length 86.3 s.

| Shot | Frames | Length | Beats (local seconds) |
|---|---|---|---|
| S06R road closing | 2200-2739 | 18.0 s | high beside the bridge, the deck crossing the frame with its traffic (reference framing); SUNSET to NIGHT 0-2.8; no new cars onto the deck from 3.0, the last ones drive off; barriers rise on every approach with flashing beacons 3.2-4.6; worklights switch on mast by mast from 7.0; both carriers crawl in under the deck 9.5-17.6 |
| S08R lift, crack, V | 2760-3149 | 13.0 s | reference framing above the deck edge; lift 0.8-3.0; red crack line from 3.0 (pulsing, out by 12.5); dust bursts 4.0-8; the deck slowly bends into a V 4.5-10 (5.5 degrees, 1.8 m sag, which S09 now starts from); hold |

Labels C7 and C8 sit on S06R, C9 on S08R; the 43-hour bar starts as the road closes. `tools/make_recut_sfx.py` makes the sound for both shots (barrier clanks, beacon ticks, worklight thuds, carrier rumble, lift hiss, crack, creak, settle).
