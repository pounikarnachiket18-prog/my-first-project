# Storyboard: Indian Railways, The Axle Counter

## Reference analysis (`reference/reference.mp4`)

- Container reports 1280x720, 30 fps, 54.2 s, H.264 + AAC. The stream carries a
  **-90° display-matrix rotation**, so it plays as **720x1280 vertical (9:16)**.
- The user chose to keep the reference's vertical format: **1080x1920, 30 fps**.
- Burned-in word captions in the reference are not reproduced (user's choice:
  JUST KNOW IT logo + technical labels only).

### Reference shot log (1 s contact sheet)

| Time | Reference shot | What it teaches |
|---|---|---|
| 0–2.0 | Low angle, steel box beside empty track, slow push | "this small box" |
| 2.0–9.0 | Vande Bharat arrives and passes behind the box (arrow points at box) | scale: box vs train |
| 9.0–10 | Wide: box, OHE masts, countryside | context |
| 10–11 | Red grid title card "Axle counter box" | name it |
| 11–13 | Very low shot of box base, cable leaving plinth | box is wired to the track |
| 13–18 | Rail-mounted sensor on the rail web, wheels rolling past | the sensor is on the rail |
| 18–21 | Bogie / wheel close-ups, tracking | wheel = axle |
| 21–22 | Box again | |
| 22–24 | Dark CG: Box A / Box B counts 0 → 94 "wheels" | counting |
| 24–31 | Train passing box again | |
| 31–33 | Dark HUD: 100 vs 184, then 100 = 100 ✓ | compare counts |
| 33–34 | Green signal | |
| 34–40 | Bogie tracking shots, train going away | |
| 40–44 | Signal green → red | mismatch = not clear |
| 44–48 | Passenger in coach by the window | why it matters |
| 48–54 | Golden-hour aerial of a train on a curve, "follow" card | bigger picture |

## Rebuilt shot list (frames @ 30 fps, 1620 frames = 54.0 s)

| Shot | Frames | Time | Source | Content |
|---|---|---|---|---|
| SH01 | 0–300 | 00:00–00:10 | Blender | Low-angle slow dolly-in on the trackside axle-counter cabinet (stainless, sloped hood, louvres, latch, concrete plinth). Vande Bharat appears far down the line (~f40), arrives and thunders past behind the cabinet (f110–300). Shallow DOF, daylight. Label: "TRACKSIDE ELECTRONIC UNIT". |
| SH02 | 300–360 | 00:10–00:12 | Blender | Ground-level shot of the cabinet base: cable in conduit leaves the plinth and runs under the ballast toward the rail. Label: "CABLE TO RAIL-MOUNTED DETECTOR". |
| SH03 | 360–480 | 00:12–00:16 | Blender | Macro of the axle detector clamped to the rail web; wheels roll over it (motion blur). |
| SH04 | 480–630 | 00:16–00:21 | Blender | Camera tracks with the bogie; speed ramps to slow-motion as the leading wheel passes the detector. Remotion: cutaway label "AXLE DETECTED · +1", restrained pulse rings anchored to the detector. |
| SH05 | 630–900 | 00:21–00:30 | Blender + Remotion | High three-quarter view down a straight monitored section. POINT A (ENTRY) near, POINT B (EXIT) far, both detectors projected from 3D. An 8-car Vande Bharat (32 axles) enters through A (IN count rises axle by axle, driven by the real axle crossing times exported from Blender) and leaves through B (OUT rises). Section bar shows OCCUPIED while the train is inside. |
| SH06a | 900–1050 | 00:30–00:35 | Remotion | Dark evaluator interface: IN 48 / OUT 48, equipment health OK → STATUS: CLEAR. Tag: "ILLUSTRATIVE DEMONSTRATION · NOT OPERATING DATA". |
| SH06b | 1050–1110 | 00:35–00:37 | Blender | Indian 3-aspect colour-light signal (green top, yellow, red bottom) at dusk showing green. Caption: "Signal aspects are set by the interlocking". |
| SH06c | 1110–1200 | 00:37–00:40 | Remotion | IN 48 / OUT 47 → STATUS: OCCUPIED (and "fault → not clear"). |
| SH06d | 1200–1260 | 00:40–00:42 | Blender | Same signal at danger (red). |
| SH07 | 1260–1410 | 00:42–00:47 | Blender | Vande Bharat chair-car interior, passenger by the window, daylight, landscape streaming past. |
| SH08 | 1410–1620 | 00:47–00:54 | Blender | Golden-hour aerial: Vande Bharat on a sweeping curve with OHE masts through green Indian countryside; camera rises and pulls back for the final wide. |

JUST KNOW IT logo top-left on every frame.

## Narration (user records in ElevenLabs)

The exact Hindi script from the brief, timed per scene, is in
`audio/narration/VO_SCRIPT_elevenlabs.txt`. Drop the MP3 at
`remotion/public/audio/vo.mp3` and re-render; see `render-notes.md`.

## Technical accuracy rules applied

- Cabinet is labelled as trackside electronics, never as the sensor.
- The detector sits on the rail (field side, clamped to the web) at both points.
- CLEAR only when IN = OUT **and** equipment healthy; mismatch or fault → not clear.
- The signal shots are context only; captions say the interlocking sets the aspect,
  using track-occupancy information from the axle counter among other inputs.
- Counts in the evaluator demo (48/48, 48/47) are tagged illustrative.
