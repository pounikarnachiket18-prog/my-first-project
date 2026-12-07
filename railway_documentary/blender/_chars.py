import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, lib, people, time
from lib import M
lib.clear_scene(); people.reset(); lib.build_materials()
lib.box("Floor", (20, 20, 0.1), (0, 0, -0.05), M.tiles)
Y=(0.85,0.48,0.0); W=(0.86,0.86,0.84)
t=time.time()
people.person("A", (0, -1.6, 0), shirt=Y, heading=math.radians(-60))
people.person("B", (0, -0.8, 0), shirt=(0.05, 0.25, 0.45), stride=1.0, heading=math.radians(-90))
people.person("D", (0, 0.1, 0), shirt=W, pants=W, kurta=True, tiffin=True, beard=1.0, hair=W, stride=0.71, heading=math.radians(-90), skin=3)
people.person("E", (0, 1.0, 0), shirt=Y, beard=1.0, reach=1.0, tiffin=True, heading=math.radians(-90), skin=1)
people.person("F", (0, 1.8, 0), shirt=(0.15,0.55,0.45), heading=math.radians(-120), mouth=True, skin=2)
for i in range(200): people.person("crowd%d"%i, (30+i,30,0))
print("BUILD", time.time()-t)
lib.golden_hour_world(sun_elev=30, sun_rot=140, strength=0.6, haze=0)
lib.camera((0.9, -3.15, 1.62), (0, -1.6, 1.6), lens=85)
lib.render_settings(samples=24, path="/tmp/claude-0/s/544701145940/scratchpad/chars2.png", pct=50)
s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = 1920, 1080
bpy.ops.render.render(write_still=True)
