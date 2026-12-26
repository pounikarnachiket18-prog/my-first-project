"""The way to the last door: an iron grille, a wooden door and the sealed iron door on one axis"""
from kit import *
import chamber as C, treasure as TR, mesh as MS
def wall(x, DW, DH, seed):
    X, Z, F = (0, 1, 0), (0, 0, 1), (-1, 0, 0)
    for s in (-1, 1): w = (C.W - DW) / 2; relief('pw', RL.blocks(w, C.HT, .008, .43, .8, seed + s), 'granite', (x, s * (DW / 2 + w / 2), 0), X, Z, F, .1); relief('pj', RL.jamb(.26, DH + .02, .003), 'carved', (x - .05, s * (DW / 2 + .13), 0), X, Z, F, .3); R = RL.Relief(.44, DH, .02); relief('pr', R, 'carved', (x + .16, s * DW / 2, 0), (1, 0, 0), Z, (0, -s, 0)); relief('pb', RL.blocks(w, C.HT, .012, .43, .8, seed + 4 + s), 'granite', (x + .38, s * (DW / 2 + w / 2), 0), X, Z, (1, 0, 0))
    relief('pt', RL.blocks(DW, C.HT - DH, .010, .43, .9, seed + 9), 'granite', (x, 0, DH), X, Z, F); relief('pl', RL.lintel(DW + .52, .40, .003), 'carved', (x - .07, 0, DH), X, Z, F, .3); R = RL.Relief(DW, .5, .02); relief('ps', R, 'carved', (x + .40, 0, DH), X, F, (0, 0, -1)); relief('pt2', RL.blocks(DW, C.HT - DH, .012, .43, .9, seed + 9), 'granite', (x + .38, 0, DH), X, Z, (1, 0, 0))
def grille(w, h, side):
    """wrought-iron leaf: square bars, rails, scrolls, spear heads"""
    mb = MS.MB(); m = M['strap']; [mb.box((0, y, h / 2), (.045, .05, h), m) for y in (-w / 2 + .025, w / 2 - .025)]; [mb.box((0, 0, z), (.05, w, .055), m) for z in (.05, .62, 1.18, 1.74, h - .03)]
    for k, y in enumerate(np.linspace(-w / 2 + .12, w / 2 - .12, 6)):
        mb.box((0, y, h / 2), (.022, .022, h - .05), m); [mb.lathe((0, y, z), (0, y, z + .1), [(0, .012), (.03, .016), (.05, .019), (.07, .016), (.1, .012)], m, 12, False) for z in (.29, .85, 1.41, 1.95)]
    for z in (.90, 1.46):
        for y in np.linspace(-w / 2 + .185, w / 2 - .185, 5):
            for sg in (-1, 1): t = np.linspace(0, 1, 22); mb.tube([(-.012, y + sg * (.008 + .035 * math.sin(a * 4.6)) * (1 - .3 * a), z + .02 + .11 * a - .03 * (1 - math.cos(a * 4.6)) * .4) for a in t], .0055, m, 6)
    mb.box((-.03, side * -0 + (-side) * 0 + 0, 0.01), (.01, .01, .01), m); return TR.hinge([mb.obj('grille', bevel=.003)], -side * w / 2)
def build():
    C.build(); TR.extra(); DW, DH = 1.62, 2.32; wall(-9.45, DW, DH, 40); wall(-5.35, DW, DH, 60)
    G = [grille(DW / 2 - .01, DH - .02, s) for s in (-1, 1)]; W = [TR.plankleaf(DW / 2 - .008, DH - .02, s, 3 + s) for s in (-1, 1)]
    for L, x in ((G, -9.40), (W, -5.28)): L[0].location = (x, DW / 2, .01); L[1].location = (x, -DW / 2, .01)
    for x, y in ((-7.0, 1), (-7.0, -1), (-11.2, 1), (-14.6, -1)): vilakku((x, y * 1.18, 0), 1.08, 40.)
    [light((x, 0, 3.0), 42., .25, (1., .76, .54)) for x in (-7.4, -12.4, -15.4, -3.2)]; o = light((-17, 0, 2.6), 60., col=(.50, .64, 1.), kind='AREA', size=1.6); o.rotation_euler = (0, -1.3, 0)
    for q in bpy.data.objects:
        if q.type == 'LIGHT' and q.data.type == 'AREA' and abs(q.location.x + 7.5) < .1: q.data.energy = 12.; q.data.color = (1., .80, .62)
    return G, W, light((-16, -.5, 1.25), 24., .03, (1., .66, .36))
