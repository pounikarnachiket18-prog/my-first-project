# JUST KNOW IT — How a JCB Excavator Works (v3) · Narration script

**Runtime:** 2:08.2 (128.2 s) · **Pace:** calm documentary, ~2.3 words/s · **Language:** simple English.
**Recording (ElevenLabs):** one take per line below, or one continuous take using the timings as cues.
Export MP3/WAV 44.1 kHz or 48 kHz and send it over. I will place each line on its cue, duck the music
under it, and loudness-match the mix (it then goes in as `audio/vo_v3.wav` and `finalize_v3.sh` mixes it).

Timings are *in-points* (seconds from the start of the film). Each line must finish before the next cue.
Lines in *[brackets]* are direction, not words.

| # | In | Shot | Line | Max length |
|---|----|------|------|-----|
| 1 | 0.2 | Hero, low angle | Tonnes of steel. Moved by oil. | 2.3 s |
| 2 | 3.0 | Crane shot, title | In the next two minutes, you'll learn what every control does. | 3.9 s |
| 3 | 7.2 | Cab wide | Now, the cab. Eight controls to know. | 2.0 s |
| 4 | 9.4 | Dashboard close-up | And a little company on the dashboard — Ganpati Bappa, and the radio. | 2.7 s |
| 5 | 12.4 | Isolation lever (red) | One: the controls isolation lever. Up — the controls are isolated. Down — they're live. | 3.3 s |
| 6 | 15.9 | Left joystick (blue) | Two: the left joystick. It swings the upper body, and moves the arm. | 3.3 s |
| 7 | 19.4 | Travel levers (green) | Three: the travel levers. One for each track. | 3.2 s |
| 8 | 22.9 | Travel pedals (green) | Four: the travel pedals do the same job, by foot. | 2.8 s |
| 9 | 25.9 | Footrests (cyan) | Five: footrests. They keep your feet off the pedals. | 2.8 s |
| 10 | 28.9 | Throttle (orange) + Start (pink) | Six: the throttle dial sets engine speed. Seven: the Start/Stop button. | 2.8 s |
| 11 | 31.9 | Right joystick (purple) | Eight: the right joystick. Boom, and bucket. | 2.6 s |
| 12 | 34.7 | Front view | Out front, the boom lifts. The arm reaches in and out. And the bucket curls to dig, and opens to dump. | 7.4 s |
| 13 | 42.4 | Start button | To start: press Start/Stop once. | 1.7 s |
| 14 | 44.2 | Display | The display wakes up. Enter your PIN if asked. | 1.6 s |
| 15 | 45.9 | Start button | Press again — and the engine starts. | 2.0 s |
| — | 48.2 | Engine exterior | *[no line — let the engine be heard]* | — |
| 16 | 50.6 | Throttle | Throttle up — more engine speed, faster movement. | 2.9 s |
| 17 | 53.8 | Split: mistake | Now push the left joystick… *[beat]* Nothing. The isolation lever is still up. | 4.2 s |
| 18 | 58.3 | Isolation lever | Pull it down. The display confirms it — controls live. | 4.0 s |
| 19 | 62.9 | Split: swing | Left joystick, left — the upper body swings left. Right — it swings right. | 6.0 s |
| 20 | 69.3 | Overhead swing | Only the top turns. The tracks don't move. | 3.8 s |
| 21 | 73.4 | Split: arm | Pull back — the arm comes in. Push forward — it goes out. | 5.6 s |
| 22 | 79.4 | Travel POV | To drive, use the travel levers. | 2.9 s |
| 23 | 82.5 | Travel side | Both forward — the machine moves ahead. Both back — it reverses. | 6.3 s |
| 24 | 89.0 | Overhead turn | Push one lever only, and it turns. Left lever forward — it turns right. Right lever — it turns left. | 6.1 s |
| 25 | 95.4 | Travel pedals | The pedals work exactly the same way. | 2.8 s |
| 26 | 98.5 | Split: boom | Right joystick, back — the boom rises. Forward — it lowers. | 6.2 s |
| 27 | 104.9 | Split: curl | Joystick left curls the bucket in. Then lift. | 4.6 s |
| 28 | 109.9 | Slow motion: dump | Joystick right — the bucket opens, and the soil falls. | 4.3 s |
| 29 | 114.4 | Display: speed | The turtle means low travel speed. Tap for the rabbit — high speed. Use low speed on slopes and in tight spaces. | 5.6 s |
| 30 | 120.6 | Disclaimer | This film is an introduction, not training. Learn with a qualified instructor, and always follow your machine's manual. | 4.2 s |
| 31 | 125.0 | End card | Just Know It. Curiosity starts here. | 2.8 s |

Line 30 is the longest for its slot (≈18 words in 4.2 s): read it a little quicker, or drop "and always follow
your machine's manual" — the same words are on screen.

## What changed from v2

* Removed with the cut: walk-around and swing-zone check, seat belt, arm-cylinder slow motion, drive-sprocket
  note, dig set-up, swing-to-dump and return, shutdown, recap.
* New: line 4 (dashboard close-up with the Ganpati idol and the radio).
* Shortened: lines 2, 16, 27.

## Accuracy notes (what is verified and what is flagged on screen)

* **Verified in JCB documentation:** the controls isolation lever (isolates the hydraulic controls);
  X-series Start/Stop button wakes the display, a PIN may be requested; the display shows the
  isolation status and low/high travel speed (turtle/rabbit). Sources are listed in
  `refinement_plan_v2.md`.
* **Flagged on screen (disclaimer):** the ISO control pattern (JCB machines can be fitted with other
  patterns), and the exact start sequence (differs by model and market).
* **Dropped in v3 for simplicity:** the drive-sprocket note (travel controls reverse when the sprocket is at
  the front). Real operators must check this; the disclaimer points viewers to the operator's manual.
* **Colour coding is a teaching aid:** real JCB controls are not coloured like this.
* The machine is a generic JCB-style ~20 t tracked excavator, not a specific model.
