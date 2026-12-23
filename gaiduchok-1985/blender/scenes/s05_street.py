"""BENCHMARK: Matrosova Street, Zhirnovsk, an early-autumn morning in 1985 (reconstruction).
python3 blender/scenes/s05_street.py <out.png> <percent> <samples> [frame] [--save]"""
import bpy, sys, math, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import numpy as np, people as P, vehicles as VH, town as T
from mathutils import Matrix, Vector
Z = lambda x, y, a, z=0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z')


def collection(n): c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c); return c


def build(cars=True, folk=True, plants=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rnd = random.Random(1985)
    g, bd, pr, vg = map(collection, ('ground', 'buildings', 'props', 'plants'))
    # --- ground -------------------------------------------------
    b = T.Batch(g, 'gr'); con = T.tex('concrete_wall_006', 2.2, (1.75, 1.7, 1.6)); walk = T.tex('asphalt_02', 2.7, (1.55, 1.42, 1.28))
    b.quad(T.asphalt(), (-3.7, -12, 0), (3.7, -12, 0), (3.7, 138, 0), (-3.7, 138, 0))
    b.quad(T.asphalt(), (-26, 118, .004), (26, 118, .004), (26, 141, .004), (-26, 141, .004)); b.quad(T.verge(), (-150, -20, -.03), (150, -20, -.03), (150, 300, -.03), (-150, 300, -.03))
    y = -12
    while y < 118:                                                  # kerbstones, some sunken / tilted
        for sg in (-1, 1):
            if rnd.random() < .95: h = .13 + rnd.uniform(-.035, .01); b.box(con, sg * 3.78 - .075, sg * 3.78 + .075, y, y + .97, -.1, h, rnd.uniform(-.012, .012))
        y += 1
    b.box(walk, 6.0, 8.0, -12, 118, -.1, .07); b.box(walk, -8.0, -6.0, -12, 118, -.1, .07); b.box(walk, -6.0, -3.85, 8, 20, -.1, .09)

    m = bpy.data.materials.get('zebra')
    if not m: t = T.NT('zebra'); m = t.done(t.mix(t.noise(3.2, 8, .46, .60, rough=.75), (.50, .49, .46), (.09, .085, .08)), .8)
    for i in range(7): x = -3.3 + i * 1.0; b.quad(m, (x, 6.6, .006), (x + .5, 6.6, .006), (x + .5, 10.2, .006), (x, 10.2, .006))
    man = T.flat((.05, .046, .042), .85); b.tube(man, (.9, 4.4, -.05), (.9, 4.4, .003), .33, n=28)
    b.flush()
    # --- buildings ----------------------------------------------
    # right: the museum building (2 storeys, pale render, dark-red joinery), then the sand-lime block with shops
    mu = T.house2(bd, 'museum', Z(10.4, 45, -90), W=20, D=11, wallc=(.68, .50, .37), trim=(.72, .70, .65), fr=(.20, .035, .03), seed=2, porch=3, quoins=True, plinth=(.42, .28, .12)); mu.flush()
    pl = T.Batch(pr, 'plq'); pl.T = Z(10.4, 45, -90) @ Matrix.Translation((3.2 * 2.7 - .9, 0, 0)); pl.box(T.flat((.16, .02, .015), .3), -2.9, -2.0, -.05, -.02, 1.55 + .1, 2.2 + .1); pl.flush()
    T.khrush(bd, 'k5', Z(12.5, 106, -90), W=56, floors=5, seed=3, shop=(('ГАСТРОНОМ', 44), ('ПРОМТОВАРЫ', 25), ('КНИГИ', 9))).flush()
    T.signboard(bd, 9.45, 11.45, 50.6, 3.75, 4.875, 12.55)
    # left: first-stage two-storey houses behind picket fences
    T.house2(bd, 'h1', Z(-12.5, 22, 90), W=24, wallc=(.64, .42, .16), seed=5, porch=4).flush(); T.house2(bd, 'h2', Z(-12.5, 52, 90), W=22, wallc=(.50, .47, .40), seed=6, porch=2).flush(); T.house2(bd, 'h3', Z(-12.5, 80, 90), W=24, wallc=(.55, .33, .20), seed=7, porch=4).flush(); T.house2(bd, 'h0', Z(-12.5, -8, 90), W=22, wallc=(.52, .50, .42), seed=8).flush()
    T.palace(bd, Z(-19, 142, 0)).flush()
    T.khrush(bd, 'k5b', Z(-62, 160, 0), W=40, seed=11).flush(); T.khrush(bd, 'k5c', Z(24, 165, 0), W=50, seed=12, col=(.42, .23, .15)).flush()
    # --- props --------------------------------------------------
    f = T.Batch(pr, 'fence'); T.fence(f, -8.7, 24, 50); T.fence(f, -8.7, 54, 76); T.fence(f, -8.7, 82, 106); T.fence(f, 9.0, 31, 40); f.flush()
    T.kiosk(pr, Z(-8.75, 17.2, 90)).flush() if False else T.kiosk(pr, Z(-8.6, 20.2, 90)).flush()
    q = T.Batch(pr, 'pl'); prev = None
    for y in (-4, 24, 52, 80, 108):
        pts = T.pole(q, 4.9, y, side=-1, lean=rnd.uniform(-.12, .12))
        if prev: T.wires(pr, prev, pts)
        prev = pts
    pp = [Vector((v.x - .2, 134, v.z)) for v in prev]; T.wires(pr, prev, pp)
    T.sign(pr, q, -4.3, 13.4, 'bus', -1); T.sign(pr, q, 4.3, 10.7, 'cross', -1, 2.3); T.sign(pr, q, -4.25, 10.6, 'cross', 1, 2.4)
    urn = T.flat((.40, .39, .36), .9); [q.tube(urn, (x, y, .07), (x, y, .62), .16, .25, 14, False) for x, y in ((-5.4, 10.6), (8.35, 22.4), (8.35, 47))]
    for x, y in ((-7.7, 13.2), (8.4, 34)):                          # park bench: cast sides, green slats
        for d in (0, 1.7): q.box(urn, x - .25, x + .25, y + d, y + d + .08, .07, .42)
        for k in range(4): q.box(T.flat((.10, .22, .13), .6), x - .24 + k * .125, x - .14 + k * .125, y - .1, y + 1.88, .43, .47)
        for k in range(3): q.box(T.flat((.10, .22, .13), .6), x + (-.30 if x < 0 else .27), x + (-.27 if x < 0 else .30), y - .1, y + 1.88, .58 + k * .14, .68 + k * .14)
    q.flush()
    # --- vegetation ---------------------------------------------
    if plants:
        A = T.tree_src('tree_small_02', .95); I = T.tree_src('island_tree_01', .8)
        for x, y, s, r, k in ((5.2, 17, 1.75, .3, A), (-5.0, 34, 1.8, 2, A), (5.1, 41, 1.7, 4, A), (-5.1, 46, 1.75, 1, A), (5.0, 64, 1.9, 2.6, A), (-5.0, 62, 1.9, 5, A), (-5.2, 74, 1.8, .7, A), (5.1, 76, 1.75, 3.3, A), (-5.0, 92, 1.95, 4.1, A), (5.0, 94, 1.9, 1.4, A), (-10.6, 28, 1.6, 2, I), (-10.4, 43, 1.7, 1, I), (-10.5, 60, 1.75, 3, I), (-10.4, 88, 1.8, 5, I), (-22, 128, 2.2, 2, I), (22, 128, 2.2, 1, I), (-28, 134, 2.4, 4, A), (28, 136, 2.4, 2, A), (-14, 134, 1.5, 3, A), (14, 134, 1.5, 5, A), (-40, 150, 3, 1, I), (40, 150, 3, 4, I), (-9.9, 15.5, 1.55, .4, A)):
            T.inst(vg, k, x, y, s * rnd.uniform(.93, 1.07), r)
        T.scatter_grass(vg, [(-5.95, -3.95, 20.5, 60), (3.95, 5.95, -2, 60), (8.1, 9.9, 6, 48), (-9.6, -8.05, -4, 60), (-12.3, -9, 24, 60)], 4200)
        T.scatter_grass(vg, [(3.95, 5.95, -3, 16), (8.05, 9.9, -3, 16)], 1700, 6)
        T.leaves(vg, [(-3.6, 3.6, -5, 60, .25, .012), (-3.75, -3.0, -5, 70, 2.5, .012), (3.0, 3.75, -5, 70, 2.5, .012), (3.9, 6, -5, 60, 1.2, .05), (6, 8, -5, 50, .6, .078), (-8, -6, -5, 50, .5, .078), (-6, -3.9, 8, 60, .7, .10)], 13000)
    for x, y, z, r, fl in ((-6, 70, 17, .4, .5), (-4.7, 74, 18.2, .5, -.1), (-7.6, 78, 18.6, .3, .35), (1.5, 90, 23, .6, .4), (-2.4, 84, 21, .4, .1)): T.crow(vg, (x, y, z), .55, fl, r)
    # --- vehicles -----------------------------------------------
    M = {}
    if cars:
        vc = collection('vehicles'); D90 = math.pi / 2
        def put(v, x, y, d, z=0): v.root.location = (x, y, z); v.root.rotation_euler.z = d; return v
        M['bus'] = put(VH.paz672(vc), -2.2, 20.5, -D90); M['car'] = put(VH.vaz2101(vc, col=(.42, .055, .035)), 1.75, 33, D90); M['izh'] = put(VH.izh27151(vc, col=(.10, .19, .22)), 2.75, 55, D90); M['car2'] = put(VH.vaz2101(vc, 'vaz2', (.50, .47, .36), 'в 71-06 ВД'), -1.8, 63, -D90); M['bus2'] = put(VH.paz672(vc, 'paz2', (.42, .24, .05), (.66, .60, .46), num='2', no='31-90 ВДА'), 6.5, 126, 0)
    # --- people -------------------------------------------------
    if folk:
        pc = collection('people'); G = (9, 9, 9.3); W = []
        def who(x, y, d, act, ph=0, z=.07, **k):
            p = P.person(pc, f'q{len(W)}', **k); p.arm.location = (x, y, z); p.arm.rotation_euler.z = math.radians(d); W.append((p, act, ph, k.get('bag', [None])[0]))
            (p.walk(ph, .72 if p.kind in ('girl', 'boy') else 1., hold=W[-1][3]) if act == 'w' else p.stand(turn=ph)); return p
        # d=180 walks away from camera (+Y), d=0 toward camera
        M['hero'] = who(1.35, 8.0, 205, 'w', .08, 0, kind='coat', top='dgrey', bottom='dgrey', hat='fedora', hatc='grey', old=.8, hairt=G, bag=('R', 'case', 'dbrown'))
        who(5.9, 20.5, 8, 'w', .55, kind='woman', top='beige', hat='beret', hatc='burg', hair='bob01', old=.2, bag=('R', 'shop', 'black')); who(2.55, 9.2, 186, 'w', .3, 0, kind='girl', weight=-.5, top='brown', hair='short03'); who(3.2, 9.5, 182, 'w', .75, 0, kind='boy', weight=-.5, top='navy', bottom='navy', hair='short01'); who(6.6, 27, 4, 'w', .2, kind='suit', top='brown', bottom='dgrey', hat='cap', old=.4, weight=.3)
        who(-1.35, 13.2, 90, 'w', .15, 0, kind='babushka', top='burg', hat='scarf', hatc='blue', old=.9, weight=.6, bag=('L', 'shop', 'brown')); who(-5.6, 13.0, 95, 's', -12, .09, kind='man', top='olive', bottom='brown', old=.3, hair='short04', check='brown'); who(-4.8, 14.3, 110, 's', 0, .09, kind='woman', top='navy', hat=None, hair='bob01', old=.5, bag=('R', 'shop', 'brown'), muf='white')
        who(3.0, 24.5, 6, 'w', .62, 0, kind='coat', top='brown', bottom='dgrey', hat='cap', hatc='dgrey', old=.7); who(-2.9, 38, 100, 'w', .4, .07, kind='woman', top='burg', hair='short03', old=.3, bag=('R', 'shop', 'black'), muf='grey'); who(-7, 40, 180, 'w', .6, kind='man', top='grey', bottom='navy', hair='short01', old=.2); who(-6.9, 47, 0, 'w', .1, kind='babushka', top='dgrey', hat='scarf', hatc='white', old=.9, weight=.5, bag=('R', 'shop', 'black')); who(7.1, 52, 180, 'w', .9, kind='coat', top='beige', bottom='brown', hat='cap', old=.3); who(6.8, 60, 0, 'w', .35, kind='woman', top='olive', hair='bob01'); who(1.0, 124, 150, 'w', .3, 0, kind='man', top='dgrey', bottom='dgrey'); who(-3.2, 129, 200, 'w', .8, 0, kind='woman', top='burg'); who(3.9, 131, 180, 'w', .5, 0, kind='man', top='navy', bottom='grey')
        M['folk'] = W
    return sc, M


def light(sc, el=24, az=-28, strength=4.6, sky=.62):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(T.R + 'hdri/kloofendal_28d_misty_puresky.hdr'); mp = t.nodes.new('ShaderNodeMapping'); tc = t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], e.inputs[0]); mp.inputs['Rotation'].default_value[2] = math.radians(101 + az); t.links.new(e.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = sky
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.color = (1, .80, .56); l.angle = math.radians(1.1); o = bpy.data.objects.new('sun', l); sc.collection.objects.link(o)
    a, h = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()   # sun stands at azimuth az from +Y


def camera(sc, loc, tgt, lens, focus, f=4):
    c = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if c.name not in sc.collection.objects: sc.collection.objects.link(c)
    sc.camera = c; c.location = loc; c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); d = c.data; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.lens = lens; d.clip_end = 800; d.dof.use_dof = f > 0; d.dof.focus_distance = focus; d.dof.aperture_fstop = f or 8; return c


FAST = False


def render(sc, out, pct=50, spp=48, w=1080, h=1920, look='AgX - Medium High Contrast', exp=0.):
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, pct; cy = sc.cycles; cy.samples = spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_prefilter, cy.denoising_quality = ('FAST', 'FAST') if FAST else ('ACCURATE', 'HIGH'); cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transparent_max_bounces = 12; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; r.use_persistent_data = True
    vl = sc.view_layers[0]; vl.use_pass_z = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = look; sc.view_settings.exposure = exp
    mt = out.endswith('.exr'); r.image_settings.media_type = 'MULTI_LAYER_IMAGE' if mt else 'IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER' if mt else 'PNG'; r.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    out, pct, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); lite = '--lite' in sys.argv
    sc, M = build(folk=not lite); light(sc); camera(sc, (2.9, -.8, 1.45), (.35, 30, 3.8), 35, 9.0, 5.6)
    if '--save' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('renders/tmp/s05.blend'))
    render(sc, out, pct, spp)
