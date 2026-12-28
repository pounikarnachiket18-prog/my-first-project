"""Stills to approve the look. usage: look.py <outdir> <flood|teach|hero|walk> <w> <h> <spp> <threads>"""
import sys, os
from bridge import *
PI = math.pi
from people import Folk, knup, basket
out, which = sys.argv[1:3]; w, h, spp, th = [int(v) for v in sys.argv[3:7]]; T0 = time.time(); reset(); C = coll("W"); sc = setup_render(w, h, spp, float(os.environ.get("EXP", "1.15" if which != "flood" else "1.0")), th)
FOG.update(dist=1500., dens=.0022, h=30., col=(.60, .74, .84), low=(.88, .93, .92))
CAM = dict(hero=((13.6, -16.5, 9.6), (-7.2, 2.5, 8.6), 58), walk=((13.2, .15, 8.35), (-8., .25, 7.6), 50), teach=((-9.7, -3.5, 8.25), (-14.6, -.1, 7.0), 48), flood=((7.5, -12.5, 7.2), (-2.5, 1.5, 3.9), 60))
SUN = dict(hero=(120, 2.1, 50, 160, 7.4), walk=(120, 2.2, 47, 168, 7.6), teach=(120, 2.3, 50, 158, 7.0), flood=(120, 1.6, 60, 130, 2.0))[which]; cam = CAM[which]; sky(*SUN)
if which == "flood": FOG.update(dist=520., dens=.0022, col=(.70, .77, .80), low=(.82, .86, .86)); overcast()
fl = 1. if which == "flood" else 0.; near_ = (lambda x, y: (y < 0) & (y > -40) & (rdist(x, y) < 13)); rv, seen = place(C, [cam], fl, clear=near_); print("place", round(time.time() - T0), flush=True); edgeplants(C, seen, clear=lambda x, y: (np.hypot(x - cam[0][0], y - cam[0][1]) < 3.2) | ((np.abs(y) < 2.6) & (rdist(x, y) < 12)) | ((which == 'teach') & (y < .5) & (y > -8) & (x < 0))); F = Folk(C)
if which == "hero": living(C); F.on(-3.2, .1, 1, "K2", "walk", .1, basket=1); F.on(1.4, -.1, 1, "K1", "walk", .55); F.on(6.6, .1, -1, "K3", "walk", .3, basket=1)
if which == "walk": living(C); F.on(3.6, .12, 1, "K4", "walk", .62, basket=1); F.on(-1.2, -.18, 1, "K3", "walk", .2, basket=1); F.on(-5.4, .1, 1, "K2", "walk", .5)
if which == "teach": fig(C); import youth; youth.guides(C); z_ = float(deckz(-14.4)) - youth.PLAT + .01; F.stand(-13.6, -1.10, "K3", "carry", .2, PI, 0, z_); F.stand(-15.0, 1.10, "K1", "carry", .6, .1, 0, z_); F.stand(-15.4, -1.35, "K4", "point", .3, 2.5, 0, z_); F.stand(-13.2, 1.12, "K2", "carry", .1, -.2, 0, z_)
if which == "flood": b = Bamboo(C); b.swept(1.0, rv); fig(C, None, 'mid'); Rain(C, cam[0])
F.show(); print("built", round(time.time() - T0), flush=True); look_cam(*cam); still(f"{out}/{which}.png"); print("done", round(time.time() - T0), flush=True)
