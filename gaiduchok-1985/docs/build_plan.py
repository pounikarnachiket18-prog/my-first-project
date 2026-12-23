"""Single source of truth for timing and camera. Writes docs/shots.json, 06, 07, 08 and remotion/src/shots.json"""
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
K = 'id t0 t1 cls title action pos h angle lens subj move speed focus fgbg light purpose trans src'.split()
S = [x.split('|') for x in '''
1A|0|4.5|C|Town wakes|Slow descent over slate roofs into Matrosova Street; chimney smoke, crows leave a wire|Above road axis, y -20 m|14 to 5 m|-18 to -4 deg|24|Street and Palace of Culture|Crane down + slight forward|0.6 m/s, ease in/out|Deep, f/8|FG poplar tops / BG Palace in haze|Low sun raking down street, long shadows|Wonder that is quietly ordinary|Match cut on wire to bus trolley rail|05_street
1B|4.5|7.5|C|First bus|PAZ-672 wheel rolls through a puddle, reflection of the sky breaks|Kerb, 1.2 m from wheel|0.25 m|+3 deg|28|Front wheel, then bus side|Pan with bus, settle|Bus 5 m/s|Rack wheel to stop sign|FG puddle / BG kiosk|Backlit spray|Time starts moving|Cut on splash|05_street
1C|7.5|10|C|Museum door|Street lamp switches off; a key turns in a brown door|Opposite pavement|1.5 m|level|50|Door and plaque|Push in|0.25 m/s|f/2.8 on the key|FG branch / BG dark hall|Lamp out, daylight takes over|Whose door is it?|Cut on key click|05_street
2A|10|14|C|The man (BENCHMARK)|He crosses the road, briefcase in hand, the town moves around him and he does not hurry|Road centre, 9 m behind|1.45 m|+4 deg|35|Him, seen from behind|Push in|0.2 m/s|f/5.6 on him|FG leaves, kerb / BG bus, Palace|Side-back sun, haze|Separate one person from the crowd|Cut on footstep|05_street
2B|14|18|A/C|Clippings|Scissors, glue, a clipping laid down; layout blocks only, no readable fake article|Desk edge|1.05 m|-35 deg|100|Hands and paper|Slider left to right|0.08 m/s|f/2.8, paper edge|FG lamp base / BG green cloth|Desk lamp key, blue window fill|The habit that defines him|Lift with the paper|04_museum
2C|18|23|A/C|One room (LOOK-DEV 2)|He looks over the exhibits; face finally visible|In front of desk|1.70 m|-9 deg|37|Him|Very slow push|0.12 m/s|f/2.8 on eyes|FG lamp / BG samovars, core trays|Warm lamp against cool window|Warmth before doubt|Lamp glow blooms to 3A|04_museum
3A|23|27|B|Another century (claimed)|Two children as silhouettes in front of pale moving light; no invented hardware on show|Behind them|1.1 m|+6 deg|35|Two silhouettes|Track in|0.4 m/s|f/2.8|FG glass reflections / BG soft towers|Overexposed cyan-white|Innocence|Light wipes frame|03_story
3B|27|31|B|The machine (claimed)|Tight space, their hands find each other|Inside|0.9 m|level|50|Joined hands|Handheld drift|slow|f/2|FG dark frame / BG light bands|Travelling light bars|Trust|Cut on shudder|03_story
3C|31|35.5|B|Separation|Light tears between them, hands part, one glow recedes. Her fate is left open|Side|1.0 m|level|65|Gap between hands|Lock-off, then slow pull|0.3 m/s|Rack her to him|FG particles / BG white|White fades to winter grey|The emotional wound|White to snow|03_story
3D|35.5|40|B|Alone|A boy in clothes that are slightly wrong on an empty winter field road; village smoke far away|Far|2.2 m|-3 deg|24|Tiny boy|Slow pull back|0.3 m/s|Deep|FG dry grass / BG village|Overcast blue dusk|Scale of being lost|Dissolve through snow|03_story
4A|40|44|B|Books, 1930s|Reading room: card drawers, green lamps, young man shelving books|Between shelves|1.5 m|level|40|Young man|Track past shelves|0.4 m/s|f/2.8|FG spines / BG reading tables|Tall window shafts|Learning a borrowed world|Whip of a page|04_past
4B|44|47.5|A|War, 1941-45|Greatcoat, kitbag, blacked-out station lamp; no combat, no invented heroics|Bench height|0.8 m|+4 deg|50|Coat and hands|Lock-off|none|f/2|FG steam / BG carriage|Single shaded lamp|Weight without spectacle|Steam wipe|04_past
4C|47.5|52|A|Oil town, 1950s|Two-storey houses going up on Matrosova Street, a drilling derrick beyond|Street corner|1.6 m|+5 deg|28|The new street|Crane up|0.5 m/s|f/8|FG brick stack / BG derrick|Clear spring sun|Hope being built|Match: scaffold to shelf|04_past
4D|52|56.5|A|29 December 1972|One room, a small showcase: oil samples, rock core|Doorway|1.5 m|level|35|Showcase|Push in|0.25 m/s|f/2.8|FG door jamb / BG visitors' coats|Window snow light|Documented beginning of the museum|Match: core to shelf|04_museum
4E|56.5|62|A|The collector, 1979|Same hands, older; folders grow in a time-lapse of light|Desk|1.2 m|-25 deg|65|Hands, folders|Lock-off time-lapse|light only|f/4|FG paper / BG window|Seasons pass on the wall|Decades in one gesture|Window light to bus window|04_museum
5A|62|65.5|C|Inside the PAZ|Passengers, tickets, streets sliding by|Aisle|1.4 m|level|28|Faces in window light|Bus sway|bus 6 m/s|f/2.8|FG handrail / BG town|Moving sun patches|Ordinary life|Door hiss cut|05_bus
5B|65.5|69|C|Kiosk|Coins, a folded paper, no readable invented headline|Kiosk side|1.5 m|level|65|Exchange of hands|Small arc|0.3 m/s|f/2.8|FG glass / BG street|Bounced warm light|Texture of the year|Follow a schoolbag|05_street
5C|69|73.5|C|The street (SHOWCASE)|Long lateral move: school pupils, bus stop, VAZ, IZh pickup, block with shops; the JUST KNOW IT signboard hangs over the shops|Pavement|1.6 m|level|28|The whole street|Dolly sideways|1.2 m/s|f/5.6|FG trees, fence / BG shops|Mid-morning sun and dapple|"The Soviet Union must feel real"|Passing bus wipe|05_street
5D|73.5|76.5|C|Grocer's|A calm queue under the shop sign, string bags|Doorway|1.5 m|level|50|Queue|Lock-off|none|Rack along queue|FG door / BG counter|Fluorescent against day|Patience|Bell cut|05_street
5E|76.5|80|B|A meeting (claimed, Moscow)|Two men seen from far on a big-city pavement; faces not shown|Across street|1.7 m|-2 deg|85|Two silhouettes|Slow push|0.2 m/s|f/2.8|FG passers-by / BG stone facade|Flat cloud light|Where the claim enters the record|Hat brim to paper edge|05_moscow
6A|80|84|B|The time ribbon (claimed)|Edge of rolled paper; ink strokes only|Table|0.9 m|-15 deg|100|Paper edge|Macro slide|0.03 m/s|f/2.8|FG fibre / BG dark|Raking lamp|Reverence|Unroll|06_ribbon
6B|84|88|B|Unrolling|Generic era tones (stone, bronze, steam), deliberately abstract|Above|1.6 m|-60 deg|40|Ribbon|Track along|0.5 m/s|f/5.6|FG weights / BG floor|Lamp pool travels|Scale of time|Continue|06_ribbon
6C|88|91|B|Where it goes blank|The strip continues past 1985 with nothing drawn|Low|0.85 m|-5 deg|50|Blank paper|Slow stop|decelerate|f/2|FG blank / BG glow|Light falls off|We refuse to invent the future|Lamp flicker|06_ribbon
6D|91|94|B|What is left|Pale rectangles on a wall where pictures once hung|Room|1.5 m|level|35|Empty wall|Lock-off|none|f/5.6|FG chair / BG wall|Dusk window|Loss of evidence|Sound drops out|04_museum
7A|94|99|C|Empty room|The desk, lamp still on, chair empty|As 2C|1.70 m|-9 deg|37|Absence|Slow pull back|0.12 m/s|f/2.8 on lamp|FG lamp / BG shelves|Lamp only|Mirror of 2C|Lamp to street lamp|04_museum
7B|99|104|C|Empty street|Same framing as 2A at blue dusk; first snow or last leaves, nobody|As 2A|1.45 m|+4 deg|35|The road|Pull back|0.2 m/s|f/5.6|FG leaves / BG lit Palace|Street lamps, blue hour|The question stays|Hold|05_street
7C|104|107|C|He passes|Far away a hat and a briefcase cross under a lamp, then the lamp goes out|As 7B|1.45 m|+4 deg|85|Tiny figure|Lock-off|none|f/4|FG dark / BG lamp|One lamp|No answer|Lamp out = cut to black|05_street
H0|0|4|B|The hook|A man in a hat walks out of a tear of light (picture of the claim)|See moves.py|-|-|-|The hook|Slow glide, see moves.py|-|-|-|-|-|Dissolve|shots_d
2D|0|4|C|Pupils|Two pupils cross on the way to school|See moves.py|-|-|-|Pupils|Slow glide, see moves.py|-|-|-|-|-|Dissolve|shots_b
Y1|0|4|C|Calendar back to 1985|Pages fly back from 2026 to 1985; year only, no day or month claimed|See moves.py|-|-|-|Calendar back to 1985|Slow glide, see moves.py|-|-|-|-|-|Dissolve|shots_d
Y2|0|4|C|Calendar to 1979|Pages turn 1941 to 1979; year only, no day or month claimed|See moves.py|-|-|-|Calendar to 1979|Slow glide, see moves.py|-|-|-|-|-|Dissolve|shots_d
Y3|0|4|C|Calendar to 1985|Pages turn 1979 to 1985; year only, no day or month claimed|See moves.py|-|-|-|Calendar to 1985|Slow glide, see moves.py|-|-|-|-|-|Dissolve|shots_d
Y4|0|4|C|Calendar to 1991|Pages turn 1985 to 1991; year only, no day or month claimed|See moves.py|-|-|-|Calendar to 1991|Slow glide, see moves.py|-|-|-|-|-|Dissolve|shots_d
END|107|110|-|Black|Black screen, the last sound fades|-|-|-|-|None|None|-|-|-|-|Let the question ring|End|remotion
'''.strip().split('\n')]
R = {r[0]: dict(zip(K, r)) for r in S}
# The edit, timed to the user's recording (audio/vo/vo_fit.wav): film in, film out, shot, part of the authored shot that is shown (None = shot is made to this length)
EDIT = '''
0     4.45  H0 -    -
4.45  5.75  1B 0    1.6
5.75  9.95  5C 0    4.5
9.95  12.35 Y1 -    -
12.35 14.5  1A .8   4.1
14.5  17.85 2C 0    5
17.85 19.45 1C 0    2.5
19.45 22.1  4D .2   4.5
22.1  25.45 2B 0    4
25.45 27.7  2A .2   3.2
27.7  30.45 3A .2   4
30.45 33.4  3B 0    4
33.4  36.5  3C 0    4.5
36.5  40.15 3D 0    4.5
40.15 42.8  4A 0    3.6
42.8  43.75 4B 1.0  2.6
43.75 45.25 4C 1.2  3.6
45.25 47.4  4E 1.2  4.6
47.4  49.0  Y2 -    -
49.0  51.1  5B .3   3.5
51.1  52.65 Y3 -    -
52.65 53.7  5A 0    1.6
53.7  54.95 2D -    -
54.95 56.15 5D .4   2.3
56.15 60.9  5E -    -
60.9  63.55 6A 0    4
63.55 65.5  6B 1.6  2.4
65.5  67.25 6C 0    3
67.25 69.65 6D 0    3
69.65 71.75 Y4 -    -
71.75 73.6  7A 0    3.6
73.6  75.1  7B 1.2  4.2
75.1  78.5  7C 0    3
78.5  80    END -   -
'''.split('\n')[1:-1]
Q = []
for e in EDIT:
    a, b, k, p, q = e.split(); r = dict(R[k]); D0 = float(r['t1']) - float(r['t0']); a, b = float(a), float(b); r['t0'], r['t1'] = a, b; r['D'] = round(b - a, 3) if p == '-' else D0; r['win'] = [0, r['D']] if p == '-' else [float(p), float(q)]; Q.append(r)
