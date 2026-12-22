"""Particle effects composited in depth: spray, bubbles, silt, motes. All are functions of time, so any frame renders alone."""
import numpy as np, cv2, math

def project(P, cam, W, H):
    R, C = np.array(cam['R']), np.array(cam['loc']); q = (P-C) @ R; d = -q[:, 2]; k = H/2/cam['tan']; dd = np.maximum(d, 1e-3)
    return W/2+q[:, 0]/dd*k, H/2-q[:, 1]/dd*k, d, k

def splat(img, z, cam, P, rad, col, alpha, fog=None, soft=1.):
    """Order-independent soft particles, depth-tested against the render. fog=(absorption rgb, water colour)."""
    H, W = z.shape; x, y, d, k = project(P, cam, W, H); r = rad*k/np.maximum(d, .05); ok = (d > .15) & (x > -r*2) & (x < W+r*2) & (y > -r*2) & (y < H+r*2) & (r < H)
    if not ok.any(): return img
    x, y, d, r = x[ok], y[ok], d[ok], r[ok]; al = np.broadcast_to(alpha, ok.shape)[ok].copy(); c = np.broadcast_to(col, (len(ok), 3))[ok].astype(np.float32); rad = np.broadcast_to(rad, ok.shape)[ok]
    zs = z[np.clip(y, 0, H-1).astype(int), np.clip(x, 0, W-1).astype(int)]; al *= np.clip((zs-d)/(rad*soft+1e-3)+.15, 0, 1)
    if fog is not None: T = np.exp(-np.asarray(fog[0])*d[:, None]); c = c*T+np.asarray(fog[1])*(1-T)
    small = r < .7; al[small] *= (r[small]/.7)**2; r = np.maximum(r, .7); A = np.zeros((H, W), np.float32); C = np.zeros((H, W, 3), np.float32)
    lv = np.clip(np.round(np.log2(r/.7)), 0, 9).astype(int)
    for l in np.unique(lv):
        m = lv == l; s = 2**max(0, l-1); h, w = H//s+9, W//s+9; X, Y = x[m]/s+4, y[m]/s+4; ix, iy = np.floor(X-.5).astype(int), np.floor(Y-.5).astype(int); fx, fy = X-.5-ix, Y-.5-iy; sg = .7*2**l/s*.55
        buf = np.zeros((h, w, 4), np.float32); a = al[m]*(2*math.pi*(sg**2+.12)); src = np.c_[c[m]*a[:, None], a]
        for dx in (0, 1):
            for dy in (0, 1):
                u, v = ix+dx, iy+dy; g = (u >= 0) & (u < w) & (v >= 0) & (v < h); np.add.at(buf, (v[g], u[g]), src[g]*((fx if dx else 1-fx)*(fy if dy else 1-fy))[g, None])
        buf = cv2.GaussianBlur(buf, (0, 0), max(sg, .3)); buf = cv2.warpAffine(buf, np.float32([[s, 0, (.5-4)*s-.5+0*s], [0, s, (.5-4)*s-.5]]), (W, H), flags=cv2.INTER_LINEAR) if s > 1 else buf[4:4+H, 4:4+W]; C += buf[..., :3]; A += buf[..., 3]
    a = 1-np.exp(-A); return img*(1-a[..., None])+C/np.maximum(A, 1e-6)[..., None]*a[..., None]

def rings(img, z, cam, P, rad, bright=1., fog=None):
    """Resolved bubbles: refractive rim and a glint."""
    H, W = z.shape; x, y, d, k = project(P, cam, W, H); r = rad*k/np.maximum(d, .05)
    for i in np.where((d > .2) & (r > 1.6) & (r < H*.05) & (x > -20) & (x < W+20) & (y > -20) & (y < H+20))[0]:
        e = int(r[i]*1.3)+2; X, Y = int(x[i]), int(y[i]); x0, x1, y0, y1 = max(X-e, 0), min(X+e+1, W), max(Y-e, 0), min(Y+e+1, H)
        if x0 >= x1 or y0 >= y1 or z[min(max(Y, 0), H-1), min(max(X, 0), W-1)] < d[i]: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; q = np.hypot(xx-x[i], (yy-y[i])*1.12)/r[i]; rim = np.exp(-((q-.88)/.13)**2)*(.45+.55*np.clip(-(yy-y[i])/r[i], -.3, 1)); gl = np.exp(-(((xx-x[i])/r[i]+.35)**2+((yy-y[i])/r[i]+.4)**2)/.03); t = math.exp(-.05*d[i])*bright
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1]*(1-.10*(q < .95)[..., None])+((rim*.34+gl*.6)*t)[..., None]*np.array([.75, 1., .97])
    return img

