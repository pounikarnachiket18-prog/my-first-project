"""The new Pamban bridge: 72.5 m lift span (bow-topped welded truss) between two 34 m towers, plate-girder spans of 18.3 m on piles either side."""
from steel import *
RAIL = 9.0; SPAN = 72.5; H = SPAN / 2; LIFT = 17.; AP = 18.3; X1 = H + 1.1; TOPZ = 42.; WY = 5.5; WIRE = 5.55
CW0 = 33.4                                                                       # centre of the counterweight with the span down
def white(): return paint("steelwhite", (.74, .78, .80), .38, 0., .30, .10)
def grey(): return paint("steelgrey", (.50, .55, .58), .42, 0., .4, .25)
def dark(): return paint("steeldark", (.055, .060, .065), .5, .2, .3, .3)
def railm(): return paint("railtop", (.40, .38, .36), .25, .85, .4, .2)
def yellow(): return paint("safety", (.80, .42, .02), .45, 0., .4, .15)
def track(a, b, C, n):
    r = Bt(n + "_r", railm(), C); s = Bt(n + "_s", dark(), C); [r.beam((a, y, RAIL - .08), (b, y, RAIL - .08), .07, .16) for y in (-.838, .838)]; [r.beam((a, y, RAIL - .14), (b, y, RAIL - .14), .14, .03) for y in (-.838, .838)]
    for x in np.arange(a + .3, b - .1, .62): s.beam((x, -1.35, RAIL - .25), (x, 1.35, RAIL - .25), .24, .17, (1, 0, 0))
    [s.beam((a, y, RAIL - .13), (b, y, RAIL - .13), .10, .10) for y in (-.60, .60)]; return [r.done(), s.done()]
