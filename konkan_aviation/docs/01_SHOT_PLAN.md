# Indian Aviation: Konkan Coast Edition - reference breakdown and shot plan

Reference: 41.42 s, 720x1280, 24 fps, H.264 + AAC. Output: 1080x1920, 30 fps, 1243 frames.

## What the reference is

One **unbroken camera take**, with no hard cuts. Fast camera moves hide the changes of place
(1.2 s, 9.3 s, 13.9 s, 27.2 s, 36.8 s). The first ~0.2 s is a bleached, motion-blurred flash.
Our version keeps the single take, so "scenes" below are sections of one move, not cuts.

## Cast

| Id | Reference | Konkan edition |
|---|---|---|
| YELLOW | Small yellow high-wing vintage monoplane, blue cheat line | Same silhouette; warm saffron-yellow, saffron/white/green cheat line, **Just KnowIt livery** (red panel on the fuselage and fin, wordmark on the wings) |
| CHASE | Silver low-wing two-seat trainer, open rear cockpit, "728" | Same role; silver, green/saffron trim, fictional wave-and-sun emblem, number 417 |
| JET | Straight-wing twin-engine jet | Same role; light grey, fictional emblem |
| NAVY x2 | Radial-engine naval fighters | Same role; sea-grey, fictional emblem |
| OWNER | White shirt, khaki trousers, runs after the plane | Same action |
| GUNNER | Blue sweater, tan harness, leather helmet, scarf | Same action |
| CHASE PILOT | Leather helmet, front cockpit | Same action |

No real air-force roundels, fin flashes or civil registrations are used.

## Beat table (narration drives everything)

| Time | Narration | Picture to preserve | Camera | Konkan upgrade |
|---|---|---|---|---|
| 0.0-0.9 | His plane took off | Plane rolls away nose-right, owner sprints beside the tail | High 3/4 rear, dropping to low | Hangars, laterite tracks, bilingual signs |
| 0.9-1.5 | without him. | Owner stops, plane lifts, seen from behind him | Low, over the owner's shoulder | Windsock, coconut palms |
| 1.5-4.7 | He'd spun the prop by hand, and the brakes didn't hold. | Plane climbs out left-to-right, then passes close overhead | Swings to a low side/underside track, moves in | Parked aircraft, ground crew, fuel bowser |
| 4.7-7.9 | Now it was headed straight for the control tower. | Plane turns away toward a chequered tower | Settles behind the tail | Tower with Marathi/English name board |
| 7.9-9.2 | It just missed, | Tower slides past on the left, plane banks right | Follows behind, tower fills left edge | Rail fence, apron |
| 9.2-11.4 | then climbed in circles over Sydney. | Steep bank, camera rises over town and inlets | Rushes up, looks down on the plane | Tiled-roof Konkan town, creeks, palms, laterite |
| 11.4-13.8 | The Air Force sent up a plane to shoot it down. | Plane level at top; chase aircraft climbs from below left | Tilts up to a side view | Creek bridge, fishing boats, coast |
| 13.8-14.3 | But the gunner | Camera drops into the chase aircraft's rear cockpit | Fast move in | - |
| 14.3-20.4 | had to wait until there was nothing below them but water. While he waited, the little plane kept climbing. | Gunner watches; land slides away; gun comes up at ~18 s | Locked over-the-shoulder, slow drift | Konkan headlands give way to Arabian Sea |
| 20.4-26.9 | By the time he fired, it was below freezing in his open cockpit. And when he tried to reload, his hands were too cold. | Gun fires; he struggles with the reload | Same shot, slow push toward him | Instruments, webbing, rivets |
| 26.9-27.4 | - | Pull back past the front cockpit and the wing | Fast pull out | - |
| 27.4-30.3 | A jet swept in and hit the little plane's right wing. | Yellow plane from the front; jet behind, strikes on the right wing, bits fly off | Orbits to front 3/4 | Haze, Sahyadri line on the horizon |
| 30.3-32.2 | Then the jet's guns jammed. | Jet stops firing, banks and passes overhead top-left | Front, steady | - |
| 32.2-33.9 | Two Navy fighters closed in. | Fighters arrive from above; camera moves close to show the holed wing | Push in to 3/4 close | Damage visible on the wing |
| 33.9-36.2 | First one opened fire, then the other. | One attacks low left, then the other from the right | Pull back wide | - |
| 36.2-38.7 | And after all that, the little plane spiraled down | Wing drops, spiral dive toward camera then past it | Rises above and looks down | Sea detail grows |
| 38.7-41.4 | and hit the sea in one piece. | Splash columns, then the plane floats nose-down, whole, in spreading foam | High 3/4, settles | Konkan shore on the horizon |

## Build

- Blender (Cycles) in modular scripts: aircraft, people, airfield, coast, sea, choreography.
- One shared choreography file drives every section, so the joins match exactly.
- Screen positions and distances of each aircraft are keyed from the reference frame by frame groups.
- Remotion: assembly, captions, original audio, 1080x1920 export.

## Open point

The narration names Sydney, because the reference tells a real Australian event of 1955. The audio is
kept untouched as briefed; the word does not match the Konkan setting.
