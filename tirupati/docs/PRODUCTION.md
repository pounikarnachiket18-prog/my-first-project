# The Journey to Tirupati Balaji: production notes

1080x1920, 30 fps, 172.6 s. Blender (Cycles) for the 3D, OpenCV for joins and grade, Remotion for text, logo and final output.

| # | Shot | Reference film moment it mirrors | Camera |
|---|---|---|---|
| 1 | `s01` Seven Hills at sunrise | opening valley flight | descending flight down the real gorge, toward the sun |
| 2 | `s02` Alipiri street | village descent and street | drop from roofs to street, toward the gopuram |
| 3 | `s03` Alipiri footpath | top-down winding path | vertical, falling along the path |
| 4 | `s04` Climbing the steps | close pilgrim shots | low at the steps, then up and back |
| 5 | `s05` Gali Gopuram path | wide path sweep | diagonal sweep |
| 5b | `sc` Alipiri check post | added on request | over the queues, through the gate past the luggage scanner, out to the hills |
| 5c | `sp` Pilgrims in kurta and lungi | added on request | crane down over the crowd, then close in on one |
| 5d | `sb` Tirumala bus | added on request | drone: in front, alongside, then high over the bends |
| 6 | `s06` Ghat road | river and road flyover | top-down, behind the bus, wide, pull-back |
| 6b | `s06b` Bus side run with height gauge | second reference, 0:20-0:23 | side track, then rise |
| 7 | `s07` Forest gorge | valley plunge | dive and pull back |
| 8 | `s08` Mokalla Parvatham | paved path with railings | low tracking, then rise |
| 9 | `s09` Map | satellite map with route | overhead to 3D relief |
| 10 | `s10`, `s10b` Akasa Ganga, Papavinasanam | river and water | aerial to close; oblique to spouts |
| 11 | `s11` Silathoranam, Tirumala | town approach | ground to aerial |
| 11b | `sm` Kalyanakatta, mundan | added on request | close on barbers, then down the hall |
| 12 | `s12a` Swami Pushkarini, `s12` plaza | water close-ups, crowd rise | low glide on water; ground level to overhead |
| 13 | `s13` Temple reveal through parting cloud | second reference, 0:54-0:58 | push-in on the temple axis |
| 13b | `s13b` Main gopuram, `s13c` golden Vimana | temple close-ups | ground-level walk-up; aerial arc |
| 13b2 | `si1` through the gate, `si2` inner halls and the deity | added on request | one drone move in, a pause, and back out |
| 13c | `sl` Srivari laddu, `sd` Mahaprasadam | added on request | laddu close-up to counters; leaf close-up to full hall |
| 13d | `sn1` town and tank at night, `sn2` lit temple | added on request | fly over the Pushkarini; rise in front of the gopuram |
| 14 | `s13e` Final symmetrical frame (rest of `s13`) | both references' last shot | push-in, small pull-back, petals |

## Rebuild
```
pip install bpy numpy scipy scikit-image pillow opencv-python-headless pyarrow
python3 blender/fetch_geo.py dem; python3 blender/fetch_geo.py ov; python3 blender/fetch_geo.py s2; python3 blender/fetch_tex.py
blender/render_all.sh                 # resumable
python3 blender/assemble.py           # -> video/public/tirupati/master.mp4
python3 audio/make_audio.py && python3 blender/sync.py
cd ../video && npx remotion render TirupatiBalaji out/tirupati.mp4
```
The soundtrack is synthesised from scratch in `audio/make_audio.py` (raga Mohanam). It contains no recordings.

Two reference films were studied: Kedarnath (69.6 s) and Badrinath (64 s, no hard cuts). From the second came the close bus pass, the height gauge, the flower-stall pass and the cloud reveal. Clouds and petals are added in `assemble.py`; everything else is in the 3D scene.

Before rendering `si1`, run `blender/hall_plate.sh` once: it makes the view through the open gate from the first frame of `si2`.


## Added on request (later)

| Shot | What |
|---|---|
| `sq`, `sqd` | darshan queue, one devotee, then the drone over about 7,200 people |
| `gt`, `gn` | sun passing from window to window of a painted gopuram, flight through the last window, Tirupati at night |
| `tirtham.py` | temple-town surroundings for every Tirumala scene |
| `trans.py` | joins: push, pull, swing, cloud, glow and matched camera, all with optical-flow timing |
| `mela.py`, `actors.py`, `fair.py`, shot `mk` | festival layer (stalls, flags, lights, chariot, crowds, fireworks) and the toy-shop scene with jointed people |
