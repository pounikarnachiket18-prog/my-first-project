"""Set pieces for the full film: pop-up foliage, jungle path, Pacific map, logo crate, night lighting, American coast."""
from .stage import *
from . import nature as N, props as P
BLUE = '#5f86c8'
def back(t, a, d=.45):
    """0 -> 1 with a small overshoot."""
    u = min(1, max(0, (t-a)/d)); return 0 if u <= 0 else 1+2.4*(u-1)**3+1.4*(u-1)**2
class Pops:
    """Bushes and palms that spring up one after another (or shrink away)."""
    def __init__(s, parent=None, wilt=0): s.k = RF.kit(wilt); s.o = sorted(s.k.objects, key=lambda o: o.name); s.L = []; s.parent = parent
    def add(s, i, loc, sc, t0, rot=None, out=None): o = inst(s.o[i], loc, rot or (0, 0, len(s.L)*2.4), .001, s.parent); s.L.append((o, sc, t0, out)); return o
    def at(s, t):
        for o, sc, t0, out in s.L: k = back(t, t0)*(1-(ease(t, out, out+.3) if out is not None else 0)); o.scale = [max(.001, sc*k)]*3
def night(ship=None, moon=True):
    sky('#0c1a3a', '#33507e', .56, .55, '#6d80a8', seed=5); sun(36, 20, 2.7, '#a9c4ff', .8); set_haze(420, '#22375c')
def dusk(): sky('#5a78b4', '#ffc48a', .54, .95, '#ffd9b8', seed=2); sun(14, -58, 4.6, '#ffbe7a', 1.); set_haze(620, '#f0b48c')
def logo_tex():
    p = os.path.join(ROOT, 'textures', 'logo_crop.png')
    if not os.path.exists(p):
        from PIL import Image; Image.open(os.path.join(ROOT, 'textures', 'justknowit_logo_source.png')).crop((200, 200, 1080, 1080)).save(p)
    return p
def logo_crate(parent, loc, q=.9, rot=0):
    """Red supply crate carrying the channel mark on every side: the brand lives inside the world."""
    g = empty('logocrate', loc, parent); g.rotation_euler = (0, 0, R(rot)); red = mat('craterred', '#b3101c', .16, .6); wd = mat('cratewood', '#8a4a2a', .3, .8); ink(box((q, q, q), (0, 0, q/2), red, .02, parent=g), .012); m = image_mat('logo', logo_tex(), .7); h = q/2+.012; a = q*.42
    for i in range(4):
        o = mesh('decal', [(-a, -h, q/2-a), (a, -h, q/2-a), (a, -h, q/2+a), (-a, -h, q/2+a)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], parent=g); o.rotation_euler = (0, 0, i*math.pi/2)
        for x in (-1, 1): c = ink(box((.09, .05, q+.03), (0, 0, 0), wd, .01, parent=g), .008); c.matrix_local = Matrix.Rotation(i*math.pi/2, 4, 'Z')@Matrix.Translation((x*(q/2-.03), -h, q/2))
    return g
def jungle(seed=4, col=None):
    """Forest path along X, camera on the -Y side. Low light shafts come from the sun between crowns."""
    gx, gy = np.meshgrid(np.linspace(-16, 16, 90), np.linspace(-9, 26, 90), indexing='ij'); H = .10*nfbm_(gx, gy, .5)+.10*np.clip((gy-3)/4, 0, 3)**1.5; n = 90; V = np.stack([gx, gy, H], -1).reshape(-1, 3); mesh('jground', V, [(i*n+j, i*n+n+j, i*n+n+j+1, i*n+j+1) for i in range(n-1) for j in range(n-1)], mat('jungle_floor', '#7d5a3a', .5, .9, scale=.8), smooth=True)
    p = RF.Plant(seed); r = p.r
    for _ in range(150): x = r.uniform(-14, 14); y = r.uniform(1.5, 22); p.put((x, y, .1*max(0, (y-3)/4)**1.5), RF.PALM if r.rand() < .35 else RF.BUSH, r.uniform(1.0, 1.6) if y > 2.6 else r.uniform(.5, .8))
    for _ in range(26): p.put((r.uniform(-12, 12), r.uniform(8, 22), 1), RF.DOME, r.uniform(1.2, 2.2))
    for x in np.arange(-13, 13.5, 1.3): p.put((x+r.uniform(-.3, .3), r.uniform(1.5, 2.2), .05), [6, 7, 8, RF.FERN], r.uniform(.45, .85))
    for x in (-7.5, -3.6, 3.4, 7.2): p.put((x, 3.4+r.rand(), -.4), [0, 1, 3], r.uniform(.8, 1.0))
    for x in (-2.6, 2.7): p.put((x, -2.55, -.35), [RF.FERN, 6], .62)
    return p.done()