def spray(t, c, n=26000, seed=0, up=11., spread=5., jet=(0, 0), life=2.6, dur=.45, base=(3.2, 2.0)):
    """Water thrown up by an impact at t=0: crown sheet, central column, falling droplets → (points, radius, alpha)."""
    r = np.random.default_rng(seed); b = r.random(n)**1.5*dur; J = 46; ja = r.random(J)*2*np.pi; ji = r.integers(0, J, n); a = np.where(r.random(n) < .72, ja[ji]+r.normal(0, .07, n), r.random(n)*2*np.pi); kind = r.random(n); s = np.where(kind < .62, r.uniform(.45, 1, n), r.uniform(.0, .55, n))
    v = np.stack([np.cos(a)*s*spread+jet[0], np.sin(a)*s*spread+jet[1], up*np.where(kind < .62, r.uniform(.25, .85, n), r.uniform(.3, 1.15, n))*(1-.35*b/dur)], 1)*r.uniform(.6, 1.05, (n, 1)); ta = t-b; g = ta > 0
    clump = np.sin(a*7+seed)*.18+np.sin(a*13+2*seed)*.12+r.uniform(.55, 1.15, J)[ji]; v *= clump[:, None]
    p0 = np.stack([c[0]+np.cos(a)*base[0]*.5*s, c[1]+np.sin(a)*base[1]*.5*s, np.full(n, c[2])], 1); dr = 1.1; e = (1-np.exp(-dr*np.maximum(ta, 0)))/dr; P = p0+v*e[:, None]; P[:, 2] -= 9.8*(np.maximum(ta, 0)-e)/dr
    P += .10*np.sin(P[:, [1, 2, 0]]*2.3+seed)*np.minimum(np.maximum(ta, 0), 1)[:, None]; big = r.random(n) < .035; rad = np.where(big, r.uniform(.12, .42, n)*(1+1.6*np.maximum(ta, 0)), .005+.016*r.random(n)**2); al = np.where(big, .010, .42)*np.where(kind < .62, 1, .6)*r.uniform(.25, 1, J)[ji]*np.clip((life-ta)/.9, 0, 1); g &= (P[:, 2] > c[2]-.4) & (ta < life); return P[g], rad[g], al[g]

def silt(t, c, L, ang, n=2600, seed=0, life=5.5, h=1.3, W=1.6):
    """Bed sediment pushed out from under a settling hull, billowing and slowly clearing."""
    if t <= 0: return np.zeros((0, 3)), np.zeros(0), np.zeros(0)
    r = np.random.default_rng(seed); b = r.random(n)*.5; ta = np.maximum(t-b, 0); u = r.uniform(-1, 1, n)*L; sd = np.sign(r.random(n)-.5); v = (.25+1.35*np.abs(r.normal(0, 1, n)))*(1+.5*np.sin(u*1.9+seed)+.3*np.sin(u*4.3))*sd; e = (1-np.exp(-1.6*ta))/1.6; lx, ly = u+np.sign(u)*(np.abs(u) > L*.85)*e*1.6, sd*W*.7+v*e
    z = r.random(n)**1.6*h*(1-np.exp(-1.3*ta))*np.exp(-np.abs(v)*.12)+.10+.10*np.sin(u*3+ta*1.4+seed); C, S = math.cos(ang), math.sin(ang); w = .22*np.sin(lx*1.7+ta)+.16*np.sin(ly*2.9-ta*.7)
    lx = lx+e*1.3*r.normal(0, 1, n); ly = ly+e*.8*r.normal(0, 1, n)
    P = np.stack([c[0]+(lx+w)*C-(ly+w)*S, c[1]+(lx+w)*S+(ly+w)*C, c[2]+z], 1); rad = r.uniform(.16, .50, n)*(1+.55*ta); al = .075*np.clip(1.25-np.abs(v)/4.5, .1, 1)*np.clip(ta/.15, 0, 1)*np.clip(1-ta/life, 0, 1)**1.3; return P, rad, al

def bubbles(t, src, n=500, seed=0, t0=0., t1=3., spread=.8, rise=1.6):
    """Air escaping from a moving source: src(time) → position. Each bubble keeps its own birth, size and wobble."""
    r = np.random.default_rng(seed); b = t0+r.random(n)**1.3*(t1-t0); ta = t-b; g = (ta > 0) & (ta < 7); b, ta = b[g], ta[g]; m = len(b)
    if not m: return np.zeros((0, 3)), np.zeros(0)
    k = r.random((n, 5))[g]; p = np.array([src(q) for q in np.linspace(t0, t1, 24)]); i = (b-t0)/(t1-t0+1e-9)*23; P = np.stack([np.interp(i, np.arange(24), p[:, j]) for j in range(3)], 1)+(k[:, :3]-.5)*spread*2
    rad = .010+.050*k[:, 3]**3; P[:, 2] += ta*rise*(.7+.6*k[:, 4]); P[:, 0] += .10*np.sin(ta*5+k[:, 0]*6); P[:, 1] += .10*np.cos(ta*4.3+k[:, 1]*6); return P, rad

def motes(t, cam, n=1500, box=13., seed=3):
    """Marine snow fixed in the world, drifting with the current and wrapped around the camera."""
    r = np.random.default_rng(seed); C = np.array(cam['loc']); p = r.random((n, 3))*box+np.array([.07, .04, -.035])*t+.05*np.sin(t*.7+r.random((n, 3))*6); return (p-C) % box-box/2+C, r.uniform(.0025, .0075, n)
