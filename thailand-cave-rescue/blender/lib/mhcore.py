"""MakeHuman (CC0) data reader: base mesh, targets, joints, clothes fitting. Pure numpy, no bpy.

Only data files are read (assets_ext/mh, fetched by tools/fetch_assets.sh); no MakeHuman/MPFB code is run.
MakeHuman space: Y up, character faces +Z, units decimetres. Blender space here: Z up, faces -Y, metres.
"""
import os, gzip, json, re
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets_ext", "mh")
DATA = os.path.join(ROOT, "mpfb", "mpfb", "data")
SYS = os.path.join(ROOT, "sysassets")
CACHE = os.path.join(ROOT, "cache"); os.makedirs(CACHE, exist_ok=True)

def to_bl(a):
    """MH (x,y,z) dm -> Blender (x,-z,y) dm (scale applied later)."""
    a = np.asarray(a, dtype=np.float64)
    return np.stack([a[..., 0], -a[..., 2], a[..., 1]], axis=-1)

# ---------------------------------------------------------------- OBJ
def read_obj(path):
    """-> verts (N,3) MH, uvs (M,2), faces [list of vert idx], face_uvs [list of uv idx], face_group [str]"""
    cp = os.path.join(CACHE, re.sub(r"[^A-Za-z0-9]", "_", os.path.relpath(path, ROOT)) + ".npz")
    if os.path.exists(cp) and os.path.getmtime(cp) > os.path.getmtime(path):
        z = np.load(cp, allow_pickle=True)
        return z["v"], z["vt"], list(z["f"]), list(z["fu"]), list(z["g"])
    v, vt, f, fu, g = [], [], [], [], []
    grp = ""
    with open(path) as fh:
        for ln in fh:
            if ln.startswith("v "): v.append([float(x) for x in ln.split()[1:4]])
            elif ln.startswith("vt "): vt.append([float(x) for x in ln.split()[1:3]])
            elif ln.startswith("g "): grp = ln.split(None, 1)[1].strip()
            elif ln.startswith("f "):
                a, b = [], []
                for tok in ln.split()[1:]:
                    p = tok.split("/")
                    a.append(int(p[0]) - 1)
                    b.append(int(p[1]) - 1 if len(p) > 1 and p[1] else -1)
                f.append(a); fu.append(b); g.append(grp)
    v = np.array(v); vt = np.array(vt) if vt else np.zeros((0, 2))
    np.savez(cp, v=v, vt=vt, f=np.array(f, dtype=object), fu=np.array(fu, dtype=object), g=np.array(g, dtype=object))
    return v, vt, f, fu, g

_BASE = None
def base():
    global _BASE
    if _BASE is None:
        v, vt, f, fu, g = read_obj(os.path.join(DATA, "3dobjs", "base.obj"))
        groups = json.load(open(os.path.join(DATA, "mesh_metadata", "basemesh_vertex_groups.json")))
        rng = {k: np.concatenate([np.arange(a, b + 1) for a, b in r]) for k, r in groups.items()}
        _BASE = dict(v=v, vt=vt, f=f, fu=fu, g=g, groups=rng)
    return _BASE

# ---------------------------------------------------------------- targets
_TCACHE = {}
def target(rel):
    """rel like 'macrodetails/asian-male-young' -> (idx, delta) MH space."""
    if rel in _TCACHE: return _TCACHE[rel]
    p = os.path.join(DATA, "targets", rel + ".target.gz")
    if not os.path.exists(p):
        _TCACHE[rel] = None; return None
    txt = gzip.open(p, "rt").read()
    a = np.loadtxt(txt.splitlines(), ndmin=2) if txt.strip() else np.zeros((0, 4))
    r = (a[:, 0].astype(int), a[:, 1:4]) if len(a) else (np.zeros(0, int), np.zeros((0, 3)))
    _TCACHE[rel] = r
    return r

def _split(x, cut, lo, mid, hi):
    """MakeHuman-style two-sided weights for a 0..1 slider with the neutral at `cut`."""
    if x < cut: return {lo: (cut - x) / cut, mid: x / cut}
    return {mid: (1 - x) / (1 - cut), hi: (x - cut) / (1 - cut)}

