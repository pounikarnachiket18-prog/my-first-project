import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.deck import *
out = sys.argv[1]; w, h, spp = (int(x) for x in sys.argv[2:5]); th = int(sys.argv[5]); t = time.time(); reset(); night_sky((-.085, .93, .205)); sea(); deck(); mast(.92, 1.35); shrouds(-2.6, -.7, 2.2, (.4, 1.4, 6.4)); pin_rail(1.98, -1.1, .35)
barrel((1.62, .78, 0)); barrel((1.95, 1.50, 0), 1.05); coil((-1.35, .55, 0)); lantern((1.62, .74, .93), 26); lantern((-.30, -1.05, .0), 15, s=.9)
A = anchor(); A.location = (.31, -.92, .0); A.rotation_euler = (R(-10), R(-9), R(4)); A.scale = (.80,)*3
c = Captain('gasp', look=(24, -16), lids=(50, -40), browup=.018, browtilt=.004, hl=(-.34, -.20, .72), hr=(.22, -.42, .80), pl='open', pr='open', up=(0, .2, 1), head=(16, 0, 20)); c.g.location = (-.36, .06, 0); c.g.rotation_euler = (R(5), 0, R(16))
k = Cook('worry', look=(-26, -4), lids=(52, -42), browup=.016, browtilt=.016, hl=(-.20, -.34, .74), hr=(.26, -.30, .60), pl='fist', head=(4, 0, -10)); k.g.location = (.86, .34, 0); k.g.rotation_euler = (0, 0, R(-22)); k.g.scale = (.96,)*3
area((-2.6, 3.4, 4.2), (0, 0, .9), 1.0, 330, '#8fc0ff'); area((-2.4, -2.6, 2.6), (0, 0, .9), 2.2, 34, '#6f9fe0'); area((1.5, -2.6, 1.1), (.1, 0, 1.0), .9, 30, '#ffb36b'); area((.15, -2.3, .30), (.31, -.9, .5), .25, 5, '#ffd08a')
loc = (.12, -4.75, .92); tg = (.20, 0, 1.00); camera(loc, tg, 46, 4.4, 3.2); setup(w, h, spp, th, exposure=.6); print('built', round(time.time()-t, 1)); bpy.context.scene.render.filepath = out; bpy.ops.render.render(write_still=True); print('done', round(time.time()-t, 1))
