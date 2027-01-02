# The Journey to Tirupati Balaji: production notes

1080x1920, 30 fps, 74.9 s. Blender (Cycles) for the 3D, OpenCV for joins and grade, Remotion for text, logo and final output.

| # | Shot | Reference film moment it mirrors | Camera |
|---|---|---|---|
| 1 | `s01` Seven Hills at sunrise | opening valley flight | descending flight down the real gorge, toward the sun |
| 2 | `s02` Alipiri street | village descent and street | drop from roofs to street, toward the gopuram |
| 3 | `s03` Alipiri footpath | top-down winding path | vertical, falling along the path |
| 4 | `s04` Climbing the steps | close pilgrim shots | low at the steps, then up and back |
| 5 | `s05` Gali Gopuram path | wide path sweep | diagonal sweep |
| 6 | `s06` Ghat road | river and road flyover | top-down, behind the bus, wide, pull-back |
| 7 | `s07` Forest gorge | valley plunge | dive and pull back |
| 8 | `s08` Mokalla Parvatham | paved path with railings | low tracking, then rise |
| 9 | `s09` Map | satellite map with route | overhead to 3D relief |
| 10 | `s10`, `s10b` Akasa Ganga, Papavinasanam | river and water | aerial to close; oblique to spouts |
| 11 | `s11` Silathoranam, Tirumala | town approach | ground to aerial |
| 12 | `s12` Pushkarini and plaza | crowd rise | tank to ground level to overhead |
| 13-14 | `s13` Temple reveal and final frame | symmetrical temple push-in | push-in on the temple axis, small pull-back |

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
