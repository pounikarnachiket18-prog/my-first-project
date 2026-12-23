"""USS EVERGREEN: one master wooden warship. Bow is +X, starboard is -Y, waterline z=0, metres."""
from .core import *
from .nature import masters
L0, L1 = -22., 21.
MASTS = [(-13.0, 19.5), (-1.0, 25.5), (10.5, 21.5)]
def rail(x):   # top of bulwark, with raised quarterdeck and forecastle
    return 3.9+1.5*max(0, (x-2)/19)**2+1.1*max(0, (-x-4)/18)**2+(2.1 if x < -8.5 else 0)+(.9 if x > 13.5 else 0)
def deckz(x): return rail(x)-1.05
def half(x):   # half breadth at the rail
    if x > 3: return 4.9*max(0, 1-((x-3)/(L1-3))**2.3)**.75+.02
    return 4.9*(1-.24*max(0, (-x-6)/16)**2)
def sect(v): return (min(1, v/.55))**.42*(1-.13*max(0, (v-.55)/.45)**1.5)   # tumblehome
def low(x): return rail(x)-(2.1 if x < -8.5 else 0)-(.9 if x > 13.5 else 0)
def hp(x, z, out=0):
    """Point on the hull skin (x incl. bow rake / stern rake, half breadth) at station x, height z."""
    v = (z+2.2)/(low(x)+2.2); return x+max(0, (x-8)/13)**2*2.6*((z+2.2)/6.5-.35)-(.9*((z+2.2)/8-.3)*(-x-18)/4 if x < -18 else 0), max(half(x)*(sect(min(v, 1))-.06*max(0, v-1)), .03)+out
def mats():
    return dict(oak=planks('oak', '#a8683a', .34, 4.5), dark=planks('darkoak', '#5d3420', .3, 4), stripe=planks('ivory', '#eadfc0', .34, 5, vary=.08), under=planks('copper', '#a5452f', .5, 1.4, vary=.18),
        deck=planks('decking', '#cf8f58', .22, 4.2, vary=.16), trim=mat('trimred', '#a5322b', .25, .5), gold=mat('gold', '#e6a92c', .2, .3, .55), iron=mat('iron', '#2b2d38', .3, .38, .5), rope=mat('rope', '#5b4330', .2, .8),
        spar=mat('spar', '#94582f', .3, .55, scale=1.6), sail=mat('sail', '#f0e4c6', .16, .85, scale=.55, trans=.25), glass=mat('winglass', '#ffd98a', .2, .3, emit=.35), blue=mat('trimblue', '#234a86', .25, .5), ropel=mat('ropel', '#c79a62', .25, .85, scale=8))
def flag_tex():
    p = os.path.join(ROOT, 'textures', 'flag48.png')
    if not os.path.exists(p):
        from PIL import Image, ImageDraw
        W, H = 1140, 600; im = Image.new('RGB', (W, H), '#f3ecdc'); d = ImageDraw.Draw(im)
        for i in range(0, 13, 2): d.rectangle([0, i*H/13, W, (i+1)*H/13], fill='#b22d33')
        cw, ch = 456, 7*H/13; d.rectangle([0, 0, cw, ch], fill='#24407c')
        for r in range(6):
            for c in range(8):
                x = cw*(c+.5)/8; y = ch*(r+.5)/6; d.polygon([(x+(17 if k % 2 == 0 else 7)*math.sin(k*math.pi/5), y-(17 if k % 2 == 0 else 7)*math.cos(k*math.pi/5)) for k in range(10)], fill='#f7f2e6')
        im.save(p)
    return p
def flag(loc, w=4.2, parent=None, t=0, yaw=180):
    h = w*600/1140; n = 22; V = []; F = []; U = []
    for i in range(n):
        for j in range(8): u = i/(n-1); v = j/7; V.append((u*w, .32*u**.6*math.sin(u*8-t*5+v*.7)*w/4, (v-1)*h-.10*u*w*.6)); U.append((u, v))
    for i in range(n-1):
        for j in range(7): a = i*8+j; F.append((a, a+8, a+9, a+1))
    o = mesh('flag', V, F, image_mat('flag', flag_tex()), uv=U, smooth=True, parent=parent); o.location = loc; o.rotation_euler = (0, 0, R(yaw)); return o
