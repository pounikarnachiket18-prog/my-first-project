"""Night sky, moon and the moonlit sea of clouds."""
from base import *
import volcano as V
def world(top=(.0035, .007, .020), hor=(.020, .034, .068), stars=1.):
    s = bpy.context.scene; w = bpy.data.worlds.new("night"); s.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; bg = N["Background"]; L = nt.links.new
    def nd(t, ins={}, **a):
        n = N.new("ShaderNode" + t); [setattr(n, k, v) for k, v in a.items()]
        for k, v in ins.items(): L(v, n.inputs[k]) if isinstance(v, bpy.types.NodeSocket) else setattr(n.inputs[k], 'default_value', v)
        return n
    tc = nd("TexCoord").outputs["Generated"]; z = nd("SeparateXYZ", {0: tc}).outputs[2]; f = nd("MapRange", {"Value": z, "From Min": -.05, "From Max": .55}, interpolation_type='SMOOTHSTEP').outputs[0]; mx = nd("Mix", {0: f, 6: (*hor, 1), 7: (*top, 1)}, data_type='RGBA').outputs[2]
    v = nd("TexVoronoi", {"Vector": tc, "Scale": 210.}); d = nd("MapRange", {"Value": v.outputs["Distance"], "From Min": .085, "From Max": .02}).outputs[0]; r = nd("SeparateColor", {0: v.outputs["Color"]}); b = nd("Math", {0: r.outputs[0], 1: 7.}, operation='POWER').outputs[0]; st = nd("Math", {0: d, 1: b}, operation='MULTIPLY').outputs[0]
    cam = nd("LightPath").outputs["Is Camera Ray"]; st = nd("Math", {0: st, 1: cam}, operation='MULTIPLY').outputs[0]; st = nd("Math", {0: st, 1: 3.2 * stars}, operation='MULTIPLY').outputs[0]; ad = nd("Mix", {0: 1., 6: mx, 7: nd("Mix", {0: st, 6: (0, 0, 0, 1), 7: (1.6, 1.8, 2.2, 1)}, data_type='RGBA', clamp_factor=False).outputs[2]}, data_type='RGBA', blend_type='ADD').outputs[2]; L(ad, bg.inputs[0]); return w
def moon(d=(.35, -.8, .55), e=1.1, col=(.60, .74, 1.)):
    l = bpy.data.lights.new("moon", 'SUN'); l.energy = e; l.color = col; l.angle = .012; o = bpy.data.objects.new("moon", l); bpy.context.scene.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(d).to_track_quat('Z', 'Y'); return o
def worley(x, y, sc, sd):
    X, Y = x / sc, y / sc; i, j = np.floor(X).astype(int), np.floor(Y).astype(int); d = np.full(x.shape, 9.)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): p, q = i + a, j + b; h = (p * 73856093 ^ q * 19349663 ^ sd * 7919) & 0x7fffffff; d = np.minimum(d, np.hypot(p + h * 16807 % 1000003 / 1000003. - X, q + h * 48271 % 1000003 / 1000003. - Y))
    return np.clip(d, 0, 1)
def deck(C, z0, c=(0, 0), size=14000., n=900, hole=None, seed=2):
    """Cauliflower cloud tops from above. hole=(x, y, radius) keeps the mountain clear."""
    u = np.linspace(-1, 1, n); u = np.sign(u) * abs(u) ** 1.7 * size; X, Y = np.meshgrid(u + c[0], u + c[1], indexing='ij'); big = V.fbm(X, Y, 2600, 4, 70 + seed); h = 520 * (big - .45); x, y = X + 90 * (V.fbm(X, Y, 300, 3, 5) - .5), Y + 90 * (V.fbm(X, Y, 300, 3, 6) - .5)
    if hole: r = np.hypot(X - hole[0], Y - hole[1]); cut = V.sm(hole[2] * 1.25, hole[2] * .7, r + 500 * (V.fbm(X, Y, 700, 3, 8) - .5))
    P = np.stack([X, Y, h], -1); amp = .30 + 1.25 * V.sm(.36, .62, big)
    for sc, am, s in ((1150., 330., 1), (520., 170., 2), (240., 92., 3), (112., 50., 4), (54., 26., 5)):      # billow on billow, each pushed out along the skin
        gx = np.gradient(P, axis=0); gy = np.gradient(P, axis=1); N = np.cross(gx, gy); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; q = P + N * 0; P = P + N * (am * amp * (.72 - 1.25 * worley(q[..., 0] + q[..., 2] * .6, q[..., 1] - q[..., 2] * .6, sc, s + 10 * seed) ** 1.7))[..., None]
    P[..., 2] += 70 * (V.fbm(P[..., 0], P[..., 1], 130, 5, 91) - .5)
    if hole: P[..., 2] -= 1700 * cut
    P[..., 2] += z0; k = M("clouds", (.74, .77, .82), 1., Specular_IOR_Level=0., Subsurface_Weight=0.); p = k.pos(); k.bump(k.noise(.014, 9, p, .72), .8, 26.); s = k.node("SeparateXYZ", {0: p}); k.set("Emission Color", (.10, .15, .27, 1)); k.set("Emission Strength", .16); V.soft(k, .30, .012); k.haze(17000., .96, (.020, .034, .068))
    under = M("under", (.05, .06, .09), 1.); under.haze(17000., .96, (.020, .034, .068))
    idx = lambda i, j: i * n + j; I, J = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); F = np.stack([idx(I, J), idx(I + 1, J), idx(I + 1, J + 1), idx(I, J + 1)], -1).reshape(-1, 4)
    a = mesh("deck", P.reshape(-1, 3), F, k.m, C); Q = P.copy(); Q[..., 2] -= 26; b = mesh("deck_fill", Q.reshape(-1, 3), F, k.m, C); b.visible_shadow = False; Q[..., 2] -= 60; mesh("deck_core", Q.reshape(-1, 3), F, under.m, C); return a
def place(root, pos, heading=0., pitch=0., roll=0.):
    root.location = pos; root.rotation_quaternion = Matrix.Rotation(math.radians(heading), 3, 'Z') @ Matrix.Rotation(math.radians(-pitch), 3, 'Y') @ Matrix.Rotation(math.radians(roll), 3, 'X') @ Matrix.Identity(3) if False else (Matrix.Rotation(math.radians(heading), 3, 'Z') @ Matrix.Rotation(math.radians(-pitch), 3, 'Y') @ Matrix.Rotation(math.radians(roll), 3, 'X')).to_quaternion()
