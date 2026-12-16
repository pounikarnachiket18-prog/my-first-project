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