def nfbm_(x, y, s): return RF.nfbm(x, y, s, 3, 3)
def pacific_tex():
    """Illustrated Pacific, 115E to 115W. Stylised, not for navigation."""
    p = os.path.join(ROOT, 'textures', 'pacific.png')
    if os.path.exists(p): return p
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    W, H = 2600, 1500; rng = random.Random(3); im = Image.new('RGB', (W, H), '#3c7f80'); d = ImageDraw.Draw(im); F = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'; fnt = lambda z: ImageFont.truetype(F, z) if os.path.exists(F) else ImageFont.load_default(z)
    for _ in range(1500): x = rng.random()*W; y = rng.random()*H; q = rng.random()*80; d.ellipse([x-q, y-q, x+q, y+q], fill=rng.choice(['#3c7f80', '#397a7d', '#418686', '#36757a']))
    im = im.filter(ImageFilter.GaussianBlur(18)); d = ImageDraw.Draw(im); Pp = pac
    for a in range(120, 246, 15): d.line([Pp(a, 62), Pp(a, -20)], fill='#4f9190', width=4)
    for a in range(-15, 61, 15): d.line([Pp(115, a), Pp(245, a)], fill='#4f9190', width=4)
    L = [[(115, 62), (163, 62), (156, 51), (151, 59), (142, 58), (135, 54), (140, 48), (131, 43), (127.5, 40), (129, 36), (126.5, 34.5), (126, 38), (121, 40), (119, 37), (122, 31), (119, 25), (115, 22.5)],
         [(130, 31), (132, 34), (136, 34), (140.5, 35.5), (142, 40), (141, 42), (145, 43.5), (142, 45), (140, 42), (139, 38), (134, 35.8), (130, 33.5)], [(120, 22), (121.6, 25), (121, 22)], [(120, 18.5), (122.2, 18.4), (124, 13.2), (125.5, 11), (126.4, 7), (122.3, 7), (121, 13)], [(115, 5), (118.5, 5), (117, 1), (115, -4)], [(120, 1), (125, 1.4), (121.5, -1), (122.5, -5), (119.6, -5)],
         [(131, -1), (137, -1.8), (145.6, -4.4), (150.6, -10.4), (143.6, -8.4), (138, -8.3), (133, -4)], [(115, -20), (122, -17.6), (130.8, -12), (136, -12.2), (139.6, -17.4), (142.4, -10.8), (147, -20)],
         [(245, 62), (192, 62), (194, 59), (203, 57), (212, 60), (222, 58.5), (231, 52), (236, 48.5), (235.8, 41), (238, 37), (242, 33), (245, 30), (245, 62)]]
    for q in L: q = [Pp(*a) for a in q]; d.polygon([(x+10, y+14) for x, y in q], fill='#2d6468'); d.polygon(q, fill='#dcae4a'); d.line(q+[q[0]], fill='#8a5f22', width=9, joint='curve')
    for lo, la, r in [(204.5, 19.6, 15), (202, 21.3, 11), (200.4, 22, 9), (144.8, 13.5, 11), (145.7, 15.6, 9), (134.5, 7.4, 10), (151.8, 7.4, 10), (158.2, 6.9, 10), (166.6, 19.3, 9), (171, 7.4, 10), (182.6, 28.2, 9), (159, -8, 12), (178, -17.5, 14), (173, 1.5, 9)]: x, y = Pp(lo, la); d.ellipse([x-r, y-r*.8, x+r, y+r*.8], fill='#dcae4a', outline='#8a5f22', width=5)
    t = lambda lo, la, s, z, c='#fbe7b2': d.text(Pp(lo, la), s, font=fnt(z), fill=c, anchor='mm', stroke_width=5, stroke_fill='#2b4a4c')
    t(178, 41, 'PACIFIC OCEAN', 96); t(222.5, 46.5, 'AMERICA', 74); t(134.5, 24, 'PHILIPPINE SEA', 40); t(137.4, 39.4, 'JAPAN', 44)
    d.rectangle([22, 22, W-22, H-22], outline='#8a3b22', width=22); im.save(p); return p
