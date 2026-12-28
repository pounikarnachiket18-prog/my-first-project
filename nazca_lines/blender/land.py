"""Real ground: elevation and satellite colour of one place, as a fine patch inside a near square inside a far square. x east, y north, z metres above Z0."""
from biplane import *
from scipy.ndimage import gaussian_filter, map_coordinates
GEO = NAZ + "/assets/geo/"
class Land:
    def __init__(s, place, z0, blur=1.5, shape=None):
        s.n = place; s.z0 = z0; s.L = {}; s.shape = shape
        for q, b in (("near", blur), ("far", .8)): d = np.load(GEO + f"{place}_{q}.npz"); s.L[q] = (gaussian_filter(d["h"].astype(float), b), float(d["km"]) * 1000)
    def raw(s, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); r = 0
        def f(q): h, w = s.L[q]; n = len(h); return map_coordinates(h, [((y / w + .5) * n - .5).ravel(), ((x / w + .5) * n - .5).ravel()], order=1, mode='nearest').reshape(x.shape)
        e = np.maximum(np.abs(x), np.abs(y)); t = np.clip((5900 - e) / 700, 0, 1); return f("near") * t + f("far") * (1 - t) if (t < 1).any() else f("near")
    def __call__(s, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); z = s.raw(x, y); z = s.shape(x, y, z) if s.shape else z; return z - s.z0
    def patch(s, name, x0, x1, y0, y1, step, mat, C, holes=(), attrs=None, sink=0.):
        xs = np.arange(x0, x1 + step / 2, step); ys = np.arange(y0, y1 + step / 2, step); X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = s(X, Y); F = grid(xs, ys); cx, cy = (X[:-1, :-1] + step / 2).ravel(), (Y[:-1, :-1] + step / 2).ravel(); ok = np.ones(len(F), bool)
        for a, b, c, d in holes: ok &= ~((cx > a) & (cx < b) & (cy > c) & (cy < d))
        at = {k: v.ravel() for k, v in (attrs(X, Y, Z) if attrs else {}).items()}; return fmesh(name, np.stack([X, Y, Z - sink], -1).reshape(-1, 3), F[ok], mat, C, at)
def satcolour(k, place, gain, sat=1., gamma=1.):
    """satellite colour by world position, fine image inside, coarse outside."""
    p = k.pos(); out = []
    for q, w in (("near", 12000.), ("far", 56000.)): v = k.node("VectorMath", {0: p}, operation='MULTIPLY_ADD'); v.inputs[1].default_value = (1 / w, 1 / w, 0); v.inputs[2].default_value = (.5, .5, 0); t = k.tex(GEO + f"{place}_{q}.png", vec=v.outputs[0], ext='EXTEND', interp='Cubic'); out.append(t.outputs[0])
    sx = k.node("SeparateXYZ", {0: p}).outputs; e = k.math('MAXIMUM', k.math('ABSOLUTE', sx[0]), k.math('ABSOLUTE', sx[1])); c = k.mix(mapr(k, e, 5300, 5950), out[0], out[1]); c = k.node("HueSaturation", {"Color": c, "Saturation": sat, "Value": gain}).outputs[0]; return k.node("Gamma", {"Color": c, "Gamma": gamma}).outputs[0]
