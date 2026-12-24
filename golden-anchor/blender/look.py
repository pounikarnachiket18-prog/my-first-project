import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.folk import *
who, out = sys.argv[1:3]; w, h, spp = (int(x) for x in sys.argv[3:6]) if len(sys.argv) > 5 else (540, 960, 24); view = sys.argv[6] if len(sys.argv) > 6 else 'bust'
t = time.time(); reset(); hdri('lakeside_sunrise', .55, 120)
p = dict(captain=lambda: Captain('flat', look=(-6, 0), lids=(37, -34), browtilt=-.012, hl=(-.30, -.16, .52), hr=(.33, -.12, .56), pr='fist', head=(0, 0, -8)), cook=lambda: Cook('worry', look=(22, 4), browtilt=.012, browup=.012, head=(4, 0, 12), hl=(-.30, -.30, .66), hr=(.30, -.32, .66)))[who]()
fl = box((8, 8, .1), (0, 0, -.05), pbr('deck', 'wood_floor_deck', 1.6, uv=False)); 
area((-1.6, -2.2, 2.4), (0, 0, 1.1), 1.2, 70, '#ffe2bd'); area((2.0, 1.4, 2.2), (0, 0, 1.2), .8, 110, '#ffb873'); area((2.2, -1.6, 1.2), (0, 0, 1.0), 1.6, 14, '#9cc4ff')
loc, tg, ln = {'bust': ((-.25, -2.5, 1.32), (0, 0, 1.18), 70), 'full': ((-.5, -4.2, 1.15), (0, 0, .78), 66), 'face': ((-.18, -1.7, 1.33), (0, 0, 1.27), 82)}[view]
camera(loc, tg, ln, (Vector(loc)-Vector(tg)).length-.25, 4.); setup(w, h, spp, 2); print('built', round(time.time()-t, 1)); bpy.context.scene.render.filepath = out; bpy.ops.render.render(write_still=True); print('done', round(time.time()-t, 1))
