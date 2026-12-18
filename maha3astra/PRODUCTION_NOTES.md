# MAHA3ASTRA — Production notes

Final deliverable: `output/MAHA3ASTRA_final.mp4`, H.264 High, 1920 × 1080 (16:9), 30 fps, 4017 frames (133.9 s), with the **original audio stream-copied** (AAC 44.1 kHz stereo, not re-encoded, same timing).

## 1. Pipeline

| Phase | What was done | Where |
|---|---|---|
| Reference analysis | Shot detection (44 shots, frame-exact cuts), timeline, story, characters, vehicles, camera, light, signage inventory | `REFERENCE_ANALYSIS.md`, `reference/` |
| Audio | `ffmpeg -c:a copy` extraction → `reference/original_audio.m4a`; per-frame loudness envelope used only to drive mouth movement | `tools/envelope.py`, `production/env.json` |
| Typography | Every sign, plate and wordmark is **rendered type** (Pillow + HarfBuzz/Raqm shaping, Mukta font), not AI texture | `tools/make_textures.py`, `assets/tex/`, `assets/fonts/` |
| Assets | Procedural Blender library: characters (joint rigs), trucks (4 cab models × body types, 12 liveries), Maharashtra Police SUV, yard, highway, cremation ghat, landscape | `blender/lib/*.py` |
| Scene production | One function per reference shot, absolute frame numbers so lip movement and timing match the narration | `blender/shots.py` |
| Rendering | Blender 5.0 EEVEE, 3 samples, AgX "Punchy", bloom + distance haze in the compositor, resumable PNG sequences | `blender/render_shot.py`, `tools/render_queue.sh` |
| Assembly | Frame check per shot, one sequence, H.264 CRF 16, original audio muxed with `-c:a copy` | `tools/assemble.sh` |
| QC | Side-by-side contact sheets of every shot against the reference at the same timecode; black-frame / frame-count / duration checks | `output/qc/` |

Re-render one shot: `cd blender && ../../../venv… python render_shot.py S14` (finished frames are skipped).
Preview stills: `python render_shot.py S14 --frames ends --pct 50 --samples 1 --out /tmp/x`.

## 2. Creative decisions

**Brand.** Every brand in the reference is replaced by **MAHA3ASTRA** (the "3" in saffron): yard board, gate arch, truck sun-visors, container liveries, tailboards ("हॉर्न वाजवा"), office board. The yard sign "नीरज ट्रक पार्किंग" became "MAHA3ASTRA / सुरक्षित ट्रक पार्किंग / २४ × ७ • सीसीटीव्ही • चौकीदार".

**Characters** (one fixed design each, see `blender/lib/cast.py`): Neeraj (mustard shirt, wavy hair, thin moustache), Driver Bhau (sky-blue shirt, red gamchha, walrus moustache), Inspector Rathod (khaki, spectacles, peaked cap, nameplate RATHOD), two constables, village elder (white kurta + Gandhi topi), two villagers (one in a saffron pheta), watchman (grey jacket, muffler, lathi), cook, driver 2, four hamals, thief, and the dhaba regular who smokes.

**Maharashtra Police.** Khaki uniforms, peaked/patrol caps, white SUVs with a blue band, "महाराष्ट्र पोलीस" in Devanagari on the doors and shoulder titles, "पोलीस" on the light bar. No official seals, emblems or insignia were drawn (the cap badge is a plain brass disc).

**Plates.** Yellow commercial plates in Maharashtra format with a fictitious district/series (`MH 00 XX nnnn`), so no real registration is shown.

**Marathi signage** (all Devanagari, rendered type):

| Board | Text | Meaning |
|---|---|---|
| Yard board / gate arch | सुरक्षित ट्रक पार्किंग | Safe truck parking |
| Ghat gate | स्मशानभूमी | Cremation ground |
| Ghat | लाकूड साठा / शांतता राखा | Wood store / Keep silence |
| Highway | अवजड वाहनांना प्रवेश बंद — रात्री ११ वाजेपर्यंत | No entry for heavy vehicles till 11 pm |
| Highway | नागपूर ↑ / राष्ट्रीय महामार्ग | Nagpur / National Highway |
| Office | वाहतूक कार्यालय | Transport office |
| Raju's dhaba | राजूचा ढाबा — चहा • भाकरी • नाश्ता • थंड पेय | Raju's dhaba — tea, bhakri, snacks, cold drinks |
| Highway dhaba | हॉटेल घाटमाथा — शुद्ध शाकाहारी • चहा • जेवण • ट्रक पार्किंग | Hotel Ghatmatha — pure veg, tea, meals, truck parking |
| Truck tailboards | हॉर्न वाजवा | Sound horn |
| Packets | चिप्स (मसाला / खारट / टोमॅटो), चॉकलेट | Generic unbranded snacks |

**Enhancements requested during production** (all environmental: storyline, shot order, actions and timing unchanged):

