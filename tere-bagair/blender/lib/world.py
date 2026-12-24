"""Set-building kit: materials, cusped arches, columns, domes, flowers, lanterns, water, 3D Devanagari."""
import bpy, bmesh, math, os, random, numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from . import materials as M
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); PH = ROOT+"/assets/ph"; srgb = M.srgb
def link(o, col=None): (col or bpy.context.scene.collection).objects.link(o); return o
def mesh(name, V, F, mat=None, smooth=False, col=None, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); 
    if mat: me.materials.append(mat)
    if smooth: me.polygons.foreach_set("use_smooth", [True]*len(me.polygons))
    if uv is not None:
        u = me.uv_layers.new(name="UV"); u.data.foreach_set("uv", np.array([uv[l.vertex_index] for l in me.loops], np.float32).ravel())
    return link(bpy.data.objects.new(name, me), col)
# ------------------------------------------------------------------ materials
def tex(name, file, scale=.5, tint=None, amt=1., rough=None, bump=.5, wet=0., val_=1., sat=1., mul=True, tiles=0.):
    """box-projected CC0 texture set in world metres, optionally tinted"""
    m, nt, b = M.new(name)
    if not nt: return m
    L = nt.links; g = M.N(nt, 'ShaderNodeNewGeometry'); tco = M.N(nt, 'ShaderNodeTexCoord'); v = M.scaled(nt, tco.outputs['Object'], scale); im = lambda s, non: M.image(nt, f"{PH}/{file}_{s}.jpg", v, non); c = im("col", False)
    h = M.N(nt, 'ShaderNodeHueSaturation'); L.new(c, h.inputs['Color']); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val_; c = h.outputs[0]
    if tint: c = M.mix(nt, c, srgb(tint), amt, 'MULTIPLY' if mul else 'MIX')
    if tiles:
        bk = M.N(nt, 'ShaderNodeTexBrick'); bk.offset = 0; L.new(g.outputs['Position'], bk.inputs['Vector']); bk.inputs['Scale'].default_value = 1; bk.inputs['Brick Width'].default_value = tiles; bk.inputs['Row Height'].default_value = tiles; bk.inputs['Mortar Size'].default_value = .004; bk.inputs['Color1'].default_value = (1, 1, 1, 1); bk.inputs['Color2'].default_value = (.86, .85, .83, 1); bk.inputs['Mortar'].default_value = (.42, .38, .34, 1); c = M.mix(nt, c, bk.outputs[0], 1., 'MULTIPLY')
    L.new(c, b.inputs['Base Color'])
    if os.path.exists(f"{PH}/{file}_rgh.jpg") and rough is None: L.new(im("rgh", True), b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = rough or .6
    if wet:
        n = M.noise(nt, .55, 3, g.outputs['Position']); r = M.ramp(nt, n.outputs[0], [(.45, (.55,)*3), (.56, (.04,)*3)]); L.new(r, b.inputs['Roughness']); L.new(M.mix(nt, c, (0, 0, 0), wet*.45), b.inputs['Base Color'])
    nm = M.N(nt, 'ShaderNodeRGBToBW'); L.new(c, nm.inputs[0]); L.new(M.bump(nt, nm.outputs[0], bump, .01), b.inputs['Normal']); return m
def emis(name, col, k): 
    m, nt, b = M.new(name)
    if nt: b.inputs['Base Color'].default_value = (*srgb(col), 1); b.inputs['Emission Color'].default_value = (*srgb(col), 1); b.inputs['Emission Strength'].default_value = k
    return m
def leafy(name, col, col2, trans=.35, rough=.55):
    """thin petal / leaf: colour varies per instance, light passes through"""
    m, nt, b = M.new(name)
    if not nt: return m
    L = nt.links; o = M.N(nt, 'ShaderNodeObjectInfo'); c = M.mix(nt, srgb(col), srgb(col2), o.outputs['Random']); L.new(c, b.inputs['Base Color']); M.val(b, Roughness=rough); b.inputs['Specular IOR Level'].default_value = .25
    t = M.N(nt, 'ShaderNodeBsdfTranslucent'); L.new(c, t.inputs[0]); x = M.N(nt, 'ShaderNodeMixShader'); x.inputs[0].default_value = trans; L.new(b.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); L.new(x.outputs[0], out.inputs[0]); return m
def water(name, col="#0f3a40", wave=1., scale=1., rough=.03):
    m, nt, b = M.new(name)
    if not nt: return m
    L = nt.links; g = M.N(nt, 'ShaderNodeNewGeometry'); mp = M.N(nt, 'ShaderNodeMapping'); mp.name = "flow"; L.new(g.outputs['Position'], mp.inputs[0]); a = M.noise(nt, 1.1*scale, 4, mp.outputs[0]); c = M.noise(nt, 6*scale, 3, mp.outputs[0]); n = M.bump(nt, a.outputs[0], .30*wave, .12); n = M.bump(nt, c.outputs[0], .16*wave, .03, n); L.new(n, b.inputs['Normal']); b.inputs['Base Color'].default_value = (*srgb(col), 1); M.val(b, Roughness=rough); b.inputs['Specular IOR Level'].default_value = .8; b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .02; return m
def stone(k="ivory"):
    return dict(ivory=lambda: tex("st_ivory", "marble_01", .35, "#efe6d6", .65, .38, .15, sat=.5, val_=1.25), marble=lambda: tex("st_marble", "marble_01", .22, "#efe7d8", .6, .13, .05, sat=.45, val_=1.2, tiles=.8), pink=lambda: tex("st_pink", "clay_plaster", .30, "#f0b8a4", .9, .85, .35, val_=1.9, sat=.42), sand=lambda: tex("st_sand", "large_sandstone_blocks", .25, "#f0cfa4", .7, .85, .6, val_=1.25),
        cobble=lambda: tex("st_cobble", "cobblestone_floor_04", .42, "#b9b4c0", .5, None, 1., wet=.8), plaster=lambda: tex("st_plaster", "grey_plaster_02", .25, "#d9c3a5", .8, .9, .4, val_=1.3), blue=lambda: tex("st_blue", "clay_plaster", .3, "#6f92cc", 1., .85, .35, val_=1.8, sat=.1), wood=lambda: tex("st_wood", "dark_wood", .8, "#c08a5a", .6, .45, .4, val_=1.3), grass=lambda: tex("st_grass", "leafy_grass", .30, "#7fae4a", .9, .95, .6, val_=1.15), leaf=lambda: tex("st_leaf", "leafy_grass", .30, "#9aa56a", .8, .95, .8, val_=1.))[k]()
# ------------------------------------------------------------------ primitives
def box(name, c, s, mat, bev=.01, rz=0, col=None):
    x, y, z = [q/2 for q in s]; V = [(a, b, d) for a in (-x, x) for b in (-y, y) for d in (-z, z)]; F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; o = mesh(name, V, F, mat, col=col); o.location = c; o.rotation_euler[2] = rz
    if bev: b = o.modifiers.new("b", 'BEVEL'); b.width = bev; b.segments = 2
    return o
def lathe(name, prof, mat, n=32, loc=(0, 0, 0), flute=0, col=None, smooth=True, scale=1.):
    V = []
    for r, z in prof: V += [(math.sin(2*math.pi*i/n)*r*(1-(flute*abs(math.sin(math.pi*i/n*8)))), math.cos(2*math.pi*i/n)*r*(1-(flute*abs(math.sin(math.pi*i/n*8)))), z) for i in range(n)]
    F = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(len(prof)-1) for i in range(n)]; o = mesh(name, V, F, mat, smooth, col); o.location = loc; o.scale = (scale,)*3; return o