R = Q
LONG = {'H0', '2A', '3C', '3D', '6D', 'Y4', '7A'}                          # chapter changes melt more slowly
for r, n in zip(R, R[1:]): r['x'] = 0 if n['id'] == 'END' else round(min(18 if r['id'] in LONG else 12, .36 * 24 * (n['t1'] - n['t0'])))      # dissolve into the next shot, in frames
R[-1]['x'] = 0
for a, b in zip(R, R[1:]): assert a['t1'] == b['t0'], (a['id'], b['id'])
json.dump(R, open(D + 'shots.json', 'w'), ensure_ascii=False, indent=1); json.dump([{k: r[k] for k in ('id', 't0', 't1', 'cls', 'title', 'src', 'x')} for r in R], open(D + '../remotion/src/shots.json', 'w'), indent=1)
hd = '_Generated from `docs/build_plan.py`; edit there, not here._\n\nEvidence class: **A** documented locally, **B** attributed claim, **C** cinematic reconstruction.\n'
o = ['# 06 Scene breakdown\n', hd, f'{len(R)} shots, {R[-1]["t1"]:.0f} s, 24 fps, 1080x1920. Timed to the final narration recording. Calendars appear where the narration says a year.\n\n| Shot | Time | Class | Action | Purpose |\n|---|---|---|---|---|']
for r in R: o.append(f'| {r["id"]} {r["title"]} | {r["t0"]:g}-{r["t1"]:g} | {r["cls"]} | {r["action"]} | {r["purpose"]} |')
open(D + '06_scene_breakdown.md', 'w').write('\n'.join(o) + '\n')
o = ['# 08 Camera plan\n', hd, 'Lens package: 24-28 environment, 35-50 people, 65-85 isolation, 100 macro. Focal lengths are for a 36 mm tall vertical gate, as used in the Blender camera. **The film uses the slow glides in `blender/lib/moves.py`: one unbroken constant-speed move per shot, no whip pans, no tilt, and a dissolve into every next shot. Where the older per-shot plan below differs, moves.py wins.**\n']
for r in R[:-1]: o.append(f'\n### {r["id"]} {r["title"]} ({r["t1"]-r["t0"]:g} s)\n- **Camera:** {r["pos"]}; height {r["h"]}; angle {r["angle"]}; {r["lens"]} mm\n- **Subject / move:** {r["subj"]}; {r["move"]} ({r["speed"]})\n- **Focus:** {r["focus"]}\n- **Depth:** {r["fgbg"]}\n- **Light:** {r["light"]}\n- **Out:** {r["trans"]}')
open(D + '08_camera_plan.md', 'w').write('\n'.join(o) + '\n')
