# NADI KE NEECHE METRO! (Kolkata underwater metro, 70 s, 9:16)
All pictures are 3D scenes built and rendered in Blender (no AI video). Shots: `blender/wow.py`; lengths: `blender/timeline.py`; script: `voiceover.txt`. `blender/scenes.py` holds the shared world and the first, dropped set of shots.
1. `pip install bpy==5.2.6 scipy numpy pillow`; `python blender/fetch_assets.py <assets>` (CC0, Poly Haven); `export DAM_ASSETS=<assets> KM_TMP=<temp folder>`
2. Each shot: `python blender/render.py split frames/split --w 720 --spp 6` (finished frames are skipped)
3. `python sound.py <sfx folder> mix.wav [voice.mp3]`
4. `python reel.py frames mix.wav reel.mp4` (preview: `--w 720 --step 2`)

Music loop and sound effects are from Epidemic Sound and are not in the repository. IDs: loop 221f777d, fall b64605f7, braam a557c8fd, under 58a16de1, train 013236fe, break e59ce0b0, grind 957b39c6, splash ec46babc, riser aea8a2b3, block 70338fd6, whoosh 97af19db, tom 733aa046, build cfaa80f9.
