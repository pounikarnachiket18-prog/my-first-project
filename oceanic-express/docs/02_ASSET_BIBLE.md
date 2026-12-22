# Phase 2: Visual asset bible

Status: **built** = exists in this repository and has been rendered. **planned** = designed, not yet made.

## Palette
Deep turquoise, warm ivory, brass, mahogany. Water: green-teal, never fluorescent. Dusk scenes: amber to violet.

## Trams (`blender/lib/tram.py`)
| Asset | Status | Notes |
|---|---|---|
| Heritage car, long (1907, 1912) | built | 13.1 m, bogies with coil and leaf springs, clerestory roof, 3 doorways a side, 8 windows a side |
| Heritage car, classic (214) | built | Short single-truck body, 2 doorways a side |
| Story states | built | Switches for glass, doors, seats, wheels, trolley pole and lamps; continuous `age` and `algae` |
| Interior | built (basic) | Slatted reversible seats, brass poles, leather straps, globe lamps. Needs detailing for the 62 s close view |
| Stainless "newer" car (4400) | built | Same body in fluted steel with a blue band; `shatter()` in `film/shots.py` cuts it into panels that fall apart in scene 8 |
| Livery | built | Teal lower body, ivory windows, brass, faded oxide-red fascia band (the narration calls the cars red) |

## Setting
The sea off Delaware, following the narration. The three approval stills were made before this decision and show a freshwater version; the film replaces it.

## Marine life (`blender/lib/fish.py`)
| Species | Status | Role in the story |
|---|---|---|
| Black sea bass | built | The lone fish; settles inside the cars |
| Cunner (golden) | built | Colour contrast; the heart |
| Scup | built | Silver schools |
| Bluefin tuna | built | The hunters |
| Sandbar shark | built | The threat over bare sand |
| Perch, roach, carp, catfish | built, unused | From the freshwater approval stills |

12 tail-beat phases x 3 body curvatures per species. Heading, body bend and tail beat follow each fish's own path.

## Growth and sea floor (`growth.py`, `riverbed.py`)
Built: blue mussels, sponges, plumose anemones, sea whips, bryozoan tufts, eelgrass, shells, sand with scour around the cars. Rock and ground textures are Poly Haven scans (CC0), fetched by `scripts/fetch_polyhaven.py`.

## People (`blender/lib/people.py`)
Built: 12 passengers of varied age, build, ethnicity, hair and clothing, from MakeHuman's CC0 body, skins and wardrobe through the MPFB add-on. `assets/characters/passengers.blend` is generated, not stored in git. Rebuilding it needs MPFB plus the makehuman_system_assets, suits01, hats01, shirts01, pants01 and skins01 packs.

## Sets (`blender/film/sets.py`)
Built: dusk yard (9 tracks), workshop, open sea and barge, eight-storey building, sandy sea floor.

## Effects (`water.py`, `fx.py`)
Built: absorbing water, looping refracted-light caustics, light shafts, suspended matter, bubbles, silt, surface splash, wash-down, breaking glass. All are functions of time, so any frame renders on its own.

## 1920s New York (opening, 0.0-3.2 s)
`blender/film/newyork.py`, modelled from scratch: six brick/stone street blocks (recessed windows, shopfronts, awnings, cornices, fire escapes, roof tanks), elevated railway, trolley wires and poles, crook lamps, three closed motorcars, distant setback towers, and a suspension bridge with Gothic granite towers, stays, trusses and tram tracks.
Poly Haven CC0 textures: brick_wall_001, brick_wall_006, brick_wall_11, granite_wall, concrete_pavement; sky kloofendal_48d_partly_cloudy_puresky. The street is a representative composite, not a survey of one real avenue.
