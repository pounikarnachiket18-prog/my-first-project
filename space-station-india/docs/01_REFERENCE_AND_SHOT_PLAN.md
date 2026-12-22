# The Fall of the Space Station: India Edition
Reference analysis and shot plan. 9:16, 30 fps, about 79 s.

## 1. Reference breakdown (78.9 s, 720x1280, 30 fps)
| Time | Picture | Narration |
|---|---|---|
| 0.0-2.9 | Burning ISS over a dusk city street | What if the space station fell on your city? |
| 2.9-7.8 | ISS lowered over an American football field | It's as big as a football field, and it weighs almost a million pounds. |
| 7.8-14.8 | ISS in orbit, slow drift | It's slowly falling. Without a push from its engines, it would come down by itself in one or two years. |
| 14.8-20.4 | Plasma; panels tear off, modules separate | First, the air rips off the solar panels, then the rooms break apart one by one. |
| 20.4-24.7 | Meteor swarm over a night city, whip-pan | Much of it burns up, but with a million pounds, much isn't all. |
| 24.7-29.0 | Truss falling on a city grid | The heaviest pieces keep coming, and the scary part is where they land. |
| 29.0-35.5 | Solar panel hits a backyard (channel joke) | This channel is only about space... don't follow. |
| 35.5-39.8 | Globe rewinds to 1979 | How do we know where they'd land? Because it's already happened. |
| 39.8-46.1 | Skylab breaking up | In 1979 Skylab came down over Australia. |
| 46.1-52.7 | Debris line on the globe, then the US | 2,450 miles. That's Los Angeles to New York. |
| 52.7-57.8 | Tank in the desert with a littering fine | One small town gave NASA a ticket for littering. |
| 57.8-64.4 | Debris through a Florida roof | In 2024, a piece of junk crashed through a house. |
| 64.4-73.4 | Deorbit ship docks and pushes; ocean target | NASA is paying up to $843 million for a ship with one job. |
| 73.4-78.9 | Burn, then back to the opening street | Around 2030, if nothing goes wrong, because if it does... (loops) |

What makes it work: a question in the first 3 s, scale by comparison, a cause-and-effect breakup, one real historical proof, and an ending that loops into the opening.

## 2. India Edition shot plan
| # | Time | Shot | Camera |
|---|---|---|---|
| 01 | 0.0-2.8 | Orbit over India; ISS and approaching crew capsule | Drift in from behind the capsule |
| 02 | 2.8-4.8 | Capsule tracking shot, Just KnowIt + NASA markings | Side track, slow roll |
| 03 | 4.8-7.2 | Docking rings at IDA-2: align, contact, capture | Extreme close-up |
| 04 | 7.2-10.0 | Docked station revealed over the Indian coast | Orbital pull-back, title |
| 05 | 10.0-13.5 | Warning lights, vibration, first debris strike on a solar array | Close-up, handheld shake |
| 06 | 13.5-18.0 | Array tears free, truss bends, modules separate | Slow motion, wide |
| 07 | 18.0-22.0 | Fragments drift apart above the Arabian Sea and west coast | Wide, India fills the frame |
| 08 | 22.0-27.5 | Re-entry: plasma sheath, progressive breakup | Close-up, then trailing chase |
| 09 | 27.5-31.0 | Fragments fan out over India toward five separate places | High orbital, five trails |
| 10 | 31.0-34.5 | MUMBAI: Marine Drive, moving traffic (taxis, BEST-style red buses, bikes), fragment crosses the bay | Low over the road, rising to the aerial |
| 11 | 34.5-38.5 | MUMBAI: Sea Link, impact in the sea beside the bridge | Low track, spray wall |
| 12 | 38.5-41.5 | AHMEDABAD: Sabarmati Riverfront, Atal Bridge | Fast push up-river |
| 13 | 41.5-51.0 | AHMEDABAD: Narendra Modi Stadium, full sequence: live match with a packed crowd, delivery and shot, heads turn up, truss fragment overhead, tracked fall, impact on the open ground OUTSIDE the stadium, dust (proposed, needs approval) | Aerial, pitch level, then one tracked fall |
| 14 | 51.0-51.8 | Dust fills the frame | Match transition |
| 15 | 51.8-56.8 | PUNE: Katraj-Dehu Road bypass at Baner, live highway traffic, hills; solar wing lands beside the highway | Low over the median, then drone chase |
| 16 | 56.8-62.0 | NAGPUR: Zero Mile low angle, trails overhead; Deekshabhoomi aerial | Low tilt-up, aerial |
| 17 | 62.0-68.5 | NEW DELHI: India Gate, Kartavya Path; fragments pass high over Raisina Hill, one lands on the lawns | Crane up |
| 18 | 68.5-74.0 | India from orbit, five smoke plumes, silence | Slow pull-out |
| 19 | 74.0-79.0 | Intact ISS crosses the sunrise; line loops to shot 01 | Match cut to opening |

Rules kept throughout: five separate fragments with their own trajectories; no casualties shown. The stadium is full and a match is on, so nothing lands inside it. Every impact is in water, on open ground or beside a road.

Traffic rules: every vehicle follows a real mapped road, keeps left and obeys mapped one-way directions. Cross traffic waits while the main road has the green. No auto-rickshaws in South Mumbai (black-and-yellow taxis instead), and no two- or three-wheelers on the Sea Link.

## 3. Asset sources
| Asset | Source |
|---|---|
| ISS | NASA 3D Resources, "ISS (D) (IGOAL)": 555 parts, 110 textures. The file's negative axis scale is corrected so port/starboard and lettering are right |
| Crew capsule | Original model at Crew Dragon proportions (approx. 4 m diameter, 8 m with trunk) |
| India from orbit, ground colour, vegetation | ESA WorldCover Sentinel-2 composite 2021 (contains modified Copernicus Sentinel data) |
| Buildings, roads, water | Overture Maps 2026-12-16 (includes OpenStreetMap contributors, ODbL) |
| Pune relief | AWS Terrain Tiles |
| Global clouds and Earth map | earth-visualization npm package (MIT) |
| Stadium | Modelled on the mapped 312 x 287 m outline; 30 m roof cantilever and Y-columns from published engineering descriptions |
| Cricketers | MakeHuman CC0 base mesh, skin, clothes and shoes; caps, helmets, pads, bats and all animation are original. Plain kits, no team or board logos, no real players |
| Spectators and vehicles | Original models; about 70,000 spectators in the stadium bowl, 6,000 or so moving vehicles per city. Generic designs without maker badges |
| Sea Link | Mapped carriageways; 128 m and 55 m towers, 250 m and 150 m spans |

## 4. Known approximations
- Most buildings have real footprints but no recorded height, so heights are estimated per city from footprint size.
- Tower positions along the Sea Link, India Gate's secondary dimensions, the Zero Mile pillar height and horse placement, Deekshabhoomi, Raisina Hill, the chhatri and the Atal Bridge are modelled from general knowledge, not survey drawings.
- Close foreground lawns and bare soil (outside the stadium, riverfront, Deekshabhoomi, India Gate) are still soft; they need real grass and ground detail before final render.
- The match is one repeating delivery of about 7 seconds (run-up, release, shot, chase); the shot order in the edit hides the repeat.
- Junction signals are simulated only around the low cameras. Vehicles do not change lanes or brake for each other.
- Stadium seat colours (orange, with blue accents) are not confirmed by a source.
