# Just KnowIt: metal detector Instagram Reel

The upgraded, Reel-ready cut of the metal detector explainer: 1080×1920, 30 fps, H.264 and AAC, 49.4 s (47.2 s of film plus a 3 s logo ending).
It is built from the same procedural Blender project as the first remake in `../build_scene.py`, which is left
untouched. The source video and the earlier render are not modified.

## What it shows

The voice is the original Hindi narration. The reel has no subtitles. Hinglish (Roman Hindi) and English caption sets are kept in `prep_audio.py`; set `CAPTIONS = "hinglish"` or `"english"` in `cuts.py` to burn them in. The film explains the science in five steps, and an on-screen tracker follows along:

1. **Field.** The left panel holds a flat transmitter coil. Current pulses round it, slowed down so the eye can
   follow, and it sends a magnetic field (cyan) across the walkway. The right panel holds the receiver coil.
2. **Metal.** A person in a navy Just KnowIt T-shirt walks in. The field lines bend around the coins in his pocket and turn amber there.
3. **Current.** A match cut moves into the coin. Eddy currents (amber) circulate in its face and surge with every
   pulse. The incoming field bulges around the coin.
4. **Sensor.** The coin's own opposing field (rose) arches out of it. The receiver coil lights up, and a signal
   runs up the cable to the control unit.
5. **Alarm.** The red light, the alarm, the signal trace and the strength bar all react. The zone LEDs light at
   hip height, where the metal is. A meter then compares a coin, a belt and a bigger metal object.

The colours carry meaning: cyan is the transmitter field, amber is induced current, rose is the metal's own field
and red is the alarm. All on-screen text is in Latin script: the Hinglish hook and end card, and English technical names on the labels.

## Branding

The Just KnowIt logo (`assets/justknowit_logo.png`) is keyed out of its red background by `brand.py`, which both the
3D scene and the graphics pass use.

- In 3D: the T-shirt print, the ID card (red header, "Tinku Tension, AKA Shortcut King"), the detector's red logo plate
  and the scanner stripe.
- On screen: the white logo sits top left in every frame, slightly see-through with a soft shadow. The labels are dark cards with a colour key that wipe open as their leader line draws out of a
  rippling anchor dot. Each step gets a lower-third title ("01 FIELD, field banta hai"); the step tracker along the
  top is off (`SHOW_TRACKER` in `post.py`). A red brand wipe carries the cut from the cold open into the story.
- The ending: after the last word the corner brain flies to the centre while a red iris opens out of it and fills
  the frame. The wordmark then wipes in, a ring pulses out and the follow line rises in. The last frame matches the
  logo, with a whoosh, a soft hit and an A-major shimmer under it.

**Current voice:** the ElevenLabs take of the metro script (`assets/voice/elevenlabs_anant.mp3`, voice "Anant"; script
in [VOICEOVER_elevenlabs.md](VOICEOVER_elevenlabs.md)). `vo_fit.py` cuts it into its 15 lines, shortens long pauses,
speeds a line up by at most 1.12x, and slows the picture where a line needs more time than its shot, writing
`build/narration_take.wav` and the time map `build/warp.json`. `sound.py --warp` and `post.py --warp` follow the map:
sound cues move with the picture, slowed shots blend neighbouring 3D frames, and graphics are drawn crisp on top. The
reel comes out at 52.3 s (the limit is 55 s). There are no captions of the voiceover in any version, and no text over the opening: the hook is spoken.

```bash
python vo_fit.py --take assets/voice/elevenlabs_anant.mp3 --out build/narration_take.wav --warp build/warp.json
python sound.py --narration build/narration_take.wav --out build/mix_take.wav --warp build/warp.json
python post.py --frames build/frames --timeline build/timeline.json --anchors build/anchors.json \
               --audio build/mix_take.wav --warp build/warp.json --out ../out/metal-detector-reel-justknowit.mp4
```

An earlier version used the same script synthesised offline by
`tts_voiceover.py` with Kokoro (male Hindi voice `hm_omega`) and laid line by line on the shots
(`build/narration_metro.wav`, which `sound.py` takes as `--narration`). The original Hindi narration and its script are
still in `prep_audio.py` and [VOICEOVER.md](VOICEOVER.md).

## Pipeline

| Step | Script | Output |
|---|---|---|
| Narration: shorter pauses, 1.2× speed with pitch preserved, 3 s cold open, Hinglish caption timing | `prep_audio.py` | `build/narration.wav`, `build/timeline.json` |
| 3D scene: set, character, gate, physics visuals, 29 cameras on timeline markers | `build_reel.py` | `build/reel.blend` |
| Screen positions of the label anchors | `anchors.py` | `build/anchors.json` |
| Frames that show branding (to re-render only those after a branding change) | `brand_frames.py` | `build/brand_frames.txt` |
| Cycles frames, 720×1280 (resumable) | `../render.py` | `build/frames/` |
| Sound design synthesised in numpy, ducked under the voice, about −14 LUFS | `sound.py` | `build/mix.wav` |
| Upscale to 1080×1920, typography and graphics, final encode | `post.py` | `../out/metal-detector-reel-mindsetmode.mp4` |

`cuts.py` holds the shared cut list, alarm windows, labels, steps and hook text. The 3D scene, the sound and the
graphics all read their timing from it.

```bash
pip install bpy==5.3.0 pillow            # Blender as a Python module (Python 3.13); numpy comes with bpy
PYTHON=python ./make_reel.sh <original_video.mp4>
```

On a 4-core CPU, rendering takes about 15 s per frame per process. With two processes running in parallel, the
full render takes about 4 hours. `post.py --png DIR --only 30,600,1000` writes a few finished frames for review.

## Sound

All audio except the narration is synthesised in code, so there is nothing to license:

- airport room tone, crowd murmur and a PA chime
- footsteps synced to the walk cycles
- an A-minor music bed that builds through the physics and resolves to A major
- the transmitter hum, with a soft tick on every pulse
- energy swells and an eddy-current crackle
- whooshes on camera moves and low impacts on key cuts
- a two-tone detector alarm synced to the red light

`build/stems/` keeps each layer as a separate track.
