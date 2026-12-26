# The Island Nobody Was Supposed to Find, Part 1: pre-production

A fictional story. 9:16, 1080 x 1920, 30 fps, 4:00. The other parts of the package are `STORYBOARD.md` (62 shots, every requested field), `AUDIO_TIMELINE.md` and `../audio/vo_script.txt`.

## 1. Reusable assets from the first film
Copied unchanged from `impossible-camouflage/` (branch `claude/jolly-rubin-cpfjjw`), which is not modified.

| Asset | Where | Use here |
|---|---|---|
| USS Evergreen, full rig | `lib/ship.py` | Same model; now floats on real waves |
| Captain, first officer, sailors | `lib/people.py` | Same faces, clothes and colours |
| Poses, walk cycle, blinks, talking | `lib/people.py`, `lib/stage.py` | Reused, with new storm poses |
| Painterly materials, ink outline, haze | `lib/core.py` | Reused, so the look matches |
| Palm, bush and rock kit | `lib/refisland.py` | Plants the new island |
| Just KnowIt crate | `lib/setpieces.py` | Lashed on deck; breaks loose in 4H |
| Edit, caption and mix scripts | `edit/`, `audio/` | Pattern for the final assembly |

**Casting.** Captain: `captain`. First officer: `senior`. Young sailor: `sailor_ben`. Helmsman: `sailor_mack`. Rope team: `sailor_joe`, `sailor_sam`. The sailor who falls: `sailor_eli`. The first film had no character called the engineer, so `sailor_gus` (brown beard, blue knit cap) takes that part.

**One small change:** hair now reaches the nape, because this film often sees heads from behind. Faces are untouched.

## 2. New assets
Built and tested: moving ocean, buoyant ship, waterspout, rotating cloud wall, rain, lightning, breaking wave, deck wash, wet wood, fog, seabirds, cliffs, waterfall and cave, huts, tower, jetty, wrecked boat, carved sign.
Still to build: storm damage, longboat with oars, telescope matte, chart table props, title card, score and sound effects.

## 3. Screenplay
All lines are in the storyboard and in `vo_script.txt`. Scene spine:

1. **Peaceful voyage (0:00).** Beauty and routine. The sails miss one breath.
2. **Something is wrong (0:15).** The wind turns round. Ben sees it first.
3. **The tornado (0:35).** The funnel touches the sea. The captain commits.
4. **Fighting the storm (1:00).** Impact, a fall, a rescue, a turn. The crew win by working together.
5. **Forced off course (1:30).** One wave undoes the turn. The compass gives up.
6. **Silence (1:55).** Fog. The captain asks where they are, and nobody answers.
7. **The island (2:20).** Wonder first, then the empty place on the chart.
8. **First warning (2:50).** Huts, a wreck, a dark arch behind the water.
9. **Cliffhanger (3:25).** The sign, the boat, one breath of light.

## 4. Character performance
| Character | Under pressure | Hands | Eyes | Change across the episode |
|---|---|---|---|---|
| Captain | Gets quieter and stiller; shouts only when it helps | One hand always finds the ship | Looks at the crew before the danger | Certain, then for one shot not, then wary |
| First officer | Reaches for paper and instruments | Chart, log, binnacle | Down, then to the captain | From routine to doubt |
| Ben | Moves before he thinks | Telescope, pointing | Always first to see | Fear turns to curiosity |
| Gus | Checks damage by touch | On the timber | Small details | Practical, then the first to be truly scared |
| Mack | Plants his feet | On the wheel | On the bow | Loses to the sea once |
| Joe and Eli | Joe holds, Eli slips | The rope between them | On each other | Stand together after 4E |

Rules: eyes move first, then the head, then the body. Nobody stands frozen. No gesture repeats within three shots. On a rolling deck, bodies lean against the roll.

## 5. Camera plan
- Before the storm: smooth, slow moves with a level horizon.
- Storm: the camera stands on the deck and absorbs about half of the roll. Shake only on impacts.
- After: locked or very slow. The first big move is the island reveal.
- Screen direction: the ship sails left to right until 4I. From there she travels right to left, so the lost course is felt before it is explained.
- Two dissolves at most. Everything else is a motivated cut.

