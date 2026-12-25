"""Small things that make places believable: firewood, icicles, chilli strings, laundry, signs, garlands, playground, walls, orchards."""
from base import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = KON + "/assets/fonts/"; SG = OUT + "signs/"; os.makedirs(SG, exist_ok=True)
F = lambda s, w=800: ImageFont.truetype(FD + f"mukta-dev-{w}.ttf", s, layout_engine=ImageFont.Layout.RAQM)
SHOPS = [("शर्मा जनरल स्टोर", "किराना · राशन · मसाले", (150, 28, 22), (250, 236, 200)), ("हिमाचल ऊन भंडार", "शॉल · टोपी · स्वेटर", (18, 66, 112), (248, 240, 220)), ("ठाकुर चाय वाला", "गरम चाय · मैगी · समोसा", (222, 158, 28), (70, 18, 12)), ("देवभूमि फल मंडी", "ताज़े सेब · संतरे · अखरोट", (22, 92, 52), (250, 242, 214)), ("नेगी मिठाई घर", "जलेबी · लड्डू · बर्फी", (178, 44, 92), (252, 240, 222)), ("मनाली हार्डवेयर", "रस्सी · बर्तन · औज़ार", (58, 62, 70), (244, 206, 60))]
def weather(im, seed, amt=.35):
    """Sun-faded, chipped enamel paint."""
    g = np.random.default_rng(seed); w, h = im.size; a = np.asarray(im.convert("RGB")).astype(float); n = sum(np.asarray(Image.fromarray((g.random((max(2, h // s), max(2, w // s))) * 255).astype(np.uint8)).resize((w, h), 3)).astype(float) / 255 / (i + 1) for i, s in enumerate((60, 16, 4))) / 1.83
    a = a * (.80 + .3 * n[..., None]); m = np.clip((n - .69) * 9, 0, 1)[..., None] * amt * 2; dr = np.asarray(Image.fromarray((g.random((2, w // 5)) * 255).astype(np.uint8)).resize((w, h), 2)).astype(float)[..., None] / 255; a = a * (1 - .16 * dr); a = a * (1 - m) + np.array([96, 74, 58]) * m; return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def sign(name, a, b, bg, fg, w=1536, h=360):
    p = SG + name + ".png"; im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im); d.rectangle([12, 12, w - 12, h - 12], outline=fg, width=7); s = 170
    while d.textlength(a, font=F(s), language="hi") > w * .88: s -= 6
    d.text((w / 2, h * .40), a, font=F(s), fill=fg, anchor="mm", language="hi"); d.text((w / 2, h * .80), b, font=F(70, 600), fill=fg, anchor="mm", language="hi"); weather(im, len(a)).save(p); return p
def board(name, path, C_=None):
    k = M("SIGN_" + name, rough=.55, Coat_Weight=.15); k.base(k.tex(path, vec=k.coord("UV"), ext='EXTEND').outputs[0]); return k.m
def quad(name, mat, P, C):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in P], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap"); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(mat); o = bpy.data.objects.new(name, me); C.objects.link(o); return o
def _bloom():
    """Unit blossom: four rings of cupped petals, tight in the middle and open at the rim."""
    V = []; F = []
    for k, (n, tilt, L, w) in enumerate(((4, 1.25, .50, .34), (6, .95, .72, .40), (8, .55, .92, .42), (9, .12, 1.0, .40))):
        for i in range(n):
            a = 2 * math.pi * (i + .5 * k + .13 * (i % 2)) / n; u = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-math.sin(a), math.cos(a), 0)); q = lambda r, s, h: tuple(u * (r * math.cos(tilt)) + t * s + Vector((0, 0, r * math.sin(tilt) + h))); b = len(V); V += [q(.06, 0, 0), q(L * .62, -w * .5, .07), q(L * .70, 0, -.02), q(L * .62, w * .5, .07), q(L, -w * .22, .02), q(L, w * .22, .02)]; F += [(b, b + 2, b + 1), (b, b + 3, b + 2), (b + 1, b + 2, b + 4), (b + 2, b + 5, b + 4), (b + 2, b + 3, b + 5)]
    return np.array(V), F
BLOOM = _bloom()
def flower(B, p, r, g, out=None):
    d = Vector(out if out is not None else g.normal(0, 1, 3)).normalized() + Vector(g.normal(0, .35, 3)); m = np.array(d.to_track_quat('Z', 'Y').to_matrix()); a = g.uniform(0, 6.3); c, s = math.cos(a), math.sin(a); V = BLOOM[0] * np.array([1, 1, g.uniform(.7, 1.05)]); V = np.stack([V[:, 0] * c - V[:, 1] * s, V[:, 0] * s + V[:, 1] * c, V[:, 2]], 1); B.add([tuple(v) for v in (V * r) @ m.T + np.array(p)], BLOOM[1])
_g = np.random.default_rng(77)
def leafy(B, p, r, g):
    for _ in range(3): d = Vector(g.normal(0, 1, 3)).normalized(); t = d.cross(Vector((.3, .2, 1))).normalized(); p = Vector(p); B.add([p, p + d * r * 1.0 + t * r * .45, p + d * r * 2.1, p + d * r * 1.0 - t * r * .45], [(0, 1, 2), (0, 2, 3)])
def garland(K, a, b, sag=.35, n=26, r=.045, drop=0):
    a, b = Vector(a), Vector(b)
    for i in range(n + 1): t = i / n; p = a.lerp(b, t) - Vector((0, 0, 4 * sag * t * (1 - t))); flower(K["marigold"], p, r * 1.35, _g) if i % 5 else leafy(K["leaf"], p, r * .8, _g)
    if drop:
        for i in range(0, n + 1, 5):
            p = a.lerp(b, i / n) - Vector((0, 0, 4 * sag * (i / n) * (1 - i / n)))
            for q in range(drop): flower(K["marigold2" if q % 2 else "marigold"], p - Vector((0, 0, r * 1.5 * (q + 1))), r * 1.2, _g)
def cloth_line(K, a, b, g, n=7):
    a, b = Vector(a), Vector(b); K["rope"].path([a.lerp(b, t) - Vector((0, 0, .5 * t * (1 - t))) for t in np.linspace(0, 1, 9)], .008, 4); d = (b - a).normalized(); s = Vector((-d.y, d.x, 0))
    for i in range(n):
        t = (i + .5) / n; c = a.lerp(b, t) - Vector((0, 0, .5 * t * (1 - t))); w = g.uniform(.38, .75) * (b - a).length / n; h = g.uniform(.55, 1.05); V = []; m = 7; r = 6
        for j in range(r + 1):
            for q in range(m + 1): u = q / m - .5; v = j / r; V.append(c + d * (u * w * 1.3) + Vector((0, 0, -v * h)) + s * (.055 * math.sin(u * 13 + i) * (v + .15) + .10 * v * v))
        K[("cloth0", "white", "cloth2", "cloth5", "cloth4", "trimY", "blue")[int(g.integers(7))]].add(V, [(j * (m + 1) + q, j * (m + 1) + q + 1, (j + 1) * (m + 1) + q + 1, (j + 1) * (m + 1) + q) for j in range(r) for q in range(m)])
def drift(K, w, l, g, z0=-.02):
    """Snow banked against the walls so nothing meets the ground in a hard line."""
    for sx, sy, L in ((1, 0, l), (-1, 0, l), (0, 1, w), (0, -1, w)):
        n = int(L / .8)
        for i in range(n): u = (i + .5) / n * L - L / 2 + g.uniform(-.2, .2); r = g.uniform(.35, .75); K["snow"].ball((sx * (w / 2 + .25) or u, sy * (l / 2 + .25) or u, z0), r, 9, 6, (1.15, 1.15, g.uniform(.28, .55)))
def icicles(K, p0, p1, g, n):
    for i in range(n): p = Vector(p0).lerp(Vector(p1), g.random()); h = g.uniform(.08, .42) * g.uniform(.5, 1.); K["ice"].tube(p, p - Vector((0, 0, h)), .018, .002, 6)
def house(K, w, l, floors, shop, seed, trim, z=.6, h1=2.7):
    g = np.random.default_rng(seed + 900); top = z + h1; ov = .35; W, Ln = w + 2 * ov, l + 2 * ov; drift(K, w + .4, l + .4, g) if not shop else None
    if floors > 1:
        ez = top + .18 + 2.5 - .62; ex = W / 2 + 1.45
        for s in (1, -1): icicles(K, (s * ex, -Ln / 2 - 1, ez + .02), (s * ex, Ln / 2 + 1, ez + .02), g, 34)
        for s in (1, -1):                                        # rafter tails under the eaves
            for i in range(int(Ln / .7)): y = -Ln / 2 + .35 + i * .7; K["dark"].box((s * (W / 2 + .75), y, ez + .22), (1.5, .09, .12), Matrix.Rotation(s * .48, 3, 'Y'))
        q = W / 2 + .97; bz = top + 1.06
        for i in range(0 if shop else 5):                        # chilli and maize strings hung from the balcony beam
            y = -Ln / 2 + .8 + i * .36; m = "chilli" if i % 2 else "maize"
            for j in range(9): K[m].ball((-W / 2 - .80, y + g.uniform(-.04, .04), top + 2.42 - j * .085), .05, 6, 5, (.8, .8, 1.5))
        for i in range(4):                                       # tin pots with winter greens on the rail
            y = Ln / 2 - .5 - i * .62; K[("trimR", "gold", "trimB", "trimY")[i]].tube((-q, y, bz + .04), (-q, y, bz + .24), .085, .11, 10)
            for j in range(9): K["leaf"].ball((-q + g.uniform(-.09, .09), y + g.uniform(-.09, .09), bz + .30 + g.uniform(0, .14)), .045, 5, 4)
        for i in range(0 if shop else 3):                        # blankets airing over the balcony rail
            y = -.9 + i * .95 + g.uniform(-.1, .1); V = []; ww = g.uniform(.6, .85)
            for a_, h_ in ((.05, -.42), (.06, -.03), (0, .03), (-.07, -.03), (-.09, -.45), (-.10, -g.uniform(.65, .95))):
                for u in np.linspace(-.5, .5, 6): V.append((-q + a_ + .015 * math.sin(u * 17 + i), y + u * ww, bz + .06 + h_ + .02 * math.sin(u * 9)))
            K[("cloth0", "cloth2", "cloth5", "white", "cloth1")[int(g.integers(5))]].add(V, [(r * 6 + c, r * 6 + c + 1, r * 6 + c + 7, r * 6 + c + 6) for r in range(5) for c in range(5)])
        for y in (-Ln / 2 + 1.2, Ln / 2 - 1.2): K["dark"].box((-W / 2 - .06, y, top + 1.35), (.10, .95, 2.1)); K[trim].box((-W / 2 - .12, y, top + 1.30), (.05, .75, 1.85)); K["gold"].ball((-W / 2 - .17, y + .28, top + 1.25), .035, 7, 5)
        if seed % 2: c = Vector((W / 2 - .3, -Ln / 2 - .7, top + 3.3)); K["metal"].tube(c - Vector((0, 0, .7)), c, .025); K["metal"].ball(c + Vector((.12, -.1, .12)), .42, 16, 8, (1, .35, 1))
        K["metal"].tube((W * .25, Ln * .2, top + 3), (W * .25, Ln * .2, top + 5.3), .08); K["metal"].tube((W * .25, Ln * .2, top + 5.36), (W * .25, Ln * .2, top + 5.5), .17, .02, 10)
    if not shop:
        for r in range(7):                                       # split firewood stacked against the wall
            for i in range(16): y = l / 2 + .32; x = -w * .42 + i * .155 + (r % 2) * .07; K["dark" if g.random() < .5 else "wood"].tube((x, y - .22, .28 + r * .135), (x, y + .24, .28 + r * .135), g.uniform(.055, .075), None, 7); K["cutwood"].tube((x, y + .24, .28 + r * .135), (x, y + .246, .28 + r * .135), .055, None, 7)
        K["snow"].box((-w * .42 + 1.2, l / 2 + .34, 1.24), (2.7, .62, .10)); y = l * .2
        for j in range(3): K["dark"].box((-w / 2 - .09, y, z + .4 + j * .62), (.04, .85, .06))
        K["gold"].ball((-w / 2 - .12, y - .38, z + 1.0), .045, 8, 6); K["lamp"].ball((-w / 2 - .22, y + .85, z + 2.0), .07, 8, 6); garland(K, (-w / 2 - .16, y - .65, z + 2.05), (-w / 2 - .16, y + .65, z + 2.05), .14, 18, .035, 3)
        for i in range(3): c = (-w / 2 - .5 - .25 * i, y - 1.35 - .1 * i, .42 - .06 * i); K[("gold", "metal", "trimB")[i]].ball(c, .17, 12, 8, (1, 1, .9)); K["dark"].tube((c[0], c[1], c[2] + .12), (c[0], c[1], c[2] + .20), .09, .12, 10)
        K["wood"].tube((-w / 2 - .20, -l * .42, .3), (-w / 2 - .06, -l * .42, 1.75), .02); K["metal"].box((-w / 2 - .22, -l * .42, .34), (.05, .30, .34), Matrix.Rotation(.2, 3, 'Y'))
    else:
        x = -w / 2 - .95
        for i in range(3): y = l * .40 - i * .5; K["sack"].ball((x - .2, y, .36), .27, 12, 8, (1, 1, 1.15)); K[("leaf", "maize", "chilli")[i]].ball((x - .2, y, .60), .20, 12, 6, (1, 1, .35))
        for i in range(3): K["wood"].box((x - .15 + g.uniform(-.05, .05), -l * .40 + g.uniform(-.05, .05), .22 + i * .34), (.5, .62, .30), Matrix.Rotation(g.uniform(-.15, .15), 3, 'Z'))
        for i in range(12):                                      # things hanging from the shop beam
            y = -l * .40 + i * l * .8 / 11; p = Vector((-w / 2 - .30, y, z + 2.12)); k = (i + seed) % 4; K["rope"].tube(p + Vector((0, 0, .3)), p, .006, None, 4)
            if k == 0: K["metal"].ball(p - Vector((0, 0, .14)), .13, 12, 8, (1, 1, .85))
            elif k == 1: [K["chilli"].ball(p - Vector((0, 0, .06 * j)), .035, 5, 4) for j in range(8)]
            elif k == 2: K["cloth" + str((i + seed) % 6)].box(p - Vector((0, 0, .22)), (.05, .30, .46))
            else: K["wood"].ball(p - Vector((0, 0, .13)), .14, 10, 7, (1, 1, .6))
        K["metal"].tube((-w / 2 - .55, .1, z + 1.9), (-w / 2 - .55, .1, z + 1.35), .008); K["metal"].tube((-w / 2 - .55, -.18, z + 1.35), (-w / 2 - .55, .38, z + 1.35), .014); [K["metal"].ball((-w / 2 - .55, e, z + 1.08), .13, 12, 6, (1, 1, .3)) for e in (-.18, .38)]
def shop_sign(C, w, l, seed, z=.6, h1=2.7):
    a, b, bg, fg = SHOPS[seed % 6]; m = board(f"shop{seed}", sign(f"shop{seed}", a, b, bg, fg)); x = -w / 2 - 1.42; y = l * .37; z0 = z + h1 + .22
    return quad(f"SGN{seed}", m, [(x, y, z0), (x, -y, z0), (x + .14, -y, z0 + .82), (x + .14, y, z0 + .82)], C)
def temple(K):
    g = np.random.default_rng(5)
    for sx in (1, -1):
        for zz, r in ((4.4, .10), (2.2, .08)): K["gold"].tube((sx * 2.6, -5.6, zz), (sx * 2.6, -5.6, zz + .10), .32 + r, None, 16)
        garland(K, (sx * 2.6, -5.9, 4.6), (sx * 2.6, -2.7, 4.6), .5, 34, .06, 3)
        for s_ in range(5): z = 1.25 - .22 * s_; K["clay"].ball((sx * 1.95, -8.2 - .4 * s_, z), .09, 10, 6, (1, 1, .5)); K["flame"].ball((sx * 1.95, -8.2 - .4 * s_, z + .09), .032, 6, 6, (1, 1, 2.1))
        K["stone2"].tube((sx * 3.6, -7.2, 1.2), (sx * 3.6, -7.2, 1.55), .55, .45, 16); K["stone2"].tube((sx * 3.6, -7.2, 1.55), (sx * 3.6, -7.2, 4.0), .24, .17, 12)
        for j in range(5):
            for a in range(6): c = (sx * 3.6 + .36 * math.cos(a * 1.047 + j * .5), -7.2 + .36 * math.sin(a * 1.047 + j * .5), 2.0 + j * .42); K["stone2"].ball(c, .085, 7, 5, (1, 1, .6)); K["flame"].ball((c[0], c[1], c[2] + .08), .025, 5, 5, (1, 1, 2))
        for q in range(4):                                       # little replica spires on the corners
            c = Vector((sx * 3.25, 1.6 + (-3.2, 3.2)[q % 2], 5.7 + (q // 2) * 0)); [K["stone2"].tube(c + Vector((0, 0, .22 * j - .1)), c + Vector((0, 0, .22 * j + .12)), .62 * (1 - (j / 9) ** 2) + .10, None, 12) for j in range(9)]; K["gold"].ball(c + Vector((0, 0, 2.1)), .13, 10, 7)
        for j in range(3): K["rope"].box((sx * 3.22, .2 + j * 1.4, 3.6), (.06, .8, 1.7)); K["stone2"].box((sx * 3.27, .2 + j * 1.4, 4.55), (.16, 1.05, .16)); K["stone2"].ball((sx * 3.27, .2 + j * 1.4, 3.35), .26, 12, 9, (.5, .8, 1.7))
    garland(K, (-2.6, -5.85, 4.55), (2.6, -5.85, 4.55), .7, 58, .07, 5); garland(K, (-1.0, -1.72, 4.25), (1.0, -1.72, 4.25), .35, 26, .05, 3)
    for i in range(9): x = -2.0 + i * .5; K["rope"].tube((x, -5.6, 4.85), (x, -5.6, 4.5), .008); K["gold"].tube((x, -5.6, 4.5), (x, -5.6, 4.27), .035, .105, 12); K["gold"].ball((x, -5.6, 4.25), .03, 6, 5)
    for i in range(7): z = 1.7 + i * .62; [K["stone2"].box((0, 1.6, z), (6.4 + .28 * (i in (0, 6)) + .12, 6.4 + .28 * (i in (0, 6)) + .12, .10))]
    for i in range(22): a = i / 21 * 5.8 - 2.9; K["stone2"].ball((a, -1.70, 5.45), .11, 8, 6)
    b = Vector((0, -6.9, 1.62)); K["stone2"].box(b, (.9, 1.3, .24)); K["dstone"].ball(b + Vector((0, .1, .46)), .42, 16, 10, (.75, 1.25, .75)); K["dstone"].ball(b + Vector((0, .1, .80)), .20, 12, 8); K["dstone"].ball(b + Vector((0, .62, .78)), .22, 12, 9, (.8, 1.1, 1)); [K["dstone"].tube(b + Vector((s * .10, .62, .95)), b + Vector((s * .16, .66, 1.14)), .035, .01) for s in (1, -1)]; garland(K, b + Vector((-.3, .42, .72)), b + Vector((.3, .42, .72)), .2, 14, .035)
    for i in range(9): x = 2.6 + (i % 3) * .28; y = -9.6 - (i // 3) * .34; [K[("dark", "chilli", "trimB")[i % 3]].box((x + d, y, .10), (.09, .25, .05), Matrix.Rotation(g.uniform(-.4, .4), 3, 'Z')) for d in (0, .11)]
    for i in range(40): a = i / 40 * 2 * math.pi; x, y = 6.35 * max(-1, min(1, 1.35 * math.cos(a))), 7.3 * max(-1, min(1, 1.35 * math.sin(a))); K["stone2"].box((x, y, 1.45), (.24, .24, .75)) if not (abs(x) < 2.5 and y < 0) else None
    K["metal"].tube((-1.35, -2.0, 1.6), (-1.35, -2.0, 4.0), .03); [K["metal"].tube((-1.35 + d, -2.0, 3.75), (-1.35 + d * 1.3, -2.0, 4.35 - abs(d)), .025, .006) for d in (-.22, 0, .22)]; K["metal"].tube((-1.57, -2.0, 3.75), (-1.13, -2.0, 3.75), .025)
    for i in range(16): t = i / 15; p = Vector((.9, 2.6, 21.0)).lerp(Vector((5.5, -6.5, 5.6)), t) - Vector((0, 0, 3.2 * t * (1 - t))); K[("cloth1", "trimR", "trimY")[i % 3]].add([p, p + Vector((.18, -.36, -.18)), p + Vector((.1, -.15, -.62))], [(0, 1, 2)])
def school(K, C):
    g = np.random.default_rng(6); x = -4.02
    for i in range(9): K["lamp"].ball((-5.4, -14 + i * 3.5, 3.75), .06, 7, 5)
    for i in range(46): y = -16 + i * .70; K["trimY" if i % 2 else "trimB"].box((x - .03, y, 1.80), (.05, .35, .10))
    for i in range(17): K["dark"].box((-6.2, -16 + i * 2, 1.05), (.10, .10, .75)); 
    K["trimB"].box((-6.2, 9.2, 1.40), (.09, 13.5, .08)); K["trimB"].box((-6.2, -9.2, 1.40), (.09, 13.5, .08)); K["snow"].box((-6.2, 9.2, 1.46), (.12, 13.5, .05)); K["snow"].box((-6.2, -9.2, 1.46), (.12, 13.5, .05)); icicles(K, (-6.45, -17, 3.45), (-6.45, 17, 3.45), g, 110)
    for i in range(18):                                          # satchels on pegs, tiny shoes below
        y = -13.2 + i * 1.5; 
        if abs((y + 14) % 12 - 4) < 1: continue
        c = ("chilli", "trimB", "trimG", "cloth1", "cloth5")[i % 5]; K[c].box((x - .16, y, 1.35), (.17, .32, .38)); K["dark"].box((x - .26, y, 1.28), (.04, .22, .18)); [K["dark" if i % 2 else "trimR"].box((-4.75, y + d, .80), (.20, .075, .07)) for d in (0, .10)]
    K["gold"].tube((-5.9, 2.0, 3.05), (-5.9, 2.0, 3.10), .26, None, 20); K["rope"].tube((-5.9, 2.0, 3.4), (-5.9, 2.0, 3.1), .01)
    K["dark"].box((x - .05, -9.9, 2.25), (.06, 2.3, 1.35)); K["wood"].box((x - .04, -9.9, 2.25), (.05, 2.45, 1.5))
    Y = -13                                                      # playground is in front (-x)
    K["metal"].tube((-11, -9, 3.0), (-11, -4, 3.0), .06)
    for y in (-9, -4): [K["trimB"].tube((-11, y, 3.0), (-11 + d, y, -.1), .05) for d in (1.1, -1.1)]
    for i in range(2): y = -7.6 + i * 2.2; sw = .5 * (1 if i else -.7); [K["rope"].tube((-11, y + d, 3.0), (-11 + sw, y + d, .62), .012) for d in (-.25, .25)]; K["trimR"].box((-11 + sw, y, .60), (.26, .62, .05))
    K["trimY"].box((-13.2, 6.0, 1.05), (.7, 3.6, .06), Matrix.Rotation(-.55, 3, 'X')); [K["trimR"].box((-13.2 + d, 6.0, 1.18), (.05, 3.6, .22), Matrix.Rotation(-.55, 3, 'X')) for d in (-.36, .36)]; K["trimB"].box((-13.2, 7.9, 1.98), (.8, .8, .07))
    for d in (-.36, .36): K["trimB"].tube((-13.2 + d, 8.3, 0), (-13.2 + d, 8.3, 2.8), .035); K["trimB"].tube((-13.2 + d, 7.5, 0), (-13.2 + d, 7.5, 2.8), .035)
    for i in range(7): K["metal"].tube((-13.56, 8.45 + i * .06 * 0, .25 + i * .26), (-12.84, 8.45, .25 + i * .26), .02)
    K["trimG"].box((-17, -2, .72), (.24, 3.4, .07), Matrix.Rotation(.22, 3, 'X')); K["metal"].tube((-17.2, -2, .3), (-16.8, -2, .3), .12); K["trimR"].tube((-17, -2, 0), (-17, -2, .7), .08)
    c = Vector((-9.4, 12.5, 0)); [K["snow"].ball(c + Vector((0, 0, h)), r, 18, 12) for h, r in ((.42, .55), (1.12, .40), (1.66, .27))]; K["orange"].tube(c + Vector((-.24, 0, 1.66)), c + Vector((-.55, 0, 1.62)), .045, .005); [K["dark"].ball(c + Vector((-.24, d, 1.76)), .032, 6, 5) for d in (-.09, .09)]; [K["dark"].ball(c + Vector((-.38, 0, 1.0 + .16 * i)), .03, 6, 5) for i in range(3)]; K["chilli"].tube(c + Vector((0, 0, 1.40)), c + Vector((0, 0, 1.50)), .27, .24, 16); K["trimB"].tube(c + Vector((0, 0, 1.84)), c + Vector((0, 0, 2.02)), .22, .15, 14); [K["dark"].tube(c + Vector((0, s * .35, 1.2)), c + Vector((-.1, s * .95, 1.5)), .02, .01) for s in (1, -1)]
    for d in (-.13, 0, .13): K["wood"].tube((-20, d - 6, 0), (-20, d - 6, .72), .02)
    K["cutwood"].box((-15.2, -10.6, .12), (.11, .62, .05), Matrix.Rotation(.5, 3, 'Z')); K["chilli"].ball((-15.6, -9.8, .06), .04, 8, 6); K["trimR"].ball((-14.5, 1.2, .13), .13, 14, 10); K["white"].ball((-14.5, 1.2, .135), .129, 14, 10, (1, .35, 1.01))
    n = 30                                                       # low boundary wall with a painted gate
    for i in range(n):
        y = -19.5 + i * 39 / (n - 1)
        if abs(y) > 2: K["stone"].box((-26, y, .45), (.45, 1.42, 1.0)); K["snow"].box((-26, y, 1.0 + .02 * math.sin(i)), (.56, 1.44, .15))
    for s in (1, -1): K["yellow"].box((-26, s * 1.9, 1.3), (.6, .6, 2.6)); K["trimR"].box((-26, s * 1.9, 2.66), (.76, .76, .16)); K["snow"].box((-26, s * 1.9, 2.80), (.7, .7, .14)); [K["trimB"].tube((-26 - .1 - .20 * j, s * (1.6 - .05 * j), .15), (-26 - .1 - .20 * j, s * (1.6 - .05 * j), 1.7), .018) for j in range(8)]
    K["metal"].tube((-22, 14.5, 0), (-22, 14.5, 1.15), .07); K["metal"].tube((-22, 14.5, .95), (-22.35, 14.5, .85), .035); K["metal"].tube((-22, 14.5, 1.15), (-21.45, 14.5, 1.38), .025); K["stone"].box((-22.2, 14.5, .05), (1.5, 1.5, .14))
    K["wood"].tube((-9, 0, 0), (-9, 0, 7.0), .055, .035, 10); K["gold"].ball((-9, 0, 7.05), .09); V = []
    for i in range(11):
        for j in range(4): u = i / 10; V.append((-9 - .06 - u * 1.5, .16 * math.sin(u * 7) * u, 6.85 - j * .34 - .08 * u))
    for j, m in enumerate(("saffron", "white", "trimG")): K[m].add([V[i * 4 + q] for i in range(11) for q in (j, j + 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(10)])
    for q, dx in ((0, 0), (1, 1)):
        for i in range(17): t0, t1 = i / 17, (i + 1) / 17; p = Vector((-6.2, -16, 3.6)).lerp(Vector((-26, -14, 3.0)), t0) if q == 0 else Vector((-6.2, 16, 3.6)).lerp(Vector((-26, 14, 3.0)), t0); p.z -= 2.4 * t0 * (1 - t0); K[f"cloth{i % 6}"].add([p, p + Vector((-.8, 0, 0)), p + Vector((-.4, .05, -.55))], [(0, 1, 2)])
def school_boards(C):
    """Name board, blackboard lesson and a painted alphabet wall, as separate textured panels in school space."""
    o = [quad("SCH_NAME", board("school", sign("school", "राजकीय प्राथमिक विद्यालय", "शिक्षा ही सबसे बड़ा धन है", (16, 60, 118), (252, 240, 210), 2048, 420)), [(-6.32, 5.2, 3.55), (-6.32, -5.2, 3.55), (-6.25, -5.2, 5.2), (-6.25, 5.2, 5.2)], C)]
    im = Image.new("RGB", (1400, 820), (30, 48, 40)); d = ImageDraw.Draw(im); w = (232, 232, 222); d.text((60, 40), "आज का सुविचार", font=F(96, 600), fill=(246, 214, 120), language="hi"); d.text((60, 190), "मेहनत का फल मीठा होता है", font=F(92, 600), fill=w, language="hi"); d.text((60, 380), "2 + 3 = 5     7 − 4 = 3", font=F(110, 600), fill=w); d.text((60, 560), "क  ख  ग  घ   च  छ  ज  झ", font=F(110, 600), fill=(170, 214, 240), language="hi"); im = im.filter(ImageFilter.GaussianBlur(1)); weather(im, 4, .1).save(SG + "black.png"); o.append(quad("SCH_BLK", board("black", SG + "black.png"), [(-4.09, -8.76, 1.6), (-4.09, -11.04, 1.6), (-4.09, -11.04, 2.9), (-4.09, -8.76, 2.9)], C))
    for t, y, bg in (("अ से अनार", 13.0, (214, 88, 60)), ("आ से आम", 1.2, (62, 140, 92)), ("इ से इमली", -2.6, (70, 104, 176))):
        im = Image.new("RGB", (900, 480), bg); d = ImageDraw.Draw(im); d.ellipse([610, 110, 850, 370], fill=(250, 210, 90)); d.rectangle([14, 14, 886, 466], outline=(255, 246, 224), width=10); d.text((50, 240), t, font=F(120), fill=(255, 246, 224), anchor="lm", language="hi"); n = f"wall{int(y)}"; weather(im, int(abs(y) * 7), .3).save(SG + n + ".png"); o.append(quad("SCH_" + n, board(n, SG + n + ".png"), [(-4.07, y + .85, 3.42), (-4.07, y - .85, 3.42), (-4.07, y - .85, 4.24), (-4.07, y + .85, 4.24)], C))
    return o
def branch(K, p, d, L, r, g, lv, m="bark"):
    q = p + d * L; K[m].tube(p, q, r, r * .66, 7 if lv > 1 else 4, False)
    if lv > 2 or L > .5: K["snow"].tube(p + Vector((0, 0, r * .75)), q + Vector((0, 0, r * .55)), r * .62, r * .4, 5, False) if abs(d.z) < .75 else None
    if lv == 0: return
    for i in range(3 if lv > 1 else 2):
        a = g.uniform(0, 6.28); t = Vector((math.cos(a), math.sin(a), g.uniform(-.1, .55))); branch(K, p + d * L * g.uniform(.6, 1.), (d * .75 + t * .75).normalized(), L * g.uniform(.58, .80), r * .60, g, lv - 1, m)
def orchard_tree(C, Kit, seed):
    g = np.random.default_rng(seed); K = Kit(f"APPLE{seed}", C); K["bark"].tube((0, 0, -.2), (0, 0, .95), .13, .10, 9); K["white"].tube((0, 0, .05), (0, 0, .7), .137, .120, 9)
    for i in range(4): a = i * 1.57 + g.uniform(-.4, .4); branch(K, Vector((0, 0, .9)), Vector((math.cos(a), math.sin(a), 1.0)).normalized(), g.uniform(.9, 1.2), .07, g, 3)
    K["snow"].ball((0, 0, -.03), .55, 12, 6, (1, 1, .28)); return K.finish()
def field_props(C, Kit, z, street):
    """Dry-stone walls, stubble rows, fences, haystacks, scarecrow, power line, sledge, across the valley floor."""
    from world import scatter, height; g = np.random.default_rng(31); out = {}
    st = []; rot = []; sc = []                                    # stones of the field walls
    def wall(x0, y0, x1, y1):
        n = int(math.hypot(x1 - x0, y1 - y0) / .42)
        for i in range(n):
            t = i / n; x = x0 + (x1 - x0) * t + .25 * math.sin(i * .11); y = y0 + (y1 - y0) * t + .25 * math.cos(i * .09)
            for h in (0, .24, .46): st.append((x + g.uniform(-.07, .07), y + g.uniform(-.07, .07), h)); rot.append(g.uniform(0, 6.3)); sc.append(g.uniform(.75, 1.25) * (1 - h * .4))
    Y = [(-300, 1100), (1100, 2400), (3080, 3800), (4210, 4640), (4640, 6200)]
    for y0, y1 in Y:
        y = y0
        while y < y1:
            q = g.uniform(55, 95)
            for s in (1, -1):
                xi = 60 if y0 > 4600 else 34; a = s * (xi + g.uniform(0, 12)); b = s * g.uniform(150, 260); sk = g.uniform(-14, 14); wall(a, y, b, y + sk) if y > 420 or y < -200 else None
                if g.random() < .7 and y > 420: xx = s * g.uniform(90, 140); wall(xx, y + 2, xx + g.uniform(-8, 8), y + q)
            y += q
    P = np.array(st); P[:, 2] += height(P[:, 0], P[:, 1]) + .06; K = Kit("FSTONE", C); K["dstone"].ball((0, 0, 0), .24, 7, 5, (1.25, .85, .62)); K["snow"].ball((0, 0, .07), .20, 7, 4, (1.2, .8, .42)); s = K.finish(); C.objects.unlink(s); scatter("FWALLS", s, P, rot, sc, C); print("wall stones", len(P))
    ts = [orchard_tree(C, Kit, i) for i in range(4)]; [C.objects.unlink(t) for t in ts]; T = [[] for _ in ts]
    for _ in range(70):
        cy = g.uniform(500, 6000); s_ = g.choice((-1, 1)); cx = s_ * g.uniform(75, 210); a = g.uniform(-.2, .2)
        if 2430 < cy < 3060 or 3780 < cy < 4220 or (cy > 4600 and abs(cx) < 120): continue
        for i in range(6):
            for j in range(5): x = cx + (i * 5.2 - 13) * math.cos(a) - (j * 5.2 - 10) * math.sin(a); y = cy + (i * 5.2 - 13) * math.sin(a) + (j * 5.2 - 10) * math.cos(a); T[int(g.integers(4))].append((x + g.uniform(-.4, .4), y + g.uniform(-.4, .4), 0))
    for i, t in enumerate(ts): q = np.array(T[i]); q[:, 2] = height(q[:, 0], q[:, 1]); scatter(f"ORCH{i}", t, q, g.uniform(0, 6.3, len(q)), g.uniform(.85, 1.25, len(q)), C)
    K = Kit("HAY", C); K["hay"].tube((0, 0, 0), (0, 0, 1.7), 1.25, 1.45, 18); K["hay"].tube((0, 0, 1.7), (0, 0, 3.1), 1.55, .12, 18); K["wood"].tube((0, 0, 2.6), (0, 0, 3.6), .04); K["snow"].tube((0, 0, 1.95), (0, 0, 3.18), 1.36, .14, 18)
    for i in range(170): a = g.uniform(0, 6.3); h = g.uniform(.05, 1.8); r = 1.3 + .11 * h; p = Vector((r * math.cos(a), r * math.sin(a), h)); K["hay"].tube(p, p + Vector((.16 * math.cos(a), .16 * math.sin(a), -g.uniform(.1, .35))), .012, .004, 4, False)
    h_ = K.finish(); C.objects.unlink(h_); q = np.array([(s * g.uniform(24, 130), g.uniform(4680, 6000), 0) for s in (1, -1) for _ in range(16)] + [(s * g.uniform(60, 180), g.uniform(500, 2400), 0) for s in (1, -1) for _ in range(14)]); q[:, 2] = height(q[:, 0], q[:, 1]) - .05; scatter("HAYS", h_, q, g.uniform(0, 6, len(q)), g.uniform(.8, 1.2, len(q)), C)
    m = 110000; x = g.uniform(-75, 75, m); y = np.round(g.uniform(4660, 5700, m) / .55) * .55 + g.normal(0, .05, m); keep = np.sin(x * .11) + np.sin(y * .031 + x * .05) + g.normal(0, .5, m) > .1; x, y = x[keep], y[keep]; K = Kit("STUB", C)
    for i in range(11): a = i * 1.9; p = Vector((.05 * math.cos(a), .05 * math.sin(a), -.03)); K["hay"].tube(p, p + Vector((.05 * math.cos(a), .05 * math.sin(a), g.uniform(.09, .20))), .0045, .002, 3, False)
    b = K.finish(); C.objects.unlink(b); scatter("STUBBLE", b, np.stack([x, y, height(x, y)], 1), g.uniform(0, 6.3, len(x)), g.uniform(.8, 1.5, len(x)), C)
    K = Kit("FPROPS", C); Zz = lambda x, y: float(height(x, y))
    for i in range(34):                                          # paling fence the plane will break through
        x = -17 + i; z0 = Zz(x, 4860); K["wood"].box((x, 4860, z0 + .5), (.11, .05, 1.15), Matrix.Rotation(g.uniform(-.07, .07), 3, 'Y')); K["snow"].box((x, 4860, z0 + 1.09), (.13, .08, .06))
        if i < 33: [K["wood"].box((x + .5, 4860.05, z0 + h), (1.05, .05, .09)) for h in (.35, .80)]
    c = Vector((34, 4952, Zz(34, 4952))); K["wood"].tube(c, c + Vector((0, 0, 1.9)), .04); K["wood"].tube(c + Vector((-.85, 0, 1.35)), c + Vector((.85, 0, 1.40)), .03); K["cloth0"].tube(c + Vector((0, 0, .75)), c + Vector((0, 0, 1.48)), .33, .20, 12); [K["cloth0"].tube(c + Vector((s * .15, 0, 1.38)), c + Vector((s * .72, 0, 1.30)), .11, .13, 9) for s in (1, -1)]; [K["hay"].tube(c + Vector((s * .72, 0, 1.31)), c + Vector((s * g.uniform(.9, 1.05), g.uniform(-.1, .1), 1.31 + g.uniform(-.14, .14))), .01, .004, 4) for s in (1, -1) for _ in range(12)]; K["sack"].ball(c + Vector((0, 0, 1.72)), .17, 14, 10); K["hay"].tube(c + Vector((0, 0, 1.83)), c + Vector((0, 0, 1.86)), .34, .33, 16); K["hay"].tube(c + Vector((0, 0, 1.86)), c + Vector((0, 0, 2.06)), .17, .10, 14); [K["dark"].ball(c + Vector((d, -.155, 1.75)), .022, 6, 5) for d in (-.06, .06)]
    prev = None                                                  # wooden power poles and sagging wires up the valley
    for y in range(-250, 4640, 42):
        x = -27 + 4 * math.sin(y / 300); x = float(street(y)) - 13.5 if 2500 < y < 3000 else x; b = Vector((x, y, Zz(x, y))); K["dark"].tube(b - Vector((0, 0, .3)), b + Vector((0, 0, 7.6)), .12, .08, 8); K["dark"].box(b + Vector((0, 0, 7.1)), (1.7, .10, .12)); hs = [b + Vector((d, 0, 7.24)) for d in (-.75, 0, .75)]; [K["white"].ball(h, .05, 6, 5) for h in hs]
        if prev: [K["rope"].path([a.lerp(e, t) - Vector((0, 0, 3.2 * t * (1 - t))) for t in np.linspace(0, 1, 9)], .014, 4) for a, e in zip(prev, hs)]
        prev = hs
    K.finish()