def bow(x): u = abs(x) / H; return 1.35 + 8.1 * (1 - u ** 2.1)                    # height of the top chord above the bottom chord
class Pul:
    def __init__(s, C, near=True, reach=46):
        s.C = C; s.span(C); s.towers(C); s.approach(C, reach); s.ropes(C); s.set(0.)
    def span(s, C):
        w = Bt("span", white(), C); g = Bt("span_g", grey(), C); zb = RAIL - .85; Y = 3.55; N = 10; xs = np.linspace(-H + 3.6, H - 3.6, N + 1); O = []
        for sy in (-Y, Y):
            w.beam((-H, sy, zb), (H, sy, zb), .62, 1.0); q = np.linspace(-H + .4, H - .4, 41); [w.beam((a, sy, zb + bow(a)), (b, sy, zb + bow(b)), .66, .74) for a, b in zip(q, q[1:])]
            for e in (-1, 1): X = [e * (H - .2), e * (H - 5.6)]; w.beam((X[0], sy, zb + .2), (X[0], sy, zb + bow(X[0]) + .2), .66, .8, (0, 1, 0)); w.add([(X[0], sy + o, z) for o in (-.12, .12) for z in (zb, zb + bow(X[0]))] + [(X[1], sy + o, z) for o in (-.12, .12) for z in (zb, zb + bow(X[1]) * .72)], [(0, 1, 5, 4), (2, 3, 7, 6), (1, 3, 7, 5), (4, 5, 7, 6)])
            top = [(xs[i] + xs[i + 1]) / 2 for i in range(N)]                      # W bracing
            for i in range(N): [w.beam((a, sy, zb + .4), (top[i], sy, zb + bow(top[i]) - .3), .40, .50) for a in (xs[i], xs[i + 1])]; w.beam((top[i] - .9, sy, zb + bow(top[i]) - .55), (top[i] + .9, sy, zb + bow(top[i]) - .55), .10, 1.0)
            for x in xs: w.beam((x - 1.1, sy, zb + .62), (x + 1.1, sy, zb + .62), .10, .75)
        for i in range(1, N - 1): a, b = top[i], top[i + 1]; [w.beam((a, e * Y, zb + bow(a)), (b, -e * Y, zb + bow(b)), .28, .28) for e in (-1, 1)]
        for a in top[1:-1]: w.beam((a, -Y, zb + bow(a)), (a, Y, zb + bow(a)), .40, .46, (1, 0, 0))
        for x in np.linspace(-H + .5, H - .5, 21): g.ibeam((x, -Y, zb - .05), (x, Y, zb - .05), .40, .80, (1, 0, 0))
        [g.ibeam((-H, y, RAIL - .62), (H, y, RAIL - .62), .36, .56) for y in (-.95, .95)]; pl = Bt("span_w", grey(), C); [pl.box((0, y, RAIL - .32), (SPAN - .4, 1.15, .05)) for y in (-2.3, 2.3)]; hr = Bt("span_h", yellow(), C); [hr.rail([(-H + .4, y, RAIL - .3), (H - .4, y, RAIL - .3)], 1.05, .026) for y in (-2.92, 2.92)]
        o = Bt("span_o", dark(), C); o.tube((-H, 0, RAIL + WIRE), (H, 0, RAIL + WIRE), .012, n=5); o.tube((-H, 0, RAIL + WIRE + .8), (H, 0, RAIL + WIRE + .8), .012, n=5)
        [o.tube((x, 0, RAIL + WIRE), (x, 0, max(RAIL + WIRE + .8, zb + bow(x))), .02, n=5) for x in top[1:-1]]
        lift = Bt("yoke", yellow(), C); [lift.box((e * (H - .1), y, zb + 2.3), (1.0, .8, 1.3)) for e in (-1, 1) for y in (-4.25, 4.25)]; [lift.beam((e * (H - .1), 3.4 * q, zb + 2.2), (e * (H - .1), 4.4 * q, zb + 2.2), .9, .8, (1, 0, 0)) for e in (-1, 1) for q in (-1, 1)]
        gl = haze(M("lamp", (.1, .9, .3), .3, Emission_Color=(.1, 1., .35, 1), Emission_Strength=5.)).m; L = Bt("lamps", gl, C); [L.box((x, y, zb - .75), (.45, .3, .3)) for x in (-1.2, 1.2) for y in (-3.6, 3.6)]
        s.lift = parent([w.done(), g.done(), pl.done(), hr.done(), o.done(), lift.done(), L.done()] + track(-H, H, C, "tr0"), "LIFT", C)
    def towers(s, C):
        w = Bt("tower", white(), C); g = Bt("tower_g", grey(), C); c = Bt("tower_c", concrete(), C, True); y = Bt("tower_y", yellow(), C); d = Bt("tower_d", dark(), C); gl = Bt("tower_gl", haze(M("tglass", (.03, .07, .09), .08)).m, C); s.cw = []
        for e in (-1, 1):
            x0 = e * (X1 + 1.1); xb = e * (X1 + 9.6); xt = e * (X1 + 3.4)
            for q in (-1, 1):
                Y = q * WY; w.beam((x0, Y, 7.4), (x0, Y, TOPZ - 3.2), 1.55, 1.75, (0, 1, 0)); w.beam((xb, Y, 7.4), (xt, Y, TOPZ - 3.4), 1.0, 1.35, (0, 1, 0), .95)
                for z in (15.5, 23.5, 31.5): u = (z - 7.4) / (TOPZ - 10.8); w.beam((x0, Y, z), (lerp((xb, 0, 0), (xt, 0, 0), u)[0], Y, z), .5, .7)
                for z in np.arange(10., TOPZ - 5, 1.15): d.box((x0 - e * .885, Y, z), (.03, .28, .55))                      # rack and guide slots
                d.beam((x0 - e * .95, Y - q * .45, 7.6), (x0 - e * .95, Y - q * .45, TOPZ - 3.4), .12, .12); g.rail([(x0 + e * .2, Y + q * .95, 7.8), (x0 + e * .2, Y + q * .95, 8.)], .1)
                for z in np.arange(8.5, TOPZ - 4, .34): g.beam((x0 + e * .95, Y - .22, z), (x0 + e * .95, Y + .22, z), .03, .03, (1, 0, 0))   # ladder
                [g.beam((x0 + e * .95, Y + o, 8.), (x0 + e * .95, Y + o, TOPZ - 3), .05, .05) for o in (-.24, .24)]
            for z in (16.6, 24., 31.4): w.beam((xb + (xt - xb) * (z - 7.4) / (TOPZ - 10.8), -WY, z), (xb + (xt - xb) * (z - 7.4) / (TOPZ - 10.8), WY, z), .7, .8, (1, 0, 0))
            for a, b in ((16.6, 24.), (24., 31.4)): X = lambda z: xb + (xt - xb) * (z - 7.4) / (TOPZ - 10.8); [w.beam((X(a), q * WY, a), (X(b), -q * WY, b), .32, .32) for q in (-1, 1)]
            # machine house in the lintel
            xm = e * (X1 + 2.2); w.box((xm, 0, TOPZ - 1.9), (5.2, 14.4, 2.9)); w.box((xm, 0, TOPZ - .25), (6.6, 15.8, .35)); w.box((xm, 0, TOPZ - 3.45), (6.2, 15.2, .3)); g.rail([(xm + a, b, TOPZ - .1) for a, b in ((-3.1, -7.7), (3.1, -7.7), (3.1, 7.7), (-3.1, 7.7), (-3.1, -7.7))], 1.1, .03); g.rail([(xm + a, b, TOPZ - 3.3) for a, b in ((-3., -7.5), (3., -7.5), (3., 7.5), (-3., 7.5), (-3., -7.5))], 1.05, .03)
            [gl.box((xm + a * 2.61, b, TOPZ - 1.7), (.05, 1.5, 1.)) for a in (-1, 1) for b in (-4.6, -1.6, 1.6, 4.6)]; [gl.box((xm + b, a * 7.21, TOPZ - 1.7), (1.3, .05, 1.)) for a in (-1, 1) for b in (-1.2, 1.2)]; d.tube((xm, 5, TOPZ), (xm, 5, TOPZ + 4.5), .05, n=6); [d.box((xm + e * 1.5, y_, TOPZ + .5), (1.6, 1.6, 1.1)) for y_ in (-3, 1.)]
            # counterweight: steel case filled with ballast, on its own guides
            k = Bt(f"cw{e}", paint("ballast", (.72, .25, .025), .5, 0., .45, .35), C); kx = e * (X1 + 3.0); k.box((kx, 0, 0), (2.0, 8.6, 5.2)); [k.box((kx - e * 1.03, b, 0), (.10, .22, 5.2)) for b in np.linspace(-4.1, 4.1, 7)]; [k.box((kx - e * 1.05, 0, z), (.12, 8.6, .24)) for z in (-2.48, 0, 2.48)]; k.box((kx, 0, 2.75), (.7, 9.0, .35)); s.cw.append(parent([k.done()], f"CW{e}", C))
            # foundation: two pile caps and a deck
            for X in (x0, xb): c.box((X, 0, 5.9), (4.4, 17., 3.0)); [c.tube((X + a, b, -6), (X + a, b, 4.5), .75, n=20) for a in (-1.2, 1.2) for b in (-7, -2.4, 2.4, 7)]
            c.box(((x0 + xb) / 2, 0, 7.15), (12., 3.4, .5)); [y.rail([(x0 - e * 2., b, 7.4), (xb + e * 2., b, 7.4)], 1.05, .03) for b in (-8.3, 8.3)]
            for z in (1.4, 2.2, 3.0): d.beam((x0 - e * 2.6, -9.5, z), (x0 - e * 2.6, 9.5, z), .35, .30, (1, 0, 0))
            [d.beam((x0 - e * 2.7, b, -3), (x0 - e * 2.7, b, 4.2), .35, .35, (1, 0, 0)) for b in np.linspace(-9, 9, 9)]
        # control room: the chequered building beside the +x tower
        ch = M("cheq", rough=.8); P = ch.pos(); q = ch.node("SeparateXYZ", {0: P}).outputs; mm = ch.math; f = lambda v: mm('FLOOR', mm('DIVIDE', v, 1.15)); a = mm('PINGPONG', mm('ADD', mm('ADD', f(q[0]), f(q[2])), f(mm('ADD', q[1], .4))), 1.); ch.base(ch.mix(a, (.80, .78, .74, 1), (.62, .055, .035, 1))); r = Bt("cabin", haze(ch).m, C); cx = X1 + 27; r.box((cx, -11.5, 11.2), (20, 6.5, 6.6)); w.box((cx, -11.5, 14.7), (21.2, 7.7, .35)); w.box((cx, -11.5, 11.3), (21.2, 7.9, .22)); [gl.box((cx - 8.4 + 2.4 * i, -11.5 + 3.27 * k_, z), (1.3, .06, 1.25)) for i in range(8) for z in (9.7, 12.9) for k_ in (-1, 1)]; g.rail([(cx + a, b, 14.9) for a, b in ((-10.4, -15.2), (10.4, -15.2), (10.4, -7.8), (-10.4, -7.8), (-10.4, -15.2))], 1.); c.box((cx, -11.5, 7.2), (23, 10, 1.0)); [c.tube((cx + a, -11.5 + b, -6), (cx + a, -11.5 + b, 6.8), .55, n=16) for a in (-9, -3, 3, 9) for b in (-3.6, 3.6)]; d.tube((cx + 6, -11.5, 14.8), (cx + 6, -11.5, 24), .08, n=6); d.box((cx + 6, -11.5, 22.6), (1.6, .1, .6))
        [q_.done() for q_ in (w, g, c, y, d, gl, r)]
    def approach(s, C, reach):
        P = []; a0 = X1 + 11.6
        g = Bt("ap_g", white(), C); G = Bt("ap_s", grey(), C); c = Bt("ap_c", concrete(), C, True); h = Bt("ap_h", yellow(), C); o = Bt("ap_o", grey(), C); w = Bt("ap_w", dark(), C); PR = coll("ap_protos"); PR.hide_render = True
        for y in (-1.05, 1.05): g.ibeam((-AP / 2 + .06, y, RAIL - 1.28), (AP / 2 - .06, y, RAIL - 1.28), .46, 1.75, (0, 1, 0), .06, .05); [g.box((x, y, RAIL - 1.28), (.05, .42, 1.6)) for x in np.linspace(-AP / 2 + .4, AP / 2 - .4, 12)]
        for a, b in zip(np.linspace(-AP / 2 + .4, AP / 2 - .4, 7), np.linspace(-AP / 2 + .4, AP / 2 - .4, 7)[1:]): G.beam((a, -1, RAIL - 1.7), (b, 1, RAIL - 1.7), .12, .12); G.beam((a, 1, RAIL - 1.7), (b, -1, RAIL - 1.7), .12, .12); G.beam((a, -1.05, RAIL - .7), (a, 1.05, RAIL - .7), .2, .3, (1, 0, 0))
        [G.box((0, y, RAIL - .36), (AP - .05, .95, .05)) for y in (-2.0, 2.0)]; [G.beam((x, -2.5, RAIL - .44), (x, 2.5, RAIL - .44), .1, .12, (1, 0, 0)) for x in np.linspace(-AP / 2 + .4, AP / 2 - .4, 10)]; [h.rail([(-AP / 2, y, RAIL - .34), (AP / 2, y, RAIL - .34)], 1.05, .025) for y in (-2.45, 2.45)]
        c.box((-AP / 2, 0, RAIL - 2.65), (2.3, 6.2, .95)); [c.tube((-AP / 2, y, -8), (-AP / 2, y, RAIL - 3.1), .62, n=20) for y in (-2.1, 2.1)]; c.box((-AP / 2, 0, 1.5), (1.0, 4.2, .8))
        o.beam((-AP / 2, 3.35, RAIL - 2.4), (-AP / 2, 3.35, RAIL + 7.6), .26, .26); [o.tube((-AP / 2, 3.35, RAIL + z), (-AP / 2, .1, RAIL + z2), .04, n=6) for z, z2 in ((7., 6.5), (5.4, 6.45), (5.4, 5.75))]; [w.tube((-AP / 2, 3.1, RAIL + z), (-AP / 2, 2.7, RAIL + z), .10, n=8) for z in (6.93, 5.42)]
        w.tube((-AP / 2, 0, RAIL + WIRE), (AP / 2, 0, RAIL + WIRE), .012, n=5); sg = np.linspace(-1, 1, 9); [w.tube((a * AP / 2, 0, RAIL + WIRE + .35 + .6 * a * a), (b * AP / 2, 0, RAIL + WIRE + .35 + .6 * b * b), .012, n=5) for a, b in zip(sg, sg[1:])]
        L = [q.done() for q in (g, G, c, h, o, w)] + track(-AP / 2, AP / 2, C, "tr1")
        for q in L: C.objects.unlink(q); PR.objects.link(q)
        s.xe = a0 + AP * reach
        for e in (-1, 1):
            for i in range(reach): q = bpy.data.objects.new("ap", None); q.instance_type = 'COLLECTION'; q.instance_collection = PR; q.location = (e * (a0 + AP * (i + .5)), 0, 0); q.rotation_euler = (0, 0, 0 if e > 0 else PI); C.objects.link(q)
        PR.hide_render = False; bpy.context.scene.collection.children.unlink(PR)
        # short deck through each tower
        for e in (-1, 1):
            track(min(e * H, e * a0), max(e * H, e * a0), C, f"trt{e}"); q = Bt(f"tdeck{e}", grey(), C); [q.ibeam((e * (H + .3), y, RAIL - .9), (e * a0, y, RAIL - .9), .4, 1.1) for y in (-1.05, 1.05)]; [q.box((e * (H + a0) / 2, y, RAIL - .36), (a0 - H - .3, 1.2, .05)) for y in (-2.1, 2.1)]; q.done(); t = Bt(f"twire{e}", dark(), C); t.tube((e * H, 0, RAIL + WIRE), (e * a0, 0, RAIL + WIRE), .012, n=5); t.done()
    def ropes(s, C):
        """drawn unit-long and stretched: span side and weight side of each sheave"""
        s.rp = []; m = paint("rope", (.10, .10, .105), .45, .5, .2)
        for e in (-1, 1):
            for x, k in ((e * (H - .1), 'span'), (e * (X1 + 3.0), 'cw')):
                b = Bt("rope", m, C, True); [b.tube((x + o, y + q, 0), (x + o, y + q, 1), .032, n=6) for y in (-4.25, 4.25) for q in (-.24, 0, .24) for o in (-.12, .12)]; s.rp.append((b.done(), k))
            sh = Bt("sheave", dark(), C, True); [sh.tube((e * (X1 + 1.45), y - .35, TOPZ - 3.0), (e * (X1 + 1.45), y + .35, TOPZ - 3.0), 1.55, n=36) for y in (-4.25, 4.25)]; sh.done()
    def set(s, u):
        """u = 0 span down, 1 = up."""
        s.u = u; z = LIFT * u; s.lift.location.z = z; zc = CW0 - z
        for c in s.cw: c.location.z = zc
        for o, k in s.rp: a = RAIL + 2.0 + z if k == 'span' else zc + 2.9; o.location.z = a; o.scale.z = max(TOPZ - 3.0 - a, .01)