def cannon(M, parent, loc, yaw, s=1):
    g = empty('cannon', loc, parent); g.rotation_euler = (0, 0, R(yaw)); g.scale = (s, s, s)   # muzzle +X
    b = lathe([(.02, -.95), (.10, -.92), (.09, -.84), (.25, -.78), (.26, -.3), (.22, -.27), (.20, .5), (.17, .55), (.16, 1.25), (.23, 1.38), (.23, 1.46), (.12, 1.47), (.11, 1.2)], M['iron'], 18, g, (0, 0, .62)); b.rotation_euler = (0, R(90), 0); ink(b, .02)
    for sy in (-1, 1):
        ink(box((1.5, .13, .34), (-.2, sy*.29, .42), M['trim'], .03, parent=g), .015)
        for x in (-.7, .3): w = lathe([(.02, 0), (.19, 0), (.19, .11), (.02, .11)], M['spar'], 16, g, (x, sy*.36-(.11 if sy < 0 else 0), .19)); w.rotation_euler = (R(-90), 0, 0); w.location.y = sy*.42
    return g
def lantern(M, loc, parent, s=1, on=True):
    g = empty('lan', loc, parent); g.scale = (s, s, s); lathe([(.05, 0), (.19, .02), (.19, .08), (.05, .1)], M['gold'], 10, g); lathe([(.14, .08), (.17, .42), (.10, .45)], mat('lamp', '#ffcf6a', .1, .3, emit=2.2) if on else M['iron'], 8, g, smooth=False); lathe([(.22, .44), (.10, .60), (.03, .72)], M['gold'], 10, g); return g
