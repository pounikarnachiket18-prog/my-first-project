# Konkanchi Rani: a truck on the Konkan ghats
Original 9:16 Blender film, 30 s at 24 fps, seven shots in monsoon rain. Truck, painted art, music and landscape are original and procedural; plants, rocks, ground textures and sky are CC0 from Poly Haven.

1. `python3 -I fetch_assets.py PH`
2. `node paint/paint.js assets/paint`
3. `bash render_all.sh PYTHON PH FRAMES` (bpy 5.3; resumable, about 36 s per frame on 4 cores)
4. `python blender/grade.py FRAMES GRADED 1080 1920`
5. `python sound.py sound.wav; bash assemble.sh GRADED sound.wav output/konkanchi_rani.mp4`

Shot order: E valley and waterfall, A round the bend, G front with garland, F inside the cab, B low tracking, C from behind, D into the sunset.
