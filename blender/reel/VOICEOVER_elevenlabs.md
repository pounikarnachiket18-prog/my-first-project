# ElevenLabs voiceover: metro metal detector (Just KnowIt)

The script for generating the reel's voice in ElevenLabs. It is the same metro script as the current reel, with the
Hindi in Devanagari and the English terms in English, which is how ElevenLabs' Hindi voices pronounce them best.

## Settings

- **Model:** Eleven Multilingual v2 (or Eleven v3).
- **Voice:** a male Hindi voice with energy, for example one made for reels or shorts. In the Voice Library, filter
  Language: Hindi, Gender: Male, Use case: Social media / Narration.
- **Voice settings:** Stability about 45%, Similarity about 75%, Style about 20%, Speaker boost on, Speed 1.0–1.1.
- **Output:** MP3 at 44.1 kHz and 128 kbps or better, or WAV.

## Two ways to generate it

**Option A (best timing): one clip per line.** Generate each numbered line below separately and name the files
`01.mp3`, `02.mp3` … `15.mp3`. I place each one exactly on its shot.

**Option B (quicker): one take.** Paste the full script at the end into one generation. I split it at the pauses and
line each sentence up with its shot.

Either way, upload the file(s) here. If a line runs longer than its time, I speed it up slightly (at most 1.25×), so
the times are a guide, not a hard limit.

## Lines

| # | Starts at | Max length | On screen | Text to paste into ElevenLabs |
|---|---|---|---|---|
| 01 | 0:00 | 1.7 s | Hook text, the alarm goes off | एक छोटा सा सिक्का… और BEEP! |
| 02 | 0:02 | 1.0 s | "Lekin aakhir KAISE?" | आख़िर कैसे? |
| 03 | 0:03 | 4.9 s | The gate, the man in line | Metro का metal detector, जेब का छोटा सा सिक्का भी पकड़ लेता है। |
| 04 | 0:08 | 2.4 s | Quick cuts | जवाब है… electromagnetic induction. |
| 05 | 0:10.5 | 2.7 s | Control unit, screen | गेट में दो coils होती हैं, transmitter और receiver. |
| 06 | 0:13.3 | 3.6 s | Coin and card | दोनों मिलकर metal को पाँच steps में पकड़ती हैं। |
| 07 | 0:17 | 3.3 s | Transmitter coil | Transmitter coil हर second सैकड़ों current pulses भेजती है। |
| 08 | 0:20.4 | 2.9 s | 01 Field | इससे गेट के बीच magnetic field बनता है। |
| 09 | 0:23.4 | 5.5 s | 02 Metal | शरीर से field नहीं बदलता। लेकिन metal आते ही, field disturb हो जाता है। |
| 10 | 0:29 | 4.1 s | 03 Current | इस बदलाव से metal के अंदर eddy currents घूमने लगते हैं। |
| 11 | 0:33.2 | 4.3 s | 04 Sensor, 05 Alarm | ये currents उल्टा field बनाते हैं, receiver इसे पकड़ता है, और alarm बज जाता है! |
| 12 | 0:37.6 | 4.3 s | Zone lights, coin size | Zone lights बताती हैं metal कहाँ है। Signal जितना strong, metal उतना बड़ा। |
| 13 | 0:42 | 2.6 s | Signal meter | इसलिए सिक्का, belt, बड़ा metal… सबका response अलग। |
| 14 | 0:44.7 | 1.6 s | Final shot at the gate | बस, इतना सा science. |
| 15 | 0:46.4 | 2.7 s | Logo ending, FOLLOW FOR MORE | और explainers के लिए, follow करो, Just KnowIt! |

## Full script (for Option B, one take)

```
एक छोटा सा सिक्का… और BEEP!

आख़िर कैसे?

Metro का metal detector, जेब का छोटा सा सिक्का भी पकड़ लेता है।

जवाब है… electromagnetic induction.

गेट में दो coils होती हैं, transmitter और receiver.

दोनों मिलकर metal को पाँच steps में पकड़ती हैं।

Transmitter coil हर second सैकड़ों current pulses भेजती है।

इससे गेट के बीच magnetic field बनता है।

शरीर से field नहीं बदलता। लेकिन metal आते ही, field disturb हो जाता है।

इस बदलाव से metal के अंदर eddy currents घूमने लगते हैं।

ये currents उल्टा field बनाते हैं, receiver इसे पकड़ता है, और alarm बज जाता है!

Zone lights बताती हैं metal कहाँ है। Signal जितना strong, metal उतना बड़ा।

इसलिए सिक्का, belt, बड़ा metal… सबका response अलग।

बस, इतना सा science.

और explainers के लिए, follow करो, Just KnowIt!
```

## Delivery tips

- **Tone:** confident and conversational, like explaining to a friend; a little punchy for lines 01, 02 and 15.
- **Pace:** brisk, about 3 words a second.
- **Retries:** if a word comes out wrong, regenerate just that line (Option A makes this easy).
- **"Just KnowIt":** should sound like "Just Know It". If the voice says it oddly, try "Just Know-It".