def pac(lon, lat): return ((lon-115)*2600/130, (62-lat)*1500/82)
ROUTE = [(129, 9), (138, 4.5), (150, 3), (163, 6), (174, 13), (187, 21), (201, 29), (216, 35), (228, 37.5), (236.6, 37.6)]
class PacMap:
    """Lit paper map with a model ship that lays a trail of red pins."""
    def __init__(s):
        sky('#6a5a48', '#8a7a62', .9, .5); set_haze(1e6); area((-3, -4, 7), (0, 0, 0), 4, 900, '#ffe6bd'); area((5, 3, 6), (0, 0, 0), 5, 420, '#d8e2ff'); box((17, 11, .1), (0, 0, -.08), planks('maptable', '#7a4a2c', .34, 1.4, vary=.12), .02, uvm=True)
        mesh('map', [(-6.5, -3.75, 0), (6.5, -3.75, 0), (6.5, 3.75, 0), (-6.5, 3.75, 0)], [(0, 1, 2, 3)], image_mat('pacific', pacific_tex(), .85), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); red = mat('pinred', '#d0202c', .1, .4)
        q = [Vector((pac(*a)[0]/200-6.5, 3.75-pac(*a)[1]/200, 0)) for a in ROUTE]; s.pts = []
        for i in range(len(q)-1):
            a, b, c, d = q[max(0, i-1)], q[i], q[i+1], q[min(len(q)-1, i+2)]
            for k in range(12): u = k/12; s.pts.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
        s.pts.append(q[-1]); s.dots = [ink(sphere(.052, p+Vector((0, 0, .03)), red, 12, (1, 1, .6)), .008) for p in s.pts[::2]]
        s.end = ink(lathe([(.01, .02), (.17, .02), (.17, .07), (.12, .07), (.12, .03)], red, 24, None, s.pts[-1]), .01); wd = mat('tokwood', '#7a3f22', .3, .5); sl = mat('toksail', '#f3ead2', .12, .8); s.ship = empty('tokship'); v = [(-.34, -.10), (.14, -.11), (.40, 0), (.14, .11), (-.34, .10)]
        ink(mesh('h', [(p*.85, k*.7, .02) for p, k in v]+[(p, k, .16) for p, k in v], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)]+[(i, (i+1) % 5, 5+(i+1) % 5, 5+i) for i in range(5)], wd, parent=s.ship), .012)
        for x, h in ((-.17, .42), (.04, .52), (.22, .42)): tube([(x, 0, .1), (x, 0, h+.16)], .012, wd, 6, s.ship); ink(mesh('s', [(x+.02, -.17, .22), (x+.02, .17, .22), (x+.05, .13, h+.10), (x+.05, -.13, h+.10), (x+.10, 0, .3)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], sl, parent=s.ship), .010)
    def at(s, k, t):
        n = len(s.pts)-1; f = min(n-.001, max(0, k*n)); i = int(f); p = s.pts[i].lerp(s.pts[i+1], f-i); d = s.pts[i+1]-s.pts[i]; s.ship.location = p; s.ship.rotation_euler = (R(4*math.sin(t*3)), R(3*math.sin(t*2.3)), math.atan2(d.y, d.x))
        for j, o in enumerate(s.dots): q = min(1, max(0, (f-2*j)*.8)); o.scale = [max(.001, q)]*2+[max(.001, q*.6)]
        s.end.scale = [1+.10*math.sin(t*5)]*3; return p
