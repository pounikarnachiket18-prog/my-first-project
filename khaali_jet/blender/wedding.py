"""Mountain wedding: carpeted stage, flower arch, mandap with havan, welcome gate, chairs, lights, sweets and band."""
from base import *
import detail
from world import height, scatter
Y0 = 3440.; z = lambda x, y: float(height(x, y))
def build(C, Kit):
    g = np.random.default_rng(21); K = Kit("WEDSET", C); z0 = z(0, Y0); h = .62; O = Vector((0, Y0, z0))
    def at(x, y, zz=0): return O + Vector((x, y, zz))
    def pillar(p, H, r=.09):
        K["white"].tube(p, p + Vector((0, 0, H)), r, None, 14); K["gold"].tube(p, p + Vector((0, 0, .18)), r * 2.1, r * 1.5, 14); K["gold"].tube(p + Vector((0, 0, H - .16)), p + Vector((0, 0, H)), r * 1.4, r * 2.2, 14)
        for i in range(int(H / .045)): a = i * .52; q = p + Vector(((r + .035) * math.cos(a), (r + .035) * math.sin(a), .2 + i * .045 * .93)); detail.flower(K["marigold" if (i // 6) % 3 else "rose"], q, .058, g, q - p)
    K["wood"].box(at(0, 0, h / 2), (6.8, 5.2, h - .02)); K["carpet"].box(at(0, 0, h - .01), (6.86, 5.26, .05)); K["gold"].box(at(0, -2.63, h - .09), (6.86, .03, .05)); K["trimR"].box(at(0, -2.62, h / 2 - .06), (6.8, .04, h - .16))
    for i in range(3): K["carpet"].box(at(0, -2.80 - .32 * i, h - .20 - .19 * i), (2.4, .36, .05)); K["wood"].box(at(0, -2.80 - .32 * i, (h - .22 - .19 * i) / 2), (2.36, .33, max(.05, h - .22 - .19 * i)))
    K["carpet"].box(at(0, -9.0, .035), (2.0, 11.0, .05))
    for i in range(14): t = i / 13; x = -3.25 + 6.5 * t; detail.garland(K, at(x - .25, -2.66, h - .06), at(x + .25, -2.66, h - .06), .22, 13, .034, 2) if abs(x) > 1.25 else None
    # floral arch behind the couple, low enough to leave the sky open
    A = [at(1.75 * math.cos(a) * -1, 1.9, h + 1.25 + 1.75 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]; A = [at(-1.75, 1.9, h + .05 + i * .1) for i in range(12)] + A + [at(1.75, 1.9, h + 1.25 - i * .1) for i in range(12)]
    for p in A:
        for _ in range(17): q = p + Vector(g.normal(0, .10, 3)); m = ("rose", "white", "marigold", "leaf", "pinkf", "rose", "white")[int(g.integers(7))]; detail.leafy(K[m], q, .05, g) if m == 'leaf' else detail.flower(K[m], q, g.uniform(.06, .115), g, (q - p) + Vector((0, -.07, 0)))
    for s in (1, -1):                                              # drapes either side of the arch
        for u0, m in ((1.95, "ivory"), (2.65, "drape")):
            V = []; 
            for j in range(16):
                for q in range(19): u = q / 18; V.append(at(s * (u0 + u * .72 * (1 - .28 * math.sin(math.pi * j / 15))), 2.15 + .055 * math.sin(u * 30 + j * .15), h + 2.75 - j * .182))
            K[m].add(V, [(j * 19 + q, j * 19 + q + 1, j * 19 + q + 20, j * 19 + q + 19) for j in range(15) for q in range(18)]); K["gold"].tube(at(s * u0, 2.15, h + 2.77), at(s * (u0 + .75), 2.15, h + 2.77), .025)
        for i in range(24): K["lamp"].ball(at(s * (1.95 + (i % 6) * .28), 2.05, h + 2.62 - (i // 6) * .55 - .1 * math.sin(i)), .022, 6, 5)
        b = at(s * 1.28, -1.9, h)                                  # brass urns with coconut, mango leaves
        K["gold"].ball(b + Vector((0, 0, .22)), .22, 18, 12, (1, 1, .95)); K["gold"].tube(b + Vector((0, 0, .40)), b + Vector((0, 0, .50)), .10, .15, 16); K["sack"].ball(b + Vector((0, 0, .60)), .11, 12, 9, (1, 1, 1.15)); [K["leaf"].ball(b + Vector((.15 * math.cos(a), .15 * math.sin(a), .53)), .085, 6, 4, (.45, .45, 1.2)) for a in np.linspace(0, 6.28, 8)]
        detail.garland(K, b + Vector((-.2, -.13, .30)), b + Vector((.2, -.13, .30)), .1, 12, .025)
        c = at(s * 2.55, 1.15, h)                                  # carved thrones
        K["gold"].box(c + Vector((0, 0, .40)), (.74, .66, .10)); K["carpet"].box(c + Vector((0, 0, .48)), (.64, .58, .10)); K["gold"].box(c + Vector((0, .32, .98)), (.80, .08, 1.05)); K["carpet"].box(c + Vector((0, .27, .98)), (.58, .05, .82)); K["gold"].ball(c + Vector((0, .32, 1.55)), .16, 12, 8, (1.4, .4, 1)); [K["gold"].tube(c + Vector((a * .33, e * .28, 0)), c + Vector((a * .33, e * .28, .40)), .035) for a in (1, -1) for e in (1, -1)]; [K["gold"].box(c + Vector((a * .36, 0, .68)), (.07, .60, .07)) for a in (1, -1)]
    # mandap with the sacred fire, off to the side
    M_ = at(-7.4, 3.6); zz = z(M_.x, M_.y) - z0; M_.z = z0 + zz
    K["carpet"].box(M_ + Vector((0, 0, .09)), (3.6, 3.6, .2))
    for a in (1, -1):
        for e in (1, -1): pillar(M_ + Vector((a * 1.65, e * 1.65, .1)), 2.9)
    for a, e, b_, f in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)): p, q = M_ + Vector((a * 1.65, e * 1.65, 2.95)), M_ + Vector((b_ * 1.65, f * 1.65, 2.95)); K["gold"].tube(p, q, .035); detail.garland(K, p, q, .42, 40, .042, 4)
    V = [M_ + Vector((0, 0, 3.75))] + [M_ + Vector((1.75 * a, 1.75 * e, 3.0)) for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [K[m].add([V[0], V[i], V[j]], [(0, 1, 2)]) for m, i, j in (("drape", 1, 2), ("saffron", 2, 3), ("drape", 3, 4), ("saffron", 4, 1))]; K["gold"].ball(V[0] + Vector((0, 0, .08)), .10, 12, 8)
    for i in range(4): s_ = .62 - .10 * i; K["clay"].box(M_ + Vector((0, 0, .26 + .08 * i)), (s_, s_, .08))
    for i in range(6): a = i * 1.05; K["dark"].tube(M_ + Vector((.16 * math.cos(a), .16 * math.sin(a), .54)), M_ + Vector((-.10 * math.cos(a), -.10 * math.sin(a), .66)), .022)
    for i in range(10): K["flame"].ball(M_ + Vector((g.normal(0, .05), g.normal(0, .05), .66 + i * .035)), .06 * (1 - i / 12), 7, 6, (1, 1, 1.9))
    for i in range(5): a = 2.2 + i * .5; p = M_ + Vector((.72 * math.cos(a), .72 * math.sin(a), .20)); K["gold"].tube(p, p + Vector((0, 0, .025)), .13, .15, 16); [K[("marigold", "rose", "white", "leaf", "maize")[i]].ball(p + Vector((g.normal(0, .045), g.normal(0, .045), .045)), .03, 6, 4) for _ in range(9)]
    # guests' chairs with bows, aisle flower stands, buffet
    for s in (1, -1):
        for r in range(4):
            for c_ in range(3):
                if s < 0 and r > 2: continue
                p = at(s * (2.2 + c_ * .74), -6.2 - r * 1.25); p.z = z(p.x, p.y); K["ivory"].box(p + Vector((0, 0, .25)), (.46, .46, .50)); K["ivory"].box(p + Vector((0, -.21, .73)), (.46, .06, .52)); K["drape"].box(p + Vector((0, -.215, .70)), (.475, .075, .13)); K["drape"].ball(p + Vector((0, -.27, .70)), .08, 8, 6, (1.5, .5, 1))
        for r in range(5): p = at(s * 1.25, -4.6 - r * 1.9); K["gold"].tube(p, p + Vector((0, 0, .82)), .022); [(detail.leafy(K["leaf"], p + Vector((0, 0, .94)) + Vector(g.normal(0, .08, 3)), .05, g) if i % 4 == 3 else detail.flower(K[("rose", "white", "marigold")[i % 4]], p + Vector((0, 0, .94)) + Vector(g.normal(0, .08, 3)), .075, g)) for i in range(30)]
    T = at(8.0, -2.0); T.z = z(T.x, T.y); K["ivory"].box(T + Vector((0, 0, .42)), (1.1, 5.0, .84)); K["drape"].box(T + Vector((0, 0, .845)), (1.14, 5.04, .02))
    for i in range(7):
        p = T + Vector((0, -2.1 + i * .7, .86)); K["metal"].tube(p, p + Vector((0, 0, .04)), .25, .28, 20)
        for q in range(26): a, r_ = g.uniform(0, 6.3), .20 * math.sqrt(g.random()); K[("orange", "maize", "chilli", "white", "clay", "orange", "marigold")[i]].ball(p + Vector((r_ * math.cos(a), r_ * math.sin(a), .07 + .10 * (1 - r_ / .2) * g.random())), .036, 7, 5)
    for s in (1, -1): D = at(s * 1.9 - 4.2, -3.8); D.z = z(D.x, D.y); K["wood"].tube(D + Vector((-.32, 0, .34)), D + Vector((.32, 0, .34)), .27, .24, 22); [K["ivory"].tube(D + Vector((e * .32, 0, .34)), D + Vector((e * .345, 0, .34)), .285, None, 22) for e in (1, -1)]; [K["rope"].path([D + Vector((-.32, .275 * math.cos(a), .34 + .275 * math.sin(a))), D + Vector((.32, .275 * math.cos(a + .35), .34 + .275 * math.sin(a + .35)))], .007, 4) for a in np.linspace(0, 6.28, 15)]
    # fairy lights strung from poles, welcome gate at the end of the aisle
    P_ = [at(s * 6.0, y_) for y_ in (-15, -7, 1.0) for s in (1, -1)]
    for p in P_: p.z = z(p.x, p.y); K["dark"].tube(p - Vector((0, 0, .2)), p + Vector((0, 0, 4.4)), .05)
    for a, b in ((0, 2), (2, 4), (1, 3), (3, 5)):
        p, q = P_[a] + Vector((0, 0, 4.3)), P_[b] + Vector((0, 0, 4.3)); L = [p.lerp(q, t) - Vector((0, 0, 2.6 * t * (1 - t))) for t in np.linspace(0, 1, 25)]; K["rope"].path(L, .008, 4); [K["lamp"].ball(v - Vector((0, 0, .05)), .035, 7, 5) for v in L]
    G = at(0, -15.5); G.z = z(0, G.y); [pillar(G + Vector((s * 1.9, 0, 0)), 3.1, .13) for s in (1, -1)]; detail.garland(K, G + Vector((-1.9, -.1, 2.35)), G + Vector((1.9, -.1, 2.35)), .35, 46, .05, 5)
    o = K.finish(); m = detail.board("wed", detail.sign("wed", "शुभ विवाह", "आपका हार्दिक स्वागत है", (120, 14, 30), (250, 214, 120), 1400, 420)); detail.quad("WEDSIGN", m, [G + Vector((-1.9, 0, 2.45)), G + Vector((1.9, 0, 2.45)), G + Vector((1.9, 0, 3.5)), G + Vector((-1.9, 0, 3.5))], C); return o
def party(cr, g):
    """(key, x, y, heading, scale): the couple centre stage, pandit ji beside them, guests all round looking up."""
    it = [("GRM_frozen", -.50, Y0, math.pi / 2, 1.), ("BRD_frozen", .50, Y0, -math.pi / 2, 1.06), ("PND_shock", -1.75, Y0 + .85, .75, 1.), ("GF1_mouth", 1.70, Y0 + .75, -.75, 1.), ("GM1_shock", 2.45, Y0 + .1, -.95, 1.), ("C2_mouth", 1.35, Y0 - .55, -1.2, 1.), ("C1_point", -1.30, Y0 - .50, 1.25, 1.), ("F4_mouth", -2.45, Y0 + .15, .95, 1.), ("M2_shock", -2.65, Y0 + 1.2, .6, 1.), ("F1_mouth", 2.7, Y0 + 1.35, -.6, 1.)]
    ks = ["M1_film", "F1_film1", "M2_point", "M3_shade", "F2_shock", "M4_point", "F3_film", "F3_mouth", "F4_mouth", "M5_shock", "M5_film1", "GM1_film", "GM1_shock", "GF1_shock", "GF1_mouth", "M1_shock", "M2_duck", "GM1_duck", "M4_cover"]; P = []; t = 0
    while len(P) < 74 and t < 9000:
        t += 1; x = g.uniform(-9, 9); y = Y0 + g.uniform(-13, 8)
        if (abs(x) < 3.9 and y > Y0 - 4.2) or abs(x) < 1.6 or math.hypot(x + 7.4, y - Y0 - 3.6) < 2.1 or (7.1 < x < 9 and abs(y - Y0 + 2) < 3) or (1.8 < abs(x) < 4.2 and Y0 - 10.5 < y < Y0 - 5.6) or any((x - a) ** 2 + (y - b) ** 2 < .42 for a, b in P): continue
        P.append((x, y)); it.append((ks[int(g.integers(len(ks)))], x, y, math.atan2(-x, y - Y0 + .001) + g.normal(0, .5), g.uniform(.96, 1.05)))
    return it
def petals(C, Kit, g):
    """Rose petals whipped off the stage by the propeller wash."""
    z0 = z(0, Y0); V = [(-.5, -.35, 0), (.5, -.35, .12), (.55, .35, 0), (-.45, .4, .14)]
    for i, m in enumerate(("rose", "pinkf", "marigold")):
        K = Kit(f"PET{i}", C); B = K[m]
        for _ in range(420): p = Vector((g.normal(0, 2.0), Y0 + g.normal(.4, 1.8), z0 + .7 + abs(g.normal(0, 1.5)))); R = Euler_(g); B.add([p + R @ (Vector(v) * g.uniform(.022, .038)) for v in V], [(0, 1, 2, 3)])
        for _ in range(500): p = Vector((g.normal(0, 1.1), Y0 - 1 + g.normal(0, 2.4), z0)); p.z += .66 if abs(p.y - Y0) < 2.6 else .07 if abs(p.x) < 1 else .03; R = Matrix.Rotation(g.uniform(0, 6.3), 3, 'Z'); B.add([p + R @ (Vector(v) * .032) for v in V], [(0, 1, 2, 3)])
        K.finish()
def Euler_(g): from mathutils import Euler; return Euler(tuple(g.uniform(0, 6.3, 3))).to_matrix()