## 6. Environment plan
- **Ocean:** 0.3 m swell, rising to 1 m, then about 3 m waves on a 90 m wavelength, then flat fog water.
- **Storm:** funnel about 170 m tall under a cloud wall 800 m across. The ship is 43 m long.
- **Island:** horseshoe cliffs up to about 100 m around a still bay, with an 84 m waterfall at its head and a cave arch behind the water. Settlement on the left-hand beach.

## 7. Lighting plan
| Scenes | Key | Colour | Contrast |
|---|---|---|---|
| 1 | Warm sun, 43° | Turquoise and gold | Medium |
| 2 | Sun closing down | Blue to slate | Falling |
| 3 to 4 | Lightning and the pale horizon gap | Slate and teal; lanterns are the only warmth | High |
| 5 | Lamp inside, grey outside | Amber against slate | High |
| 6 | Shadowless fog | Pearl grey | Very low |
| 7 | Sun breaking through haze | Green and gold | Rising |
| 8 | Bright beach, shaded cliffs | Natural greens | Medium |
| 9 | Late sun, then dusk blue | Gold to blue, one amber light | Rising |

## 8. Audio plan
Every shot's sound is in `AUDIO_TIMELINE.md`. Real silences: before the wave (4B), after the tear (4I), the fog (6A to 6D), and from four seconds into 9G. Distant thunder arrives late. The waterfall is heard in 7A before it is seen. Score and effects will be original.

## 9. Continuity sheet
| Item | Starts | Then |
|---|---|---|
| Damage 1: port rail amidships | Breaks in 4D | Visible in every later deck shot |
| Damage 2: red crate | Lashed until 4H | Lies on its side by the fore hatch |
| Damage 3: fore topsail | Tears in 4I | Hangs torn to the end, including the reveal |
| Compass | Fails in 5D | Still turning in 6D |
| Chart | Falls in 5E | Wet and creased in 6D, 7E and 7F |
| Telescope | Ben, 2C | Captain from 2E; Ben 6F to 7A; captain from 7B; lent to Gus in 9C |
| Eli's glasses | Straight until 4D | Slightly crooked afterwards |
| Wetness | Dry until 3B | Soaked to 6C, damp in 7, dry by 9 |
| Ship heading | Left to right | Right to left from 4I; into the bay from 7C |
| Time of day | Morning, scene 1 | Midday storm; afternoon island; dusk at 9G |
| Landing party | Captain, Senior, Ben, and Joe at the oars | Mack, Gus, Sam and Eli stay aboard |

## 10. Quality gate for each shot
Story clear on mute; framing intentional; faces on model; feet planted; nothing passing through anything; light matches the scene; damage and props match this sheet; sound event for each visible action. A shot that fails is re-rendered, not hidden in the edit.

## 11. Prototype review: fix before the final render
- Waterfall: left edge is scalloped where the cliff cuts into it.
- Sign: the symbol looks like raised rods; it must look cut into the wood.
- Captain: a thin white gap shows between beard and hair when his head turns.
- Wave shot: a bright arc crosses the top of the sail for a few frames.

## 12. Direction from the client, 24 December 2026 (overrides earlier sections and the storyboard where they differ)
- **The ship is big.** Same approved design at 1.5 times the size (`BIG` in `isl/world.py`): 65 m hull, 38 m mainmast, sailors still 1.7 m.
- **The ship is crowded.** `isl/company.py`: 100 to 270 sailors per shot, ten looks, on deck, on the shrouds, along the yards and in the tops. Moods: storm, panic, alert (island), calm.
- **The captain steers.** In the storm he is at the wheel himself (`steer` in `isl/physics.py`); Mack has the wheel in calm water and hands it over. Board shots 4F, 4G, 4H and 5B are rewritten to match.
- **The ship answers to the tornado.** Roll, pitch, heave, heading and drift are simulated from waves, storm wind, the funnel's wind field and the rudder (`Voyage`). Roll reaches about 20 to 28 degrees to each side with a period near 5 to 6 s. Lower sails are furled, as a real crew would do.
- **People panic.** Screaming, fleeing, sliding downhill as she heels, cowering; a few teams still hold their ropes. Scream sounds are still to be made.
- **Smoothness gate.** Before any render, measure per-frame movement of every hand, foot and body; no main-character hand may move more than about 0.1 m in one frame without a reason.
- **Premium animated-movie look** (from the scene after the storm onwards). `blender/isl/cinema.py`: one low sun that tints mist and sky, height fog, shallow focus, scene-linear EXR frames. `blender/isl/finish.py`: sun shafts, bloom, soft highlight shoulder, grade, grain, 1080x1920.
- **A living island.** Singing birds, flowers, real falling water: `blender/isl/life.py` (gravity-timed waterfall, spray, hibiscus and frangipani, songbirds whose beaks follow `NOTES`, parrots in flight, butterflies, blossoms on the slopes). Two shots added to the storyboard: `birds` and `falls` in `blender/shots/dawn.py`. Chirps must be placed at the times in `NOTES`.