def build(sails=True, billow=1., t=0, on=True, struck=False):
    """struck=True: topmasts and flags lowered for the disguise (same ship, same lower masts)."""
    M = mats(); G = empty('EVERGREEN'); K = {}
    # ---- hull skin
    xs = sorted(set(list(np.linspace(L0, L1, 70))+[-8.5, -8.499, 13.5, 13.501])); vs = np.concatenate([np.linspace(0, .5, 9), np.linspace(.54, 1, 14)]); V = []; U = []; F = []; mi = []; nv = len(vs)
    for sy in (-1, 1):
        o = len(V)
        for x in xs:
            zr = rail(x)
            for v in vs:
                z = -2.2+(zr+2.2)*v; X, w = hp(x, z); V.append((X, sy*w, z)); U.append((x, z))
        for i in range(len(xs)-1):
            for j in range(nv-1):
                a = o+i*nv+j; f = (a, a+nv, a+nv+1, a+1); F.append(f if sy < 0 else f[::-1]); z = (V[a][2]+V[a+1][2])/2; zr = rail(xs[i])
                b = rail(xs[i])-(2.1 if xs[i] < -8.5 else 0)-(.9 if xs[i] > 13.5 else 0)   # stripe follows the sheer
                mi.append(3 if z < .25 else (2 if b-1.95 < z < b-.95 else (1 if z < .7 or zr-.32 < z else 0)))
    hull = mesh('hull', V, F, [M['oak'], M['dark'], M['stripe'], M['under']], mi, U, True, G); ink(hull, .05)
    inn = hull.modifiers.new('wall', 'SOLIDIFY'); inn.thickness = .22; inn.offset = -1; hull.modifiers.move(1, 0)
    # rails, wales
    def run(zf, r, m, x0, x1, n=40, out=0):
        for sy in (-1, 1):
            P = []
            for x in np.linspace(x0, x1, n):
                X, w = hp(x, zf(x), out); P.append((X, sy*w, zf(x)))
            ink(tube(P, r, m, 8, G), .025)
    for a, b in ((L0, -8.55), (-8.45, 13.45), (13.55, L1-.05)): run(rail, .15, M['trim'], a, b)
    run(lambda x: low(x)-.93, .10, M['dark'], L0, L1-.1, 60, .03); run(lambda x: low(x)-1.97, .12, M['dark'], L0, L1-.1, 60, .03)
    # ---- decks
    for x0, x1 in ((L0+.2, -8.5), (-8.5, 13.5), (13.5, L1+1.2)):
        X = np.linspace(x0, x1, 24); V = []; U = []
        for x in X:
            xx = min(max(x, x0+.01), x1-.01); xx = min(xx, L1); w = max(.02, half(xx)*sect(.9)-.12); z = deckz(xx)
            for y in np.linspace(-w, w, 7): V.append((x, y, z)); U.append((x, y))
        F = [(i*7+j, i*7+7+j, i*7+8+j, i*7+1+j) for i in range(23) for j in range(6)]; mesh('deck', V, F, M['deck'], uv=U, parent=G)
    # bulkheads: cabin front (captain's area) and forecastle break
    zc0 = deckz(-8.4); zc1 = deckz(-8.6); hw = half(-8.5)*.9
    box((.25, hw*2, zc1-zc0), (-8.62, 0, (zc0+zc1)/2), M['oak'], uvm=True, parent=G); ink(box((.45, hw*2+.1, .22), (-8.6, 0, zc1+.02), M['trim'], .04, parent=G), .02)
    for y in (-1.15, 1.15): ink(box((.12, .95, 1.75), (-8.44, y, zc0+.89), M['dark'], .05, uvm=False, parent=G), .02); sphere(.06, (-8.35, y*.72, zc0+.9), M['gold'], 10, parent=G)
    for y in (-2.45, 2.45):
        ink(box((.10, .9, .8), (-8.45, y, zc0+1.15), M['stripe'], .04, parent=G), .02); box((.12, .72, .62), (-8.43, y, zc0+1.15), M['glass'], parent=G)
        box((.14, .05, .62), (-8.42, y, zc0+1.15), M['stripe'], parent=G); box((.14, .72, .05), (-8.42, y, zc0+1.15), M['stripe'], parent=G)
    ink(box((.14, 2.5, .36), (-8.42, 0, zc1+.36), M['blue'], .05, parent=G), .02); text('U.S.S. EVERGREEN', .235, (-8.33, 0, zc1+.36), (R(90), 0, R(90)), M['gold'], .02, G)
    lantern(M, (-8.3, 0, zc0+1.25), G, .8, on)
    for sy in (-1, 1):   # stairs and balustrade
        for i in range(8): box((.34, 1.0, .09), (-8.35+1.95-i*.26, sy*(hw-.62), zc0+.2+i*.262), M['deck'], .02, parent=G)
        for dy in (-.52, .52): tube([(-6.2, sy*(hw-.62)+dy, zc0+.15), (-8.5, sy*(hw-.62)+dy, zc1+.1)], .07, M['dark'], 6, G); tube([(-6.2, sy*(hw-.62)+dy, zc0+1.0), (-8.5, sy*(hw-.62)+dy, zc1+1.0)], .055, M['trim'], 6, G); tube([(-6.2, sy*(hw-.62)+dy, zc0), (-6.2, sy*(hw-.62)+dy, zc0+1.1)], .07, M['dark'], 6, G)
    ys = np.arange(-hw+1.35, hw-1.3, .38)
    for y in ys: lathe([(.05, 0), (.075, .2), (.04, .45), (.07, .7), (.05, .9)], M['stripe'], 8, G, (-8.6, y, zc1))
    ink(tube([(-8.6, ys[0]-.1, zc1+.95), (-8.6, ys[-1]+.1, zc1+.95)], .085, M['trim'], 8, G), .02)
    zf0 = deckz(13.4); zf1 = deckz(13.6); w = half(13.5)*.9; box((.2, w*2, zf1-zf0+.02), (13.6, 0, (zf0+zf1)/2), M['oak'], uvm=True, parent=G); [box((.35, 1.1, .1), (13.3-i*.3, 0, zf1-.22*(i+1)), M['deck'], .02, parent=G) for i in range(3)]
    # wheel + binnacle on the quarterdeck
    wz = deckz(-11); wg = empty('wheel', (-10.9, 0, wz+1.02), G); K['wheel'] = wg; ink(tube([(0, .62*math.cos(a), .62*math.sin(a)) for a in np.linspace(0, 6.2832, 25)], .055, M['spar'], 8, wg), .012)
    for i in range(8): a = i*math.pi/4; tube([(0, 0, 0), (0, .86*math.cos(a), .86*math.sin(a))], .035, M['spar'], 6, wg); sphere(.05, (0, .86*math.cos(a), .86*math.sin(a)), M['gold'], 8, parent=wg)
    sphere(.13, (0, 0, 0), M['gold'], 12, parent=wg); box((.3, .25, 1.0), (-11.1, 0, wz+.5), M['dark'], .05, parent=G); lathe([(.24, 0), (.18, .1), (.16, .8), (.26, .9), (.22, 1.0), (.05, 1.12)], M['gold'], 14, G, (-9.9, 0, wz))
    # ---- gun ports, broadside guns, deck guns
    for x in np.arange(-19, 14.5, 3.3):
        zp = low(x)-1.45; X, w = hp(x, zp)
        for sy in (-1, 1):
            y = sy*w; yaw = math.degrees(math.atan2(sy*(half(x+.4)-half(x-.4)), .8)); g = empty('port', (X, y, zp), G); g.rotation_euler = (0, 0, R(yaw))
            ink(box((.92, .16, .82), (0, 0, 0), M['trim'], .04, parent=g), .02); box((.72, .2, .62), (0, sy*.01, 0), mat('void', '#1a1318', .1, .9), parent=g); ink(box((.92, .09, .8), (0, sy*.42, .66), M['trim'], .03, (sy*R(62), 0, 0), g), .02)
            b = lathe([(.17, 0), (.15, .8), (.21, .92), (.21, 1.0), (.10, 1.01)], M['iron'], 14, g); b.rotation_euler = (R(-90*sy), 0, 0); ink(b, .02)
    for x in (-5.6, 2.4, 6.2):
        for sy in (-1, 1): cannon(M, G, (x, sy*(half(x)*.9-1.35), deckz(x)), 90*sy)
    # hatches, barrels, crates, boat, anchors, coils
    for x, lx in ((3.9, 2.4), (-2.7, 1.4)):
        z = deckz(x); ink(box((lx, 1.7, .32), (x, 0, z+.16), M['dark'], .05, parent=G), .02); [box((.07, 1.6, .08), (x-lx/2+.2+i*.28, 0, z+.35), M['spar'], parent=G) for i in range(int(lx/.28)-1)]; [box((lx-.1, .07, .08), (x, -.7+i*.35, z+.36), M['spar'], parent=G) for i in range(5)]
    def barrel(x, y, z, s=1): b = lathe([(.27, 0), (.34, .22), (.36, .42), (.34, .62), (.27, .84)], M['spar'], 14, G, (x, y, z)); ink(b, .015); [lathe([(.352, zz), (.366, zz+.03), (.352, zz+.07)], M['iron'], 14, G, (x, y, z)) for zz in (.22, .55)]
    for x, y in ((-7.6, 0), (-7.0, .55), (12.4, 1.5), (12.6, .75), (8.2, -2.4)): barrel(x, y, deckz(x))
    for x, y, q in ((8.3, 2.3, .8), (12.3, -1.6, .75), (-6.9, -.9, .65)): ink(box((q, q, q), (x, y, deckz(x)+q/2), M['deck'], .03, (0, 0, .2), G, True), .015)
    for x, y in ((0.4, 2.6), (5, -1.8), (9.4, .9), (-14.8, 1.4)): [tube([((.34-.05*k)*math.cos(a)+x, (.34-.05*k)*math.sin(a)+y, deckz(x)+.05+.07*k) for a in np.linspace(0, 6.283, 17)], .05, M['ropel'], 6, G) for k in range(4)]
    for sy in (-1, 1):
        x = 16.2; y = sy*(half(x)+.35); z = 2.6; a = empty('anchor', (x+1.0, y, z), G); a.rotation_euler = (0, 0, R(-22*sy)); ink(tube([(0, 0, 1.1), (0, 0, -.7)], .09, M['iron'], 8, a), .02); ink(tube([(.85*math.sin(u), 0, .15-.85*math.cos(u)) for u in np.linspace(-1.15, 1.15, 11)], .10, M['iron'], 8, a), .02); tube([(0, -.55, .85), (0, .55, .85)], .08, M['spar'], 8, a); tube([(0, 0, 1.1), (-.3, -sy*.3, 2.2)], .05, M['ropel'], 6, a)
    # ---- stern gallery, name board, figurehead, stern lanterns
    sx = L0-.35; ink(box((.35, half(L0)*1.72, 4.2), (sx+.15, 0, rail(L0)-2.2), M['oak'], .1, (0, R(-9), 0), G, True), .04); ink(box((.5, half(L0)*1.66, 4.4), (sx+.95, 0, 1.2), M['dark'], .1, (0, R(-9), 0), G, True), .04)
    for zz, n in ((rail(L0)-1.45, 5), (rail(L0)-3.0, 5)):
        off = (rail(L0)-2.2-zz)*.158
        for i in range(n): y = (i-(n-1)/2)*1.22; g = empty('w', (sx-.05+off, y, zz), G); g.rotation_euler = (0, R(-9), 0); ink(box((.12, .95, .95), (0, 0, 0), M['stripe'], .04, parent=g), .025); box((.14, .76, .76), (-.02, 0, 0), M['glass'], parent=g); box((.16, .05, .76), (-.03, 0, 0), M['stripe'], parent=g); box((.16, .76, .05), (-.03, 0, 0), M['stripe'], parent=g)
        ink(box((.3, 6.6, .16), (sx+off-.08, 0, zz-.68), M['gold'], .04, (0, R(-9), 0), G), .02)
    ink(box((.12, 5.0, .52), (sx-.32, 0, rail(L0)-.32), M['blue'], .06, (0, R(-9), 0), G), .02); text('EVERGREEN', .42, (sx-.40, 0, rail(L0)-.32), (R(90), 0, R(-90)), M['gold'], .02, G)
    for y in (-2.6, 0, 2.6): lantern(M, (sx+.1, y, rail(L0)+.12), G, 1.5, on)
    bx = L1+1.6; zb = rail(L1); sp0 = Vector((L1-3, 0, zb-.3)); sp1 = Vector((L1+1.0, 0, zb+.5)) if struck else Vector((L1+9.5, 0, zb+3.4)); ink(tube([sp0, sp1], [.26, .12], M['spar'], 10, G), .03)
    e = empty('eagle', (bx+.75, 0, zb-1.15), G); e.rotation_euler = (0, R(-28), 0); ink(sphere(.42, (0, 0, 0), M['gold'], 16, (1.5, .75, .8), e), .025); ink(sphere(.27, (.72, 0, .22), M['stripe'], 14, (1.15, .85, .95), e), .02); ink(tube([(.95, 0, .24), (1.2, 0, .14)], [.12, .02], M['gold'], 8, e), .015)
    for sy in (-1, 1): ink(mesh('wing', [(.45, sy*.25, .15), (.2, sy*.75, .95), (-.7, sy*.9, 1.05), (-1.5, sy*.7, .55), (-1.1, sy*.45, .1), (-.4, sy*.3, -.15)], [(0, 1, 2, 3, 4, 5) if sy < 0 else (5, 4, 3, 2, 1, 0)], M['gold'], parent=e), .03); [tube([(-.6-k*.1, 0, -.1), (-2.2-k*.2, sy*(.3+k*.25), -.75+k*.55)], [.14, .03], M['gold'], 6, e) for k in range(3)]
    # ---- masts, yards, sails, rigging
    segs = []; rat = []; K['sails'] = []
    for mi_, (x, H) in enumerate(MASTS):
        if struck: H *= .30
        z0 = deckz(x)-.5; ink(tube([(x, 0, z0), (x-.1, 0, z0+H*.55), (x-.25, 0, z0+H)], [.36, .28, .12], M['spar'], 12, G), .035)
        for zz in (.8, 1.4, 5.6): lathe([(.40, 0), (.42, .1), (.40, .22)], M['ropel'], 12, G, (x, 0, z0+zz))
        ztop = z0+H*.54; ink(lathe([(.4, 0), (1.15, .12), (1.2, .22), (.4, .24)], M['dark'], 16, G, (x-.1, 0, ztop)), .025)
        lev = [z0+3.5, z0+H*.50, z0+H*.76, z0+H*.95]; half_y = [5.9, 5.0, 3.9, 2.7]; q = H/25.5; half_y = [a*(.55+.45*q)*(.4 if struck else 1) for a in half_y]
        if mi_ == 0: lev[0] = z0+H*.22
        for k in (1, 2, 3) if not struck else (): ink(tube([(x+.35, -half_y[k]*1.08, lev[k]), (x+.35, 0, lev[k]+.1), (x+.35, half_y[k]*1.08, lev[k])], [.07, .15, .07], M['spar'], 8, G), .025)
        if sails:
            for k in (0, 1, 2):
                if mi_ == 0 and k == 0: continue      # mizzen carries the spanker instead
                a = lev[k]+.25; b = lev[k+1]-.12; wa = half_y[k]*(.98 if k else 1.0); wb = half_y[k+1]; V = []; U = []; n = 15
                for i in range(n):
                    v = i/(n-1)
                    for j in range(n):
                        u = 2*j/(n-1)-1; ww = wa+(wb-wa)*v; by = billow*1.75*q*math.sin(math.pi*(v*.85+.05))**.8*(1-abs(u)**2.6*.85); V.append((x+.45+by, u*ww*(1-.05*math.sin(math.pi*v)), a+(b-a)*v+.35*(1-v)*(1-u*u)*.9)); U.append((u*ww, a+(b-a)*v))
                F = [(i*n+j, i*n+j+1, i*n+n+j+1, i*n+n+j) for i in range(n-1) for j in range(n-1)]; o = mesh('sail', V, F, M['sail'], uv=U, smooth=True, parent=G); ink(o, .035); K['sails'].append(o)
                for u in (4, 7, 10): segs += [(Vector(V[i*n+u])+Vector((-.03, 0, 0)), Vector(V[(i+2)*n+u])+Vector((-.03, 0, 0))) for i in range(0, n-2, 2)]
                for c in (0, n-1): segs.append((V[c], (x-1.5, math.copysign(half(x)*.95, V[c][1]), rail(x-1.5))))
        else:
            for k in (1, 2, 3) if not struck else (): ink(tube([(x+.42, y, lev[k]-.22) for y in np.linspace(-half_y[k]*.95, half_y[k]*.95, 13)], [.10+.10*abs(math.sin(i*1.1)) for i in range(13)], M['sail'], 8, G), .02)
        w = half(x)*.98
        for sy in (-1, 1):   # shrouds and ratlines
            B = [Vector((x+dx, sy*half(x+dx)*.98, rail(x+dx))) for dx in (-2.0, -1.2, -.4, .4)]; T = Vector((x-.1, sy*.5, ztop)); segs += [(b, T) for b in B]
            for i in range(1, 14): f = i/15; rat.append((B[0].lerp(T, f), B[-1].lerp(T, f)))
            C = [Vector((x+dx, sy*1.1, ztop+.2)) for dx in (-.5, .3)]; T2 = Vector((x-.2, 0, z0+H*.86)); segs += [(b, T2) for b in C]; rat += [(C[0].lerp(T2, i/11), C[1].lerp(T2, i/11)) for i in range(1, 9)]
        nx = MASTS[mi_+1] if mi_ < 2 else None; tp = Vector((x-.2, 0, z0+H*.95))
        if nx: segs += [(tp, (nx[0], 0, deckz(nx[0])+nx[1]*.52)), ((x-.1, 0, ztop), (nx[0], 0, deckz(nx[0])+.6))]
        else: segs += [(tp, sp1), ((x, 0, ztop), sp0.lerp(sp1, .55))]
        if mi_ in (1, 2) and not struck: flag((x-.25, 0, z0+H+1.3), 2.0 if mi_ == 2 else 3.2, G, t); tube([(x-.25, 0, z0+H-.1), (x-.25, 0, z0+H+1.4)], .05, M['spar'], 6, G)
    tp = Vector((MASTS[2][0]-.2, 0, deckz(10)+MASTS[2][1]*.7))
    if sails:      # two jibs + spanker
        for f0, f1, tz in ((.42, .72, .45), (.70, .98, .70)):
            A = sp0.lerp(sp1, f1); B = Vector((MASTS[2][0]+.4, 0, deckz(10)+MASTS[2][1]*tz)); C = sp0.lerp(sp1, f0)-Vector((3.6, 0, -.9)); V = []; n = 10
            for i in range(n):
                for j in range(n): u = i/(n-1); v = j/(n-1); P = A.lerp(B, u).lerp(C.lerp(B, u), v); V.append(P+Vector((0, billow*.9*math.sin(math.pi*v)*math.sin(math.pi*min(1, u*.9+.1))*(1-u), 0)))
            o = mesh('jib', V, [(i*n+j, i*n+j+1, i*n+n+j+1, i*n+n+j) for i in range(n-1) for j in range(n-1)], M['sail'], smooth=True, parent=G); ink(o, .03); segs.append((A, B)); K['sails'].append(o)
        x, H = MASTS[0]; z0 = deckz(x); A = [(x-.5, z0+2.6), (x-8.6, z0+3.2), (x-6.2, z0+10.6), (x-.5, z0+8.0)]; V = []; n = 10
        for i in range(n):
            for j in range(n): u = i/(n-1); v = j/(n-1); p = (1-v)*((1-u)*np.array(A[0])+u*np.array(A[1]))+v*((1-u)*np.array(A[3])+u*np.array(A[2])); V.append((p[0], billow*.8*math.sin(math.pi*u)*math.sin(math.pi*v), p[1]))
        o = mesh('spanker', V, [(i*n+j, i*n+j+1, i*n+n+j+1, i*n+n+j) for i in range(n-1) for j in range(n-1)], M['sail'], smooth=True, parent=G); ink(o, .03); K['sails'].append(o)
    x, H = MASTS[0]; z0 = deckz(x)
    if struck: H *= .30
    if struck: K['root'] = G; return K     # boom, gaff and running rigging are sent down for the disguise
    ink(tube([(x-.3, 0, z0+2.5), (x-9.0, 0, z0+3.1)], [.14, .08], M['spar'], 8, G), .025); ink(tube([(x-.3, 0, z0+8), (x-6.6, 0, z0+10.8)], [.12, .06], M['spar'], 8, G), .025)
    if not struck: flag((x-6.6, 0, z0+10.9), 3.8, G, t)
    segs += [((x-9, 0, z0+3.1), (x-.2, 0, z0+H*.9)), ((x-6.6, 0, z0+10.8), (L0, 1.5, rail(L0))), (sp1, (L1+1.5, 0, 1.2))]
    tubes(segs, .035, M['rope'], 5, G); tubes(rat, .022, M['rope'], 4, G)
    K['root'] = G; return K
