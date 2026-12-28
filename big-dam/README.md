# नदी का रास्ता बदल दो: how a big dam is built

About 50 s, 9:16, sequel to the village-dam film. Script A was chosen; voiceover is recorded by the channel, logo sits on real objects, no captions.

| Still | Script line |
|---|---|
| 1_stones | तीन पत्थरों से छोटी नदी रुक जाती है... |
| 2_washaway | सीधे कंक्रीट डालोगे? |
| 3_tunnel | पहाड़ के अंदर से, एक सुरंग बनाकर |
| 4_river_turns | पूरी नदी, सुरंग में मुड़ जाती है |
| 5_dry_bed | जहाँ नदी बहती थी, वहाँ अब ट्रक चल रहे हैं |
| 6_rising | ब्लॉक के ऊपर ब्लॉक |
| 7_pressure | नीचे सबसे मोटा |
| 8_lake | धीरे-धीरे बनती है, एक झील |
| 9_city | पाँचों दरवाज़े एक साथ खुलते हैं... और पूरा शहर जगमगा उठता है |

## Rebuild
1. `pip install bpy scipy numpy`
2. `python blender/fetch_assets.py <assets>` (CC0, Poly Haven), then `export DAM_ASSETS=<assets>`
3. `python blender/scene.py 4_river_turns out.png --w 1080 --spp 32`

## Look
Giant scale: river about 160 m wide, dam 100 m high and about 450 m long, five spillway doors. The doors stay closed while the lake fills and all open together in the last shot, above the lit city.

## Film
`blender/timeline.py` holds the 13 shots and their lengths (57.5 s, cut to the recorded voice). Render each with `scene.py SHOT frames/SHOT --w 720 --spp 4 --frames 0:N` (N = seconds x 24 + 8), then `python blender/edit.py frames film.mp4 [voice.mp3]`, which adds the synthesised sound effects, lowers them under the voice, and loops the end into shot 1. Output is enlarged from 720x1280 to 1080x1920.
Captions: `python blender/captions.py voice.wav 45 cap.ass`, then `edit.py frames film.mp4 voice.wav 45 cap.ass`. Font: Mukta ExtraBold (SIL Open Font License, `assets/fonts/OFL.txt`).
