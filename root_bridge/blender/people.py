"""Khasi villagers placed on the bridge and the paths, with the cone basket (khoh) carried from a head strap and the leaf rain shield (knup)."""
from bridge import *
def wicker(name, col): k = M(name, rough=.75); P = k.coord(); s = k.node("SeparateXYZ", {0: P}).outputs; m = k.math; a = m('MULTIPLY', m('ARCTAN2', s[1], s[0]), 9.); q = m('PINGPONG', a, .5); r = m('PINGPONG', m('MULTIPLY', s[2], 26.), .5); ch = m('ABSOLUTE', m('SUBTRACT', q, r)); k.base(k.mix(mapr(k, ch, .03, .30), (*[v * .35 for v in col], 1), (*col, 1))); k.bump(ch, .8, .01); return fog(k).m
_p = {}
def basket(C):
    """khoh: a deep woven cone, wide at the top, carried on the back by a band over the head."""
    if 'b' not in _p:
        n = 40; V = []; F = []; R = [(.015, 0), (.07, .10), (.13, .25), (.185, .42), (.215, .55), (.225, .57), (.205, .56), (.17, .40), (.10, .30)]
        for r, z in R: V += [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 6.2832, n, endpoint=False)]
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(R) - 1) for i in range(n)]; o = fmesh("khoh", V, F, wicker("khoh", (.50, .33, .14)), C); o.hide_render = True; _p['b'] = o
        r = np.random.default_rng(2); P = r.normal(0, .075, (34, 3)) * [1, 1, .25] + [0, 0, .53]; L = Strands(6); k = M("betel", (.55, .24, .04), .45); me = []
        import bmesh; bm = bmesh.new()
        for p in P: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.030, matrix=Matrix.Translation(p) @ Matrix.Diagonal((1, 1, 1.25, 1)))
        m_ = bpy.data.meshes.new("betel"); bm.to_mesh(m_); bm.free(); m_.materials.append(fog(k).m); m_.polygons.foreach_set("use_smooth", np.ones(len(m_.polygons), bool)); o = bpy.data.objects.new("betel", m_); C.objects.link(o); o.hide_render = True; _p['n'] = o
    return _p['b'], _p['n']
