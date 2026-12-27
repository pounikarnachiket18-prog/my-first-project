"""Moving cloth and wind: Meher's anarkali skirt and dupatta are re-shaped every frame from the body's motion, hair by a wind node group.

update(actor, t, vel, turn, wind) - vel: world m/s of the wearer, turn: rad/s of yaw, wind: world vector (1 = light breeze)
"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from . import materials as M
NA, NR, NL, NW = 288, 46, 90, 14        # skirt: around, down; dupatta: along, across
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def silk(name, col, dark, gold, border):
    m, nt, b = M.new(name)
    if not nt: return m
    L = nt.links; N = M.N; uv = N(nt, 'ShaderNodeTexCoord').outputs['UV']; s = N(nt, 'ShaderNodeSeparateXYZ'); L.new(uv, s.inputs[0]); c1, c2, g = M.srgb(col), M.srgb(dark), M.srgb(gold)
    n = M.noise(nt, 5, 3, uv); c = M.mix(nt, c1, c2, M.ramp(nt, n.outputs[0], [(.35, (0,)*3), (.75, (1,)*3)]))
    # small woven butis + gold border bands, in UV metres
    v = N(nt, 'ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 9; v.inputs['Randomness'].default_value = 0; L.new(uv, v.inputs['Vector']); dot = M.ramp(nt, v.outputs['Distance'], [(.09, (1,)*3), (.105, (0,)*3)])
    ed = s.outputs[1]; bands = M.ramp(nt, ed, [(0, (0,)*3), (border[0]-.002, (0,)*3), (border[0], (1,)*3), (border[0]+.012, (1,)*3), (border[0]+.014, (.25,)*3), (border[1]-.03, (.25,)*3), (border[1]-.026, (1,)*3)])
    w = N(nt, 'ShaderNodeTexVoronoi'); w.inputs['Scale'].default_value = 34; w.inputs['Randomness'].default_value = 0; L.new(uv, w.inputs['Vector']); zar = M.ramp(nt, w.outputs['Distance'], [(.22, (1,)*3), (.27, (0,)*3)])
    a = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(bands, a.inputs[0]); a.inputs[1].default_value = 1
    inb = N(nt, 'ShaderNodeMath', operation='GREATER_THAN'); L.new(ed, inb.inputs[0]); inb.inputs[1].default_value = border[0]; z = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(inb.outputs[0], z.inputs[0]); L.new(zar, z.inputs[1])
    f = N(nt, 'ShaderNodeMath', operation='MAXIMUM'); L.new(a.outputs[0], f.inputs[0]); L.new(z.outputs[0], f.inputs[1]); f2 = N(nt, 'ShaderNodeMath', operation='MAXIMUM'); L.new(f.outputs[0], f2.inputs[0]); L.new(dot, f2.inputs[1])
    L.new(M.mix(nt, c, g, f2.outputs[0]), b.inputs['Base Color']); L.new(f2.outputs[0], b.inputs['Metallic']); M.val(b, Roughness=.42); b.inputs['Sheen Weight'].default_value = .12; b.inputs['Sheen Tint'].default_value = (1, .55, .5, 1)
    wv = M.noise(nt, 420, 2, uv); L.new(M.bump(nt, wv.outputs[0], .18, .001), b.inputs['Normal']); return m
def _grid(name, nu, nv, uvf, mat, col, closed):
    me = bpy.data.meshes.new(name); V = [(0, 0, 0)]*(nu*nv); F = [(j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i) for j in range(nv-1) for i in range(nu if closed else nu-1)]; me.from_pydata(V, [], F); ul = me.uv_layers.new(name="UV"); k = 0
    for p in me.polygons:
        i0 = p.vertices[0] % nu
        for vi in p.vertices: i, j = vi % nu, vi//nu; i = nu if closed and i == 0 and i0 == nu-1 else i; ul.data[k].uv = uvf(i, j); k += 1
    me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True]*len(F)); o = bpy.data.objects.new(name, me); col.objects.link(o); s = o.modifiers.new("Sub", 'SUBSURF'); s.levels = 0; s.render_levels = 1; return o
def make_skirt(ctx):
    N = ctx["N"]; J, hipz, neck = ctx["J"], ctx["hipz"], ctx["neck"]; ku = next(o for o in ctx["parts"] if o.name.endswith("_kurta")); a = np.empty(len(ku.data.vertices)*3); ku.data.vertices.foreach_get("co", a); c = a.reshape(-1, 3); zt = hipz+.185
    r = c[(np.abs(c[:,2]-zt) < .02) & (np.abs(c[:,0]) < .25)]; q = ctx["sp"].get("silk", ("#9a1029", "#6d0a1b", "#e0b45a")); m = silk(N+"_silk", *q, (1.0-.115, 1.0)); o = _grid(N+"_skirt", NA, NR, lambda i, j: (i/NA*3.2, j/(NR-1)), m, ctx["body"].users_collection[0], True)
    o["zt"] = float(zt); o["rx"] = float(np.abs(r[:,0]).max()+.004); o["yf"] = float(r[:,1].min()-.004); o["yb"] = float(r[:,1].max()+.004); o["zb"] = .035; o.parent = ctx["rig"]; s = o.modifiers.new("t", 'SOLIDIFY'); s.thickness = .0015; ctx["parts"].append(o)
    from .groom import tube; g = M.simple(N+"_zari", M.srgb("#d9a441"), .35, .9); cy = (o["yf"]+o["yb"])/2; ry = (o["yb"]-o["yf"])/2      # gold waistband covers the seam
    for i, dz in enumerate((.006, -.004, -.014)): tube(ctx, f"waist{i}", [(math.sin(t)*(o["rx"]+.012), cy-math.cos(t)*(ry+.012), zt+dz) for t in np.linspace(0, 2*math.pi, 72, endpoint=False)], .0058, g if i != 1 else m, "spine04", True)
def make_dupatta(ctx):
    N = ctx["N"]; m = silk(N+"_dupatta", *ctx["sp"].get("veil", ("#ad1a33", "#8a1127", "#e6bd66")), (2.1, 2.3)); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Alpha'].default_value = .82
    o = _grid(N+"_dupattacloth", NL, NW, lambda i, j: (i/(NL-1)*2.4, j/(NW-1)*.5), m, ctx["body"].users_collection[0], False); o.parent = ctx["rig"]; J = ctx["J"]; o["sx"], o["sy"], o["sz"] = [float(q) for q in J["joint-l-shoulder"]]; o["ny"] = float(ctx["neck"][1]); o["nz"] = float(ctx["neck"][2]); ctx["parts"].append(o)
    bv = []; [bv.append(p) for p in ctx["parts"] if p.name.endswith("_kurta")]; c = np.empty(len(bv[0].data.vertices)*3); bv[0].data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); k = (np.abs(c[:,0]-.10) < .04)
    o["front"] = [float(c[k & (np.abs(c[:,2]-z) < .03), 1].min()) for z in np.linspace(ctx["neck"][2]-.02, ctx["hipz"], 8)]; o["back"] = [float(c[k & (np.abs(c[:,2]-z) < .03), 1].max()) for z in np.linspace(ctx["neck"][2]-.02, ctx["hipz"], 8)]; o["hz"] = float(ctx["hipz"])
def wind_modifier(o):
    ng = bpy.data.node_groups.get("DeformHair"); 
    if not ng:
        ng = bpy.data.node_groups.new("DeformHair", 'GeometryNodeTree'); ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry'); a = ng.nodes.new("NodeGroupInput"); b = ng.nodes.new("GeometryNodeDeformCurvesOnSurface"); c = ng.nodes.new("NodeGroupOutput"); ng.links.new(a.outputs[0], b.inputs[0]); ng.links.new(b.outputs[0], c.inputs[0])
    o.modifiers.new("Deform", 'NODES').node_group = ng; g = bpy.data.node_groups.new("HairWind", 'GeometryNodeTree'); I = g.interface; I.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); I.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = g.nodes, g.links; a = N.new("NodeGroupInput"); z = N.new("NodeGroupOutput"); sp = N.new("GeometryNodeSetPosition"); par = N.new("GeometryNodeSplineParameter"); pw = N.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.7; L.new(par.outputs['Factor'], pw.inputs[0])
    no = N.new("ShaderNodeTexNoise"); no.name = "gust"; no.noise_dimensions = '4D'; no.inputs['Scale'].default_value = 5.; no.inputs['Detail'].default_value = 1; po = N.new("GeometryNodeInputPosition"); L.new(po.outputs[0], no.inputs['Vector']); sb = N.new("ShaderNodeVectorMath"); sb.operation = 'SUBTRACT'; L.new(no.outputs[1], sb.inputs[0]); sb.inputs[1].default_value = (.5, .5, .5)
    tb = N.new("ShaderNodeVectorMath"); tb.name = "turb"; tb.operation = 'SCALE'; L.new(sb.outputs[0], tb.inputs[0]); tb.inputs['Scale'].default_value = .1; dr = N.new("ShaderNodeVectorMath"); dr.name = "dir"; dr.operation = 'ADD'; L.new(tb.outputs[0], dr.inputs[0]); dr.inputs[1].default_value = (0, 0, 0)
    ml = N.new("ShaderNodeVectorMath"); ml.operation = 'SCALE'; L.new(dr.outputs[0], ml.inputs[0]); L.new(pw.outputs[0], ml.inputs['Scale']); L.new(a.outputs[0], sp.inputs[0]); L.new(ml.outputs[0], sp.inputs['Offset']); L.new(sp.outputs[0], z.inputs[0]); o.modifiers.new("Wind", 'NODES').node_group = g
def _put(o, P): o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); o.data.update()
def _seated(top, W, th, tw, pl, hip, kn, toe, drag, t):
    """lap, fall over the knees, and the back half resting on the seat: five guide rings joined by arc length"""
    S, C = np.sin(th), np.cos(th); c = np.clip(C, 0, 1)**.7; bk = sm(.05, .45, -C); sg = np.sign(S)*np.abs(S)**.8; st = hip[2]-.085; one = np.ones_like(S); P = lambda x, y, z: np.stack([x*one, y*one, z*one], -1)[0]
    ky, kz = kn[1], kn[2]; fy = min(ky-.17, toe[1]-.03); w0 = top[0]; mix = lambda a, b, k: a*(1-k)+b*k
    w1 = P(sg*.215, hip[1]-.09*C+.03, mix(st+.13, hip[2]+.145, c)); w2 = P(sg*mix(.335, .25, c), mix(mix(ky+.10, ky-.045, c), hip[1]+.17*-C, bk), mix(mix(st+.055, kz+.118, c), st+.03, bk)); w3 = P(sg*mix(.36, .33, c), mix(mix(ky-.075, ky-.165, c), hip[1]+.20*-C, bk), mix(mix(st-.14, kz-.10, c), st+.016, bk)); w4 = P(sg*mix(.41, .40, c), mix(mix(ky-.10, fy, c), hip[1]+.235*-C, bk), mix(.10, st+.012, bk))
    G = np.stack([w0, w1, w2, w3, w4]); d = np.linalg.norm(np.diff(G, axis=0), axis=-1); cum = np.concatenate([np.zeros((1, d.shape[1])), np.cumsum(d, 0)]); cum /= cum[-1]; n = len(tw); O = np.empty((n, G.shape[1], 3)); u = tw[:, 0]
    for i in range(G.shape[1]):
        for k in range(3): O[:, i, k] = np.interp(u, cum[:, i], G[:, i, k])
    for _ in range(5): O[1:-1] = (O[:-2]+2*O[1:-1]+O[2:])/4       # round the knees and the lap
    fall = sm(.45, .8, tw)*(1-bk); O[..., 0] += S*pl*1.1*(.35+fall); O[..., 1] -= C*pl*1.1*fall; O[..., 2] += np.abs(pl)*.55*(1-fall)*sm(.05, .3, tw); O[..., :2] += drag[None, None, :2]*.5*(fall*tw**2)[..., None]; O[..., 1] += np.sin(1.9*t+th*2)*.006*fall; return O
def _over_seat(Q, T, th, top=-2.38, front=-.28, m=.022):
    """keep the cloth out of the swing: it lies on the pad and falls over the front edge. T: wearer -> swing space.
    Points inside slide outwards along rays from a line deep below the seat, so neighbours stay neighbours round the edge"""
    A, o = T[:3, :3], T[:3, 3]; X = Q@A.T+o; y, z = X[..., 1], X[..., 2]; zt, yf = top+m*.6, front-m; cy, cz = front+.35, top-.9; dy, dz = y-cy, z-cz
    inside = (z < zt) & (y > yf) & (np.abs(X[..., 0]) < .90); fr = 1-sm(.25, .55, -np.cos(th)); k = np.minimum((zt-cz)/np.maximum(dz, 1e-3), np.where(dy < -1e-3, (yf-cy)/np.minimum(dy, -1e-3), 1e3)); k = np.clip(k, 1, 40)
    X[..., 1] = np.where(inside, y+dy*(k-1)*fr, y); X[..., 2] = np.where(inside, (z+dz*(k-1))*fr+zt*(1-fr), z); return (X-o)@np.linalg.inv(A).T
def update(actor, t, vel=(0, 0, 0), turn=0., wind=(0, 0, 0), lift=0., seat=None):
    rig = actor.rig; name = rig.name.split("_")[0]; R = rig.matrix_world.to_3x3().inverted(); vl = np.array(R@Vector(vel)); wl = np.array(R@Vector(wind)); drag = wl*.075-vl*.13; g = lambda f, p: math.sin(f*t+p)
    h = next((o for o in bpy.data.objects if o.name == name+"_hair" and o.modifiers.get("Wind")), None)
    if h:
        n = h.modifiers["Wind"].node_group.nodes; sp = min(2.5, float(np.linalg.norm(drag))/.10); n["gust"].inputs['W'].default_value = t*.55; n["turb"].inputs['Scale'].default_value = .035+.13*sp; d = drag*.95+np.array([-turn*.02, 0, .02*sp]); n["dir"].inputs[1].default_value = tuple(d*(1+.25*g(1.7, 0)))
    P = actor.P; M_ = lambda b: np.array(P.M(b)@P.inv[b])
    s = next((o for o in bpy.data.objects if o.name == name+"_skirt"), None)
    if s:
        A = M_("spine04"); tw = np.linspace(0, 1, NR)[:, None]; th = np.linspace(0, 2*math.pi, NA, endpoint=False)[None]; zt, zb = s["zt"], s["zb"]; cy = (s["yf"]+s["yb"])/2; ry = (s["yb"]-s["yf"])/2; lag = th-turn*.16*tw**1.4
        fl = .012+.10*tw+.165*tw**1.5+min(.28, abs(turn)*.045)*tw**1.3+lift*tw**1.5; pl = np.sin(lag*18+.8*np.sin(lag*5))*.016*tw**.8+np.sin(lag*7+1.3+1.1*t*.6)*.020*tw**1.3
        rx = (s["rx"]+fl+pl); ryy = (ry+fl+pl); W = np.stack([np.sin(lag)*rx, cy-np.cos(lag)*ryy, np.broadcast_to(zt-(zt-zb)*tw, rx.shape)], -1); top = W@A[:3, :3].T+A[:3, 3]
        # hem hangs under the pelvis, trails the motion, is pushed out by the knees and feet
        f = lambda b: np.array(P.head(b)); hipc = (f("upperleg01.L")+f("upperleg01.R"))/2; gc = hipc*[1, 1, 0]; root0 = np.array([0, cy, 0]); H = W+(gc-root0)*[1, 1, 0]; H[..., 2] += (hipc[2]-(f0 := float((P.rest["upperleg01.L"].to_translation()).z)))*(1-tw)
        H[..., :2] += (drag[None, None, :2]*.95*tw[..., None]**1.6); wv = np.sin(2.3*t+lag*3+tw*4)*.012+np.sin(3.7*t-lag*5+tw*6)*.007; sp = min(2.2, float(np.linalg.norm(drag))/.1); H[..., :2] *= 1; H[..., 0] += np.sin(lag)*wv*tw*(.5+sp); H[..., 1] -= np.cos(lag)*wv*tw*(.5+sp); H[..., 2] += (.02*sp*np.clip((np.stack([np.sin(lag), -np.cos(lag)], -1)@(drag[:2]/(np.linalg.norm(drag[:2])+1e-6))), 0, 1)+min(.10, abs(turn)*.018)+lift*.4)*tw**2
        k = sm(.0, .28, tw)[..., None]; Q = top*(1-k)+H*k
        for it in range(4):
            Q0 = Q.copy()
            for b0, b1, r in (("upperleg01.L", "lowerleg01.L", .095), ("upperleg01.R", "lowerleg01.R", .095), ("lowerleg01.L", "foot.L", .075), ("lowerleg01.R", "foot.R", .075), ("foot.L", "toe2-1.L", .07), ("foot.R", "toe2-1.R", .07)):
                a, b = f(b0), f(b1); d = b-a; u = np.clip(((Q-a)@d)/(d@d), 0, 1); c = a+u[..., None]*d; v = Q-c; v[..., 2] = 0; o_ = Q-gc; o_[..., 2] = 0; o_ /= np.linalg.norm(o_, axis=-1, keepdims=True)+1e-6; e = (v*o_).sum(-1); near = np.exp(-((v-o_*e[..., None])**2).sum(-1)/(2*.075**2))*(np.abs(Q[..., 2]-c[..., 2]) < .12); push = np.maximum(0, r-e)*near; Q += o_*push[..., None]
            D = Q-Q0      # spread the push of knees and feet over the cloth, so it falls softly instead of making a shelf
            for q in (1, 2, 4): D = (np.roll(D, q, 1)+2*D+np.roll(D, -q, 1))/4
            for q in (1, 2, 3): e_ = np.concatenate([D[:1]]*q+[D]+[D[-1:]]*q); D = (e_[:-2*q]+2*D+e_[2*q:])/4
            Q = Q0+D*1.12
        kn = (f("lowerleg01.L")+f("lowerleg01.R"))/2; si = float(sm(.08, .16, .42-(hipc[2]-kn[2])))      # thighs level = seated
        if si > 0: Q = Q*(1-si)+_seated(top, W, th, tw, pl, hipc, kn, (f("toe2-1.L")+f("toe2-1.R"))/2, drag, t)*si
        if seat is not None: Q = _over_seat(Q, np.array(seat.inverted()@rig.matrix_world), th)
        Q[..., 2] = np.maximum(Q[..., 2], .012); _put(s, Q.reshape(-1, 3))
    d = next((o for o in bpy.data.objects if o.name == name+"_dupattacloth"), None)
    if d:
        A = M_("spine01"); u = np.linspace(-1, 1, NL)[None]; w = np.linspace(-1, 1, NW)[:, None]; LF, LB = .62, 1.05; sx, sy, sz = d["sx"], d["sy"], d["sz"]; ln = np.where(u < 0, -u*LF, u*LB); zs = np.linspace(d["nz"]-.02, d["hz"], 8); zz = sz+.052-np.maximum(0, ln-.055); fy = np.interp(-zz, -zs, d["front"]); by = np.interp(-zz, -zs, d["back"]); on = sm(0, .075, ln)
        x = sx*.62+w*.050+.0*ln+w*.03*sm(.1, .5, ln); y = np.where(u < 0, sy*(1-on)+(fy-.016)*on, sy*(1-on)+(by+.080)*on); z = np.where(ln < .055, sz+.062-.10*ln**1.0*(ln/.055), zz)+.0*w; ples = np.sin(w*9+2*np.sin(ln*4))*(.006+.012*ln); y = y+np.where(u < 0, -1, 1)*np.abs(ples); X = np.stack([x*np.ones_like(u), y*np.ones_like(w), z*np.ones_like(w)], -1); X = X@A[:3, :3].T+A[:3, 3]
        fr = np.where(u < 0, .35, 1.)*sm(.12, .95, ln)**1.2; sp = min(2.5, float(np.linalg.norm(drag))/.1); X += fr[..., None]*drag*2.6; X[..., 2] += fr*(.20*min(1.4, sp))+fr*np.sin(5.2*t-ln*6+w*.5)*.035*sp; X[..., 0] += fr*np.sin(3.9*t-ln*5+w*1.0)*(.012+.045*sp); X[..., 1] += fr*np.sin(4.6*t-ln*7+w*1.4)*(.006+.03*sp); X[..., 2] = np.maximum(X[..., 2], .03); _put(d, X.reshape(-1, 3))

def neat_brows(o, n=760, seed=7):
    """rebuild sparse eyebrows for close-ups: more hairs, combed along the brow, both sides matching, thin at the ends"""
    import bpy
    from mathutils.kdtree import KDTree
    c = o.data; m = len(c.curves); p = np.empty(len(c.points)*3, np.float32); c.attributes["position"].data.foreach_get("vector", p); r = p.reshape(m, -1, 3)[:, 0].astype(float); uv = np.empty(m*2, np.float32); c.attributes["surface_uv_coordinate"].data.foreach_get("vector", uv); uv = uv.reshape(m, 2)
    a = np.abs(r[:, 0]); x0, x1 = a.min(), a.max(); U = lambda x: (x-x0)/(x1-x0); mid = np.polyfit(U(a), r[:, 2], 3); zm = r[:, 2].mean()
    F = lambda x, z: np.stack([np.ones_like(x), U(x), U(x)**2, U(x)**3, (z-zm)*100, (z-zm)*100*U(x)], -1); fit = np.linalg.lstsq(F(a, r[:, 2]), r[:, 1], rcond=None)[0]; surf = lambda x, z: F(x, z)@fit
    g = np.random.default_rng(seed); u = g.random(n)**.80; w = .0021*np.clip(.55+2.2*u, 0, 1)*np.clip((1.06-u)*1.9, .16, 1); x = x0+u*(x1-x0); z = np.polyval(mid, u)+w*np.clip(g.normal(0, .52, n), -1, 1)
    slope = np.polyval(np.polyder(mid), u)/(x1-x0); ang = np.arctan(slope)+np.radians(np.interp(u, [0, .15, .5, .8, 1], [48, 30, 13, 2, -6]))-(z-np.polyval(mid, u))/.0021*.16+g.normal(0, .07, n); L = np.interp(u, [0, .2, .7, 1], [.0046, .0066, .0062, .0042])*g.uniform(.85, 1.1, n); s = np.linspace(0, 1, 5)
    P, W = [], []
    for q in (1, -1):
        k = np.flatnonzero(r[:, 0]*q > 0); kd = KDTree(len(k)); [kd.insert((a[i], 0, r[i, 2]), i) for i in k]; kd.balance()
        X = x[:, None]+L[:, None]*s*np.cos(ang)[:, None]; Z = z[:, None]+L[:, None]*(s*np.sin(ang)[:, None]-.10*s*s); Y = surf(X.ravel(), Z.ravel()).reshape(X.shape)-(.00025+.0011*np.clip(u-.62, 0, .3)/.3)[:, None]-.0005*np.sin(s*math.pi*.6); P.append(np.stack([X*q, Y, Z], -1))
        for i in range(n): h = kd.find_n((x[i], 0, z[i]), 4); v = np.array([1/(d+1e-5) for _, _, d in h]); W.append((uv[[j for _, j, _ in h]]*v[:, None]).sum(0)/v.sum())
    P = np.concatenate(P); N = len(P); d = bpy.data.hair_curves.new(c.name+"_neat"); d.add_curves([5]*N); d.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel()); R_ = d.attributes.get("radius") or d.attributes.new("radius", 'FLOAT', 'POINT'); R_.data.foreach_set("value", np.tile(.00013*(1-.8*s**2), N).astype(np.float32))
    d.attributes.new("surface_uv_coordinate", 'FLOAT2', 'CURVE').data.foreach_set("vector", np.array(W, np.float32).ravel()); [d.materials.append(t) for t in c.materials]; d.surface = c.surface; d.surface_uv_map = c.surface_uv_map; o.data = d
