"""Look stills. usage: look.py <outdir> <hook|hero|train|weight> <w> <h> <spp> <threads>"""
from steel import *
import pul, samundar, jahaz, rail, time
out, which = sys.argv[1:3]; w, h, spp, th = [int(v) for v in sys.argv[3:7]]; T0 = time.time(); reset(); C = coll("W"); sc = setup_render(w, h, spp, float(os.environ.get("EXP", ".95")), th); kit.HAZE = FOG['col']
CAM = dict(hook=((-17, -118, 19), (2, -10, 13.5), 50), hero=((-30, -88, 25), (5, 0, 14.5), 56), train=((-52, -47, 21), (13, 2, 15.5), 56), weight=((14, -25, 21), (37.5, 0, 26.5), 60))[which]
sky(140 / 57.3, 1.0, 50, 215, 5.2); B = pul.Pul(C); sea = samundar.Sea(C, (0, -30 if which != 'hook' else -40), .5, 75, piles=samundar.piles()); print("bridge+sea", round(time.time() - T0), flush=True)
samundar.coast(C, B.xe - 25, 1, 3, True); samundar.coast(C, -B.xe + 25, -1, 5)
if which in ('hook', 'hero', 'weight'):
    S = jahaz.Ship(C); y, a = dict(hook=(-52., PI / 2), hero=(-2., -PI / 2), weight=(2, PI / 2))[which]; fn = lambda t: (0., y, a, 5.); sea.ship(fn, jahaz.L, jahaz.B); S.at(0., y, a, 1., sea)
B.set(dict(hook=0., hero=1., weight=.55, train=0.)[which])
if which in ('train', 'hook'): rail.Train(9, 'electric').at(52. if which == 'train' else 30.)
sea.tick(1.); print("built", round(time.time() - T0), flush=True); look_cam(*CAM); still(f"{out}/{which}.png"); print("done", round(time.time() - T0), flush=True)