def america():
    """Golden hills, a red suspension bridge and a small harbour town at the end of the voyage."""
    red = mat('gate', '#c8472c', .16, .6); hill = mat('hills', '#b08a3e', .4, .9, scale=.05); grn = mat('hillgreen', '#6f8a3a', .4, .9, scale=.06)
    for x, y, r, h, m in ((-175, 250, 95, 62, hill), (-265, 300, 120, 90, grn), (-110, 330, 90, 48, grn), (180, 255, 100, 56, hill), (275, 310, 125, 84, grn), (120, 340, 85, 42, hill), (0, 520, 260, 50, grn)):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
        for v in bm.verts: v.co *= 1+.22*noise.noise(v.co*1.6+Vector((x, y, 0))*.01)+.07*noise.noise(v.co*5)
        o = from_bm('hill', bm, m, True); o.location = (x, y, -6); o.scale = (r, r*.8, h)
    Y = 236
    for x in (-62, 62):
        for s in (-3.2, 3.2): ink(box((4.2, 2.4, 92), (x, Y+s*1.6, 40), red, .3), .25)
        for z, q in ((30, 3), (50, 2.4), (66, 2.2), (82, 2.4)): box((3.6, 9, q), (x, Y, z), red, .2)
        box((9, 16, 8), (x, Y, 1), mat('pier', '#cfc3ae', .2, .8), .4)
    ink(box((400, 8, 2.4), (0, Y, 24), red, .2), .25)
    for s in (-5, 5):
        cb = lambda x: 27+(84-27)*((abs(x)/62)**2 if abs(x) < 62 else max(0, 1-(abs(x)-62)/88)**1.4); tube([(x, Y+s, cb(x)) for x in np.linspace(-150, 150, 61)], .55, red, 6)
        for x in range(-140, 141, 8): tube([(x, Y+s, 25), (x, Y+s, cb(x))], .14, red, 4)
    rs = random.Random(5); cols = ['#e8d2ae', '#d98a63', '#c9d3cc', '#efe6d2', '#b9684a']
    for i in range(46):
        x = rs.uniform(78, 190); y = 214-rs.random()*16+(x-78)*.05; h = rs.uniform(4, 11); box((rs.uniform(4, 7), 6, h), (x, y, h/2+1), mat('town'+str(i % 5), cols[i % 5], .15, .8), .1)
    box((130, 30, 3), (135, 212, -.2), mat('quay', '#a58a6c', .3, .9), .2)
    city(); harbour(); sign(Y)
def _windows():
    p = os.path.join(ROOT, 'textures', 'windows.png')
    if not os.path.exists(p):
        r = np.random.RandomState(3); a = np.ones((256, 128, 4), np.float32); a[..., :3] = (.60, .42, .32)      # 4 x 8 windows per tile, two thirds of them lit
        for i in range(8):
            for j in range(4): a[i*32+7:i*32+27, j*32+9:j*32+23, :3] = (1., .80, .42) if r.rand() < .62 else (.17, .21, .31)
            a[i*32:i*32+3, :, :3] = (.46, .31, .24)
        im = bpy.data.images.new('win', 128, 256); im.colorspace_settings.name = 'sRGB'; im.pixels.foreach_set(a.ravel()); im.filepath_raw = p; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
    return image_mat('windows', p, .8, .22)
def block(x, y, z, w, d, h, m, cap):
    """One storey-stacked block with real window rows on every side."""
    c = [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]; V = []; F = []; U = []
    for k in range(4):
        (x0, y0), (x1, y1) = c[k], c[(k+1) % 4]; n = len(V); V += [(x+x0, y+y0, z), (x+x1, y+y1, z), (x+x1, y+y1, z+h), (x+x0, y+y0, z+h)]; F.append((n, n+1, n+2, n+3)); q = max(1, round((w if k % 2 == 0 else d)/9)); v_ = max(1, round(h/16)); U += [(0, 0), (q, 0), (q, v_), (0, v_)]
    mesh('tower', V, F, m, uv=U); ink(box((w+.9, d+.9, 1.1), (x, y, z+h+.5), cap, .15), .22)