## 13. Superseded: the giants' fight (replaced by section 14 the same day; kept because the models may return in Part 2)
A is good, B is bad, C is unknown. The sign's eye belongs to C. The barefoot prints on the beach belong to the lost villagers.
1. **Into the past.** The captain touches the sign. Birds and wind stop, light sweeps out from the waterfall, the broken huts become new, the jetty repairs itself, fires light. The village looks lived in, but nobody is there.
2. **The diary.** Ben finds it open beside a burning candle, the ink still wet: drawings of their ship, the tornado, the boat. Text: "Today they arrive. Seven of them." Ben counts seven crew.
3. **B arrives.** The bay rises and the drowned one climbs out and reaches for the crew.
4. **A arrives, "The mountain wakes up", about 12 s.** (a) B's wet hand comes down over fallen Ben; sound drops to a heartbeat. (b) Boom; B looks up past the crew. (c) The cliff cracks, dust, hundreds of birds leave the trees on A's shoulders. (d) Two golden eyes open in dark stone. (e) A stands; the camera tilts up and up. (f) B strikes; A's hand slams into the sand and blocks it, Ben safe between the fingers. (g) Hero shot from behind tiny Ben, sun behind A's head, one second of silence. (h) The roar blows the hats off; A charges.
5. **Fight.** A throws B into the bay and the wave rocks the ship; B pulls A into the water; tiny sailors run between their feet.
6. **Silence.** A slow drum. Both let go and step back. A lowers its head.
7. **C arrives** through the waterfall, taller than both, a wooden mask with the sign's eye.
8. **C's face.** The mask fills the screen and slowly opens: one real eye looks at us.
9. Cut to black: "PART 2".

Models: A `Guardian` 60 m and B `Drowned` 58 m in `blender/isl/giants.py`; C `Masked` 84 m in `blender/isl/masked.py`. Pictures and shots: `blender/shots/ending.py` (`hero`, `deep`, `through`, and turntables `turn`, `turnb`, `turnc`).

## 14. Superseded by section 15 the same day: "They have been here before", first version
Rule: the audience is always one step ahead of the crew. No fight. A is redesigned (temple stone) and approved; B and C are held for Part 2.
1. **Silence, 5 s.** The captain's hand leaves the sign. The birds stop together. The crew walks up between the huts.
2. **The hut, 9 s.** Ben pushes a door; a blade of light crosses the floor and climbs a table. Seven skeletons sit round it as if at supper. Ben counts them, then counts the crew: seven.
3. **The clothes, 8 s.** One wears a red striped shirt like Joe's. One wears Ben's sailor collar. At the head of the table: the captain's hat. The captain takes off their own hat and holds the two side by side: the same tear, the same badge.
4. **The diary, 10 s.** Under the captain's bones. Drawings: their ship, the tornado, the longboat. The captain goes pale: "This is my handwriting." The last page: "DO NOT WAKE HIM."
5. **The marks, 6 s.** On the wall, the sign's eye and three strokes, and under them the knife. Ben: "Three marks. We came three times." A fourth stroke is there, fresh, with the wood dust still falling.
6. **Him, 10 s.** The candle flames lean toward the door. The ground breathes. Through the doorway, what they took for a cliff is a stone face; it opens its eyes.
7. Cut to black on the breath in. "PART 2".

Continuity: the carved sign (landing scene) already shows the eye and exactly three strokes.

