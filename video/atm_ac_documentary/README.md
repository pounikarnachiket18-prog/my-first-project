# JUST KNOW IT — "ATM room में AC क्यों?" (32 s, 1920×1080, 30 fps)

The topic is the same as the reference video. Every asset is original and built procedurally in Blender 5.x (Cycles).

| File | What it is |
|---|---|
| `blender/jki_assets.py` | Bright ATM room, graphite and aluminium ATM, graphite and silver split AC, airflow ribbons |
| `blender/jki_character.py` | **Jugnu Bhaiya**, the comedy lead: an armature rig with face controls (brows, lids, eye look, mouth, moustache) and finger curls. API: `pose()`, `face()`, `hand()`, `walk()` |
| `blender/character_preview.py` | Approval sheets: `body` (3 poses) and `faces` (4 expressions) |
| `previews/` | Rendered approval stills |

Render (Blender as a Python module: `pip install bpy`):

```
cd blender
python character_preview.py body  ../previews/jugnu_character_sheet.png
python character_preview.py faces ../previews/jugnu_expressions.png
```

Status: the character is waiting for approval. Next comes Scene 1 (0–5 s) as a preview, then scenes 2–5, then Remotion assembly.
