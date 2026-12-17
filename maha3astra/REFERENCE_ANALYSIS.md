# MAHA3ASTRA — Reference analysis (Phase 1)

Reference: `reference/reference.mp4` (user upload, "Sonalal_Kumar…mp4")

| Property | Value |
|---|---|
| Duration | video 133.80 s (4014 frames), audio 133.908 s |
| Resolution | 720 × 1280 (9:16) |
| Frame rate | 30 fps |
| Audio | AAC-LC, 44.1 kHz stereo, ~43 kb/s, Hindi single-narrator storytelling + soft BGM |
| Style | Stylised low-poly 3D cartoon (smooth-shaded primitives, big sphere heads, dot eyes, simple moustaches), mostly night, warm sodium lamps + cool moonlight |
| On-screen text in reference | Top "label card" on every shot (small tag + big Hindi line), burned-in Hindi subtitles at mid/bottom, tiny "काल्पनिक कहानी" disclaimer in last shot. **All removed in our version.** |

**Delivery format change (user, 2026-12-17):** the user asked for **16:9 (1920 × 1080)** in place of 9:16. Every shot keeps the reference's camera position, angle, subject placement and movement. The extra width only reveals more of the same environment.

Original audio is extracted losslessly to `reference/original_audio.m4a` (stream copy) and is muxed unchanged into the final file.

## Story (from narration / subtitles)

Outside a town, next to a lonely crematorium, a truck yard owned by a young man, **Neeraj**, fills with ~10 big trucks every night at 2 am. They are gone by 5 am. The neighbourhood gossips that smuggled goods come in. Neeraj takes cash from drivers. Police suspect illicit liquor or stolen diesel. One night **Inspector Rathod** raids with 3 jeeps, surrounds the yard and has the tarpaulins pulled off: every truck is empty. Neeraj explains: heavy vehicles may not enter the city until 11 pm, so hundreds of trucks wait on the lonely highway, where diesel theft and tyre-slashing cost drivers up to ₹50,000. He took the 3-acre "unlucky" barren plot by the crematorium and added 2 bright lights, 4 CCTV cameras and a guard. Safe parking at ₹400 a night. It started with 10 trucks and now has 50. He also sells chai-roti for ₹100 and earns commission arranging return loads from the 5 am mandis. Rathod asks how much: 50 × ₹400 = ₹20,000 a day, ₹6 lakh a month, plus extra. Rathod closes his diary: "We came to catch smugglers, and in the dark you built a ₹6-lakh-a-month business on this cursed land."

## Shot-by-shot breakdown

Cut times come from ffmpeg scene detection (threshold 0.2, checked visually). "N" = Neeraj, "R" = Inspector Rathod. The narration column paraphrases the reference subtitles (for timing only; none of it appears on screen).

