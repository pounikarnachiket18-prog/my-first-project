"""Hand props and the cottage kitchen."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from . import materials as M, sets as S
def mesh(name, V_, F_, mats, mi=None, smooth=True, bev=0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V_], [], F_); [me.materials.append(m) for m in (mats if isinstance(mats, (list, tuple)) else [mats])]
    if mi is not None: me.polygons.foreach_set("material_index", mi)
    me.polygons.foreach_set("use_smooth", np.full(len(F_), smooth)); o = S.obj(name, me)
    if bev: b = o.modifiers.new("b", 'BEVEL'); b.width = bev; b.segments = 2
    return o
def lathe(V_, F_, prof, n=32, c=(0, 0, 0)):
    o = len(V_)
    for r, z in prof: V_ += [(c[0]+r*math.cos(6.2832*i/n), c[1]+r*math.sin(6.2832*i/n), c[2]+z) for i in range(n)]
    F_ += [(o+a*n+i, o+a*n+(i+1) % n, o+(a+1)*n+(i+1) % n, o+(a+1)*n+i) for a in range(len(prof)-1) for i in range(n)]
def tube(V_, F_, pts, r, n=8):
    pts = [Vector(p) for p in pts]; o = len(V_)
    for k, p in enumerate(pts):
        d = (pts[min(k+1, len(pts)-1)]-pts[max(k-1, 0)]).normalized(); u = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); w = d.cross(u); V_ += [tuple(p+(u*math.cos(6.2832*i/n)+w*math.sin(6.2832*i/n))*(r[k] if hasattr(r, '__len__') else r)) for i in range(n)]
    F_ += [(o+k*n+i, o+k*n+(i+1) % n, o+(k+1)*n+(i+1) % n, o+(k+1)*n+i) for k in range(len(pts)-1) for i in range(n)]
def mug(name="Mug", col="#efe4cd", band="#6f8f63", tea=True):
    """stoneware mug, origin at the base centre, handle along -X"""
    V_, F_ = [], []; lathe(V_, F_, [(.001, .004), (.034, .0), (.040, .006), (.0425, .030), (.0420, .065), (.0425, .092), (.0415, .095), (.0385, .092), (.0380, .040), (.034, .010), (.001, .008)]); k = len(F_)
    tube(V_, F_, [(-.040-.032*math.sin(t), 0, .050+.028*math.cos(t)) for t in np.linspace(0, math.pi, 10)], .0062); h = len(F_)
    lathe(V_, F_, [(.0385, .080), (.001, .080)] if tea else [(.001, .009), (.001, .0091)])
    m, nt, b = M.new("glaze"+col)
    if nt:
        g = M.N(nt, 'ShaderNodeTexCoord'); s = M.N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Object'], s.inputs[0]); r = M.ramp(nt, s.outputs[2], [(.0, (0,)*3), (.055, (0,)*3), (.056, (1,)*3), (.078, (1,)*3), (.079, (0,)*3)]); n = M.noise(nt, 40, 3, g.outputs['Object']); c = M.mix(nt, M.srgb(col), M.srgb("#d8c49c"), M.ramp(nt, n.outputs[0], [(.5, (0,)*3), (.7, (.5,)*3)])); nt.links.new(M.mix(nt, c, M.srgb(band), r), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .28
    return mesh(name, V_, F_, [m, M.simple("tea", (.10, .032, .008), .08)], [0]*h+[1]*(len(F_)-h))
def round_table(loc=(0, 0, 0), r=.36, h=.72):
    V_, F_ = [], []; lathe(V_, F_, [(.001, h-.022), (r-.01, h-.022), (r, h-.012), (r-.004, h), (.001, h)], 48); lathe(V_, F_, [(.03, .05), (.028, h-.03)], 16)
    for a in (0.5, 2.6, 4.7): tube(V_, F_, [(math.cos(a)*q*.30, math.sin(a)*q*.30, .22-.22*q**1.4+.012) for q in np.linspace(.05, 1, 8)], .015)
    o = mesh("GardenTable", V_, F_, plaster("painted_iron", "#7f9a8c")); o.location = loc; return o
def wood(name="oldpine", a="#6b4a2c", b_="#a77b4c", sc=(1.6, 22, 22)):
    m, nt, b = M.new(name)
    if nt: L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); mp = M.N(nt, 'ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = sc; n = M.noise(nt, 1.6, 6, mp.outputs[0]); L.new(M.ramp(nt, n.outputs[0], [(.3, M.srgb(a)), (.7, M.srgb(b_))]), b.inputs['Base Color']); L.new(M.bump(nt, n.outputs[0], .35, .003), b.inputs['Normal']); b.inputs['Roughness'].default_value = .55
    return m
def plaster(name, col):
    m, nt, b = M.new(name)
    if nt: tc = M.N(nt, 'ShaderNodeTexCoord'); n = M.noise(nt, 2.2, 6, tc.outputs['Object']); n2 = M.noise(nt, 26, 5, tc.outputs['Object']); nt.links.new(M.mix(nt, M.srgb(col), M.mix(nt, M.srgb(col), (.30, .27, .22), .35), M.ramp(nt, n.outputs[0], [(.45, (0,)*3), (.8, (.6,)*3)])), b.inputs['Base Color']); nt.links.new(M.bump(nt, n2.outputs[0], .35, .004), b.inputs['Normal']); b.inputs['Roughness'].default_value = .9
    return m
def kitchen():
    """Rose Cottage kitchen, seen through its doorway. Room x -1.9..1.9, y -1.7..2.0, doorway at y=-1.7. Window in the left wall."""
    w, d0, d1, h = 1.9, -1.7, 2.0, 2.45; W, WF, P, PF, B, BF = [], [], [], [], [], []
    wl = plaster("limewash", "#ded3bd"); pine = wood(); dark = wood("oldbeam", "#2c1d12", "#54381f"); sage = M.simple("sagepaint", M.srgb("#8f917c"), .5)
    S.box(W, WF, (0, d1+.1, h/2), (2*w+.4, .2, h)); S.box(W, WF, (w+.1, (d0+d1)/2, h/2), (.2, d1-d0, h)); S.box(W, WF, (0, (d0+d1)/2, h+.05), (2*w+.4, d1-d0+.4, .1))
    y0, y1, z0, z1 = -.25, 1.15, .98, 1.98      # window opening
    S.box(W, WF, (-w-.12, (d0+y0)/2, h/2), (.24, y0-d0, h)); S.box(W, WF, (-w-.12, (y1+d1)/2, h/2), (.24, d1-y1, h)); S.box(W, WF, (-w-.12, (y0+y1)/2, z0/2), (.24, y1-y0, z0)); S.box(W, WF, (-w-.12, (y0+y1)/2, (z1+h)/2), (.24, y1-y0, h-z1))
    mesh("KitchenWalls", W, WF, wl, smooth=False); W, WF = [], []
    for s in (-1, 1): S.box(W, WF, (s*(w/2+.36), d0-.12, h/2), (w-.62, .24, h))
    S.box(W, WF, (0, d0-.12, (2.08+h)/2), (2*w, .24, h-2.08)); mesh("HallWall", W, WF, plaster("hallwall", "#3b3228"), smooth=False)
    for s in (-1, 1): S.box(B, BF, (s*.72, d0-.16, 1.05), (.11, .34, 2.1))
    S.box(B, BF, (0, d0-.16, 2.14), (1.55, .34, .13))
    for y in (-.9, .15, 1.2): S.box(B, BF, (0, y, h-.07), (2*w, .16, .17))
    mesh("Beams", B, BF, dark, smooth=False, bev=.01)
    for y in (y0, (y0+y1)/2, y1): S.box(P, PF, (-w-.16, y, (z0+z1)/2), (.05, .055, z1-z0))
    for z in (z0, (z0+z1)/2, z1): S.box(P, PF, (-w-.16, (y0+y1)/2, z), (.05, y1-y0, .05))
    S.box(P, PF, (-w+.02, (y0+y1)/2, z0-.02), (.34, y1-y0+.16, .045)); mesh("Window", P, PF, M.simple("whitepaint", (.72, .70, .64), .45), smooth=False, bev=.004)
    fl = mesh("Flags", [(-w, d0-2.6, 0), (w, d0-2.6, 0), (w, d1, 0), (-w, d1, 0)], [(0, 1, 2, 3)], S.tex("flags", "stone_pathway", .55, (.95, .86, .74), .6), smooth=False)
    T, TF = [], []; ty = .10      # scrubbed table
    for i in range(6): S.box(T, TF, (0, ty-.35+.14*i, .755), (1.45, .134, .04))
    for sx in (-1, 1):
        for sy in (-1, 1): S.box(T, TF, (sx*.63, ty+sy*.33, .37), (.075, .075, .74))
        S.box(T, TF, (sx*.63, ty, .68), (.03, .62, .10))
    for sy in (-1, 1): S.box(T, TF, (0, ty+sy*.33, .68), (1.22, .03, .10))
    mesh("KitchenTable", T, TF, pine, smooth=False, bev=.006)
    D, DF = [], []; dx, dy = .55, d1-.20      # dresser with plates on the back wall
    S.box(D, DF, (dx, dy, .44), (1.5, .42, .88)); S.box(D, DF, (dx, dy-.02, .90), (1.58, .48, .04)); S.box(D, DF, (dx, d1-.03, 1.5), (1.5, .04, 1.2))
    for z in (1.22, 1.56, 1.90): S.box(D, DF, (dx, d1-.13, z), (1.5, .20, .025))
    for s in (-1, 1): S.box(D, DF, (dx+s*.75, d1-.13, 1.42), (.03, .22, 1.04))
    for k in range(3): S.box(D, DF, (dx-.5+.5*k, dy-.215, .38), (.44, .02, .58)); S.box(D, DF, (dx-.5+.5*k, dy-.215, .77), (.44, .02, .14))
    mesh("Dresser", D, DF, sage, smooth=False, bev=.006); C, CF = [], []; rng = np.random.default_rng(2)
    for z in (1.24, 1.58):
        for k in range(6):
            x = dx-.62+.25*k; o = len(C); lathe(C, CF, [(.001, .0), (.055, .002), (.095, .012), (.098, .016), (.055, .007), (.001, .005)], 28)
            R = Matrix.Rotation(math.radians(78+rng.normal()*2), 3, 'X')
            for i in range(o, len(C)): q = R@Vector(C[i]); C[i] = (q.x+x, q.y+d1-.075, q.z+z+.098)
    mesh("Plates", C, CF, M.simple("creamware", M.srgb("#e8dcc2"), .25)); J, JF = [], []
    for x, s in ((dx-.55, 1.), (dx-.30, .8), (dx+.55, 1.1)): lathe(J, JF, [(.001, 0), (.05*s, 0), (.062*s, .05*s), (.055*s, .13*s), (.035*s, .16*s), (.040*s, .18*s), (.001, .18*s)], 24, (x, dy-.05, .92))
    mesh("Jugs", J, JF, M.simple("stoneware", M.srgb("#8a7a5f"), .4))
    K, KF = [], []; S.box(K, KF, (-1.05, d1-.02, 1.68), (.62, .035, .09))
    for k in range(3): tube(K, KF, [(-1.27+.22*k, d1-.03, 1.68), (-1.27+.22*k, d1-.11, 1.70)], .011)
    mesh("Pegs", K, KF, pine, smooth=False)
