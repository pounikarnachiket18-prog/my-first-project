"""The ORIGINAL set for "Sapnon ka Ghar": the builder's hoarding with two real windows, film-poster roof, chai pulley, hero motorcycle, dolls'-house wall, neighbours."""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
from mesh import *
import mats, stage
from mats import M, ART
from world import quad
from stage import O, FL, ZB, ZT, HW, G, put, grp, bar, ibeam, ibeam_v, cable
WINS = [(2.3, 10.60), (3.45, 10.60)]; WW, WH = .80, .96; PF = [-4.8, -2.4, 0, 1.65, 2.875, 4.15, 4.8]; PB = [-4.8, -2.4, 0, 2.4, 4.8]; CAT = 8.58
def panel(name, y, holes, mat, flip):
    xs = sorted({-HW, HW, *np.linspace(-HW, HW, 17).round(3), *[x+s*WW/2 for x, _ in holes for s in (-1, 1)]}); zs = sorted({ZB, ZT, *np.linspace(ZB, ZT, 9).round(3), *[z+s*WH/2 for _, z in holes for s in (-1, 1)]}); V = [(x, y, z) for z in zs for x in xs]; n = len(xs); F = []
    for j in range(len(zs)-1):
        for i in range(n-1):
            cx, cz = (xs[i]+xs[i+1])/2, (zs[j]+zs[j+1])/2
            if not any(abs(cx-x) < WW/2 and abs(cz-z) < WH/2 for x, z in holes): F.append((j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); uv = me.uv_layers.new(name='UV')
    for l in me.loops: v = me.vertices[l.vertex_index].co; u = (v.x+HW)/(2*HW); uv.data[l.index].uv = (1-u if flip else u, (v.z-ZB)/(ZT-ZB))
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return put(name, o)
def skins():
    ad = mats.pic_mat('ad', .42); panel('skinF_out', -G-.03, WINS, ad, False); panel('skinF_in', -G, WINS, M['ply'], False)
    b = panel('skinB_out', G+.03, [], mats.pic_mat('back', .45), True); c = panel('skinB_in', G, [], M['ply'], False)
    m = MB()
    for x, z in WINS:       # raw plywood edge of each opening
        for s in (-1, 1): m.box((x+s*WW/2, -G-.015, z), (.006, .034, WH), M['cut']); m.box((x, -G-.015, z+s*WH/2), (WW, .034, .006), M['cut'])
    put('rims', m.obj('rims'))
    for i, (x, z) in enumerate(WINS):      # the cut-out piece, hinged on its outer side like a casement
        sg = -1 if i == 0 else 1; h = Vector((x+sg*WW/2, -G-.03, z)); w, hh = WW/2-.005, WH/2-.005; me = bpy.data.meshes.new('sash'); V = [(x+a*w-h.x, y, b_*hh) for y in (-.002, .03) for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; me.from_pydata(V, [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); uv = me.uv_layers.new(name='UV')
        for l in me.loops: v = me.vertices[l.vertex_index].co+h; uv.data[l.index].uv = ((v.x+HW)/(2*HW), (v.z-ZB)/(ZT-ZB))
        [me.materials.append(q) for q in (ad, M['cut'])]; [setattr(p, 'material_index', 0 if k == 0 else 1) for k, p in enumerate(me.polygons)]; o = bpy.data.objects.new(f'sash{i}', me); bpy.context.scene.collection.objects.link(o); o.location = h; put(f'sash{i}', o)
    per = 2*(WW+WH); k = 0
    def edge(d):
        d %= per; x, z = WINS[0]
        for L, a, b in ((WW, (-1, 1), (1, 1)), (WH, (1, 1), (1, -1)), (WW, (1, -1), (-1, -1)), (WH, (-1, -1), (-1, 1))):
            if d <= L: u = d/L; return x+(a[0]+(b[0]-a[0])*u)*WW/2, z+(a[1]+(b[1]-a[1])*u)*WH/2
            d -= L
    O['edge'] = edge; O['per'] = per
    for i in range(22): m = MB(); m.tube([(edge(per*(i+t)/22+1e-4)[0], -G-.036, edge(per*(i+t)/22+1e-4)[1]) for t in np.linspace(0, .999, 7)], .014, M['black'], 5); put(f'kerf{i}', m.obj('kerf'))
def frame():
    s, b = M['steel'], M['beam']; m = MB()
    m.lathe((0, 0, -.3), (0, 0, 9), [(0, .55), (8.68, .55)], M['poleblue'], 40); m.lathe((0, 0, 8.28), (0, 0, 9), [(0, .78), (.06, .78), (.06, .6), (.10, .6)], s, 32); ibeam(m, (-5.3, 0, 8.69), (5.3, 0, 8.69), .42, .62, b, .045)
    for x in (-4., -1.3, 1.3, 4.): ibeam(m, (x, -2.0, 8.52), (x, 1.75, 8.52), .20, .26, s, .025)
    m.obj('beam', .004)
    for sg, P, nm in ((-1, PF, 'frameF'), (1, PB, 'frameB')):
        m = MB(); [ibeam_v(m, x, sg*(G-.10), 8.35, 13.98, s) for x in P]; [m.box((0, sg*(G-.055), z), (2*HW, .06, .10), s) for z in (11.75, 13.9, 8.62)]
        for x in (-HW, HW): m.box((x+.03*np.sign(x), sg*(G+.01), (ZB+ZT)/2), (.07, .20, ZT-ZB+.12), M['trim'])
        for z in (ZB-.03, ZT+.03): m.box((0, sg*(G+.01), z), (2*HW+.13, .20, .07), M['trim'])
        put(nm, m.obj(nm, .004))
    m = MB(); [m.box((0, y, CAT-.05), (10.4, .05, .07), s) for y in (-1.80, -2.55)]; [m.box((x, -2.175, CAT-.02), (.045, .76, .03), s) for x in np.arange(-5.1, 5.15, .13)]; [bar(m, (x, -1.75, 8.45), (x, -2.55, CAT-.06), .03, s, 8) for x in (-4, -1.3, 1.3, 4)]; m.obj('catwalk'); m = MB(); f = MB()
    for x in stage.LX: bar(m, (x, -2.5, 8.5), (x, -3.75, 7.95), .035, s, 8); R = Matrix.Translation((x, -3.85, 7.98))@Matrix.Rotation(math.radians(-38), 4, 'X'); m.box((0, 0, 0), (.62, .34, .14), M['black'], M=R); f.box((0, .0, .075), (.54, .27, .012), M['floodface'], M=R)
    m.obj('lamps', .006); f.obj('lampglass'); m = MB(); m.box((.6, -2.62, 7.96), (3.1, .05, .68), M['white']); [bar(m, (x, -2.58, 8.1), (x, -2.55, 8.5), .025, s, 6) for x in (-.6, 1.8)]; m.obj('plateback'); quad('plate', (.6, -2.65, 7.96), (1, 0, 0), (0, 0, 1), 3.0, .63, mats.pic_mat('plate'))
    m = MB(); m.lathe((0, 0, -.1), (0, 0, 1), [(0, 1.12), (.55, 1.05), (.62, .98), (.62, .2)], M['chuna'], 40); m.lathe((0, 0, .12), (0, 0, 1), [(0, 1.118), (.16, 1.105)], M['geru'], 40, False); m.lathe((0, 0, .9), (0, 0, 2), [(0, .554), (.5, .554)], M['kerb_y'], 40, False); m.lathe((0, 0, 1.4), (0, 0, 2), [(0, .554), (.25, .554)], M['black'], 40, False); m.obj('FOOT'); quad('num', (0, -.56, 2.35), (1, 0, 0), (0, 0, 1), .62, .15, mats.pic_mat('numY'))
LADX = 5.50
def ladder():
    m = MB(); s = M['steel']      # welded maintenance ladder on the beam end
    for y in (-.25, .25): bar(m, (LADX, y, .0), (LADX, y, 10.0), .026, s, 10)
    for z in np.arange(.35, 9.0, .315): bar(m, (LADX, -.25, z), (LADX, .25, z), .014, s, 8)
    for z in (2.2, 4.4, 6.6): bar(m, (LADX, 0, z), (.5, 0, z+.0), .03, s, 8)
    [bar(m, (LADX, y, 8.75), (5.25, y*.8, 8.75), .025, s, 8) for y in (-.25, .25)]; put('ladder', m.obj('ladder'))
def roof():
    m = MB()
    for x in (-4.4, -2.2, 0, 2.2, 4.4): bar(m, (x, -1.72, 13.98), (x, 1.72, 13.98), .045, M['bamboo'], 10)
    for y in (-.85, 0., .85): bar(m, (-5.0, y, 14.05), (5.0, y, 14.05), .035, M['bamboo'], 10)
    [m.torus((x, y, 14.01), (.2, .1, 1), .06, .014, M['rope'], 10, 5) for x in (-4.4, -2.2, 0, 2.2, 4.4) for y in (-1.62, -.85, 0, .85, 1.62)]; put('bamboos', m.obj('bamboos'))
    nx, ny = 70, 16; X = np.linspace(-5.1, 5.1, nx); Y = np.linspace(-1.78, 1.78, ny); xx, yy = np.meshgrid(X, Y); z = 14.11-.035*np.abs(np.sin((xx+4.4)*math.pi/2.2))-.03*(yy/1.78)**2+.012*np.sin(xx*9+yy*4); o = raw_mesh('flex', np.stack([xx, yy, z], -1).reshape(-1, 3), grid_faces(ny, nx), None, True); me = o.data; uv = me.uv_layers.new(name='UV')
    for l in me.loops: v = me.vertices[l.vertex_index].co; uv.data[l.index].uv = ((v.y+1.78)/3.56, (v.x+5.1)/10.2)
    s = Sh('flexmat'); u = s.n('ShaderNodeSeparateXYZ', {0: s.n('ShaderNodeUVMap').outputs[0]}); bf = s.n('ShaderNodeNewGeometry').outputs['Backfacing']; U = s.math('ADD', s.math('MULTIPLY', u.outputs[0], s.math('SUBTRACT', s.math('MULTIPLY', bf, 2), 1)), s.math('SUBTRACT', 1, bf)); im = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeCombineXYZ', {0: U, 1: u.outputs[1]}).outputs[0]}); im.image = image(ART+'/flex.png'); d = s.bsdf(im.outputs[0], .38, emit=im.outputs[0], es=0.); M['flexmat_em'] = d.node.inputs['Emission Strength']; t = s.n('ShaderNodeBsdfTranslucent', {0: im.outputs[0]}).outputs[0]; q = s.n('ShaderNodeMixShader', {0: .45, 1: d, 2: t}).outputs[0]; fr = s.n('ShaderNodeValue'); fr.name = 'FRONT'; fr.outputs[0].default_value = 9.; k = s.math('LESS_THAN', s.n('ShaderNodeSeparateXYZ', {0: s.objco()}).outputs[0], fr.outputs[0]); sh = s.n('ShaderNodeMixShader', {0: k, 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: q}).outputs[0]; M['flexmat'] = s.out(sh, False); me.materials.append(M['flexmat']); put('flex', o)
    m = MB(); bar(m, (0, -1.76, 0), (0, 1.76, 0), 1., M['flexback'], 24); [bar(m, (.03*math.cos(a), -1.78, .03*math.sin(a)), (.03*math.cos(a), 1.78, .03*math.sin(a)), .93, M['flexred'], 24) for a in (0,)]; put('roll', m.obj('roll'))
def planks():
    r = random.Random(2)
    for i in range(34): m = MB(); y0 = r.uniform(-.04, .04); m.box((0, y0, -.025), (.292, 3.02+r.uniform(-.05, .05), .05), M['plank']); [m.cyl((dx, y0+y, -.002), (dx, y0+y, .002), .011, M['steel'], 6) for dx in (-.08, .08) for y in (-1.25, 0., 1.25)]; o = m.obj(f'plank{i}', .004); o.location = (4.95-.3*i, 0, FL); put(f'plank{i}', o)
    m = MB(); [m.box((.02*r.uniform(-1, 1), (i % 3-1)*.30, .06*(i//3)), (2.9, .28, .05), M['plank']) for i in range(12)]; [m.torus((x, 0, .09), (1, 0, 0), .42, .014, M['rope'], 20, 5) for x in (-.9, .9)]; m.tube([(-.9, 0, .5), (0, 0, 1.15), (.9, 0, .5)], .014, M['rope'], 6); put('bundle', m.obj('bundle'))
PUL = Vector((6.05, .62, 11.2))
def pulley():
    m = MB(); s = M['steel']; bar(m, (4.8, 1.45, 11.25), (6.25, .55, 11.45), .035, s, 10); bar(m, (4.8, 1.45, 10.2), (5.9, .76, 11.38), .025, s, 8); m.torus(tuple(PUL), (.55, .83, 0), .10, .022, M['toolred'], 20, 8); m.cyl((PUL.x-.02, PUL.y-.03, PUL.z), (PUL.x+.02, PUL.y+.03, PUL.z), .03, s, 10); m.box((PUL.x, PUL.y, PUL.z+.13), (.03, .05, .2), s); put('pulley', m.obj('pulley'))
    for n in ('ropeA', 'ropeB'): m = MB(); m.cyl((0, 0, 0), (0, 0, -1), .010, M['rope'], 6); put(n, m.obj(n))
    m = MB(); b = M['bstl']; m.lathe((0, 0, -.62), (0, 0, 1), [(0, .11), (.01, .125), (.25, .155), (.26, .165)], b, 24, False); m.lathe((0, 0, -.60), (0, 0, 1), [(0, .0), (.001, .12)], b, 24, False); m.tube([(.16*math.cos(a), 0, -.37+.37*math.sin(a)) for a in np.linspace(0, math.pi, 15)], .006, b, 6); put('balti', m.obj('balti'))
    for n in ('glassA', 'glassB'): m = MB(); m.lathe((0, 0, 0), (0, 0, 1), [(0, .026), (.085, .035)], M['glassy'], 18, False); m.lathe((0, 0, .004), (0, 0, 1), [(0, .0), (.001, .024), (.066, .0315), (.067, .0)], M['chai'], 18, False); put(n, m.obj(n))
    m = MB(); m.lathe((0, 0, -.47), (0, 0, 1), [(0, .09), (.14, .10), (.15, .05), (.18, .03)], b, 18); put('kettle', m.obj('kettle')); O['kettle'].parent = O['balti']
def home():
    stage.home()
    for n in ('cable_out', 'cable_in', 'socket', 'fairyb', 'fairyw'): bpy.data.objects.remove(O.pop(n), do_unlink=True)
    def mv(n, l, rz=None): O[n].location = l; O[n].rotation_euler = (0, 0, O[n].rotation_euler[2] if rz is None else rz)
    mv('kitchen', (-3.62, -1.19, FL), math.pi); mv('fridge', (-2.62, -1.16, FL), math.pi/2); mv('tv', (-1.45, -.92, FL), math.radians(140)); mv('sofa', (.72, -1.05, FL)); mv('rug', (-.15, .25, FL)); mv('lamp', (.45, 0, 13.95)); mv('toran', (.72, -1.42, -.35), math.pi/2); mv('cal', (-.55, -G+.02, 11.35), math.pi); mv('devghar', (-2.62, -G+.12, 11.15)); mv('fan', (1.98, -1.05, FL), math.radians(140)); extras()
    for p in O['lamp'].data.materials: pass
    m = MB(); cs = ('marigold_y', 'kandilr'); R, H = .24, .20      # akash kandil, the paper star lantern
    for k in range(8):
        a, b = 2*math.pi*k/8, 2*math.pi*(k+1)/8; c = (a+b)/2; f = lambda t, r, z: (r*math.cos(t), r*math.sin(t), z); mt = M[cs[k % 2]+'L' if False else ('kandily' if k % 2 else 'kandilr')]
        m.add([f(a, R, 0), f(b, R, 0), f(c, R*1.05, H), f(c, R*.35, H*1.5)], [(0, 1, 2)], mt); m.add([f(a, R, 0), f(b, R, 0), f(c, R*1.05, -H)], [(1, 0, 2)], mt); m.add([f(c, R*1.05, H), f(b, R, 0), f(c+math.pi/4, R*1.05, H)], [(0, 1, 2)], M['kandily']); m.add([f(c, R*1.05, -H), f(b, R, 0), f(c+math.pi/4, R*1.05, -H)], [(2, 1, 0)], M['kandily'])
        for j in range(3): m.box(((R*.8)*math.cos(a+.13*j), (R*.8)*math.sin(a+.13*j), -H-.28), (.014, .014, .5), mt)
    bar(m, (0, 0, H), (0, 0, 1.3), .005, M['black'], 5); put('kandil', m.obj('kandil')); O['kandil'].location = (3.0, .25, 12.65)
    # steel trunk, pillow, quilt-roll near the open end so the room feels lived in; potted tulsi
    m = MB(); m.lathe((0, 0, 0), (0, 0, 1), [(0, .10), (.03, .13), (.22, .17), (.25, .18), (.25, .15)], M['clay'], 18); r = random.Random(2)
    for i in range(70): a, h, q = r.uniform(0, 6.28), r.uniform(.28, .62), r.uniform(.02, .17); p = Vector((q*math.cos(a), q*math.sin(a), h)); d = Vector((math.cos(a), math.sin(a), .5))*.05; e = Vector((-math.sin(a), math.cos(a), 0))*.022; m.add([p-d, p+e, p+d, p-e], [(0, 1, 2, 3)], M['bushleaf'])
    grp('tulsi', m, (4.45, -1.15, FL))
def extras():
    T = M['teak']; m = MB(); s = M['steel']      # blue water drum on an iron stand, CPVC line down to a tap over the counter
    for a in (-.26, .26):
        for b in (-.26, .26): bar(m, (a, b, 0), (a, b, .95), .018, s, 6)
    for z in (.3, .95): [bar(m, (-.26, b, z), (.26, b, z), .014, s, 6) for b in (-.26, .26)]; [bar(m, (a, -.26, z), (a, .26, z), .014, s, 6) for a in (-.26, .26)]
    m.lathe((0, 0, .96), (0, 0, 3), [(0, .27), (.02, .30), (.26, .30), (.28, .315), (.31, .30), (.56, .30), (.58, .315), (.61, .30), (.84, .29), (.88, .25), (.885, .0)], M['pvcblue'], 28); P = M['pvc']
    for a, b in (((.28, 0, 1.05), (.42, 0, 1.05)), ((.42, 0, 1.05), (.42, -.28, 1.05)), ((.42, -.28, 1.05), (.95, -.28, 1.05))): bar(m, a, b, .018, P, 10)
    bar(m, (.95, -.28, 1.05), (.95, -.10, 1.05), .014, M['brass'], 8); bar(m, (.95, -.10, 1.06), (.95, -.10, .99), .012, M['brass'], 8); grp('drum', m, (-4.45, -1.12, FL))
    m = MB()       # wall shelf of books and a radio over the sofa, clock
    m.box((0, 0, 0), (1.15, .20, .03), T); r = random.Random(9); x = -.52
    while x < .12: w = r.uniform(.022, .05); h = r.uniform(.16, .25); m.box((x+w/2, 0, .015+h/2), (w*.92, .14, h), M[r.choice(('plasticred', 'fridge', 'marigold_y', 'plasticgreen', 'cream', 'sandook', 'clay'))]); x += w
    m.box((.36, 0, .115), (.30, .10, .19), T); m.cyl((.29, .05, .115), (.29, .06, .115), .065, M['cream'], 16); m.box((.43, .052, .13), (.10, .01, .05), M['white']); bar(m, (.48, 0, .2), (.56, 0, .52), .003, M['chrome'], 4); grp('shelf', m, (.72, -G+.13, 11.55))
    m = MB(); m.cyl((0, 0, 0), (0, .035, 0), .17, M['plasticred'], 28); m.cyl((0, .035, 0), (0, .038, 0), .145, M['white'], 28); bar(m, (0, .042, 0), (.05, .042, .06), .006, M['black'], 4); bar(m, (0, .042, 0), (-.03, .042, .11), .005, M['black'], 4); grp('clock', m, (-1.45, -G+.02, 11.75))
    for i, (png, x, z, w, h) in enumerate((('hb1', -.55, 12.45, 1.05, .59), ('hb4', 2.0, 12.45, 1.05, .59))): q = quad(f'poster{i}', (0, 0, 0), (-1, 0, 0), (0, 0, 1), w, h, mats.pic_mat(png, name=f'pst{i}')); q.location = (x, -G+.03, z); put(f'poster{i}', q)
    m = MB(); bar(m, (1.55, .0, 0), (4.8, .0, .06), .004, M['ropewhite'], 5)      # washing line: shirt, gamcha, lungi
    def cloth(x, w, h, mt, seed):
        n, k = 9, 7; V = [(x+w*(i/(n-1)-.5)*(1-.06*j/(k-1)), .035*math.sin(i*1.6+seed)*(j/(k-1)), .02-h*j/(k-1)) for j in range(k) for i in range(n)]; m.add(V, [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(k-1) for i in range(n-1)], M[mt], True)
    cloth(3.95, .55, .72, 'marigold_y', 1); cloth(4.45, .42, .50, 'fridge', 4); cloth(3.45, .34, .60, 'plasticred', 2); grp('washing', m, (0, .95, 11.35))
    m = MB(); R = random.Random(3)      # wet paste brushed on the hoarding
    for i in range(7): m.box((.42+.24*i, 0, R.uniform(-.06, .06)), (.20, .002, R.uniform(.55, .75)), M['wetpaste'])
    grp('smear', m, (0, -G-.036, 9.78))
def bike():
    """hero motorcycle, a 100 cc commuter; +X forward, wheels are separate so they can roll"""
    m = MB(); c, k, p, s = M['chrome'], M['black'], M['bikepaint'], M['steel']
    def wheel(n, x):
        w = MB(); w.torus((0, 0, 0), (0, 1, 0), .268, .042, M['rubber'], 36, 10); w.torus((0, 0, 0), (0, 1, 0), .228, .013, c, 32, 6); w.cyl((0, -.05, 0), (0, .05, 0), .065, s, 18); [bar(w, (.06*math.cos(a), .03*(-1)**i, .06*math.sin(a)), (.226*math.cos(a+.2*(-1)**(i//2)), 0, .226*math.sin(a+.2*(-1)**(i//2))), .0022, c, 4) for i, a in enumerate(np.linspace(0, 6.283, 28, endpoint=False))]; o = w.obj(n); o.location = (x, 0, .31); put(n, o)
    wheel('wheelF', .64); wheel('wheelR', -.62)
    arc = lambda x, a0, a1, R, w, mt: m.add([(x+R*math.cos(a), y, .31+R*math.sin(a)+(-.01 if abs(y) > w*.9 else .01)) for a in np.linspace(a0, a1, 14) for y in (-w, -w*.5, w*.5, w)], [(i*4+j, i*4+j+1, i*4+j+5, i*4+j+4) for i in range(13) for j in range(3)], mt, True)
    arc(.64, .35, 2.5, .335, .062, c); arc(-.62, .2, 2.7, .345, .075, p)
    for y in (-.085, .085): bar(m, (.64, y, .31), (.46, y, .86), .020, c, 10); bar(m, (.52, y, .70), (.46, y, .90), .028, k, 10); bar(m, (-.62, y*1.35, .31), (-.50, y*1.35, .70), .022, c, 8); [m.torus((-.62+.12*t, y*1.35, .31+.39*t), (.3, 0, 1), .030, .006, k, 12, 5) for t in np.linspace(.3, .95, 8)]; bar(m, (-.05, y*.8, .34), (-.62, y*1.15, .31), .020, k, 8)
    bar(m, (.44, 0, .92), (.30, 0, .45), .028, k, 8); bar(m, (.43, 0, .88), (-.55, 0, .68), .024, k, 8); bar(m, (.30, 0, .45), (-.05, 0, .30), .022, k, 8)
    prof = [(0, .03), (.03, .085), (.10, .118), (.22, .135), (.34, .128), (.44, .10), (.50, .055), (.52, .01)]; m.lathe((.40, 0, .84), (-.12, 0, .80), prof, p, 24); m.lathe((.18, 0, .965), (.18, 0, 1), [(0, .035), (.012, .03)], c, 14)
    m.add([(x, y*1.04, z) for x, y, z in ((.33, -.118, .84), (.05, -.137, .84), (.05, -.13, .88), (.33, -.11, .88))], [(0, 1, 2, 3)], M['marigold_y']); m.add([(x, -y*1.04, z) for x, y, z in ((.33, -.118, .84), (.05, -.137, .84), (.05, -.13, .88), (.33, -.11, .88))], [(3, 2, 1, 0)], M['marigold_y'])
    for i, (x, w, h, z) in enumerate(((-.16, .25, .06, .80), (-.35, .27, .07, .805), (-.56, .27, .07, .82), (-.74, .24, .06, .84))): m.lathe((x-.14, 0, z), (x+.14, 0, z), [(0, w*.40), (.03, w*.50), (.25, w*.50), (.28, w*.40)], k, 18)
    for y in (-.10, .10): m.box((-.30, y*1.15, .64), (.30, .03, .18), p); m.box((-.72, y*.9, .76), (.22, .03, .09), p)
    for i in range(7): m.box((.16, 0, .48+.022*i), (.17, .20, .010), s)
    m.cyl((.06, -.11, .38), (.06, .11, .38), .115, s, 20); m.cyl((.04, .11, .38), (.04, .135, .38), .09, c, 20); m.tube([(.20, -.05, .46), (.27, -.10, .38), (.10, -.15, .25), (-.15, -.16, .26)], .018, c, 10); m.lathe((-.15, -.16, .26), (-1, -.17, .33), [(0, .022), (.06, .04), (.55, .045), (.60, .03), (.62, .02)], c, 16)
    bar(m, (.45, 0, .98), (.45, 0, .90), .025, k, 8); m.tube([(.36, -.36, 1.02), (.42, -.22, 1.05), (.45, 0, .99), (.42, .22, 1.05), (.36, .36, 1.02)], .011, c, 8); [bar(m, (.40, y*.26, 1.035), (.35, y*.38, 1.015), .018, k, 10) for y in (-1, 1)]
    for y in (-1, 1): bar(m, (.42, y*.20, 1.05), (.40, y*.30, 1.24), .006, c, 6); m.lathe((.385, y*.31, 1.26), (1, y*.31, 1.26), [(0, .055), (.02, .05)], k, 14); m.lathe((.56, y*.15, .90), (1, y*.15, .90), [(0, .02), (.05, .024)], M['kandilr'], 10); bar(m, (.10, y*.10, .30), (.10, y*.24, .30), .014, k, 8); bar(m, (-.42, y*.10, .40), (-.42, y*.23, .40), .012, k, 8)
    m.lathe((.50, 0, .93), (1, 0, .93), [(0, .05), (.03, .085), (.10, .092), (.11, .085)], k, 20); m.lathe((.607, 0, .93), (1, 0, .93), [(0, .082), (.008, .05), (.012, .0)], M['headlamp'], 20); m.box((-.90, 0, .74), (.05, .13, .07), M['taillit']); q = quad('numb', (-.925, 0, .60), (0, -1, 0), (0, 0, 1), .22, .07, mats.pic_mat('numW'))
    m.tube([(-.45, .15, .30), (-.45, .17, .62), (-.85, .16, .66), (-.88, .15, .34), (-.45, .15, .30)], .008, c, 6); [bar(m, (-.45-.08*i, .16, .31), (-.45-.08*i, .165, .63), .005, c, 5) for i in range(5)]; bar(m, (-.10, .08, .30), (-.20, .25, .02), .012, k, 8); o = m.obj('herobike', .004); put('herobike', o); q.parent = o
    for n in ('wheelF', 'wheelR'): O[n].parent = o
def neighbours():
    """other hoardings down the highway; one little window in each is somebody's too"""
    O['glow'] = []
    for i, (x, y) in enumerate(((-27, 1.5), (-53, 3.5), (-82, 5.5), (-114, 8), (-150, 11))):
        m = MB(); W, H = 9., 5.06; s = M['steel']; m.lathe((0, 0, -.2), (0, 0, 9), [(0, .5), (8.7, .5)], M['poleblue'], 24); m.box((0, 0, 8.9+H/2), (W+.2, 2.6, H+.15), M['trim']); [bar(m, (a, -1.4, 8.7), (a, -3.2, 8.2), .04, s, 6) for a in (-3, 0, 3)]; [m.box((a, -3.3, 8.25), (.6, .35, .15), M['black']) for a in (-3, 0, 3)]; rz = math.radians(26); o = m.obj(f'nb{i}'); o.location = (x, y, 0); o.rotation_euler = (0, 0, rz)
        mt = mats.pic_mat(f'hb{i % 4+1}', name=f'hb{i}', glow=.0001); q = quad(f'nbq{i}', (0, -1.33, 8.9+H/2), (1, 0, 0), (0, 0, 1), W, H, mt); q.parent = o; wx, wz = (-3.3, 10.15)
        e = mats.em(f'nbw{i}', (1., .66, .28), 0.); g = quad(f'nbg{i}', (wx, -1.36, wz), (1, 0, 0), (0, 0, 1), 1.75, 2.1, M[f'nbw{i}']); g.parent = o; w = MB(); [w.box((wx+a*.5, -1.38, wz), (.11, .05, 2.25), M['white']) for a in (-1.84, 0, 1.84)]; [w.box((wx, -1.38, wz+b*1.09), (1.95, .05, .11), M['white']) for b in (-1, 1)]; w.lathe((wx+.3, -1.37, wz-1.02), (wx+.3, -1.37, 20), [(0, .34), (.66, .30), (.76, .10), (.86, .17), (1.06, .19), (1.20, .05)], M['black'], 12); fr = w.obj(f'nbf{i}'); fr.parent = o; O['glow'].append((g, fr, e.inputs[1], mt))
def brush():
    m = MB(); bar(m, (0, 0, -.30), (0, 0, .55), .014, M['bamboo'], 8); m.box((0, 0, .60), (.22, .05, .07), M['teak']); m.box((0, 0, .68), (.20, .045, .10), M['cream']); put('brush', m.obj('brush'))
    m = MB(); m.lathe((0, 0, 0), (0, 0, 1), [(0, .11), (.26, .14)], M['plasticred'], 20, False); m.lathe((0, 0, .20), (0, 0, 1), [(0, 0), (.001, .13)], M['white'], 20, False); m.tube([(.14*math.cos(a), 0, .25+.15*math.sin(a)) for a in np.linspace(0, math.pi, 12)], .004, M['chrome'], 5); m.cyl((.3, -.5, .09), (.3, .5, .09), .07, M['white'], 14); put('paste', m.obj('paste'))
def build(sc):
    stage.extra_mats(); from mats import pl; pl('flexback', (.62, .60, .56), .5); pl('flexred', (.50, .07, .04), .45); pl('chai', (.42, .17, .05), .2); s = Sh('wetpaste'); M['wetpaste'] = s.out(s.n('ShaderNodeMixShader', {0: s.math('MULTIPLY', .62, s.smooth(s.noise(s.scale(s.pos(), (3., 1, 7)), 1., 3), .30, .70)), 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: s.bsdf((.90, .88, .80), .12, spec=.8)}).outputs[0], False); pl('bikepaint', (.26, .012, .016), .18, spec=.7)
    for n, c in (('kandilr', (.90, .05, .06)), ('kandily', (1., .55, .05))):
        s = Sh(n); d = s.bsdf(c, .8, emit=c, es=.05); M[n] = s.out(d); mats.NIGHTLY.append((d.node.inputs['Emission Strength'], .05, 2.4))
    mats.em('headlamp', (1., .92, .75), 18.); frame(); skins(); ladder(); roof(); planks(); pulley(); home(); stage.tools(); bpy.data.objects.remove(O.pop('stool'), do_unlink=True); stage.rain(); bike(); brush(); h = bpy.data.objects.new('HOARD', None); sc.collection.objects.link(h); O['HOARD'] = h; neighbours(); return O
