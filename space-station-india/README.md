# The Fall of the Space Station: India Edition
Vertical 9:16, 1080x1920, 24 fps, 1 min 55 s. Blender (Cycles) film with a Hindi voiceover. Fiction: every frame carries a small "काल्पनिक CGI" label. No other captions.

**Reel version (70 s, 30 fps, opens on the asteroid, no docking):** `output/FALL_OF_THE_SPACE_STATION_70s.mp4`  
**Full film (1:55):** `output/FALL_OF_THE_SPACE_STATION_FINAL.mp4`

## Story
1. **Imagined:** a capsule docks, an asteroid hits the station, it breaks up, re-enters and falls on Mumbai, Pune, Nagpur, New Delhi and a night cricket match in Ahmedabad.
2. **True:** how big the station is; Skylab falling on Western Australia (11 July 1979, 31.8 S 124.4 E) and the $400 fine; the piece that hit a house in Naples, Florida (8 March 2024); the planned deorbit vehicle; Point Nemo; the station still passing overhead tonight.

The deorbit craft is based on published descriptions of NASA's US Deorbit Vehicle. Both spacecraft carry only the Just KnowIt logo.

## Build
| Step | Command |
|---|---|
| Render a shot | `blender/film.py SHOT 720 SAMPLES [half or frame list]` |
| Re-render only the craft's logo area in finished frames | `SRC=frames blender/film.py SHOT 720 SAMPLES FRAMES --out DIR` |
| Calendar and Australia map | `blender/calendar3d.py`, `blender/ausmap.py` |
| In-between and slow-motion frames | `tools/tween.py`, `tools/slow.py` |
| Shot order and speed ramps | `tools/timeline.py` |
| Effects, score, voice and mix | `tools/audio/film_audio.py` (uses `score.py`, `voice.py`) |
| Quick 720p join | `tools/quick_join.py` |
| Final graded 1080x1920 film | `tools/final_join.py` |
| 70 s version, cut from the graded film | `tools/short_cut.py plan`, `audio`, `video N OF`, `join` |

Frames are rendered at 720x1280 and enlarged to 1080x1920 for the final. Uses the pip `bpy` 5.3.1 module (Python 3.13). Source data, rendered frames and the voiceover recording are not in git.

## Credits
- Station and Skylab models, Blue Marble and Black Marble Earth images: NASA. No NASA endorsement.
- City footprints: Overture Maps. Satellite ground: Sentinel-2. Borders: Natural Earth.
- People: MakeHuman (CC0). Fonts: Inter, Mukta (OFL).
- Sound effects: Epidemic Sound and vidIQ libraries, plus original synthesis. Score: original. Voice: ElevenLabs.