def camouflage(K, amount=1., wilt=0, seed=3, stage=None):
    """Weave the foliage kit over hull, decks and masts so the outline reads as a wooded islet."""
    G = K['root']; F = masters(wilt); rng = random.Random(seed); n = 0; put = lambda k, p, s, r=None: inst(F[k], p, r or (rng.uniform(-.25, .25), rng.uniform(-.25, .25), rng.random()*6.28), s, G)
    lim = L0+(L1+1-L0)*amount
    for _ in range(620):      # hanging nets of leaves on both sides, down to the waterline
        x = rng.uniform(L0, L1+1.2); 
        if x > lim: continue
        v = rng.uniform(.36, 1.02); sy = rng.choice((-1, 1)); xx = min(x, L1-.3); z = -2.2+(rail(xx)+2.2)*v; w = half(xx)*sect(min(v, 1)); br = max(0, (xx-8)/13)**2*2.6*(v-.35); put(rng.choice(['bush0', 'bush1', 'bush2', 'bush0', 'fern', 'branch']), (x+br, sy*(w+.18), z), rng.uniform(1.0, 1.7), (sy*rng.uniform(-1.4, -.8), 0, rng.random()*.6))
    for _ in range(70):     # stern
        if amount < .1: break
        put(rng.choice(['bush0', 'bush1', 'fern']), (L0-.7, rng.uniform(-3.9, 3.9), rng.uniform(.1, rail(L0))), rng.uniform(1.1, 1.7), (0, R(-70), rng.random()))
    def env(x):   # hill profile that swallows the three struck masts
        return 1.6+7.6*math.exp(-((x-.5)/6.2)**2)+4.4*math.exp(-((x+13)/4.2)**2)+5.2*math.exp(-((x-11)/3.6)**2)+.8*math.sin(x*1.7)
    for _ in range(760):
        x = rng.uniform(L0+.4, L1+.8)
        if x > lim: continue
        w = half(min(x, L1-.5))*.97; y = rng.uniform(-1, 1); z = deckz(min(x, L1))+env(x)*(1-abs(y)**1.7)*rng.uniform(.82, 1.05); y *= w*(1+.06*env(x)/5)
        k = rng.choice(['canopy0', 'canopy1', 'canopy2', 'canopy0', 'bush0', 'bush1', 'bush2', 'fern', 'fern']); put(k, (x, y, z), rng.uniform(.75, 1.45) if k[0] == 'c' else rng.uniform(1.2, 2.0))
    for x in np.arange(L0+1.2, L1+.4, .95):   # palms lashed upright; tallest amidships
        if x > lim: continue
        y = rng.uniform(-.85, .85); e = env(x)*(1-abs(y)**1.7); put(f'palm{rng.randrange(3)}', (x, y*half(min(x, L1-1)), deckz(min(x, L1))+max(0, e-1.6)), rng.uniform(1.05, 1.6), (-y*.35+rng.uniform(-.1, .1), rng.uniform(-.22, .22), rng.random()*6.28))
    for sy in (-1, 1):     # overhanging fronds break up the straight rail line
        for x in np.arange(L0+.5, L1, .8):
            if x < lim: put('fern', (x, sy*half(x)*.98, rail(x)+.1), rng.uniform(1.1, 1.8), (-sy*.6, 0, rng.random()*6.28))
def wake_fn(cx=0, cy=0, yaw=0, speed=1.):
    c, s = math.cos(-R(yaw)), math.sin(-R(yaw))
    def f(X, Y):
        x = (X-cx)*c-(Y-cy)*s; y = (X-cx)*s+(Y-cy)*c; hw = np.array([half(min(max(v, L0), L1)) for v in np.linspace(L0, L1, 60)]); w = np.interp(x, np.linspace(L0, L1, 60), hw); d = np.abs(y)-w*.88
        a = np.exp(-np.maximum(0, d)/1.0)*(x > L0-1)*(x < L1+.6)*.75; back = np.clip(L1-x, 0, 200); v = np.exp(-((np.abs(y)-(1+back*.24))/(.5+back*.035))**2)*np.exp(-back/42)*(x < L1+1); t = np.exp(-(y/(3.2+np.clip(L0-x, 0, 99)*.07))**2)*np.exp(-np.clip(L0-x, 0, 300)/30)*(x < L0+.5)
        return np.clip(np.maximum.reduce([a, v*1.1, t]), 0, 1)*speed
    return f