def city():
    """1940s American skyline: stepped art-deco towers with spires, lit for the evening, on both shores."""
    w = _windows(); cap = mat('cornice', '#d9b98c', .15, .8); br = mat('cornice2', '#a5573c', .18, .8); gold = mat('spire', '#e6b04a', .1, .35, .5); rs = random.Random(11)
    for x, y, b, h, st in ((-122, 262, 26, 66, 3), (-92, 272, 22, 92, 3), (-66, 280, 20, 54, 2), (-40, 292, 24, 104, 3), (-14, 300, 20, 62, 2), (10, 306, 22, 82, 3), (36, 296, 24, 118, 3), (62, 284, 20, 60, 2), (88, 274, 24, 88, 3), (116, 264, 22, 58, 2), (144, 258, 24, 74, 3), (-150, 256, 24, 48, 2)):
        z = 1; f = 1.
        for k in range(st): hh = h*((.55, .28, .17) if st == 3 else (.68, .32))[k]; block(x, y, z, b*f, b*f*.8, hh, w, cap if (x//2) % 2 else br); z += hh+1; f *= .70
        if st == 3: ink(lathe([(b*.15, 0), (b*.11, 3), (.5, 9), (.18, 20), (.01, 21)], gold, 12, loc=(x, y, z)), .16)
    for i in range(34):      # low waterfront rows in front of the towers
        x = -165+i*10+rs.uniform(-2, 2); h = rs.uniform(9, 20); block(x, 246+abs(x)*-.05+rs.uniform(0, 5), 1, rs.uniform(7, 10), 8, h, w, br if i % 3 else cap)
def harbour():
    """Quays, warehouses, three dock cranes and a lighthouse."""
    q = mat('quay', '#a58a6c', .3, .9); brick = mat('brick', '#a34f38', .25, .85, scale=.6); roof = mat('shed', '#4f6b6a', .2, .7); st = mat('crane', '#d9a53a', .15, .5); wh = mat('lwhite', '#f3ead8', .1, .7); rd = mat('lred', '#c23a2c', .1, .6); lamp = mat('lamp2', '#ffe2a0', emit=2.2)
    for sx in (-1, 1):
        box((116, 34, 5), (sx*104, 214, 0), q, .3); ink(box((116, 1.2, 1), (sx*104, 196.6, 2.7), wh, .1), .12)
        for k in range(3):
            x = sx*(66+k*30); ink(box((24, 12, 9), (x, 208, 7), brick, .15), .18); o = mesh('roof', [(-13, -7, 0), (13, -7, 0), (13, 7, 0), (-13, 7, 0), (-13, 0, 5), (13, 0, 5)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], roof); o.location = (x, 208, 11.5)
            for j in range(4): box((3, .3, 4), (x-8+j*5.4, 201.9, 6), mat('doors', '#3f5560', .1, .7))
    for x, a in ((-58, 28), (-92, -20), (84, 160)):
        for dx in (-3, 3):
            for dy in (-3, 3): tube([(x+dx, 199+dy, 2), (x+dx*.4, 199+dy*.4, 27)], .42, st, 6)
        ink(box((6, 5, 4), (x, 199, 28), st, .2), .2); c, s = math.cos(R(a)), math.sin(R(a)); top = (x+26*c, 199-abs(8*s), 48); tube([(x, 199, 29), top], .6, st, 6); tube([(x, 199, 38), top], .16, st, 4); tube([(x, 199, 29), (x, 199, 38)], .4, st, 6); tube([top, (top[0], top[1], 20)], .14, st, 4); box((3.4, 3.4, 3), (top[0], top[1], 18.6), brick, .1)
    g = empty('lighthouse', (47, 176, 0)); ink(lathe([(9, -2), (8, 1.6), (6, 3), (.1, 3)], mat('rocks2', '#8d7a66', .4, .9), 12, g), .15)
    for k in range(5): r0, r1 = 3.2-.28*k, 3.2-.28*(k+1); ink(lathe([(r0, 3+4.4*k), (r1, 3+4.4*(k+1))], wh if k % 2 else rd, 24, g), .12)
    ink(lathe([(2.6, 25), (2.6, 25.8), (1.5, 25.8)], wh, 24, g), .1); lathe([(1.3, 25.8), (1.3, 28.6)], lamp, 16, g); ink(lathe([(1.9, 28.6), (.1, 31)], rd, 16, g), .1)
def sign(Y):
    """The giant AMERICA nameplate slung between the bridge towers."""
    navy = mat('signnavy', '#12295c', .12, .6); gold = mat('signgold', '#f0b93c', .1, .4, emit=.25); wh = mat('signwhite', '#fff6e0', .03, .6, emit=.85); red = mat('gate', '#c8472c', .16, .6); y = Y-9
    for z in (50.2, 73.8): ink(box((124, 2, 1.8), (0, y+1.4, z), red, .2), .22)
    ink(box((104, 1.6, 21), (0, y, 62), navy, .4), .3)
    for z in (52.6, 71.4): box((101, .5, .8), (0, y-1, z), gold, .1)
    for x in (-50.2, 50.2): box((.8, .5, 19.6), (x, y-1, 62), gold, .1)
    o = text('AMERICA', 18.5, (0, y-1.1, 61.7), (R(90), 0, 0), wh, .35); 
    for x in (-45.4, 45.4):      # one white star at each end
        P_ = [(x+(3.2 if k % 2 == 0 else 1.3)*math.sin(k*math.pi/5), y-1.2, 62+(3.2 if k % 2 == 0 else 1.3)*math.cos(k*math.pi/5)) for k in range(10)]; mesh('star', P_, [tuple(range(10))[::-1]], wh)
def potted_palm(parent, loc, s=.42):
    g = empty('pot', loc, parent); ink(lathe([(.01, 0), (.20, 0), (.27, .34), (.30, .36), (.30, .44), (.25, .44), (.24, .38), (.01, .38)], mat('terracotta', '#c4623a', .25, .8), 24, g), .012); o = inst(sorted(RF.kit().objects, key=lambda q: q.name)[2], (0, 0, .42), (0, 0, .6), s*.62, g); return g, o