| # | Start–End (s) | Content / action | Characters | Vehicles | Camera | Light | Narration (subtitle) |
|---|---|---|---|---|---|---|---|
| S01 | 0.00–3.90 | Highway at the edge of town. A crematorium wall + sign on the left. A stream of trucks drives along the road toward the yard; the camera tracks with them and reveals the walled sandy yard and the parking signboard | – | 5 trucks (white container, blue flatbed, green body, yellow box, maroon body) | Elevated side-tracking shot moving right, foreground bush | Night, moon, street lamps | शहर के बाहर श्मशान वाली सुनसान सड़क पर हर रात ठीक दो बजे… |
| S02 | 3.90–6.20 | Yard gate from inside. N stands by the gate waving. An orange-cab box truck turns in through the gate and drives toward the camera, a blue truck follows | N | orange-cab box truck, blue truck | Low, static, wide | Night, gate lamps | …दस बड़े-बड़े ट्रक आकर रुकते |
| S03 | 6.20–8.23 | Dawn. High angle on the yard: trucks pull out of the gate one by one onto the highway | – | 6–8 trucks | High three-quarter, slow drift | Blue dawn | और सुबह पाँच बजे गायब हो जाते। |
| S04 | 8.23–13.10 | Roadside in front of the yard sign: 3 local men gossip (one points, one whispers, one listens) | 3 villagers | parked trucks behind fence | Eye level, static | Night | धीरे-धीरे पूरे मोहल्ले में अफवाह फैल गई कि वहाँ कोई तस्करी का बड़ा माल उतरता है। |
| S05 | 13.10–16.80 | Inside yard: N waves trucks into line. A row of parked trucks behind him. At ~16.0 a container truck drives across the foreground | N | row of 5 trucks, 1 container truck | Low wide, static | Night, moon | पिछले दो महीने से लोग देख रहे थे कि नीरज नाम का एक लड़का हर रात उन ट्रकों… |
| S06 | 16.80–20.37 | Two-shot: a driver hands cash notes to N | N, Driver | trucks behind | Medium over-shoulder | Night | …को अंदर खड़ा करवाता और ड्राइवरों से नकद पैसे लेता। |
| S07 | 20.37–23.00 | Outside the fence: 2 constables + R watch the yard through the railings | R, 2 constables | trucks behind fence | Medium wide | Night | पुलिस को पक्का शक हो गया कि अंदर या तो अवैध शराब… |
| S08 | 23.00–25.67 | R close-up, finger on chin, suspicious | R | – | Medium close-up | Night | …का गोदाम है या चोरी का डीज़ल बिकता है। |
| S09 | 25.67–28.40 | High aerial: yard full of trucks. 3 police jeeps race along the highway toward the gate | – | 3 police SUVs, ~50 parked trucks | High aerial, slow push | Night | एक रात तीन जीप लेकर इंस्पेक्टर राठौड़ ने उस अहाते को चारों… |
| S10 | 28.40–31.30 | Police SUV stops with beacon flashing. R and constables walk out with torches, fanning out | R, 2 constables | 1 police SUV | Low, static | Night, red/blue flash, torches | …तरफ से घेर लिया और टॉर्च मारकर चिल्लाए, |
| S11 | 31.30–34.10 | R medium shot shining his torch at the camera, angry | R, constable | trucks | Medium, slight push | Night | इन ट्रकों के अंदर क्या छुपा रखा है? |
| S12 | 34.10–35.60 | N close-up in front of a truck, relaxed and smiling | N | truck | Medium close-up | Night | नीरज ने बिना डरे हँसते हुए |
| S13 | 35.60–38.17 | Behind an open-body truck: N pulls the tarpaulin off while a constable watches | N, constable | open-body truck with tarp | Wide from behind the truck | Night | एक ट्रक का तिरपाल हटवा दिया। |
| S14 | 38.17–40.30 | R close-up, eyes widen in shock, mouth opens | R | – | Close-up | Night, flashing lights behind | इंस्पेक्टर की आँखें फटी की फटी… |
| S15 | 40.30–42.00 | Looking into the empty truck bed; torch beams sweep it; 2 constables' heads in the foreground | 2 constables | open truck | Over-shoulder, high | Torch beams | रह गईं। अंदर एक तिनका भी नहीं था, |
| S16 | 42.00–43.90 | Constables check other trucks: all empty | 2 constables | 2–3 open trucks | Three-quarter wide | Night | सारे ट्रक बिल्कुल खाली थे। |
| S17 | 43.90–47.40 | R medium, torch in hand, asks in surprise | R | – | Medium | Night | इंस्पेक्टर ने चौंककर पूछा, खाली ट्रक के पैसे कौन देता है? |
| S18 | 47.40–51.30 | N medium in front of a truck, starts to explain with open hands | N | truck | Medium, slow push | Night | तब नीरज ने असली खेल खोला। उसने कहा, साहब, |
| S19 | 51.30–54.73 | Red roadside board "heavy vehicles no entry till 11 pm" on a pole. Parked trucks behind | – | parked trucks | Low, slow push-in on board | Night | शहर में रात ग्यारह बजे से पहले भारी ट्रकों की नो-एंट्री लग जाती है। |
| S20 | 54.73–58.70 | Long line of trucks parked along the empty highway shoulder | – | ~12 trucks | High oblique, tracks along the line | Night | इस वजह से बाहर से आने वाले सैकड़ों ट्रक सुनसान हाईवे पर खड़े रहते हैं, |
| S21 | 58.70–62.00 | A thief crouches under a parked truck draining diesel into a yellow can | thief | 1 truck | Low side, static | Dark | जहाँ हर हफ्ते डीजल चोरी और टायर काटने की वजह से ड्राइवरों… |
| S22 | 62.00–65.20 | Worried driver in front of his truck, hand to chin | Driver | truck | Medium wide | Night | …को करीब पचास हज़ार रुपये तक का नुकसान हो जाता है। |
| S23 | 65.20–68.53 | Aerial on a barren 3-acre plot with tyre marks, next to the crematorium | – | – | High aerial, slow drift | Night | उधर श्मशान के बगल में मेरे पास तीन एकड़ बंजर ज़मीन थी, |
| S24 | 68.53–70.30 | Lonely dark tree at the plot edge | – | – | Medium, static | Night | जिसे लोग मनहूस समझते थे। |
| S25 | 70.30–72.40 | The plot with two small sheds. Two bright floodlights switch on | – | – | High oblique | Night → lights on | मैंने वहाँ सिर्फ दो तेज़ लाइटें, |
| S26 | 72.40–73.50 | CCTV camera on a pole, red LED blinking | – | – | Low close-up, push | Night | चार कैमरे लगवाए और एक पक्का |
| S27 | 73.50–75.20 | Old watchman with a stick stands guard | Watchman | – | Medium wide | Night | चौकीदार रख लिया। |
| S28 | 75.20–78.73 | Small office: N at a desk with a register, CCTV monitors on the wall | N | – | Medium, static | Interior | फिर चार सौ रुपये प्रति रात के हिसाब से सुरक्षित पार्किंग शुरू कर दी। |
| S29 | 78.73–80.90 | Aerial on the yard: only ~10 trucks | – | 10 trucks | High aerial | Night | शुरुआत में रोज़ सिर्फ दस ट्रक आते थे, |
| S30 | 80.90–86.10 | Same aerial, time-lapse: 10 → 18 → 37 → 50 trucks | – | up to 50 trucks | High aerial, very slow push | Night | लेकिन धीरे-धीरे ड्राइवरों में बात फैल गई और अब रोज़ करीब पचास ट्रक यहाँ खड़े होते हैं। |
| S31 | 86.10–91.20 | Chai-roti stall: cook behind the counter (stove, kettle, drums), a driver on a bench eating | Cook, Driver 2 | trucks behind | Medium wide | Night, stall lamp | ऊपर से रात को जागने वाले ड्राइवरों के लिए सौ रुपये में गरमा-गरम चाय-रोटी का इंतज़ाम कर दिया। |
| S32 | 91.20–95.07 | Early morning: labourers load sacks/boxes onto trucks for the return trip | 4 labourers | 2 open trucks | Low wide | Blue dawn | इतना ही नहीं, सुबह पाँच बजे शहर की मंडियों से लौटने वाले ट्रकों को रिटर्न माल दिलवाने का काम भी शुरू… |
| S33 | 95.07–99.70 | Driver and N shake hands (commission) | N, Driver | trucks | Medium two-shot | Night | जिससे अलग से छोटा-सा कमीशन मिलने लगा। |
| S34 | 99.70–104.93 | R medium, surprised, asks | R | trucks | Medium | Night | इंस्पेक्टर राठौड़ ने हैरानी से पूछा, तो इतने सारे ट्रकों से कितनी कमाई हो जाती है? |
| S35 | 104.93–107.00 | N medium, smiles and answers | N | truck | Medium | Night | नीरज मुस्कुराकर बोला, साहब, |
| S36 | 107.00–109.00 | N gestures "one truck" | N | truck | Medium | Night | एक ट्रक से चार सौ रुपये मिलते हैं। |
| S37 | 109.00–110.50 | N counts on his hands | N | truck | Medium | Night | अब रोज़ पचास ट्रक आते हैं, |
| S38 | 110.50–112.40 | Aerial: full yard, 50 trucks | – | 50 trucks | High aerial | Night | यानी रोज़ के बीस हज़ार रुपये |
| S39 | 112.40–115.60 | N close, counting, smiles | N | truck | Medium close-up | Night | और महीने के छह लाख रुपये सिर्फ पार्किंग से आते हैं। |
| S40 | 115.60–119.20 | Chai stall again: driver eats, cook works, trucks behind | Cook, Driver 2 | trucks | Medium wide | Night | इसके अलावा चाय-रोटी और मंडियों से माल दिलवाने का कमीशन अलग है। |
| S41 | 119.20–124.50 | In the yard: N stands. The watchman walks past with a torch along the truck row | N, Watchman | truck row | Wide, static | Night | चौकीदार की तनख्वाह, बिजली और बाकी खर्च निकालने के बाद भी अच्छी-खासी कमाई बच जाती है। |
| S42 | 124.50–127.23 | R closes his red diary | R | – | Medium | Night | इंस्पेक्टर राठौड़ ने अपनी डायरी बंद की और बोले, |
| S43 | 127.23–130.60 | R close-up, speaks | R | trucks | Medium close-up | Night | हम तस्कर पकड़ने आए थे, और तुमने तो अंधेरे में ही इस मनहूस ज़मीन से छह लाख |
| S44 | 130.60–133.90 | R and N stand in the yard among trucks. The camera cranes up and back past a CCTV camera to an aerial of the yard | R, N, constables | yard trucks | Crane up / pull back | Night | रुपये महीने का कारोबार खड़ा कर दिया। |

