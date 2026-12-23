"""Japanese command cabin, chart table, spyglass, small props."""
from .core import *
from .people import cast
def chart_tex():
    """Fictional western-Pacific planning chart (stylised, not for navigation)."""
    p = os.path.join(ROOT, 'textures', 'war_chart.png')
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    W, H = 1600, 1100; rng = random.Random(2); im = Image.new('RGB', (W, H), '#d8c08a'); d = ImageDraw.Draw(im); F = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
    fnt = lambda z: ImageFont.truetype(F, z) if os.path.exists(F) else ImageFont.load_default(z)
    for _ in range(900): x = rng.random()*W; y = rng.random()*H; q = rng.random()*60; d.ellipse([x-q, y-q, x+q, y+q], fill=rng.choice(['#d8c08a', '#d4ba82', '#dcc693', '#d0b67e']))
    im = im.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(im); P = lambda lon, lat: ((lon-112)*W/62, (24-lat)*H/42)
    for a in range(115, 175, 10): d.line([P(a, 24), P(a, -18)], fill='#a88f5c', width=3)
    for a in range(-10, 24, 10): d.line([P(112, a), P(174, a)], fill='#a88f5c', width=3)
    lands = [[(120, 18.5), (122.2, 18.4), (122, 16), (124, 13.5), (123.6, 12.8), (120.8, 13.8), (120, 16)], [(122, 7), (124, 8.5), (126.2, 9), (126.4, 6.8), (125.4, 5.6), (124, 6.4)], [(123, 11), (125, 12), (125.2, 10.2), (123.3, 9.4)],
        [(131, -1), (134.5, -.8), (137, -1.8), (141, -2.6), (145.6, -4.4), (147.5, -6), (150.6, -10.4), (147, -9.6), (143.6, -8.4), (141, -9.1), (138, -8.3), (138, -5.6), (133, -4)], [(148.4, -5.6), (152.2, -4.2), (151.8, -5.6), (149.6, -6.3)], [(119, 1), (120.8, 1.2), (125, 1.4), (121, .4), (121, -1), (123, -1), (121.6, -2), (122.4, -4.6), (120.4, -5.4), (119.4, -3.4)],
        [(112, -18), (112, -17.8), (122, -17.6), (124, -16), (128, -14.6), (130.8, -12.2), (136, -12.2), (136, -15), (139.6, -17.4), (141, -16), (142.4, -10.8), (145.4, -15), (146.4, -18)]]
    for L in lands: q = [P(*a) for a in L]; d.polygon(q, fill='#8d9a58'); d.line(q+[q[0]], fill='#4d4a2c', width=6, joint='curve')
    for lon, lat in [(144.8, 13.5), (145.7, 15.2), (134.5, 7.4), (138.1, 9.5), (151.8, 7.4), (158.2, 6.9), (163, 5.3), (171, 7.1), (157, -7), (159.8, -9), (161, -9.6), (166.6, 19.3)]: x, y = P(lon, lat); d.ellipse([x-12, y-9, x+12, y+9], fill='#8d9a58', outline='#4d4a2c', width=4)
    rt = [P(*a) for a in ((136, 5), (141, 3.8), (147, 4.2), (153, 3), (160, 5.4), (167, 9), (173, 14))]
    for a, b in zip(rt, rt[1:]):
        for k in range(0, 10, 2): d.line([a[0]+(b[0]-a[0])*k/10, a[1]+(b[1]-a[1])*k/10, a[0]+(b[0]-a[0])*(k+1.2)/10, a[1]+(b[1]-a[1])*(k+1.2)/10], fill='#b3282d', width=13)
    x, y = rt[0]; d.line([x-26, y-26, x+26, y+26], fill='#b3282d', width=12); d.line([x-26, y+26, x+26, y-26], fill='#b3282d', width=12)
    for q in (90, 170): x, y = P(148, 4); d.ellipse([x-q, y-q, x+q, y+q], outline='#1b2434', width=7)
    d.text(P(151, 21), 'PACIFIC OCEAN', font=fnt(54), fill='#4d4a2c'); d.text(P(120, 21.6), 'PHILIPPINES', font=fnt(32), fill='#4d4a2c'); d.text(P(138.6, -5.9), 'NEW GUINEA', font=fnt(32), fill='#33311d'); d.text(P(125.5, -15.6), 'AUSTRALIA', font=fnt(44), fill='#33311d')
    d.rectangle([18, 18, W-18, H-18], outline='#4d4a2c', width=8); im.save(p); return p
