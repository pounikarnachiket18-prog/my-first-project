"""Underwater optics: refracted-photon caustics, absorbing/glowing water body, and light-shaft compositing."""
import numpy as np, os, math
TILE = 4.2            # metres covered by one caustic tile
SURF = 11.5           # water surface height above the bed
SUN = np.array([.34, .50, -1.]); SUN /= np.linalg.norm(SUN)     # refracted sunlight direction

def caustic(t=0., n=1024, depth=.30, seed=4, period=8.):
    """Tileable, loopable caustic map: photons refracted by a sum of travelling waves, binned on the bed."""
    r = np.random.default_rng(seed); k = []
    for _ in range(26):
        m = r.uniform(1.2, 9); a = r.normal(.6, .9); kx, ky = round(m*math.cos(a)), round(m*math.sin(a))
        if kx or ky: k.append((kx, ky))
    s = 2; g = (np.arange(n*s)+.5)/(n*s); X, Y = np.meshgrid(g, g); dx, dy = np.zeros_like(X), np.zeros_like(X)
    for kx, ky in k:
        q = math.hypot(kx, ky); ph = 2*np.pi*(kx*X + ky*Y + round(math.sqrt(q)*period*.35)*t/period + r.random())
        a = .052*q**-1.15; S = np.sin(ph)*a; dx += S*kx/q; dy += S*ky/q
    px = np.floor(((X + dx*depth/.3*.9) % 1)*n).astype(int) % n; py = np.floor(((Y + dy*depth/.3*.9) % 1)*n).astype(int) % n
    H = np.bincount((py*n+px).ravel(), minlength=n*n).reshape(n, n)/(s*s)
    f = np.fft.fft2(H); fx = np.fft.fftfreq(n)[:, None]**2 + np.fft.fftfreq(n)[None]**2
    return np.real(np.fft.ifft2(f*np.exp(-fx*2*(np.pi*1.3)**2))).astype(np.float32)

def blur(img, sig):
    n = len(img); fx = np.fft.fftfreq(n)[:, None]**2 + np.fft.fftfreq(n)[None]**2
    return np.real(np.fft.ifft2(np.fft.fft2(img)*np.exp(-fx*2*(np.pi*sig)**2))).astype(np.float32)

def save_caustic(path, t=0.):
    import cv2
    c = caustic(t); cv2.imwrite(path, np.repeat((np.clip(c/6, 0, 1)*65535).astype(np.uint16)[..., None], 3, 2)); return c