* *Cremation ghat* (S01, S09, S23–S25, S29–S30, S38, S44): working Maharashtrian smashanbhumi with RCC antyavidhi shed, stone otas, a respectfully shrouded pyre with calm flames, embers and soft smoke, wood store, Mahadev shrine, tulsi vrindavan, mourners arriving, standing with folded hands, talking softly and leaving, workers tending the pyre and carrying wood. No body parts, no horror cues.
* *Raju's dhaba* (S31, S40 and every wide shot): "राजूचा ढाबा" boards outside and behind the counter, hanging strips of chips packets, a chocolate rack, toffee jars, a marigold toran, and a regular smoking by the post (drags, glowing tip, exhaled smoke and a thin wisp from the cigarette).
* *Decorated yard:* saffron pennant bunting along the whole compound, bhagwa flags on alternate pillars, saffron/navy painted wall bands, a lit gate arch with marigold torans, coloured festival bulbs, bhagwa flags, potted plants and a rangoli at the gate.
* *Landscapes of Maharashtra*, chosen per camera direction so each shot shows something different:
  * North of the yard (aerials, S01, S41, S44, Rathod's reverse shots): sugarcane country, a red Mangalore-tile village with lit windows, temple, banyan par, tractor and bullock cart, then a dam with a lit crest and its reservoir, then the stepped Deccan-trap mesas of the Sahyadri with a wind farm on the crest (blinking synchronised red aviation lights, slowly turning rotors) and a hill fort inspired by Raigad/Sinhagad (bastions, merlons, Maha Darwaja, bhagwa).
  * Highway stretch (S19–S22): a Western Ghats escarpment close to the road with a monsoon waterfall over a basalt cliff, a stream under a small bridge, a second dhaba (हॉटेल घाटमाथा) with charpais and parked trucks, and the wind farm above.
  * West: Vidarbha-style orange orchards. South (S02, S10): two villages beyond the cotton/soy fields.
  * Dawn shots (S03, S32): monsoon cloud banks, valley mist, warm low sun; a tractor hauling cane and a bullock cart on the farm roads.
  * Atmospheric depth from a distance haze (mist pass) in the compositor: blue moonlit air at night, warm air at dawn.

## 3. Limitations and the closest faithful solutions

* **Captions and floating text removed.** The reference's top label cards, burned-in subtitles and the closing "काल्पनिक कहानी" disclaimer are floating text, so they are removed and not replaced, as the brief asks. If the disclaimer is legally needed, it should be added back as a deliberate decision.
* **16:9 instead of 9:16.** At the user's request. Camera positions, angles, subject placement and moves follow the reference; the wider frame shows more environment. Aerials are tilted up slightly so the new skyline (ghats, turbines, fort) sits in the top band.
* **Remotion not used.** With all overlays removed there was nothing to composite in Remotion. Rendering is Blender, assembly is FFmpeg.
* **Smoke and fire** are animated soft-edged cards (pyre, cigarette, waterfall spray), not a fluid simulation. Volumetric smoke rendered black with the CPU-only GPU emulation in this environment, and the cards keep the flames calm and dignified as the brief asks.
* **Night clouds** are omitted; night depth comes from the haze. Large translucent cloud banks quadrupled render time on this CPU renderer, so clouds and mist appear in the dawn shots only.
* **Characters are procedural** (primitive-based rigs with audio-driven mouths, blinks, gestures and walk cycles), in keeping with the reference's low-poly cartoon look. Lip movement follows loudness, not phonemes.
* **The hill fort, dam, villages and wind farm are inspired composites**, not replicas of real sites, and carry no real names.
* **Rendering** is CPU-only (llvmpipe), so EEVEE runs at 3 samples. Shadows on fine details (railings, bunting) can show slight noise.

## 4. QC record

Final file: `output/MAHA3ASTRA_final.mp4` (73 MB), assembled 2026-12-18 with `tools/assemble.sh`.

| Check | Result |
|---|---|
| Video | H.264 High, 1920×1080, 30 fps, **4,017 frames, 133.900 s**, the same frame count as the reference |
| Audio | AAC, **stream-copied** from the reference, 133.908 s. The MD5 of the audio stream is identical in the original and the final (`d614a230…a350`), so the sound is bit-for-bit unchanged |
| Missing frames | 0. Every shot is verified frame by frame before encoding |
| Black frames | 0 (`blackdetect`, d=0.03 s, pixel threshold 0.08) |
| Captions, subtitles, floating text | None. Checked on every contact sheet |
| Watermarks | None |
| Cuts | All 44 cuts land on the reference's cut frames (table in `REFERENCE_ANALYSIS.md`) |
| Shot-by-shot match | `output/qc/S01.jpg` … `S44.jpg`: the reference frame next to the render at the start, middle and end of every shot. Composition, character placement, action and timing were compared for all 44 shots |

Fixes made during QC:
* **S05:** the crossing truck passed right past the lens and filled the frame with a blank panel for about half a second. It now enters close on the left, swings behind the boy and heads into the yard, as in the reference, and the shot was re-rendered.
* **Earlier preview rounds** (before the final render): camera positions for S04, S05, S07, S13 and S32; Neeraj's mark in S02; fill lights for S21, S23 and S24; the tarp direction in S13; Rathod's glasses changed from black boxes to thin rims; aerial targets moved so the skyline shows; the arch's Marathi line re-laid out after it was cut off; the waterfall rebuilt as a basalt cliff with water strands.

Known small differences:
* `freezedetect` flags four stretches of 1.7–2.4 s with very little motion: S05 start, S16, S24 and S28. In these shots the camera is locked and the characters make small gestures. The reference shots have the same static framing; they only *look* busier because of the animated caption cards that were removed.
* The reference's last shot carries a small "काल्पनिक कहानी" (fictional story) disclaimer line under its subtitles. It was removed with the other floating text, so the final shot ends clean on the aerial of the yard.
* The QC sheet's reference thumbnail for S44 at frame 4013 is blank because the 1 fps reference stills stop before the last frame. Checked directly: the reference holds the aerial to the end, as ours does.
* S23 (the barren 3-acre plot) is framed slightly tighter than the reference; the 16:9 frame shows the same plot and roadside.