def knup(C): return None
class Folk:
    def __init__(s, C): s.C = C; s.L = []; s.A = None
    def load(s):
        s.A = dict(np.load(RB + "/assets/gen/khasi.npz"))
        for k in s.A: a = s.A[k].copy(); z = np.percentile(a[:, 2::3], .05, axis=1); a[:, 2::3] -= z[:, None]; s.A[k] = a
        with bpy.data.libraries.load(RB + "/assets/gen/khasi.blend") as (a, b): b.collections = a.collections
        s.src = {c.name[2:]: c.objects[0] for c in b.collections}
    def _add(s, pos, n, c, ph, yaw, bk, v=0.):
        if s.A is None: s.load()
        o = bpy.data.objects.new(f"man{len(s.L)}", s.src[n].data.copy()); s.C.objects.link(o); B = [bpy.data.objects.new(f"bk{len(s.L)}{i}", q.data) for i, q in enumerate(basket(s.C))] if bk else []; [s.C.objects.link(q) for q in B]; strap = None
        s.L.append(dict(o=o, n=n, c=c, ph=ph, yaw=yaw, pos=pos, B=B, v=v)); return s.L[-1]
    def on(s, x, y, d, n, c, ph, basket=0, v=1.2, k=1., hue=None, zf=None): q = s._add(lambda t: (x + d * .80 * v * k * t, y, (zf(x) if zf else float(deckz(x + d * .80 * v * k * t)) + .012)), n, c, ph, math.pi / 2 * d, basket, v); q['k'] = k; hue is not None and s.dye(q['o'], n, hue); return q
    def dye(s, o, n, hue):
        """the same cut of clothes in another colour: (hue shift, saturation, value), one for the top and one for the wrap."""
        for i, m in enumerate(o.data.materials):
            h = hue[0] if m.name.endswith("_top") else hue[1] if m.name.endswith(("_skirt", "_sash", "_cap")) else None
            if h is None: continue
            m = m.copy(); o.data.materials[i] = m; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); c = b.inputs['Base Color']; hs = m.node_tree.nodes.new("ShaderNodeHueSaturation"); hs.inputs[0].default_value = h[0]; hs.inputs[1].default_value = h[1]; hs.inputs[2].default_value = h[2]
            if c.links: m.node_tree.links.new(c.links[0].from_socket, hs.inputs['Color'])
            else: hs.inputs['Color'].default_value = c.default_value
            m.node_tree.links.new(hs.outputs[0], c)
    def file(s, xs, y, d, seed=1, v=1.2, wob_=.10, basket=.35, kids=.18):
        """a line of people, no two alike."""
        r = np.random.default_rng(seed); last = None
        for x in xs:
            n = r.choice([q for q in ("K1", "K2", "K3", "K4") if q != last]); last = n; k = r.uniform(.62, .74) if r.random() < kids else r.uniform(.94, 1.05); H = lambda: (.5 + r.uniform(-.5, .5), r.uniform(.55, 1.15), r.uniform(.7, 1.5)); s.on(x + r.uniform(-.12, .12), y + r.uniform(-wob_, wob_), d, n, "walk", r.random(), int(r.random() < basket and k > .9), v / k ** .5, k, (H(), H()))
    def stand(s, x, y, n, c, ph, yaw, basket=0, z=None): return s._add(lambda t: (x, y, gz(x, y) if z is None else z), n, c, ph, yaw, basket)
    def tuck(s, q, co):
        """someone standing close to the camera: the legs stay inside the wrap."""
        me = q['o'].data; V = co.reshape(-1, 3).copy()
        if 'leg' not in q:
            nm = [m.name for m in me.materials]; mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); nl = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", nl); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); pm = np.repeat(mi, nl); sk = np.zeros(len(V), bool); sk[lv[np.isin(pm, [i for i, n in enumerate(nm) if n.endswith("_skirt")])]] = True; ot = np.zeros(len(V), bool); ot[lv[np.isin(pm, [i for i, n in enumerate(nm) if not n.endswith(("_skirt", "_sash", "_top", "_cap"))])]] = True; z = V[sk][:, 2]; q['leg'] = ot & ~sk & (V[:, 2] < z.max() + .02) & (V[:, 2] > z.min() - .02) & (np.abs(V[:, 0] - V[sk][:, 0].mean()) < .185); q['sk'] = sk; sh = np.zeros(len(V), bool); sh[lv[np.isin(pm, [i for i, n in enumerate(nm) if n.endswith('_sash')])]] = True; q['sash'] = sh & ~sk; print("tuck", nm, q['leg'].sum(), flush=True)
        c = V[q['sk']][:, :2].mean(0); V[q['leg'], :2] = c + (V[q['leg'], :2] - c) * .45; top = q['sk'] & (V[:, 2] > V[q['sk']][:, 2].max() - .045); V[top | q['sash'], 2] += .045; return V.ravel().astype(co.dtype)
    def show(s, t=0.):
        for q in s.L:
            A_ = s.A[f"{q['n']}_{q['c']}"]; k = len(A_); u = (q['ph'] + t * (.62 * q['v'] if q['v'] else .30)) % 1 * k; u = (q['ph'] + .030 * math.sin(1.9 * t + 7 * q['ph']) + .012 * math.sin(4.3 * t)) % 1 * k if q['c'] in ('carry', 'walk') and not q['v'] else u; i = int(u); g = u - i; co = A_[i] * (1 - g) + A_[(i + 1) % k] * g; o = q['o']; co = s.tuck(q, co) if q['c'] == 'walk' and not q['v'] else co; o.data.vertices.foreach_set("co", co); o.data.update(); o.location = q['pos'](t); o.rotation_euler = (0, 0, q['yaw']); o.scale = (q.get('k', 1.),) * 3; V = co.reshape(-1, 3)
            if q['B']:
                hz = V[:, 2].max(); tor = V[(V[:, 2] > hz * .68) & (V[:, 2] < hz * .76) & (np.abs(V[:, 0]) < .10)]; by = tor[:, 1].max(); f = Matrix.Translation(o.location) @ Matrix.Rotation(q['yaw'], 4, 'Z') @ Matrix.Scale(q.get('k', 1.), 4) @ Matrix.Translation((float(tor[:, 0].mean()), by + .17, hz * .50)) @ Matrix.Rotation(-.16, 4, 'X')
                for b in q['B']: b.matrix_world = f