# ------------------------------------------------------------------ Blender side
def water_body(caustic_png, clarity=1., sun=15., glow=1., sun_tint=(1., .80, .62)):
    """Homogeneous absorbing + in-scattering water (analytic, noise-free) under a caustic-casting surface sheet."""
    import bpy; from core import MB, new_mat, NT; from mathutils import Vector
    sc = bpy.context.scene
    m, t, out = new_mat("WaterBody"); a = np.array([.135, .044, .056])/clarity; col = np.array([.0085, .066, .068])*glow
    ab = t.n('ShaderNodeVolumeAbsorption', {'Color': tuple(1-a/a.max()), 'Density': float(a.max())})
    em = t.n('ShaderNodeEmission', {'Color': tuple(col*a/(col*a).max()), 'Strength': float((col*a).max())})
    t.set(out.inputs[1], t.n('ShaderNodeAddShader', {0: ab, 1: em}))
    b = MB(); b.box((0, 0, SURF/2-3), (160, 160, SURF+6), m); o = b.obj("WaterBody"); o.visible_shadow = True
    m, t, out = new_mat("WaterSurface"); uv = t.n('ShaderNodeNewGeometry').outputs['Position']
    mp = t.n('ShaderNodeMapping', {'Vector': uv, 'Scale': (1/TILE,)*3}); im = t.img(caustic_png, mp, True).outputs[0]
    k = t.math('MULTIPLY', im, 6.); lp = t.n('ShaderNodeLightPath')
    # visible underside: wind-stretched ripples; brightness follows wave slope, not a caustic net
    mp2 = t.n('ShaderNodeMapping', {'Vector': uv, 'Scale': (.16, .42, 1), 'Rotation': (0, 0, .35)}); wa = t.noise(mp2, 1., 7, .62, 1.1)
    mp3 = t.n('ShaderNodeMapping', {'Vector': uv, 'Scale': (.75, 1.5, 1), 'Rotation': (0, 0, -.2)}); wb = t.noise(mp3, 1., 5, .6, .8)
    ww = t.math('ADD', t.math('MULTIPLY', wa, .68), t.math('MULTIPLY', wb, .32)); pat = t.math('ADD', t.ramp(ww, .40, .68, .05, .85), t.math('MULTIPLY', t.math('POWER', t.ramp(ww, .50, .70), 3.), 2.6))
    inc = t.n('ShaderNodeSeparateXYZ', {0: t.n('ShaderNodeNewGeometry').outputs['Incoming']}).outputs[2]
    win = t.ramp(t.math('ABSOLUTE', inc), .30, .80, .22, 2.6)                          # Snell's window brightening
    e = t.n('ShaderNodeEmission', {0: (.50, .88, .82), 1: t.math('MULTIPLY', t.math('ADD', pat, .16), win)})
    kk = t.math('ADD', t.math('MULTIPLY', k, .74), .26); tr = t.n('ShaderNodeBsdfTransparent', {0: t.n('ShaderNodeCombineColor', {0: kk, 1: kk, 2: kk})})
    t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: lp.outputs['Is Camera Ray'], 1: tr, 2: e}))
    b = MB(); b.add([(-79, -79, SURF-.02), (79, -79, SURF-.02), (79, 79, SURF-.02), (-79, 79, SURF-.02)], [(0, 1, 2, 3)], m); b.obj("WaterSurface")
    l = bpy.data.lights.new("Sun", 'SUN'); l.energy = sun; l.color = sun_tint; l.angle = math.radians(.6); lo = bpy.data.objects.new("Sun", l)
    lo.rotation_euler = Vector(SUN).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(lo)
    w = bpy.data.worlds.new("w"); sc.world = w
    if not w.node_tree: w.use_nodes = True
    q = NT(w.node_tree); bg = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0]
    z = q.n('ShaderNodeSeparateXYZ', {0: q.n('ShaderNodeNewGeometry').outputs['Position']}).outputs[2]
    q.set(bg.inputs[0], q.mix(q.ramp(z, -.2, .9), (.012, .05, .05), (.30, .62, .58))); q.set(bg.inputs[1], 1.5*glow)

# ------------------------------------------------------------------ compositing
def read_exr(path):
    import OpenEXR
    out = {}
    with OpenEXR.File(path, separate_channels=True) as f:
        for p in f.parts:
            for n, c in p.channels.items(): out[n] = np.asarray(c.pixels, np.float32)
    g = lambda e: next(v for k, v in out.items() if k.endswith(e))
    return np.stack([g('Combined.R'), g('Combined.G'), g('Combined.B')], -1), next(v for k, v in out.items() if 'Depth' in k)

