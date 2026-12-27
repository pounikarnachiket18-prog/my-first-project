import sys
from flora import *
which, out = sys.argv[1], sys.argv[2]; w, h, spp = [int(v) for v in sys.argv[3:6]]; T0 = time.time(); reset(); C = coll("W"); setup_render(w, h, spp, float(os.environ.get("EXP", ".75")), 4)
if which == 'head': FOG['dens'] = 0
a = Anaconda(C); a.at(0, look=((float(os.environ.get('LX', '-20')), -80, 1.5), 0)); hd = a.h.matrix_world.translation.copy(); f = a.h.matrix_world.to_3x3().col[1].normalized(); sd = a.h.matrix_world.to_3x3().col[0].normalized()
E_ = a.eyes[0].matrix_world.translation.copy(); cams = dict(top=((hd.x + 4, -6, 95), (hd.x + 4.01, -4, 0), 46), bank=((-52, -62, 34), (8, 2, 0), 50), head=(hd + f * 9 - sd * 6.5 + Vector((0, 0, 3.0)), hd + f * -1.5 + Vector((0, 0, -.2)), 40), eye=(E_ - sd * 2.3 + f * 1.1 + Vector((0, 0, .45)), E_ - f * .12 + Vector((0, 0, -.03)), 24)); cam = cams[which]; cam = (tuple(cam[0]), tuple(cam[1]), cam[2])
sky(110, 1.15, 52, 262, 9.5); sc = Seen([cam]); site(C, sc, a, dense=float(os.environ.get('DENSE', '1')), reg=(-1500, 1800, -400, 2200))
look_cam(*cam); print("built", time.time() - T0, "len", a.tr.s[-1], flush=True); still(out); print("done", time.time() - T0)
