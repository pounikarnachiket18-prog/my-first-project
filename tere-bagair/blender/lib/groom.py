"""Grooming and wardrobe toolkit for the courtroom cast."""
import numpy as np, math, bpy, bmesh, os
from mathutils import Vector, Matrix
from . import materials as M
from .characters import *
from .characters import _arm, _lap, _normals, _trim, _dup, _BVH, _keep, ASSETS
SK = ASSETS+"/skins/"; TMP = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "derived")); os.makedirs(TMP, exist_ok=True)

def _rco(ctx):
    for o in ctx["parts"]:
        if o.type == 'MESH' and not o.data.attributes.get("rco"):
            c = coords(o.data); a = o.data.attributes.new("rco", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", c.astype(np.float32).ravel())
def head_frame(ctx):
    v = coords(ctx["body"].data); head = v[v[:,2] > ctx["neck"][2]+.04]; top = head[:,2].max()
    return v, top, np.array([0, (head[:,1].min()+head[:,1].max())/2+.012, ctx["eyeL"][2]+.35*(top-ctx["eyeL"][2])])
def earinfo(ctx, v):
    ear = ctx["C"][gmask(ctx["base"], "ears")]
    from mathutils.kdtree import KDTree
    kd = KDTree(len(ear)); [kd.insert(p, i) for i, p in enumerate(ear)]; kd.balance()
    return ear[:,1].mean(), ear[:,2].mean(), np.array([kd.find(p)[2] < .001 for p in v])

def brows(ctx, mat, n=420, length=.012, thick=.005, lift=.0, arch=.35, width=1.0, rad=.00020, tilt=0):
    v, top, cen = head_frame(ctx); e = ctx["eyeL"]; hs = ctx["sp"]["head"]; cx = e[0]*1.06; hw = .0225*hs*width; z0 = e[2]+.0225*hs+lift
    P, Nn, uv = sample(ctx["body"], (np.abs(v[:,2]-z0) < .02*hs)*(v[:,1] < cen[1]-.04)*(np.abs(np.abs(v[:,0])-cx) < hw*1.3)*1., n*16, 5)
    u = (np.abs(P[:,0])-cx)/hw; zc = z0+thick*(arch*2*(u-u**3*.6)-.45*u*u)+tilt*u; tk = thick*(.60-.32*np.clip(u, -1, 1))*np.clip((1.05+u)*1.9, .18, 1)
    r = np.random.default_rng(3).random(len(P)) < np.exp(-((P[:,2]-zc)/tk)**4)*(np.abs(u) < 1); q = np.flatnonzero(r); q = np.concatenate([q[P[q, 0] > 0][:n], q[P[q, 0] <= 0][:n]]); P, Nn, uv = P[q], Nn[q], uv[q]      # same count each side
    def flow(p, n_, t): s = np.sign(p[0]); uu = (abs(p[0])-cx)/hw; return np.array([s*1.0, .15, .30-.50*uu])+n_*.10
    return hair(ctx["body"], ctx["rig"], ctx["N"]+"_brows", P, Nn, uv, flow, lambda p: length*np.clip(.80+.35*(abs(p[0])-cx)/hw, .5, .95), 200, rad, mat, steps=5, clump=.15, lift=.0008, seed=4, jitter=.10)

def short_hair(ctx, n=30000, part=.030, vol=1.0, length=.055, side=.016, back=.55, sweep=1.0, recede=.35, hl=.050, seed=1, rad=.00021, wave=.15, stick=.25):
    """side-parted or swept-back barbered cut with faded sides"""
    sp = ctx["sp"]; v, top, cen = head_frame(ctx); e = ctx["eyeL"]; hs = sp["head"]; x, y, z = v.T; ey, ez, earm = earinfo(ctx, v)
    mat = M.hairmat(ctx["N"]+"_hair", sp["hair"], sp["hair_tip"], sp["grey"]); a = np.abs(x)/(.072*hs)
    fz = e[2]+hl*hs+.012*hs*recede*np.exp(-((a-.62)/.22)**2)-.006*hs*np.exp(-(a/.3)**2)*recede
    front = (z > fz) & (np.abs(x) < .052*hs) | (z > fz+.004*hs) & (np.abs(x) >= .052*hs) & (y > ey-.075*hs)
    sides = (np.abs(x) > .048*hs) & (y > ey-.034*hs) & (z > e[2]-.012*hs) | (y > ey+.006) & (z > ez-.036*hs)
    w = ((front | sides) & ~earm & (z > ctx["neck"][2]+.03)).astype(float); P, Nn, uv = sample(ctx["body"], w, n, seed); pl = part*hs; paint(ctx, 'scalpmask', w)
    def h01(p): return float(np.clip((p[2]-e[2]-.030*hs)/(.045*hs), 0, 1))
    def flow(p, n_, t):
        s = -1 if p[0] > pl else 1; h = h01(p); f = float(np.clip((cen[1]-p[1])/(.08*hs), -1, 1))
        d = np.array([(-s)*(.75*sweep)*h if part else (.42+.10*np.sign(p[0]))*h, 1.1*back*h+.35*(1-h), -.25*h*abs(p[0])/(.07*hs)-1.0*(1-h)-.7*max(-f, 0)])
        d[0] += math.sin(p[1]*70+p[2]*40)*wave*h
        return d+n_*(.75*vol*h*max(f+.25, 0)*(1-t)**1.5)
    ln = lambda p: (side+(length-side)*h01(p)**1.3)*hs
    return hair(ctx["body"], ctx["rig"], ctx["N"]+"_hair", P, Nn, uv, flow, ln, 1500, rad, mat, steps=11, clump=.42, lift=.0045*vol, seed=seed, jitter=.08, hug=.75, tip=.25, stick=stick)

def paint(ctx, name, w):
    at = ctx["body"].data.attributes.get(name) or ctx["body"].data.attributes.new(name, 'FLOAT', 'POINT'); at.data.foreach_set("value", np.clip(w, 0, 1).astype(np.float32))
def bone(ctx, o, name="head"):
    bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = ctx["rig"]; o.parent_type = 'BONE'; o.parent_bone = name; bpy.context.view_layer.update(); o.matrix_world = mw; ctx["parts"].append(o)

def bun_hair(ctx, n=34000, part=.014, seed=3, rad=.00022, bun=.040):
    """long hair, parted and combed back into a low bun"""
    sp = ctx["sp"]; v, top, cen = head_frame(ctx); e = ctx["eyeL"]; hs = sp["head"]; x, y, z = v.T; ey, ez, earm = earinfo(ctx, v); N = ctx["N"]
    mat = M.hairmat(N+"_hair", sp["hair"], sp["hair_tip"], sp["grey"]); a = np.abs(x)/(.072*hs); fz = e[2]+.052*hs-.030*hs*np.clip(a-.55, 0, 1)
    w = (((z > fz) & (y < ey+.01) & (np.abs(x) < .062*hs) | (z > fz) & (y > ey-.05*hs) | (np.abs(x) > .050*hs) & (y > ey-.036*hs) & (z > e[2]+.002) | (y > ey+.004) & (z > ez-.034*hs)) & ~earm & (z > ctx["neck"][2]+.03)).astype(float)
    paint(ctx, 'scalpmask', w); P, Nn, uv = sample(ctx["body"], w, n, seed); bk = v[(np.abs(x) < .01) & (z < e[2]-.005*hs) & (z > e[2]-.035*hs), 1].max(); B = np.array([0, bk+.018*hs, e[2]-.030*hs]); pl = part*hs
    def flow(p, n_, t):
        s = 1 if p[0] > pl else -1; f = float(np.clip((cen[1]-p[1])/(.07*hs), 0, 1)); to = B-p; to = to/np.linalg.norm(to); h = float(np.clip((p[2]-e[2])/(.09*hs), 0, 1))
        return to*(1.0-.45*f*h)+np.array([s*.80*f*h, .25*h, -.10*f*h])+n_*.10*h
    ln = lambda p: float(np.linalg.norm(B-p))*1.22+.012
    hair(ctx["body"], ctx["rig"], N+"_hair", P, Nn, uv, flow, ln, 1500, rad, mat, steps=18, clump=.45, lift=.0034, seed=seed, jitter=.03, hug=.94, tip=.5, stick=.9)
    rng = np.random.default_rng(seed); R, k = bun*hs, 9000; S = 26; ph = rng.random(k)*2*math.pi; rr = np.sqrt(rng.random(k)); th = rng.random(k)*2*math.pi; tt = np.linspace(0, 1, S)
    A = th[:,None]+tt[None]*2.6; q = ph[:,None]+tt[None]*1.5; r = .46*R*(.72+.28*rr)[:,None]*(1+.06*np.sin(A*3+ph[:,None])); q_ = .56*R+r*np.cos(q)
    pts = np.stack([q_*np.cos(A), r*np.sin(q), q_*np.sin(A)], -1); pts += rng.normal(size=(k, 1, 3))*.0006; pts = pts@np.array(Matrix.Rotation(math.radians(-22), 3, 'X')).T+B+np.array([0, .010*hs, .0])
    cu = bpy.data.hair_curves.new(N+"_bun"); cu.add_curves([S]*k); cu.attributes["position"].data.foreach_set("vector", pts.astype(np.float32).ravel())
    ra = cu.attributes.get("radius") or cu.attributes.new("radius", 'FLOAT', 'POINT'); ra.data.foreach_set("value", np.full(k*S, rad*1.15, np.float32)); cu.materials.append(mat)
    o = bpy.data.objects.new(N+"_bun", cu); ctx["body"].users_collection[0].objects.link(o); bone(ctx, o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=B+np.array([0, .010*hs, 0]), segments=32, ring_count=16); c = bpy.context.object; c.scale = (R*.92, R*.42, R*.92); c.rotation_euler[0] = math.radians(-22); c.name = N+"_buncore"
    c.data.materials.append(M.simple(N+"_buncore", tuple(q*.5 for q in M.srgb(sp["hair"])), .7)); bone(ctx, c)

def facial_hair(ctx, kind, mat, n=9000, length=.007, rad=.00017):
    sp = ctx["sp"]; v, top, cen = head_frame(ctx); m, nt, hs = ctx["mouth"], ctx["nt"], sp["head"]; ey, ez, _ = earinfo(ctx, v); X, Y, Z = v.T
    P, Nn, uv = sample(ctx["body"], ((Z < nt[2]+.012*hs) & (Z > m[2]-.075*hs) & (Y < ey)).astype(float), n*6, 8); x, y, z = P.T; ax = np.abs(x)/hs; dz = (z-m[2])/hs
    st = (dz > .0062-.10*np.clip(ax-.020, 0, 1)) & (dz < (nt[2]-m[2])/hs-.0075-.28*np.clip(ax-.008, 0, 1)) & (ax < .0295) & (ax > .0012)
    if kind == "moustache": k = st*1.0
    else:
        line = .010+.42*np.clip(ax-.028, 0, 1)+.030*smoothstep(ey-.040*hs, ey-.012*hs, y); jaw = (dz < line) & (dz > -.052) & (np.sqrt((ax/.0275)**2+(dz/.0108)**2) > 1)
        k = np.clip(st*1.0+jaw*np.where(dz < -.040, .4, 1.0)*(1-.55*np.exp(-((ax-.034)/.012)**2)*(dz > -.010)), 0, 1)
    if kind != "moustache":
        from mathutils.kdtree import KDTree
        kd = KDTree(len(P)); [kd.insert(q, i) for i, q in enumerate(P)]; kd.balance(); sw = np.zeros(len(v))
        for i in np.nonzero((Z < nt[2]+.01*hs) & (Z > m[2]-.085*hs) & (Y < ey+.01))[0]:
            q = [j for _, j, d in kd.find_range(v[i], .006*hs)]; sw[i] = k[q].mean() if q else 0
        paint(ctx, "stubble", sw)
    r = np.random.default_rng(2).random(len(P)) < k; P, Nn, uv = P[r][:n], Nn[r][:n], uv[r][:n]
    def flow(p, n_, t):
        s = np.sign(p[0]) or 1
        return (np.array([s*.80, .10, -.75])+n_*.10) if p[2] > m[2]+.003 and abs(p[0]) < .032*hs else np.array([-p[0]*2, -.05, -1])+n_*.35
    hair(ctx["body"], ctx["rig"], ctx["N"]+"_"+kind, P, Nn, uv, flow, lambda p: length*(1.0 if kind == "moustache" else (.9 if p[2] > m[2] else .75)), 700, rad, mat, steps=6, clump=.25, lift=.0011, seed=2, jitter=.10, hug=.6, stick=.5)

# ------------------------------------------------------------------ wardrobe helpers
def retex(src, dst, fn):
    """derive a re-coloured garment texture from a CC0 one"""
    from PIL import Image
    p = os.path.join(TMP, dst); im = Image.open(ASSETS+"/clothes/"+src).convert("RGB"); a = np.asarray(im).astype(np.float32)/255
    h, w = a.shape[:2]; v, u = np.mgrid[0:h, 0:w]; Image.fromarray((np.clip(fn(a, u/w, v/h), 0, 1)*255).astype(np.uint8)).save(p); return p
def texmat(name, col, nor=None, rough=.8, sheen=.2, weave=2400, bumpy=.25, nstr=1.0):
    m, nt, b = M.new(name)
    if not nt: return m
    L = nt.links; i = M.N(nt, 'ShaderNodeTexImage'); i.image = bpy.data.images.load(col, check_existing=True); L.new(i.outputs[0], b.inputs['Base Color']); prev = None
    if nor:
        j = M.N(nt, 'ShaderNodeTexImage'); j.image = bpy.data.images.load(ASSETS+"/clothes/"+nor, check_existing=True); j.image.colorspace_settings.name = 'Non-Color'; k = M.N(nt, 'ShaderNodeNormalMap'); k.inputs[0].default_value = nstr; L.new(j.outputs[0], k.inputs[1]); prev = k.outputs[0]
    tc = M.N(nt, 'ShaderNodeTexCoord'); w = M.noise(nt, weave/6, 3, tc.outputs['UV']); L.new(M.bump(nt, w.outputs[0], bumpy, .0008, prev), b.inputs['Normal'])
    M.val(b, Roughness=rough); b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Specular IOR Level'].default_value = .3; return m
def wear(ctx, key, mat):
    o = ctx["worn"][key]; o.data.materials.clear(); o.data.materials.append(mat); n = len(o.data.polygons); o.data.polygons.foreach_set("material_index", [0]*n); o.data.polygons.foreach_set("use_smooth", [True]*n); o.hide_render = o.hide_viewport = False
    s = o.modifiers.new("Sub", 'SUBSURF'); s.levels = 0; s.render_levels = 1; ctx["parts"].append(o); return o
def hide_under(cut_neck, wrist=.0):
    def f(C, J, armw):
        hz = np.zeros(len(C), bool)
        for s in "lr":
            a, b = J[f"joint-{s}-elbow"], J[f"joint-{s}-hand"]; d = (b-a)/np.linalg.norm(b-a); hz |= ((C-b)@d > wrist) & (np.linalg.norm(C-b, axis=1) < .4) & (armw > .5)
        return (C[:,2] < J["joint-neck"][2]+cut_neck) & ~hz
    return f
def solid(name, V, F, mat, ctx, thick=None, bn="head", bev=0, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V], [], F); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [smooth]*len(F)); o = bpy.data.objects.new(ctx["N"]+"_"+name, me); ctx["body"].users_collection[0].objects.link(o)
    if thick: q = o.modifiers.new("t", 'SOLIDIFY'); q.thickness = thick; q.offset = 1
    if bev: q = o.modifiers.new("b", 'BEVEL'); q.width = bev; q.segments = 2
    bone(ctx, o, bn); return o
def tube(ctx, name, pts, r, mat, bn="head", cyc=False):
    cu = bpy.data.curves.new(ctx["N"]+"_"+name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; s = cu.splines.new('POLY' if cyc else 'NURBS'); s.points.add(len(pts)-1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_cyclic_u = cyc
    if not cyc: s.use_endpoint_u = True; s.order_u = 4
    cu.materials.append(mat); o = bpy.data.objects.new(cu.name, cu); ctx["body"].users_collection[0].objects.link(o); bone(ctx, o, bn); return o
def metal(n, c, r=.25): return M.simple(n, M.srgb(c), r, 1.0)