def arch_pts(w, h, spring, cusps=9, depth=.055):
    """cusped (multifoil) Mughal arch opening: from left foot, over, to right foot"""
    P = [(-w/2, 0), (-w/2, spring)]; R = h-spring; K = cusps*8
    for i in range(1, K):
        t = i/K; a = math.pi*(1-t); x = math.cos(a)*w/2; y = spring+R*(math.sin(a)**.80)*(.86+.14*(1-abs(2*t-1))**1.5); c = abs(math.sin(t*cusps*math.pi)); nx, ny = math.cos(a), math.sin(a); d = depth*w*(1-c)*.9; P.append((x-nx*d, y-ny*d))
    return P+[(w/2, spring), (w/2, 0)]
def panel(name, w, h, holes, mat, depth=.35, bev=.012, col=None):
    """wall in XZ, thickness along Y, with polygon holes ([(x,z)..])"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth/2; cu.bevel_depth = bev; cu.bevel_resolution = 1
    for P in [[(-w/2, 0), (w/2, 0), (w/2, h), (-w/2, h)]]+holes:
        s = cu.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u = True
        for q, (x, y) in zip(s.points, P): q.co = (x, y, 0, 1)
    cu.materials.append(mat); o = bpy.data.objects.new(name, cu); link(o, col); o.rotation_euler = (math.pi/2, 0, 0); return o
def inst(o, loc, rz=0, scale=1., col=None):
    q = o.copy(); link(q, col); q.location = loc; q.rotation_euler = (o.rotation_euler[0], o.rotation_euler[1], rz); q.scale = [k*scale for k in o.scale]; q.hide_render = False; return q
def column(mat, h=2.6, r=.13, name="column", col=None):
    p = [(r*1.75, 0), (r*1.75, .10), (r*1.45, .12), (r*1.55, .17), (r*1.15, .24), (r*1.35, .30), (r, .36), (r*.98, h*.55), (r*.88, h-.42), (r*1.05, h-.40), (r*.92, h-.36), (r*1.25, h-.24), (r*1.7, h-.12), (r*1.85, h-.10), (r*1.85, h)]
    return lathe(name, p, mat, 32, flute=.07, col=col)
def dome(mat, gold, r=1.2, name="dome", loc=(0, 0, 0), col=None):
    p = [(r*1.02, 0), (r*1.02, .06*r), (r*.96, .08*r)]+[(r*(.98*math.cos(a)**.72 if a < 1.5 else 0)*(1+.10*math.sin(a*2.2)), .08*r+r*1.22*math.sin(a)**1.12) for a in np.linspace(.02, 1.545, 22)]
    o = lathe(name, p, mat, 48, loc, flute=.035, col=col); zt = .08*r+r*1.2; f = lathe(name+"_fin", [(r*.18, 0), (r*.10, r*.05), (r*.05, r*.10), (r*.09, r*.17), (r*.03, r*.24), (r*.055, r*.30), (.004, r*.48), (0, r*.5)], gold, 20, (0, 0, zt-.01), col=col); f.parent = o; return o
def chhatri(mat, gold, loc, r=1.1, h=2.2, n=8, col=None):
    for i in range(n):
        a = 2*math.pi*(i+.5)/n; c = column(mat, h, .07, "chcol", col); c.location = (loc[0]+math.cos(a)*r, loc[1]+math.sin(a)*r, loc[2])
    lathe("cheave", [(r*.9, h-.02), (r*1.45, h+.02), (r*1.47, h+.07), (r*1.08, h+.20), (r*1.05, h+.28)], mat, 48, loc, col=col); return dome(mat, gold, r*1.05, "chdome", (loc[0], loc[1], loc[2]+h+.26), col)
def jaali(name, w, h, mat, step=.16, bar=.035, depth=.06, col=None):
    """pierced lattice screen as crossing diagonal bars"""
    bm = bmesh.new()
    def bar_(a, b):
        d = Vector((b[0]-a[0], 0, b[1]-a[1])); L = d.length
        if L < .02: return
        r = bmesh.ops.create_cube(bm, size=1); m = Matrix.Translation(((a[0]+b[0])/2, 0, (a[1]+b[1])/2))@d.to_track_quat('X', 'Y').to_matrix().to_4x4()@Matrix.Diagonal((L, depth, bar, 1)); bmesh.ops.transform(bm, matrix=m, verts=r["verts"])
    for s in (1, -1):
        for i in range(-int(h/step)-1, int((w+h)/step)+1):
            x0 = -w/2+i*step; pts = []; 
            for zz in (0, h):
                pts.append((x0+(zz if s > 0 else h-zz), zz))
            (xa, za), (xb, zb) = pts; f = lambda x: za+(x-xa)*(zb-za)/(xb-xa); lo, hi = max(min(xa, xb), -w/2), min(max(xa, xb), w/2)
            if hi > lo: bar_((lo, f(lo)), (hi, f(hi)))
    for a, b in (((-w/2, 0), (w/2, 0)), ((-w/2, h), (w/2, h)), ((-w/2, 0), (-w/2, h)), ((w/2, 0), (w/2, h))): bar_(a, b)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); return link(bpy.data.objects.new(name, me), col)
def arcade(n, mat, wall, pitch=2.4, h=3.6, aw=1.75, ah=2.95, spring=1.75, depth=.42, name="arcade", cornice=True, carved=0.):
    """row of n cusped arches on fluted columns; returns [objects] centred on x"""
    W = n*pitch; O = [panel(name, W, h, [[(x+(i-(n-1)/2)*pitch, max(.02, z)) for x, z in arch_pts(aw, ah, spring)] for i in range(n)], wall, depth)]; c0 = column(mat, spring+.02, .11, name+"_col")
    for i in range(n+1):
        for dy in (-depth/2-.02,): O.append(inst(c0, ((i-n/2)*pitch, dy, 0)))
    if carved: O += [sc("dancers", carved, ((i-n/2)*pitch, -depth/2-.02, 0), 47*i, .86) for i in range(n+1)]      # dancer reliefs ring every column foot
    c0.hide_render = True; c0.location = (0, 0, -50)
    if cornice: O += [box(name+"_cor", (0, 0, h+.05), (W+.1, depth+.35, .10), mat, .02), box(name+"_chajja", (0, -depth/2-.28, h-.10), (W+.1, .70, .06), mat, .015)]; O[-1].rotation_euler[0] = math.radians(16)
    return O
# ------------------------------------------------------------------ carved work: museum scans (docs/CREDITS.md), 1 unit tall, facing -Y
STONED = dict(floral=("#5e3a26", "#d9ab7c", .12, .62), elephant=("#4a3324", "#cfa77c", .03, .55), dancers=("#3c2c20", "#dcc3a0", .03, .6))
def sc(name, h, loc, rz=0, wide=1.):
    """one piece of real Indian sculpture, h metres tall; copies share one mesh"""
    k = "SC_"+name
    if k not in bpy.data.objects:
        with bpy.data.libraries.load(os.path.join(os.path.dirname(PH), "build", "sculpt.blend")) as (a, b): b.objects = [k]
        if name in STONED:      # museum colour -> weathered stone of the place, keeping the carved shading
            for m in bpy.data.objects[k].data.materials:
                nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                im = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None); src = im.outputs[0] if im else None
                if b is None: b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .8; nt.links.new(b.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])      # scan came unlit
                c = b.inputs['Base Color']; [nt.links.remove(l) for i in ('Metallic',) for l in list(b.inputs[i].links)]; b.inputs['Metallic'].default_value = 0; a, z, lo, hi = STONED[name]
                if src: bw = M.N(nt, 'ShaderNodeRGBToBW'); nt.links.new(src, bw.inputs[0]); nt.links.new(M.ramp(nt, bw.outputs[0], [(lo, srgb(a)), (hi, srgb(z))]), c)
    o = bpy.data.objects[k].copy(); o.animation_data_clear(); o.rotation_mode = 'XYZ'; link(o); o.location = loc; o.rotation_euler = (0, 0, math.radians(rz)); o.scale = (h*wide, h*wide, h); return o
def floral(h, loc, rz=0, flat=False):
    """relief of vines and lotus, c.1700, set into a wall; flat: turned on its side for friezes"""
    o = sc("floral", h, loc, rz)
    if flat: o.rotation_mode = 'XYZ'; o.rotation_euler = (0, math.pi/2, math.radians(rz)); o.location = Vector(loc)+Matrix.Rotation(math.radians(rz), 3, 'Z')@Vector((-h/2, 0, 0))
    return o
def shrine(piece, h, loc, rz=0, mat=None, plinth=.7, r=.55, lamps=True, power=14):
    """idol on a moulded plinth with a row of oil lamps at its feet; always above the ground nobody walks on"""
    p = lathe("plinth", [(r*1.35, 0), (r*1.35, .10), (r*1.2, .14), (r*1.25, .20), (r*1.0, .26), (r*.96, plinth-.22), (r*1.12, plinth-.16), (r*1.08, plinth-.10), (r*1.25, plinth-.06), (r*1.25, plinth), (0, plinth)], mat, 8, flute=0); O = [p, sc(piece, h, (0, 0, plinth-.005))]
    if lamps:
        f = Vector((0, -r*1.02, plinth))
        for x in (-.32, -.16, 0, .16, .32): c, fl = diya(); c.location = fl.location = f+Vector((x*r/.55, abs(x)*.25, 0)); O += [c, fl]
        O.append(point(f+Vector((0, -.12, .28)), power, "#ffa14f", .08, "shl"))
    return group(O, loc, math.radians(rz))
def group(O, loc, rz=0):
    e = bpy.data.objects.new("grp", None); link(e)
    for o in O: o.parent = e
    e.location = loc; e.rotation_euler[2] = rz; return e
# ------------------------------------------------------------------ instancing
def protos(name, objs):
    c = bpy.data.collections.new(name); 
    for i, o in enumerate(objs):
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o); o.location = (0, 0, 0); o.name = f"{name}_{i:02d}"
    return c
def scatter(name, P, coll, scale=(.8, 1.2), rot=None, seed=0, tilt=.15, normal=None, idx=None):
    """instances of a prototype collection on points; rot: per-point euler or None for random yaw"""
    rng = np.random.default_rng(seed); P = np.asarray(P, float); n = len(P); me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set("co", P.astype(np.float32).ravel()); s = rng.uniform(*scale, n) if not hasattr(scale, "shape") else scale
    R = np.stack([rng.normal(size=n)*tilt, rng.normal(size=n)*tilt, rng.uniform(0, 6.283, n)], 1) if rot is None else np.asarray(rot, float)
    me.attributes.new("scl", 'FLOAT', 'POINT').data.foreach_set("value", s.astype(np.float32)); me.attributes.new("rot", 'FLOAT_VECTOR', 'POINT').data.foreach_set("vector", R.astype(np.float32).ravel()); me.attributes.new("pick", 'INT', 'POINT').data.foreach_set("value", (rng.integers(0, max(1, len(coll.objects)), n) if idx is None else np.asarray(idx)).astype(np.int32))
    o = link(bpy.data.objects.new(name, me)); g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket("G", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("G", in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links; a, z = N.new("NodeGroupInput"), N.new("NodeGroupOutput"); ip = N.new("GeometryNodeInstanceOnPoints"); ci = N.new("GeometryNodeCollectionInfo"); ci.inputs[0].default_value = coll; ci.inputs[1].default_value = True; ci.inputs[2].default_value = True
    def at(nm, ty): q = N.new("GeometryNodeInputNamedAttribute"); q.data_type = ty; q.inputs[0].default_value = nm; return q.outputs[0]
    L.new(a.outputs[0], ip.inputs['Points']); L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True; L.new(at("pick", 'INT'), ip.inputs['Instance Index']); e2r = N.new("FunctionNodeEulerToRotation"); L.new(at("rot", 'FLOAT_VECTOR'), e2r.inputs[0]); L.new(e2r.outputs[0], ip.inputs['Rotation']); L.new(at("scl", 'FLOAT'), ip.inputs['Scale']); L.new(ip.outputs[0], z.inputs[0]); o.modifiers.new("inst", 'NODES').node_group = g; return o
def move_points(o, P, R=None, S=None):
    o.data.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    if R is not None: o.data.attributes["rot"].data.foreach_set("vector", np.asarray(R, np.float32).ravel())
    if S is not None: o.data.attributes["scl"].data.foreach_set("value", np.asarray(S, np.float32))
    o.data.update()
# ------------------------------------------------------------------ flowers
def petal(name, mat, L=.05, W=.03, cup=.4, curl=.5, nu=7, nv=9, notch=.0):
    V, F = [], []
    for j in range(nv):
        t = j/(nv-1); w = W*math.sin(math.pi*min(1, t*.80+.10))**.75
        for i in range(nu): u = 2*i/(nu-1)-1; x = u*w*(1-.0*t); y = L*(t-.10*notch*(1-abs(u))*(t > .9)-.10*u*u*t); z = cup*w*u*u+curl*L*t*t*.45+.0018*math.sin(u*5+t*9)*t; V.append((x, y, z))
    for j in range(nv-1):
        for i in range(nu-1): a = j*nu+i; F.append((a, a+1, a+nu+1, a+nu))
    return mesh(name, V, F, mat, True)
def bloom(name, mat, rings, heart=None):
    """flower from petal rings [(count, length, width, open angle deg from vertical, cup, curl)]"""
    bm = bmesh.new()
    for k, (n, L, W, op, cup, curl) in enumerate(rings):
        p = petal("tmpp", mat, L, W, cup, curl, 5, 7); 
        for i in range(n):
            a = 2*math.pi*(i+.5*(k % 2))/n+random.Random(k*31+i).uniform(-.08, .08); m = Matrix.Rotation(a, 4, 'Z')@Matrix.Rotation(math.radians(90-op+random.Random(i*7+k).uniform(-5, 5)), 4, 'X')@Matrix.Translation((0, L*.06, 0)); q = p.data.copy(); q.transform(m); bm.from_mesh(q); bpy.data.meshes.remove(q)
        me = p.data; bpy.data.objects.remove(p); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); return link(bpy.data.objects.new(name, me))
def rose(name, mat, s=1.): return bloom(name, mat, [(4, .030*s, .017*s, 12, .9, -.3), (5, .038*s, .022*s, 26, .8, -.1), (6, .045*s, .027*s, 45, .6, .3), (7, .050*s, .030*s, 66, .4, -.6)])
def marigold(name, mat, s=1.): return bloom(name, mat, [(8, .016*s, .007*s, 15, .4, .5), (12, .022*s, .008*s, 35, .4, .3), (16, .026*s, .009*s, 55, .4, .0), (18, .029*s, .010*s, 74, .4, -.4), (18, .030*s, .010*s, 95, .4, -.8)])
def lotus(name, mat, s=1.): return bloom(name, mat, [(6, .12*s, .035*s, 18, .7, .3), (8, .16*s, .046*s, 38, .7, .4), (10, .19*s, .052*s, 62, .6, .5), (10, .19*s, .050*s, 82, .5, .5)])
def flower_protos():
    if bpy.data.collections.get("fl_red"): return {k: bpy.data.collections["fl_"+k] for k in ("red", "gold", "white", "pink", "leaf", "petal", "lotus")}
    C = {}; O = lambda k, c1, c2: leafy("pt_"+k, c1, c2)
    C["red"] = protos("fl_red", [rose("r1", O("red", "#a50f26", "#d0253c")), rose("r2", O("red", "", ""), 1.2) if False else rose("r2", bpy.data.materials["pt_red"], 1.25)])
    C["pink"] = protos("fl_pink", [rose("p1", O("pink", "#e59aa8", "#f4c9cc")), rose("p2", bpy.data.materials["pt_pink"], 1.2)]); C["gold"] = protos("fl_gold", [marigold("g1", O("gold", "#e8890c", "#f7b52a")), marigold("g2", bpy.data.materials["pt_gold"], 1.3)]); C["white"] = protos("fl_white", [marigold("w1", O("white", "#efe6d2", "#fffaf0"), 1.), rose("w2", bpy.data.materials["pt_white"], 1.)])
    lf = leafy("pt_leaf", "#2f5a24", "#5f8a35", .3); C["leaf"] = protos("fl_leaf", [bloom("l1", lf, [(5, .07, .017, 55, .3, .5), (6, .08, .019, 78, .3, .3)]), bloom("l2", lf, [(4, .06, .015, 35, .3, .5), (7, .075, .017, 70, .3, .2)])])
    C["petal"] = protos("fl_petal", [petal("pp1", bpy.data.materials["pt_red"], .042, .021, .6, .7), petal("pp2", bpy.data.materials["pt_red"], .036, .019, .9, -.5)]); C["lotus"] = protos("fl_lotus", [lotus("lo1", leafy("pt_lotus", "#e88ba6", "#f8d3da", .45)), lotus("lo2", bpy.data.materials["pt_lotus"], .75)]); return C
def bed(name, pts, z=0., dens=1, kinds=("red",), seed=0, h=.16):
    """planting over ground points: leaves underneath, blooms on top"""
    C = flower_protos(); P = np.c_[pts, np.full(len(pts), z)] if np.shape(pts)[1] == 2 else np.asarray(pts); rng = np.random.default_rng(seed); P = P+np.c_[rng.normal(size=(len(P), 2))*.02, rng.uniform(.6, 1.1, len(P))*h]; out = [scatter(name+"_lf", P*[1, 1, 1]-[0, 0, h*.45], C["leaf"], (1.5, 2.4), seed=seed)]; k = rng.integers(0, len(kinds), len(P))
    for i, q in enumerate(kinds): out.append(scatter(f"{name}_{q}", P[k == i], C[q], (1.2, 2.0), seed=seed+i+1, tilt=.3))
    return out
def petals(name, P, seed=0, kind="petal", scale=(.8, 1.3)): return scatter(name, P, flower_protos()[kind], scale, seed=seed, tilt=1.2)
def fall(t, n, box_, seed=0, speed=.45, wind=(.3, 0, 0), swirl=.25):
    """positions + rotations of n petals drifting through a box ((x0,x1),(y0,y1),(z0,z1)) at time t"""
    r = np.random.default_rng(seed); lo = np.array([b[0] for b in box_]); sz = np.array([b[1]-b[0] for b in box_]); p0 = r.random((n, 3)); v = speed*r.uniform(.6, 1.3, n); ph = r.uniform(0, 6.28, (n, 3)); f = r.uniform(.8, 1.9, n); q = p0*sz; q[:, 0] += wind[0]*t; q[:, 1] += wind[1]*t; q[:, 2] -= v*t; q = lo+np.mod(q, sz); q[:, 0] += swirl*np.sin(f*t*2+ph[:, 0]); q[:, 1] += swirl*np.cos(f*t*1.7+ph[:, 1]); return q, ph+np.stack([f*2.2*t, f*1.6*t, f*1.1*t], 1)
# ------------------------------------------------------------------ models, lanterns, text
def model(n, name=None):
    """a Poly Haven model joined under one collection, returned as a list of objects"""
    f = f"{PH}/{n}/{n}.blend"
    with bpy.data.libraries.load(f) as (a, b): b.objects = a.objects
    O = [o for o in b.objects if o is not None and o.type == 'MESH']; return O
def diya(col=None):
    c = lathe("diyabowl", [(0, 0), (.030, .002), (.048, .018), (.055, .034), (.050, .036), (.040, .022), (0, .012)], M.simple("clay", srgb("#9a4a24"), .8), 24, col=col); f = lathe("diyaflame", [(0, .026), (.006, .034), (.008, .046), (.005, .062), (0, .082)], emis("flame", "#ffb04a", 26), 12, col=col); return c, f
def lantern(kind="paper", s=1., k=6.):
    """sky lantern: glowing paper barrel"""
    m, nt, b = M.new("paperglow")
    if nt:
        L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); sp = M.N(nt, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); r = M.ramp(nt, sp.outputs[2], [(0, srgb("#ffdf9a")), (.35, srgb("#ff9a3c")), (1, srgb("#a83a14"))]); L.new(r, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = k; b.inputs['Base Color'].default_value = (*srgb("#e8a060"), 1)
    return lathe("skylantern", [(q*s, z*s) for q, z in ((.13, 0), (.15, .04), (.20, .22), (.205, .32), (.17, .42), (.08, .47), (0, .48))], m, 16)
def shaped(text, font="Yatra", size=1.):
    """HarfBuzz-shaped outlines -> closed polygons, so matras and conjuncts are correct"""
    import uharfbuzz as hb; from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
    p = f"{ROOT}/assets/{font}.ttf"; fo = hb.Font(hb.Face(hb.Blob.from_file_path(p))); bu = hb.Buffer(); bu.add_str(text); bu.guess_segment_properties(); hb.shape(fo, bu); tt = TTFont(p); gs = tt.getGlyphSet(); order = tt.getGlyphOrder(); up = tt["head"].unitsPerEm; x = y = 0; out = []
    for inf, ps in zip(bu.glyph_infos, bu.glyph_positions):
        pen = DecomposingRecordingPen(gs); gs[order[inf.codepoint]].draw(pen); ox, oy = x+ps.x_offset, y+ps.y_offset; cur = []
        for op, a in pen.value:
            if op == "moveTo": cur = [a[0]]
            elif op == "lineTo": cur.append(a[0])
            elif op == "qCurveTo":
                off = list(a[:-1]); end = a[-1]; q = cur[-1]; seq = [(off[i], ((off[i][0]+off[i+1][0])/2, (off[i][1]+off[i+1][1])/2)) for i in range(len(off)-1)]+[(off[-1], end)] if off else [(end, end)]
                for c, e in seq: cur += [((1-t)**2*q[0]+2*t*(1-t)*c[0]+t*t*e[0], (1-t)**2*q[1]+2*t*(1-t)*c[1]+t*t*e[1]) for t in (.2, .4, .6, .8, 1)]; q = e
            elif op == "curveTo":
                q = cur[-1]; b_, c, e = a; cur += [((1-t)**3*q[0]+3*t*(1-t)**2*b_[0]+3*t*t*(1-t)*c[0]+t**3*e[0], (1-t)**3*q[1]+3*t*(1-t)**2*b_[1]+3*t*t*(1-t)*c[1]+t**3*e[1]) for t in np.linspace(.1, 1, 10)]
            elif op in ("closePath", "endPath") and len(cur) > 2: out.append([((ox+u)/up*size, (oy+v)/up*size) for u, v in cur])
        x += ps.x_advance; y += ps.y_advance
    xs = [u for P in out for u, _ in P]; ys = [v for P in out for _, v in P]; cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2; return [[(u-cx, v-cy) for u, v in P] for P in out], max(xs)-min(xs), max(ys)-min(ys)
def text3d(name, text, mat, size=1., depth=.12, bev=.012, font="Yatra"):
    """solid word lying in the XY plane, centred on the origin. Each glyph is its own spline set so overlaps stay filled."""
    P, w, h = shaped(text, font, size); cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth/2; cu.bevel_depth = bev; cu.bevel_resolution = 2
    for q in P:
        s = cu.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u = True
        for a, (u, v) in zip(s.points, q): a.co = (u, v, 0, 1)
    cu.materials.append(mat); o = link(bpy.data.objects.new(name, cu)); o["w"], o["h"] = w, h; return o
def inside(text, size, step, font="Yatra", jit=.3, seed=0):
    """grid points inside the letterforms (nonzero winding) - for words planted in flowers or lit by lamps"""
    P, w, h = shaped(text, font, size); xs = np.arange(-w/2, w/2, step); ys = np.arange(-h/2, h/2, step); X, Y = [q.ravel() for q in np.meshgrid(xs, ys)]; r = np.random.default_rng(seed); X = X+r.uniform(-jit, jit, len(X))*step; Y = Y+r.uniform(-jit, jit, len(Y))*step; W = np.zeros(len(X), int)
    for q in P:
        a = np.array(q); b = np.roll(a, -1, 0)
        for (x0, y0), (x1, y1) in zip(a, b):
            if y0 == y1: continue
            c = (x1-x0)*(Y-y0)-(X-x0)*(y1-y0); W += ((y0 <= Y) & (y1 > Y) & (c > 0)).astype(int)-((y0 > Y) & (y1 <= Y) & (c < 0)).astype(int)
    k = W != 0; return np.stack([X[k], Y[k]], 1)
# ------------------------------------------------------------------ light and sky
def sky(hdr, k=1., rot=0, tint=None, sat=1.):
    w = bpy.data.worlds.get("sky") or bpy.data.worlds.new("sky"); bpy.context.scene.world = w; nt = w.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(f"{PH}/{hdr}.hdr", check_existing=True); mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "rot"; mp.inputs['Rotation'].default_value[2] = math.radians(rot); tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0]); h = nt.nodes.new("ShaderNodeHueSaturation"); h.inputs['Saturation'].default_value = sat; nt.links.new(e.outputs[0], h.inputs['Color']); c = h.outputs[0]
    if tint: c = M.mix(nt, c, srgb(tint), 1., 'MULTIPLY')
    b = nt.nodes.new("ShaderNodeBackground"); b.inputs[1].default_value = k; nt.links.new(c, b.inputs[0]); o = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(b.outputs[0], o.inputs[0]); return w
def night(top="#050a1c", low="#23305c", k=1., stars=True, glow="#4a3a5e"):
    w = bpy.data.worlds.get("sky") or bpy.data.worlds.new("sky"); bpy.context.scene.world = w; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs['Generated'], sp.inputs[0]); c = M.ramp(nt, sp.outputs[2], [(0, srgb(glow)), (.10, srgb(low)), (.55, srgb(top))])
    if stars:
        D = tc.outputs['Generated']; tw = N.new("ShaderNodeValue"); tw.name = "twinkle"
        def mul(p, q): m = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(p, m.inputs[0]); (L.new(q, m.inputs[1]) if hasattr(q, "links") else m.inputs[1].__setattr__("default_value", q)); return m.outputs[0]
        # Milky Way: a soft tilted band with dark dust lanes
        dt = M.N(nt, 'ShaderNodeVectorMath', operation='DOT_PRODUCT'); L.new(D, dt.inputs[0]); dt.inputs[1].default_value = (.80, .10, -.59); ab = M.N(nt, 'ShaderNodeMath', operation='ABSOLUTE'); L.new(dt.outputs['Value'], ab.inputs[0]); band = M.ramp(nt, ab.outputs[0], [(0, (1,)*3), (.12, (.55,)*3), (.34, (0,)*3)]); nz = M.noise(nt, 4.5, 8, D); nz.inputs['Roughness'].default_value = .66
        dust = M.ramp(nt, nz.outputs[0], [(.36, (0, 0, 0)), (.52, srgb("#3a4a92")), (.70, srgb("#a99ad8"))]); c = M.mix(nt, c, M.mix(nt, band, dust, 1., 'MULTIPLY'), .42, 'ADD')
        for sc_, r0, r1, thr, gain, cols in ((210, .05, .11, .62, 1.5, ("#cfdcff", "#ffffff")), (62, .022, .055, .70, 9., ("#ffe3b8", "#cfe0ff")), (26, .012, .060, .74, 7., ("#ffffff", "#ffdcae"))):      # dust of stars, bright stars, a few with a halo
            v = M.N(nt, 'ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc_; L.new(D, v.inputs['Vector']); d = M.ramp(nt, v.outputs['Distance'], [(0, (1,)*3), (r0, (1,)*3) if sc_ > 100 else (r0, (.45,)*3), (r1, (0,)*3)]); q = M.N(nt, 'ShaderNodeSeparateColor'); L.new(v.outputs['Color'], q.inputs[0]); on = M.ramp(nt, q.outputs[0], [(thr, (0,)*3), (1, (1,)*3)])
            w4 = M.N(nt, 'ShaderNodeTexNoise', noise_dimensions='4D'); w4.inputs['Scale'].default_value = sc_*.5; w4.inputs['Detail'].default_value = 0; L.new(v.outputs['Position'], w4.inputs['Vector']); L.new(tw.outputs[0], w4.inputs['W']); fl = M.ramp(nt, w4.outputs[0], [(.32, (.25,)*3), (.62, (1,)*3)])
            I = mul(mul(mul(d, on), fl), gain); hz = M.ramp(nt, sp.outputs[2], [(.0, (0,)*3), (.16, (1,)*3)]); I = mul(I, hz); hue = M.mix(nt, srgb(cols[0]), srgb(cols[1]), q.outputs[1]); vm = M.N(nt, 'ShaderNodeVectorMath', operation='SCALE'); L.new(hue, vm.inputs[0]); L.new(I, vm.inputs['Scale']); c = M.mix(nt, c, vm.outputs[0], 1., 'ADD')
    b = N.new("ShaderNodeBackground"); b.inputs[1].default_value = k; L.new(c, b.inputs[0]); o = N.new("ShaderNodeOutputWorld"); L.new(b.outputs[0], o.inputs[0]); return w
def moon(col="#fff4de", halo="#8fb2ff", k=.95):
    """full moon from the NASA lunar map on a far card that faces the lens, with a glow around it. film.py places it for each shot"""
    n, R = 48, 1.; V, F, U = [(0, 0, 0)], [], [(.5, .5)]
    for i in range(1, 17):
        for a in range(n): r = math.sin(i/16*math.pi/2); x, y = r*math.cos(a/n*math.tau), r*math.sin(a/n*math.tau); z = math.sqrt(max(0, 1-r*r)); V.append((x, y, 0)); U.append((.5+math.atan2(x, z)/math.tau, .5+math.asin(max(-1, min(1, y)))/math.pi))
    for a in range(n):
        F.append((0, 1+a, 1+(a+1) % n)); F += [(1+(i-1)*n+a, 1+i*n+a, 1+i*n+(a+1) % n, 1+(i-1)*n+(a+1) % n) for i in range(1, 16)]
    m = bpy.data.materials.new("moon"); nt = m.node_tree; nt.nodes.clear(); L = nt.links; t = M.N(nt, 'ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(os.path.dirname(PH), "sky", "moon_1024.jpg"), check_existing=True); uv = M.N(nt, 'ShaderNodeTexCoord'); L.new(uv.outputs['UV'], t.inputs[0]); bw = M.N(nt, 'ShaderNodeRGBToBW'); L.new(t.outputs[0], bw.inputs[0]); c = M.ramp(nt, bw.outputs[0], [(.10, srgb("#77809e")), (.42, srgb("#d9d2c4")), (.80, srgb(col))]); e = M.N(nt, 'ShaderNodeEmission'); L.new(c, e.inputs[0]); e.inputs[1].default_value = k; o = M.N(nt, 'ShaderNodeOutputMaterial'); L.new(e.outputs[0], o.inputs[0])
    d = mesh("moon", V, F, m); ul = d.data.uv_layers.new(name="UV"); ul.data.foreach_set("uv", np.array([U[l.vertex_index] for l in d.data.loops], np.float32).ravel())
    g = bpy.data.materials.new("moonglow"); nt = g.node_tree; nt.nodes.clear(); L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); ln = M.N(nt, 'ShaderNodeVectorMath', operation='LENGTH'); L.new(tc.outputs['Object'], ln.inputs[0]); dv = M.N(nt, 'ShaderNodeMath', operation='DIVIDE'); L.new(ln.outputs['Value'], dv.inputs[0]); dv.inputs[1].default_value = 6.; h = srgb(halo); q = lambda f, w=0: tuple(f*(x*(1-w)+w) for x in h); rp = M.ramp(nt, dv.outputs[0], [(.10, q(.40, .6)), (.17, q(.26, .45)), (.24, q(.13, .15)), (.42, q(.05)), (1, (0, 0, 0))]); rp2 = rp
    e = M.N(nt, 'ShaderNodeEmission'); L.new(rp, e.inputs[0]); tr = M.N(nt, 'ShaderNodeBsdfTransparent'); ad = M.N(nt, 'ShaderNodeAddShader'); L.new(e.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1]); o = M.N(nt, 'ShaderNodeOutputMaterial'); L.new(ad.outputs[0], o.inputs[0]); b = mesh("moonglow", [(6*math.cos(a/64*math.tau), 6*math.sin(a/64*math.tau), .02) for a in range(64)], [tuple(range(64))], g); b.parent = d
    for x in (d, b): x.visible_diffuse = x.visible_shadow = x.visible_volume_scatter = False; x.data.materials[0].cycles.emission_sampling = 'NONE'
    return d
def aim_moon(o, cam, az, el, deg, dist=520):
    """az: 0 = +Y, towards +X; el above the horizon; deg: apparent width"""
    a, b = math.radians(az), math.radians(el); d = Vector((math.sin(a)*math.cos(b), math.cos(a)*math.cos(b), math.sin(b))); o.location = Vector(cam)+d*dist; o.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler(); o.scale = (dist*math.tan(math.radians(deg/2)),)*3
def sun(rot, k=4., col="#ffd9a0", ang=1.2):
    l = bpy.data.lights.new("sun", 'SUN'); l.energy = k; l.color = srgb(col); l.angle = math.radians(ang); o = link(bpy.data.objects.new("sun", l)); o.rotation_euler = [math.radians(q) for q in rot]; return o
def area(name, loc, to, size, k, col="#ffffff", parent=None):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = k; l.color = srgb(col); o = link(bpy.data.objects.new(name, l)); o.location = loc; o.rotation_euler = (Vector(to)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = False; return o
def point(loc, k, col="#ffb060", r=.06, name="pt"):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = k; l.color = srgb(col); l.shadow_soft_size = r; o = link(bpy.data.objects.new(name, l)); o.location = loc; return o
def haze(size, loc, dens=.012, col="#ffe2b8", aniso=.55):
    m = bpy.data.materials.new("haze"); nt = m.node_tree; nt.nodes.clear(); v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs['Density'].default_value = dens; v.inputs['Color'].default_value = (*srgb(col), 1); v.inputs['Anisotropy'].default_value = aniso; o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(v.outputs[0], o.inputs[1]); b = box("haze", loc, size, m, 0); b.visible_shadow = False; return b
