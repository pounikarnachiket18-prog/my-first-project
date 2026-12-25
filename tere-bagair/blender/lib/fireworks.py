"""Aerial fireworks: every star is a glowing ribbon that follows drag and gravity, always facing the lens. A function of film time, like everything else."""
import bpy, math, numpy as np
from mathutils import Vector as V
from . import world as W, materials as M
from .shells import CUE, RISE
LIFE = dict(peony=1.45, ring=1.3, willow=2.4, crackle=1.8); TRAIL = dict(peony=.22, ring=.12, willow=.75, crackle=.30); N = dict(peony=150, ring=46, willow=120, crackle=130)
def col(h): return np.array(W.srgb(h)[:3])**1.35
class Fire:
    def __init__(s):
        m = s.mat = bpy.data.materials.new("fire"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = nt.nodes; a = n.new("ShaderNodeAttribute"); a.attribute_name = "glow"; e = n.new("ShaderNodeEmission"); t = n.new("ShaderNodeBsdfTransparent"); ad = n.new("ShaderNodeAddShader"); o = n.new("ShaderNodeOutputMaterial")
        L = nt.links; L.new(a.outputs['Color'], e.inputs[0]); L.new(e.outputs[0], ad.inputs[0]); L.new(t.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
        s.o = W.link(bpy.data.objects.new("fire", bpy.data.meshes.new("fire"))); s.o.visible_shadow = False; s.o.visible_diffuse = False
        s.L = [W.area(f"fireflash{i}", (0, 0, 9), (0, 0, 0), 5, 0) for i in range(3)]; s.S = []; bpy.context.scene.cycles.transparent_max_bounces = 96
    def cue(s, sid, track):
        """track: [(t, cam, at, lens)] over the shot. Places each shell in the world where the lens will see it burst"""
        s.S = []
        for i, (t, q, x, y, r, kind, c, _) in enumerate(CUE):
            if q != sid: continue
            j = min(range(len(track)), key=lambda k: abs(track[k][0]-min(t+.25, track[-1][0]))); _, cam, at, lens = track[j]; f = (at-cam).normalized(); rt = f.cross(V((0, 0, 1))).normalized(); up = rt.cross(f); h = 12/lens*16/9; D = 150.
            d = f+rt*(x*h*9/16)+up*(y*h); g = np.random.default_rng(100+i); n = N[kind]; u = g.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]
            if kind == "ring": a = np.arange(n)/n*math.tau; ax = V(g.normal(size=3)).normalized(); p = ax.orthogonal().normalized(); w = ax.cross(p); u = np.cos(a)[:, None]*np.array(p)+np.sin(a)[:, None]*np.array(w)
            u *= (g.uniform(.86, 1.06, n) if kind != "ring" else np.ones(n))[:, None]; inner = g.random(n) < .32 if kind != "ring" else np.zeros(n, bool); u[inner] *= .52
            s.S.append(dict(t=t, c=np.array(cam+d*D), R=r*h*D, w=h*D*.0031, kind=kind, u=u, A=np.where(inner[:, None], col(c[1]), col(c[0])), life=LIFE[kind]*g.uniform(.8, 1.1, n), dir=d.normalized(), seed=i, col=V(col(c[0]))))
    def show(s, t, cam, focus):
        P, F, C = [], [], []; k = 0; cam = np.array(cam)
        def ribbons(Q, B, w):      # Q (n, m, 3) points head to tail, B (n, m, 3) light, w (m,) half width
            nonlocal k
            n, m = Q.shape[:2]; T = np.gradient(Q, axis=1); v = Q-cam; S = np.cross(T, v); S /= np.linalg.norm(S, axis=2)[..., None]+1e-9; O = S*np.asarray(w)[None, :, None]
            P.append(np.stack([Q-O, Q+O], 2).reshape(-1, 3)); C.append(np.repeat(B.reshape(-1, 3), 2, 0)); b = (np.arange(n)[:, None]*m+np.arange(m-1)[None]).ravel()*2+k; F.append(np.stack([b, b+1, b+3, b+2], 1)); k += n*m*2
        def dots(Q, B, r):
            nonlocal k
            f = Q-cam; f /= np.linalg.norm(f, axis=1)[:, None]; x = np.cross(f, (0, 0, 1.)); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(x, f); n = len(Q); r = np.broadcast_to(r, n)[:, None]
            P.append(np.stack([Q-x*r, Q-y*r, Q+x*r, Q+y*r], 1).reshape(-1, 3)); C.append(np.repeat(B, 4, 0)); F.append(np.arange(n*4).reshape(-1, 4)+k); k += n*4
        flash = []
        for q in s.S:
            a = t-q["t"]; R, w, c, kind = q["R"], q["w"], q["c"], q["kind"]; g = np.random.default_rng((q["seed"], int(round(t*30))+5000))
            if -RISE < a < 0:      # the rocket climbs
                m = 12; ag = np.maximum(a-np.arange(m)*.026, -RISE); z = -((-ag)/RISE)**1.35*2.6*R; Q = c+np.stack([np.sin(ag*17+q["seed"])*.012*R, np.cos(ag*13)*.012*R, z], 1); fade = (1-np.arange(m)/m)**1.6*min(1, (-a)/.12+.25); ribbons(Q[None], (np.array([1., .62, .28])*7*fade[:, None])[None], w*.75*np.linspace(1, .15, m)); continue
            if not 0 <= a < 2.8: continue
            life = q["life"]; on = a < life
            if a < .16: b = (1-a/.16); dots(c[None], np.array([[1., .93, .8]])*22*b, w*9*(1-.4*b))
            if on.any():
                m = 9; drag = 2.1 if kind == "willow" else 3.4; g_ = .30 if kind == "willow" else .13; tr = TRAIL[kind]*min(1, a/.25+.15); ag = np.maximum(a-np.arange(m)/(m-1)*tr, 0); e = 1-np.exp(-drag*ag); fall = -g_*R*ag**2
                u, A, lf = q["u"][on], q["A"][on], life[on]; Q = c+u[:, None]*(R*e)[None, :, None]; Q[..., 2] += fall; x = np.clip(1-a/lf, 0, 1); hot = math.exp(-a/.06); B = (A*(1-hot)+np.array([1, .95, .85])*hot); lum = 5.6*x**.8*(.75+.5*g.random(len(u)))
                if kind == "crackle": lum = lum*(.35 if a > .75 else 1)
                ribbons(Q, B[:, None]*lum[:, None, None]*((1-np.arange(m)/m)**1.5)[None, :, None], w*np.linspace(1, .22, m))
                if kind in ("crackle", "willow") and a > (.55 if kind == "crackle" else 1.0):      # stars burst again: crackling sparks
                    n = (3 if kind == "crackle" else 1); H = np.repeat(Q[:, 0], n, 0); H = H+g.normal(size=H.shape)*R*.055; ok = g.random(len(H)) < (.42 if kind == "crackle" else .25); H = H[ok]
                    if len(H): dots(H, np.array([[1., .86, .58]])*g.uniform(5, 17, len(H))[:, None], w*g.uniform(.7, 1.6, len(H)))
            flash.append((math.exp(-a/.22)*R, q))
        me = s.o.data; me.clear_geometry(); s.o.hide_render = not P
        if P:
            P, F, C = np.concatenate(P), np.concatenate(F), np.concatenate(C); n, m = len(P), len(F); me.vertices.add(n); me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.loops.add(m*4); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(m); me.polygons.foreach_set("loop_start", np.arange(0, m*4, 4, dtype=np.int32))
            at = me.attributes.new("glow", 'FLOAT_COLOR', 'POINT'); at.data.foreach_set("color", np.c_[C, np.ones(n)].astype(np.float32).ravel()); me.update(calc_edges=True); me.materials.clear(); me.materials.append(s.mat)
        flash.sort(key=lambda z: -z[0]); foc = V(focus)
        for i, l in enumerate(s.L):      # the couple and the terrace light up with each burst
            if i < len(flash) and flash[i][0] > .02*flash[i][1]["R"]: b, q = flash[i]; l.location = foc+q["dir"]*13+V((0, 0, 3)); l.rotation_euler = (foc-l.location).to_track_quat('-Z', 'Y').to_euler(); l.data.color = V((1, .9, .8)).lerp(q["col"], .6); l.data.energy = 1500*b/q["R"]; l.hide_render = False
            else: l.data.energy = 0; l.hide_render = True