def shafts(rgb, z, cam, caus, clarity=1., gain=1., steps=40, far=34., seed=0, particles=1.):
    """Single-scatter march through the caustic field: sun shafts that agree with the caustics on the bed."""
    import cv2
    H, W = z.shape; h, w = H//2, W//2; zz = cv2.resize(np.minimum(z, 1e3), (w, h), interpolation=cv2.INTER_NEAREST)
    R, C, ty = np.array(cam['R']), np.array(cam['loc']), cam['tan']
    y, x = np.mgrid[0:h, 0:w]; dx = ((x+.5)/w*2-1)*ty*W/H; dy = (1-(y+.5)/h*2)*ty
    D = dx[..., None]*R[:, 0] + dy[..., None]*R[:, 1] - R[:, 2]; ln = np.linalg.norm(D, axis=-1)
    T = np.minimum(zz, far); a = np.array([.135, .044, .056])/clarity
    up = D[..., 2]; T = np.where(up > 1e-4, np.minimum(T, (SURF-C[2])/np.maximum(up, 1e-4)), T)
    dl = D/ln[..., None]; mu = -(dl @ SUN); g = .55; ph = (1-g*g)/(1+g*g-2*g*mu)**1.5*.35 + .25
    soft = [blur(caus, s) for s in (5, 11)]; n = len(caus); acc = np.zeros((h, w, 3), np.float32)
    rng = np.random.default_rng(seed); jit = rng.random((h, w)); jit = cv2.GaussianBlur(jit, (0, 0), .6)
    ext = a[None, None]
    for i in range(steps):
        f = (i + jit)/steps; d = T*f**1.5; dd = T*1.5*np.sqrt(np.maximum(f, 1e-3))/steps*ln
        P = C + D*d[..., None]; hgt = SURF - P[..., 2]; q = P[..., :2] - SUN[:2]/SUN[2]*(-hgt)[..., None]*-1
        u = (q[..., 0]/TILE*.28 % 1)*n; v = ((1 - q[..., 1]/TILE*.28) % 1)*n
        s0 = cv2.remap(soft[0], u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        s1 = cv2.remap(soft[1], u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        k = np.clip(hgt/SURF, 0, 1); s = s0*(1-k)+s1*k; s = np.maximum(s-.55, 0)**1.5
        L = np.exp(-hgt[..., None]*ext*.75)*np.exp(-(d*ln)[..., None]*ext)
        amb = np.clip(P[..., 2]/SURF, 0, 1)**1.9*.24
        acc += (L*(s*ph*1.9 + amb)[..., None]*dd[..., None]*np.array([.62, 1., .95])*.034*gain).astype(np.float32)
    acc = cv2.GaussianBlur(cv2.bilateralFilter(acc, 7, .05, 5), (0, 0), 1.2); out = rgb + cv2.resize(acc, (W, H), interpolation=cv2.INTER_LINEAR)
    # suspended matter: a few soft, depth-tested motes placed in world space
    N = int(520*particles); r = rng.random((N, 4)); d = 1.2 + 11*r[:, 0]**.8; sx, sy = r[:, 1]*W, r[:, 2]*H
    lum = np.zeros((H, W), np.float32)
    for i in range(N):
        X, Y = int(sx[i]), int(sy[i])
        if z[min(Y, H-1), min(X, W-1)] < d[i]: continue
        rad = np.clip(.0030*H/d[i]*(.35+.8*r[i, 3]**3), .55, 5)*H/1920*1.6; e = int(rad*3)+2
        y0, y1, x0, x1 = max(Y-e, 0), min(Y+e+1, H), max(X-e, 0), min(X+e+1, W)
        yy, xx = np.mgrid[y0:y1, x0:x1]; lum[y0:y1, x0:x1] += .16*math.exp(-.09*d[i])*(.4+.6*r[i, 3])*np.exp(-((yy-Y)**2+(xx-X)**2)/(2*rad*rad))/max(rad, 1)**.6
    return out + lum[..., None]*np.array([.75, 1., .92])

def grade(x, exposure=1., contrast=1.24, sat=.90, vignette=.22, grain=.010, warm=0., seed=0):
    import cv2
    x = np.maximum(x*exposure, 0).astype(np.float32); H, W = x.shape[:2]
    b = cv2.GaussianBlur(np.maximum(x-.75, 0), (0, 0), H/110) + .5*cv2.GaussianBlur(np.maximum(x-.75, 0), (0, 0), H/32); x = x + .16*b
    a = x*.82; y = np.clip((a*(2.51*a+.03))/(a*(2.43*a+.59)+.14), 0, 1)              # filmic curve
    l = (y*[.2126, .7152, .0722]).sum(-1, keepdims=True); y = l + (y-l)*sat
    y = np.clip(y, 0, 1)**(1/2.2); y = np.clip((y-.45)*contrast+.45 + np.array([.012, 0, -.012])*warm, 0, 1)
    v, u = np.mgrid[-1:1:H*1j, -1:1:W*1j]; y *= 1 - vignette*np.clip((u*u*.6+v*v*.7), 0, 1.3)[..., None]**1.5
    y += np.random.default_rng(seed).normal(0, grain, (H, W, 1)); return (np.clip(y, 0, 1)*255+.5).astype(np.uint8)

def cam_info(o):
    M = o.matrix_world; c = o.data
    return dict(R=[[M[i][j] for j in range(3)] for i in range(3)], loc=[M[i][3] for i in range(3)], tan=c.sensor_height/2/c.lens)