def command_room():
    """Dark timber war-cabin: chart table, lantern, sea windows. Camera looks towards +Y."""
    wd = planks('jwood', '#4a2c20', .5, 3, vary=.15); fl = planks('jfloor', '#5b3826', .3, 3.5, vary=.15); tr = mat('jtrim', '#231519', .25, .45); br = mat('gold', '#e6a92c', .2, .3, .55); red = mat('jred', '#8c2620', .25, .7)
    box((9, 7, .1), (0, 0, -.05), fl, uvm=True); box((9, .15, 3.6), (0, 2.4, 1.8), wd, uvm=True); box((.15, 7, 3.6), (-3.4, 0, 1.8), wd, uvm=True); box((.15, 7, 3.6), (3.4, 0, 1.8), wd, uvm=True)
    for x in (-3.2, -1.75, 1.75, 3.2): ink(box((.2, .2, 3.6), (x, 2.28, 1.8), tr, .02), .012)
    for z in (.9, 2.95): ink(box((7, .16, .16), (0, 2.28, z), tr, .02), .012)
    sea, t = newmat('seaview'); uv = t.node('ShaderNodeTexCoord').outputs['UV']; s = t.node('ShaderNodeSeparateXYZ'); t.set(s.inputs[0], uv); e = t.node('ShaderNodeEmission'); t.set(e.inputs[0], t.ramp(s.outputs[1], [(0, hx('#123f63')), (.42, hx('#2f7d9d')), (.44, hx('#f2b27a')), (.7, hx('#c66d62')), (1, hx('#5a4a78'))])); e.inputs[1].default_value = 1.15; finish(t, e.outputs[0])
    for x in (-2.48, 2.48):
        mesh('v', [(x-.55, 2.31, 1.15), (x+.55, 2.31, 1.15), (x+.55, 2.31, 2.6), (x-.55, 2.31, 2.6)], [(0, 1, 2, 3)], sea, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        for zz in (1.15, 1.63, 2.12, 2.6): box((1.15, .06, .05), (x, 2.27, zz), tr)
        for xx in (-.55, -.18, .18, .55): box((.05, .06, 1.5), (x+xx, 2.27, 1.87), tr)
    ink(box((2.5, .04, 1.7), (0, 2.22, 1.95), mat('cloth_banner', '#ece4d2', .18, .9)), .012); d = lathe([(.01, 0), (.52, 0), (.52, .02), (.01, .02)], mat('disc', '#c9242b', .12, .6), 48, None, (0, 2.19, 1.95)); d.rotation_euler = (R(90), 0, 0)
    ink(box((2.7, .08, .08), (0, 2.2, 2.82), tr, .02), .01)
    # chart table
    ink(box((2.9, 1.35, .10), (0, -.15, .80), planks('jtable', '#7a4a2c', .34, 3, vary=.12), .02, uvm=True), .012); [ink(box((.13, .13, .76), (x, y, .38), tr, .02), .01) for x in (-1.3, 1.3) for y in (-.7, .4)]
    m = image_mat('chart', chart_tex(), .9); mesh('chart', [(-1.05, -.72, .862), (1.05, -.72, .862), (1.05, .42, .862), (-1.05, .42, .862)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    def ship(x, y, c, a=0):
        g = empty('tok', (x, y, .866)); g.rotation_euler = (0, 0, a); v = [(-.09, -.026), (.05, -.026), (.10, 0), (.05, .026), (-.09, .026)]; ink(mesh('h', [(p, q, 0) for p, q in v]+[(p*1.1, q*1.2, .035) for p, q in v], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)]+[(i, (i+1) % 5, 5+(i+1) % 5, 5+i) for i in range(5)], c, parent=g), .005); ink(box((.05, .025, .05), (-.01, 0, .055), c, .004, parent=g), .004)
    for x, y, a in ((.42, .12, .4), (.55, -.02, .4), (.32, -.12, .4)): ship(x, y, red, a)
    ship(-.24, -.24, mat('trimblue', '#234a86', .25, .5), .1)
    # divider, cups, rolled charts
    tube([(.75, -.45, .87), (.80, -.30, .90), (.90, -.42, .87)], .008, br, 6); [ink(tube([(-1.32, -.55+i*.09, .89+.03*(i % 2)), (-1.18, .25+i*.05, .89+.03*(i % 2))], .035, mat('paperroll', '#e2d2a6', .2, .9), 10), .006) for i in range(3)]
    lathe([(.03, 0), (.045, .01), (.05, .07), (.045, .07), (.03, .012)], mat('cup', '#5e8f8a', .2, .3), 16, None, (1.2, -.05, .85))
    # hanging lantern
    tube([(0, -.1, 3.6), (0, -.1, 3.0)], .012, tr, 6); ink(lathe([(.05, .52), (.20, .46), (.22, .42)], tr, 20, None, (0, -.1, 2.52)), .01); lathe([(.13, .02), (.17, .12), (.17, .32), (.13, .42)], mat('lampglow', '#ffcf7a', .05, .4, emit=3), 16, None, (0, -.1, 2.52)); ink(lathe([(.18, 0), (.18, .04)], tr, 20, None, (0, -.1, 2.50)), .01)
    l = bpy.data.lights.new('lamp', 'POINT'); l.energy = 150; l.color = (1, .72, .40); l.shadow_soft_size = .16; link(bpy.data.objects.new('lamp', l)).location = (0, -.1, 2.36)
def spyglass(p, hand='r', aim_=(0, -1, .1)):
    br = mat('gold', '#e6a92c', .2, .3, .55); dk = mat('leather', '#4a2a1c', .3, .6); g = empty('spy', parent=p.root); d = Vector(aim_).normalized(); g.location = p.hands[hand]+Vector((0, -.012, .03)); g.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    ink(lathe([(.026, -.16), (.026, 0), (.024, .01)], dk, 16, g), .005); ink(lathe([(.032, 0), (.032, .15), (.030, .16)], br, 16, g), .005); ink(lathe([(.040, .15), (.040, .32), (.046, .33), (.046, .36), (.03, .36)], dk, 16, g), .005); return g
def branch_in_hands(p, hand='r', s=.7, wilt=0):
    from .nature import masters
    b = inst(masters(wilt)['branch'], p.hands[hand]+Vector((0, -.03, -.12)), (R(18), R(8), .4), s, p.root); return b
