"""Real skulls for the crew that came before: sculpted as distance fields to each sailor's own head width, so the same hats still fit."""
from isl.giants import *
from isl.giants import ell as eld
from lib.people import HEADS
def _skull(P, shape, seed, gape):
    H = np.array(HEADS[shape]); r = np.random.RandomState(seed); W = np.interp(.30, H[:, 0], H[:, 1]); D = np.interp(.30, H[:, 0], H[:, 2]); top = H[-1, 0]; x, y, z = P.T; M = np.stack([np.abs(x), y, z], 1); L = lambda a, b, r0, r1: cap(M, a, b, r0, r1)
    rx = np.interp(z, H[:, 0], H[:, 1]); ry = np.interp(z, H[:, 0], H[:, 2]); q = ((np.abs(x)/rx)**2.3+(np.abs(y)/ry)**2.3)**(1/2.3); d = np.maximum((q-1)*np.minimum(rx, ry)*.8, z-top); d = -smin(-d, z-.235, .05)      # brain case
    d = sm_(.045, d, eld(M, (0, -.50*D, .185), (.50*W, .50*D, .085)), L((.80*W, -.30*D, .245), (.46*W, -.90*D, .205), .030, .036)); d = smin(d, L((.80*W, -.70*D, .405), (.10*W, -1.02*D, .345), .030, .034), .03)      # muzzle, cheekbones, a frown of bone
    w = r.uniform(.94, 1.1, 2); so = np.minimum(*[eld(P@np.array(Euler((0, s*.30, 0)).to_matrix()), np.array((s*.45*W, -1.02*D, .278))@np.array(Euler((0, s*.30, 0)).to_matrix()), (.315*W*w[i], .62*D, .078*w[i])) for i, s in enumerate((-1, 1))])
    no = smin(eld(M, (.022, -1.20*D, .188), (.026, .46*D, .030)), eld(M, (.006, -1.20*D, .222), (.020, .42*D, .034)), .012); te = eld(M, (1.08*W, -.42*D, .33), (.22*W, .42*D, .085)); ck = eld(M, (.72*W, -.72*D, .150), (.24*W, .40*D, .060)); d = cut(d, so, .016); d = cut(d, no, .008); d = cut(d, te, .04); d = cut(d, ck, .03)
    hx_, hz = r.uniform(-.5, .5)*W, r.uniform(.40, .43); br = eld(P, (hx_, -1.0*D, hz), (.05, .10, .035))+.012*n3(P, 40, seed); pass
    sk = r.uniform(-.16, .16)*W; J = P-np.stack([sk*np.clip((.2-z)/.3, 0, 1), 0*x, 0*x], 1); Jm = np.stack([np.abs(J[:, 0]), J[:, 1], J[:, 2]], 1); c = lambda a, b, r0, r1: cap(Jm, a, b, r0, r1); g = -.02-gape; jw = sm_(.03, c((.80*W, -.10*D, .225), (.66*W, -.34*D, g+.05), .028, .034), c((.66*W, -.34*D, g+.05), (.36*W, -.92*D, g), .034, .034), c((.36*W, -.92*D, g), (0, -1.02*D, g-.012), .034, .042)); d = np.minimum(d, jw)
    for up in (1, 0):      # teeth: long roots, gaps, no two alike
        n = 9 if up else 8
        for i in range(n):
            if r.rand() < .20: continue
            u = (i-(n-1)/2)/((n-1)/2); a = u*1.02; tx = .44*W*math.sin(a) if up else .42*W*math.sin(a)+sk*.8; ty = -.50*D-.49*D*math.cos(a*.92) if up else -.44*D-.56*D*math.cos(a); l = r.uniform(.6, 1.25); lean = r.normal(0, .007); z0, z1 = (.135, .135-.050*l) if up else (g+.018, g+.018+.056*l)
            d = smin(d, cap(P, (tx, ty, z0), (tx+lean, ty-.006, z1), .0185, .0105), .006)
    d = d+.0022*fb(P, 26, 3, seed)+.004*np.clip(1-np.abs(n3(P, 9, seed+4))/.035, 0, 1)*(z > .2)
    return d, np.minimum(np.minimum(so, no-.002), 9)
def bonemat():
    m, t = newmat('oldbone'); p = t.node('ShaderNodeTexCoord').outputs['Object']; g = t.node('ShaderNodeNewGeometry'); a = t.node('ShaderNodeAttribute', attribute_name='deep'); c = t.ramp(t.math('ADD', t.math('MULTIPLY', t.noise(p, 7, 6, .65, .5), .7), t.math('MULTIPLY', t.noise(t.mapping(p, (22, 22, 4)), 1, 4), .3)), [(.30, hx('#4a3b28')), (.46, hx('#8f7a55')), (.60, hx('#bfae85')), (.76, hx('#d9cda9'))]); c = t.mix(1., c, t.mix(t.step(g.outputs['Pointiness'], .40, .53), hx('#5a4632'), hx('#ffffff')), 'MULTIPLY'); c = t.mix(a.outputs['Fac'], c, hx('#050303')); b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .62; u = t.node('ShaderNodeBump'); u.inputs['Strength'].default_value = .45; u.inputs['Distance'].default_value = .006; t.set(u.inputs['Height'], t.noise(p, 60, 4, .6)); t.l.new(u.outputs[0], b.inputs['Normal']); o = t.node('ShaderNodeOutputMaterial'); t.l.new(b.outputs[0], o.inputs[0]); return m
_v = hashlib = __import__('hashlib').md5(open(os.path.abspath(__file__)).read().encode()).hexdigest()[:8]
def skull(shape, seed, gape, parent):
    os.makedirs(CACHE, exist_ok=True); p = f'{CACHE}/skull_{shape}_{seed}_{gape:.3f}_{_v}.npz'
    if os.path.exists(p): z = np.load(p); V, F, A = z['V'], z['F'], z['A']
    else:
        V, F = nets(lambda q: _skull(q, shape, seed, gape)[0], (-.36, -.34, -.24), (.36, .30, .66), .0062); so = _skull(V.astype(np.float32), shape, seed, gape)[1]; D = np.interp(.3, *np.array(HEADS[shape])[:, [0, 2]].T); A = np.clip((.012-so)/.012, 0, 1)*np.clip((V[:, 1]+D*.98)/(.10*D), 0, 1); np.savez(p, V=V, F=F, A=A)
    m = MATS.get('oldbone') or bonemat(); MATS['oldbone'] = m; o = mesh('skull', V, F, m, smooth=True, parent=parent); o.data.attributes.new('deep', 'FLOAT', 'POINT').data.foreach_set('value', A.astype(np.float32)); return o