## 15. Ending in the client's own words, 25 December 2026 (current)
"They go into a hut and they find their own skeleton, and there is a captain sitting, and ... there is a sticky note on that captain's skeleton that read this diary, and then the diary is opened. Then we cut to the part 2."
Scarier skeletons were asked for (sculpted skulls, `isl/skulls.py`). Shots in `shots/hut.py`: `found` 5.6 s (the door opens, light along the table), `face` 6.5 s (the captain's skull, down to the note READ THE DIARY and the eye mark), `diary` 5.7 s (a living hand lifts the cover, it falls open by itself: "Welcome back, Captain.", seven figures at a table, the mark with FOUR strokes; the candle goes out), card PART 2.
The stone guardian, the sea hunter and the masked one are held for Part 2.

## 16. The journey: between the landing and the hut (26 December 2026, asked for by the client)
"Add some scenes in between ... they come on the island and then they see the island, they see some unknown creatures; day and night they roam into that big island, cook food, hear some horror sounds and then one day after moving they see a hut."
All in `shots/journey.py`; forest, creatures and camp in `isl/jungle.py`. Order and length:
1. `trail` 6 s, day. Single file under giant trees. The mossy ball on the log opens its one eye when the crew is nearly past it (a watcher). The crew does not see it.
2. `valley` 7 s, late afternoon. From a ridge: the island is far bigger than it looked, and walkers cross it, as tall as a mast, palm groves on their backs. They are gentle.
3. `ridge` 5 s, sunset. Seven small silhouettes against the sun. Days are passing.
4. `camp` 7 s, night. Fire, pot, fish on sticks; warm, a little laughter.
5. `eyes` 6 s. The horror sound. Every head turns, the fire sinks, and dozens of single eyes open in the dark.
6. `nightwalk` 5 s, another night. One lantern; more eyes open beside the path.
7. `gale` 6 s. Rain and wind; bent double, and a giant tree falls across the path.
8. `flood` 6 s. A river in flood, seven people on one rope. Ben is swept off his feet; the captain catches him.
9. `escape` 5 s, night. They run for the ship. Behind them the eyes go out one after another.
10. `again` 6 s. They burst out of the trees on to the same beach, at the same sign. It had three marks; now a fourth, freshly cut, dust still falling. (The diary in section 15 also has four.)
11. `hut` 6 s, a foggy morning. No birds. A hut with the eye mark, the door ajar, candlelight inside. Leads straight into section 15.
Continuity: seven crew in every shot (story count). The watchers' eye is the mark on the sign, the hut and the note. The door has the light of the one candle in `found`.
Not decided: what makes the sound. Keep it unseen in Part 1.
Shots 7 to 10 asked for the same day: "they should also face some problems like rains and winds ... difficult position ... they will try to escape but they eventually find themselves in the same place where they started."

## 17. Score (26 December 2026, asked for by the client: "add some of the dramatic music")
Original, in `audio/score.py`, played by the FluidR3 GM sample library (MIT). One tune, the captain's theme: storm in 7/8 with low strings, drums and horns; fog, two notes that clash; the island turns the tune major; oars, a low pulse; the beach, tiptoe; the hut, the tune on a music box. Silence is written: the black after the storm, the birds leaving, the candle going out.

### 17b. Score, second version: more dramatic
A second orchestra (`film_big`, `hut_big` in `audio/score.py`) plays with the first: synthesised low horn blasts (`braam`), massed drums, hammered choir, organ, running strings. The storm starts lower and grows; the sound is cut to nothing just before the black cut, the island reveal, the mark and the skeleton, so each blow lands harder. The landing builds with each oar pull, the beach has a quickening heartbeat, and the storm's rhythm returns, speeding up, under the diary. In the storm the music stays about 5 dB above the effects so the screams and water are still heard.

## Widescreen rebuild (1920x1080)
Every shot is rendered again in 16:9. Order of the film:

| Part | Shots | Story |
|---|---|---|
| 0 | calm, chart, guns, glass_, sunset, evening, golden, north, gather, breeze, freshen, roughen | A bright day on a crowded ship where everyone has a job. The crew enjoys the sunset. Next day they steer north and the sky, wind and sea change a little at a time (`shots/weather.py`, one number from fair to storm). |
| 1 | tornado, ots, helm, deck, torn, drag, swing_west, rise, faces, smash, crack, out | The tornado drags the ship west; the compass shows it before it breaks; a giant wave knocks everyone out. |
| 2 | wake ... falls, hole, lower, rowing ... prints | They wake at an island. The ship has a great hole, so they lower the small boat to fetch wood. Old boot prints fit the captain's boot. |
| 3 | trail ... again, gone, lights, hut | Five days of trouble; the ship is gone; lights lead to a hut. |
| 4 | found, face, diary, PART 2 card | Their own skeletons, the note, the diary that already knows. |

Crowd jobs are in `blender/isl/chores.py`; the captain's chart is drawn by `art/make_chart.py`.
