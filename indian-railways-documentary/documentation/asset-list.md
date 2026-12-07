# Asset list

All 3D assets are procedural Blender Python (no downloaded models). Units are metres;
track runs along +X; Indian broad gauge (1676 mm).

| # | Asset | Builder | Notes |
|---|---|---|---|
| 1 | Vande Bharat train (8-car rake) | `assets_train.vande_bharat()` | 2 driving cars with lofted aerodynamic nose + 6 trailer cars, gangway bellows, roof AC fairings, single-arm pantographs on cars 3 and 6. Returns axle positions (32 axles) used for counting. |
| 2 | Passenger car body | `assets_train.straight_body()` | Rounded body section, UV-mapped livery `textures/coach_livery.png`: white body, navy stripe, window band with pillars, plug doors at both ends, **Indian flag + "वन्दे भारत · VANDE BHARAT" lettering + Just KnowIt badge** under the windows (readable on both sides). |
| 3 | Nose | `assets_train.nose_body()` | 28 lofted sections + rounded tip, `textures/nose_livery.png`: navy swoosh, wrap-around windscreen, headlamp clusters, deflector. |
| 4 | Bogie | `assets_train.bogie()` | Side frames, transoms, axle boxes, primary coil springs, vertical/yaw dampers, air springs, brake calipers. 2.5 m wheelbase, 14.9 m bogie centres. |
| 5 | Wheelset | `assets_train.wheelset()` | Lathe-revolved wheel with flange and tread (Ø 920 mm), web holes so rotation reads, hub bolts, brake discs, axle. Wheel rotation is driven from train travel (`x / r`), so wheels roll without slipping. |
| 6 | Track | `assets_track.track_section()` | UIC-60 rail profile extrusion with a bright worn running band, PSC sleepers (2.75 m) at 600 mm with rubber pads + elastic rail clips, ballast bed with shoulders, ~100k instanced ballast stones near camera. |
| 7 | Axle detector | `assets_track.axle_detector()` | Two sensor heads (field side + gauge side) clamped through the rail web with a yoke under the rail foot; heads sit 45 mm below the running surface; cable gland. |
| 8 | Trackside cabinet | `assets_track.axle_cabinet()` | Stainless enclosure on a post and concrete plinth, sloped hood, door with hinge/latch/ring, louvres, ID plate, cable gland. Labelled as trackside electronics (never as the sensor). |
| 9 | Cable | `assets_track.cable()` | NURBS curve with bevel, in a ribbed conduit material, from detector gland to cabinet. |
| 10 | Colour-light signal | `assets_track.colour_light_signal()` | Indian 3-aspect head (green top, yellow, red bottom), hoods, backplate with white border, post and ladder; one aspect lit. |
| 11 | OHE | `assets_track.ohe_line()` | BFB masts, cantilever stay/bracket tubes, insulators, droppers, contact + messenger wires at Indian heights (5.6 m contact). |
| 12 | Chair-car interior | `assets_interior.interior()` | 2+3 blue reclining seats, window band, luggage racks, LED coves, aisle. |
| 13 | Passenger | `assets_interior.passenger()` | Seated man, light-blue shirt, framed as a backlit profile at the window. |
| 14 | Countryside | `assets_env` | Ground shader (soil/dry grass/green, crop-field patchwork for aerial), instanced trees and shrubs, golden-hour / daylight Nishita sky. |

## Remotion components (`remotion/src/components`)

| Component | Purpose |
|---|---|
| `FrameSeq` | Plays a Blender frame sequence for a shot (supports preview step). |
| `Callout` | Technical label pinned to a projected 3D anchor (positions exported per frame from Blender). |
| `Pulse` | Restrained detection rings at the detector. |
| `SectionCount` | Point A / Point B pins on the 3D track, monitored-section highlight, live IN/OUT counts and CLEAR/OCCUPIED. |
| `Evaluator` | Dark evaluator interface for 48/48 → CLEAR and 48/47 → OCCUPIED (illustrative tag). |
| `TitleChip`, `Note`, `DemoTag` | Naming card, signalling notes, "simplified demonstration" tag. |
| `Logo`, `Grade` | JUST KNOW IT logo on every frame; vignette + grain. |

## Audio

| File | Source |
|---|---|
| `audio/sound-effects/user/train_telegram.mp3` | User-supplied pass-by → SH01–02 (train passing the cabinet) |
| `audio/sound-effects/user/train_soundjay.mp3` | User-supplied running train → SH03–04 (close, then slowed for the slow-motion), SH05 (distant), SH08 (very distant) |
| `audio/sound-effects/user/inside_express_train.mp3` | User-supplied interior → SH07 passenger shot |
| `remotion/public/audio/music.wav` | Original synthesized score (`audio/tools/build_audio.py`) |
| `remotion/public/audio/sfx.wav` | Mixed SFX stem: the user recordings above + wind, detection ping, count ticks, evaluator tones, relay clicks, whooshes |
| `remotion/public/audio/vo.mp3` | **User's ElevenLabs Hindi narration** (drop in; picked up automatically) |
