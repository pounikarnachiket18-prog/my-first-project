"""The passage and the sealed iron door of Vault B. x: into the wall (door face at x = 0, camera at -x), y: sideways, z: up"""
from kit import *
W, HT, L = 3.3, 3.45, 18.; DW, DH, SILL = 1.50, 2.36, .16
def door(open_=0.):
    out = []
    for s in (1, -1): R = RL.door_leaf(s); out.append(relief(f'leaf{s}', R, 'iron', (.02, s * .744, SILL), (0, -s if False else 1, 0), (0, 0, 1), (-1, 0, 0), .05)); out[-1].location = (0, -0 if True else 0, 0)
    for o, s in zip(out, (1, -1)): o.data.transform(Matrix.Translation((0, -s * .372, 0)))
    return out
def build(passage=False):
    materials(); X = (0, 1, 0); Z = (0, 0, 1); F = (-1, 0, 0); door()
    c = lathe('stile', [(.0, 0), (.022, 0), (.022, DH), (0, DH)], 'strap', (-.012, 0, SILL), 24, 60); r = .10
    for z in (.95, 1.42): R = RL.Relief(.44, .085, .002); e = R.edge(); R.top(.014, e > 0); R.fillet(e - .010, .008, .008, .010); R.beads([(x, .0425) for x in (-.18, -.09, .09, .18)], .013, .012, .012); relief('hasp', R, 'strap', (-.030, 0, SILL + z), X, Z, F, .02)
    # carved surround: two orders of jambs, lintel, cornice
    for s in (-1, 1):
        relief('jamb', RL.jamb(.27, DH + .04), 'carved', (-.13, s * (DW / 2 + .135), SILL - .02), X, Z, F, .30); relief('jamb2', RL.jamb(.19, DH + .46), 'carved', (-.24, s * (DW / 2 + .27 + .095), SILL - .02), X, Z, F, .40)
        R = RL.Relief(.30, DH, .006); relief('reveal', R, 'carved', (-.02, s * DW / 2, SILL), (1, 0, 0), Z, (0, -s, 0))
    relief('lintel', RL.lintel(DW + .54, .42), 'carved', (-.15, 0, SILL + DH + .02), X, Z, F, .30); R = RL.Relief(DW + 1.06, .16, .003); R.petals(R.Y - .012, R.X, .075, .115, .030); R.fillet(R.Y - .142, .016, .035); relief('cornice', R, 'carved', (-.30, 0, SILL + DH + .44), X, Z, F, .5)
    R = RL.Relief(DW + .92, .42, .01); relief('soff', R, 'carved', (-.1, 0, SILL + DH + .44), X, (-1, 0, 0), (0, 0, -1))
    for k, (d, z) in enumerate(((.62, SILL - .02), (.92, (SILL - .02) / 2))): R = RL.blocks(DW + .95 + .36 * k, d, .007, d + .01, 1.3, 5 + k, .004); relief(f'step{k}', R, 'floor', (0, 0, z), X, (-1, 0, 0), Z, .20)
    relief('back', RL.blocks(W + .3, HT + .1, .007, .43, 1.05, 2), 'granite', (.14, 0, 0), X, Z, F)
    for s in (-1, 1): relief('side', RL.blocks(L, HT + .1, .008, .43, 1.1, 8 + s), 'granite', (-L / 2 + .1, s * W / 2, 0), (1, 0, 0), Z, (0, -s, 0))
    relief('floor', RL.blocks(W + .2, L, .008, .80, 1.12, 21, .004), 'floor', (.1, 0, 0), X, (-1, 0, 0), Z); relief('ceil', RL.blocks(W + .2, L, .010, .62, 3.6, 31, .010), 'granite', (.1, 0, HT), X, (-1, 0, 0), (0, 0, -1))
    # pillars in pairs along the passage
    for i in range(6):
        x = -1.55 - 2.62 * i
        for s in (-1, 1):
            y = s * (W / 2 - .17)
            for a, (ux, un) in enumerate((((1, 0, 0), (0, -s, 0)), ((0, 1, 0), (-1, 0, 0)), ((0, 1, 0), (1, 0, 0)))): o = np.array([x, y, 0]) + np.array(un) * .17; relief('pil', RL.jamb(.34, HT - .34, .004), 'carved', o, ux, Z, un, .02)
            for a, (ux, un) in enumerate((((1, 0, 0), (0, -s, 0)), ((0, 1, 0), (-1, 0, 0)), ((0, 1, 0), (1, 0, 0)))): R = RL.lintel(.62, .34, .004); relief('cap', R, 'carved', np.array([x, y, HT - .34]) + np.array(un) * .30, ux, Z, un, .3)
    vilakku((-1.12, -.93, .0), 1.16, 34.); vilakku((-1.12, .93, .0), 1.16, 34.)
    light((-1.7, 0, 3.2), 50., col=(1., .74, .50), kind='AREA', size=1.4).rotation_euler = (0, -.55, 0); o = light((-7.5, 0, 2.6), 95., col=(.50, .64, 1.), kind='AREA', size=2.4); o.rotation_euler = (0, -1.45, 0)
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.02, .025, .035, 1)
if __name__ == '__main__':
    import sys, time; t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); build(); print('built', time.time() - t); camera((-6.1, 0, 1.42), (0, 0, 1.46), 43, 5.9, 4.); render(sys.argv[1], int(sys.argv[2]), int(sys.argv[3])); print('done', time.time() - t)
