# Konkanchi Rani: a truck on the Konkan ghats
Original 9:16 Blender film, 17 s at 24 fps, four shots. Truck, painted art and landscape are procedural; plants, rocks, ground textures and sky are CC0 from Poly Haven.

1. `python3 -I fetch_assets.py PH`
2. `node paint/paint.js assets/paint`
3. `python blender/shot.py PH FRAMES 'A:0-119,B:0-83,C:0-85,D:0-117' 540 960 20` (needs bpy 5.3; run one process at a time, about 36 s per frame on 4 cores)
4. `python blender/grade.py FRAMES GRADED 1080 1920`

Shots: A truck comes round the bend, B low tracking shot, C "HORN OK PLEASE" from behind, D driving into the sunset.
