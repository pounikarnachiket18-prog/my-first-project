"""Air-show smoke: a billowing tube grown along the flown path; radius and softness follow the age of each puff."""
from base import *
from world import fbm
COL = dict(saffron=(1.0, .27, .015), white=(.93, .94, .96), green=(.015, .38, .07))
def mat(name):
    c = COL[name]; k = M("smoke_" + name, c, 1., Specular_IOR_Level=0.); k.set("Emission Color", (*c, 1)); k.set("Emission Strength", .16)
    a = k.node("Attribute", attribute_name="age").outputs[2]; lw = k.node("LayerWeight", {"Blend": .5}).outputs["Facing"]; P = k.pos()
    n = k.noise(.55, 7, P, .62); edge = mapr(k, k.math('ADD', lw, k.math('MULTIPLY', k.math('SUBTRACT', n, .5), .9)), .98, .45); thin = mapr(k, a, .15, 1., 1., .12)
    k.link(k.math('MULTIPLY', k.math('MULTIPLY', edge, thin), k.math('ADD', .35, k.math('MULTIPLY', n, 1.2)), clamp=True), k.b.inputs["Alpha"])
    k.base(k.mix(k.math('MULTIPLY', n, .55), (*[min(1, v * 1.15 + .02) for v in c], 1), (*[v * .62 for v in c], 1))); k.bump(n, .6, .5); return k.m
def tube(name, path, t, life, col, C, m, step=.02, r0=.28, r1=2.6, drift=(1.2, .3, .25), t_on=-99., n=26):
    """path(t)->xyz numpy of the smoke nozzle. Builds the trail present at time t."""
    ts = np.arange(max(t - life, t_on), t + 1e-6, step)
    if len(ts) < 4: return None
    P = np.array([path(q) for q in ts], float); age = (t - ts) / life; P = P + np.outer(age * life, drift); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    U = np.zeros_like(P); u = np.cross(T[0], (0, 0, 1.)); u = u if np.linalg.norm(u) > .1 else np.array([1., 0, 0])
    for i in range(len(ts)): u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u) + 1e-9; U[i] = u
    W = np.cross(T, U); a = np.linspace(0, 2 * np.pi, n, endpoint=False); R = r0 + (r1 - r0) * np.clip(age, 0, 1) ** .55
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path_static(path, ts), axis=0), axis=1))]) + ts[0] * 37.
    A, S = np.meshgrid(a, s); d = fbm(S + 1000, np.cos(A) * 2.2 + 50 + np.sin(A) * 3.1, 2.6, 4, 81) - .5; R2 = R[:, None] * (1 + 1.15 * d)
    V = P[:, None] + R2[..., None] * (np.cos(A)[..., None] * U[:, None] + np.sin(A)[..., None] * W[:, None])
    o = mesh(name, V.reshape(-1, 3), ring_faces(len(ts), n), m, C); at = o.data.attributes.new("age", 'FLOAT', 'POINT'); at.data.foreach_set("value", np.repeat(age, n)); return o
def path_static(path, ts): return np.array([path(q) for q in ts], float)
