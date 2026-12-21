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
| Stainless "newer" car | planned | Fluted steel body in separable panels, for shot 8 |
| Work barge | planned | Shots 1 and 5 |

## Freshwater life (`blender/lib/fish.py`)
| Species | Status | Role in the story |
|---|---|---|
| European perch | built | Settles inside the cars (the narrator's "sea bass" beat) |
| Roach | built | Schools, heart finale |
| Common carp | built | The lone fish on bare sand; foreground |
| Wels catfish | built | Predator pass (the "shark" and "tuna" beats) |

12 tail-beat phases x 3 body curvatures per species. Placement is tested against tram, bed and neighbouring fish.

## Riverbed and growth (`riverbed.py`, `growth.py`)
Built: silt and gravel bed with scour around the tram, eelgrass, pondweed, algae tufts, zebra mussels, river sponge. Rocks, driftwood and ground textures are Poly Haven scans (CC0), fetched by `scripts/fetch_polyhaven.py`.

## Water (`water.py`)
Built: absorbing water body, refracted-light caustics that animate and loop, light shafts driven by the same caustic field, depth-tested suspended matter. Planned: bubbles, silt clouds, surface splash.

## Planned
Workshop, barge and river surface, 8-storey building, passengers (varied bodies, faces, clothing), heart choreography.