## Signage in the reference → MAHA3ASTRA / Marathi replacements

| Reference sign (Hindi) | Where | Our sign |
|---|---|---|
| श्मशान घाट | S01 crematorium wall | **स्मशानभूमी** |
| नीरज ट्रक पार्किंग / सुरक्षित • 24×7 | S01, S03, S04, S29–S30, S38 | **MAHA3ASTRA** wordmark + **सुरक्षित ट्रक पार्किंग • २४ × ७** |
| भारी वाहन नो एंट्री / रात 11 बजे तक | S19 roadside board | **अवजड वाहनांना प्रवेश बंद** / **रात्री ११ वाजेपर्यंत** |
| (none: police) | S09, S10 police SUVs | **महाराष्ट्र पोलीस** on the vehicles, **पोलीस** on the lightbar |
| (tea stall banner) | S31, S40 | **चहा • भाकरी** "MAHA3ASTRA खानावळ" |
| (office) | S28 | **वाहतूक कार्यालय** |
| highway context | S01, S20 | **नागपूर ↑ / महामार्ग** green direction board (generic, NH-style, no real number) |

## Characters (roles kept, designs new)

| Role | Reference look | Shots |
|---|---|---|
| Neeraj, yard owner | teal shirt, navy trousers, black hair, clean-shaven | S02, S05, S06, S12, S13, S18, S28, S33, S35–S37, S39, S41, S44 |
| Truck driver 1 (cash, commission, worried) | red jacket, white scarf, moustache | S06, S22, S33 |
| Inspector Rathod | khaki uniform, peaked cap, moustache, torch, red diary | S07–S08, S10–S11, S14, S17, S34, S42–S44 |
| Constables ×2–3 | khaki, caps | S07, S10, S13, S15–S16, S44 |
| Villagers ×3 | purple shirt / white kurta + green scarf elder / blue shirt | S04 |
| Watchman | old man, sweater, muffler, stick | S27, S41 |
| Tea-stall cook | white vest, orange cap | S31, S40 |
| Driver 2 (eating) | green shirt, cap | S31, S40 |
| Labourers ×4 | vests | S32 |
| Diesel thief | dark clothes | S21 |

## Production approach (summary)

* Blender 5.0 (Python `bpy` module), procedural assets in `blender/lib/`, one script per shot in `blender/shots.py`, rendered at 1920 × 1080, 30 fps.
* Signboards: Marathi typography rendered with Pillow + libraqm (proper Devanagari shaping, Mukta font), used as image textures on 3D sign geometry. Never AI-generated text.
* Assembly: FFmpeg concatenates the shot renders, then muxes `original_audio.m4a` with `-c:a copy` (no re-encode). Remotion is not used because there are no overlays or captions to compose.