def macro_weights(gender=1.0, age=0.5, muscle=0.5, weight=0.5, height=0.5, ethnic=None):
    """Returns {target rel path: weight}. age: 0=1y, 0.1875=11y, 0.5=25y, 1=90y."""
    ethnic = ethnic or {"asian": 1.0}
    G = {"female": 1 - gender, "male": gender}
    if age < 0.1875: A = {"baby": 1 - age / 0.1875, "child": age / 0.1875}
    elif age < 0.5: A = {"child": (0.5 - age) / 0.3125, "young": (age - 0.1875) / 0.3125}
    else: A = {"young": (1 - age) / 0.5, "old": (age - 0.5) / 0.5}
    Mu = _split(muscle, 0.5, "minmuscle", "averagemuscle", "maxmuscle")
    W = _split(weight, 0.5, "minweight", "averageweight", "maxweight")
    out = {}
    for g, gw in G.items():
        for a, aw in A.items():
            if gw * aw < 1e-4: continue
            for e, ew in ethnic.items():
                out[f"macrodetails/{e}-{g}-{a}"] = out.get(f"macrodetails/{e}-{g}-{a}", 0) + gw * aw * ew
            for m, mw in Mu.items():
                for w, ww in W.items():
                    k = gw * aw * mw * ww
                    if k < 1e-4: continue
                    out[f"macrodetails/universal-{g}-{a}-{m}-{w}"] = k
                    if abs(height - 0.5) > 1e-3:
                        hk = "maxheight" if height > 0.5 else "minheight"
                        out[f"macrodetails/height/{g}-{a}-{m}-{w}-{hk}"] = k * abs(height - 0.5) / 0.5
    return out

def age_value(years):
    if years <= 11: return 0.1875 * max(0.0, years - 1) / 10
    if years <= 25: return 0.1875 + 0.3125 * (years - 11) / 14
    return 0.5 + 0.5 * (years - 25) / 65

def apply_targets(v, weights):
    v = v.copy()
    for rel, w in weights.items():
        t = target(rel)
        if t is None or abs(w) < 1e-5: continue
        idx, d = t
        v[idx] += d * w
    return v

# ---------------------------------------------------------------- joints
def joints(v):
    b = base()["groups"]
    return {k[6:]: v[ix].mean(axis=0) for k, ix in b.items() if k.startswith("joint-")}

# ---------------------------------------------------------------- weights (MH default rig)
_W = None
def rig_weights():
    """{mh_bone: (idx array, w array)} for the base mesh, MH default rig."""
    global _W
    if _W is None:
        d = json.load(open(os.path.join(DATA, "rigs", "standard", "weights.default.json")))["weights"]
        _W = {k: (np.array([a for a, _ in v], int), np.array([b for _, b in v])) for k, v in d.items()}
    return _W

def rig_parents():
    r = json.load(open(os.path.join(DATA, "rigs", "standard", "rig.default.json")))
    return {k: v.get("parent") for k, v in r.items()}

# ---------------------------------------------------------------- mhclo
def read_mhclo(path):
    d = dict(refs=[], scales={}, delete=[], path=path, dir=os.path.dirname(path))
    sec = None
    for ln in open(path):
        s = ln.strip()
        if not s or s.startswith("#"): continue
        p = s.split()
        if p[0] == "verts": sec = "verts"; continue
        if p[0] == "delete_verts": sec = "delete"; continue
        if sec == "verts" and re.match(r"^-?\d", p[0]):
            if len(p) == 1: d["refs"].append(((int(p[0]), int(p[0]), int(p[0])), (1.0, 0.0, 0.0), (0.0, 0.0, 0.0)))
            else:
                d["refs"].append((tuple(int(x) for x in p[0:3]), tuple(float(x) for x in p[3:6]), tuple(float(x) for x in p[6:9])))
            continue
        if sec == "delete" and re.match(r"^\d", p[0]):
            i = 0
            while i < len(p):
                if i + 2 < len(p) and p[i + 1] == "-": d["delete"].extend(range(int(p[i]), int(p[i + 2]) + 1)); i += 3
                else: d["delete"].append(int(p[i])); i += 1
            continue
        if p[0] in ("x_scale", "y_scale", "z_scale"): d["scales"][p[0][0]] = (int(p[1]), int(p[2]), float(p[3]))
        elif p[0] in ("obj_file", "material", "name", "z_depth"): d[p[0]] = p[1]
    return d

def fit_mhclo(clo, V):
    """V: base verts in MH space (any scale). Returns fitted asset verts (MH space)."""
    sc = []
    for ax, i in (("x", 0), ("y", 1), ("z", 2)):
        if ax in clo["scales"]:
            a, b, dist = clo["scales"][ax]; sc.append(abs(V[a, i] - V[b, i]) / dist)
        else: sc.append(1.0)
    sc = np.array(sc)
    refs = clo["refs"]
    I = np.array([r[0] for r in refs]); Wt = np.array([r[1] for r in refs]); O = np.array([r[2] for r in refs])
    return (V[I] * Wt[..., None]).sum(axis=1) + O * sc, I, Wt

def read_mhmat(path):
    d = {"dir": os.path.dirname(path)}
    for ln in open(path):
        p = ln.strip().split(None, 1)
        if len(p) == 2 and not p[0].startswith("#"): d[p[0]] = p[1]
    return d
