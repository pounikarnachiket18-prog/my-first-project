"""Underwater compositor. Takes a clear-water plate (RGB + depth) and adds the sea: per-channel absorption, in-scatter,
marched headlight beams, sun shafts, marine snow lit by those same beams, then bloom, grade and grain. Output 1080x1920."""
import numpy as np, cv2, math, json, os
OUT = (1080, 1920)
Z = dict(  # c: attenuation 1/m (r,g,b); up/mid/down: ambient in-scatter seen looking up, level, down; snow: particle density
 surface=dict(c=(.115, .040, .030), up=(.20, .62, .78), mid=(.020, .215, .400), dn=(.002, .040, .115), snow=.55, beam=.35, shaft=1.),
 sun    =dict(c=(.120, .044, .032), up=(.105, .47, .70), mid=(.010, .150, .330), dn=(.001, .026, .090), snow=.6, beam=.4, shaft=1.),
 twi1   =dict(c=(.130, .055, .040), up=(.012, .110, .260), mid=(.003, .042, .130), dn=(.0005, .008, .034), snow=.9, beam=.8, shaft=.22),
 twi2   =dict(c=(.140, .065, .050), up=(.003, .028, .085), mid=(.0010, .011, .042), dn=(.0002, .002, .010), snow=1.1, beam=.9, shaft=0),
 mid    =dict(c=(.150, .075, .060), up=(.0006, .0028, .0070), mid=(.0004, .0018, .0045), dn=(.0002, .0008, .002), snow=1.2, beam=1., shaft=0),
 abyss  =dict(c=(.095, .052, .045), up=(.0006, .0026, .0056), mid=(.0006, .0030, .0062), dn=(.0003, .0012, .0026), snow=1.7, beam=.9, shaft=0),
 hadal  =dict(c=(.060, .036, .032), up=(.0008, .0036, .0072), mid=(.0006, .0030, .0062), dn=(.0002, .0010, .0024), snow=1.3, beam=.9, shaft=0),
 duel   =dict(c=(.062, .029, .022), up=(.030, .220, .400), mid=(.005, .064, .150), dn=(.0007, .012, .040), snow=1., beam=.6, shaft=.8),
 krak   =dict(c=(.055, .030, .024), up=(.0045, .046, .100), mid=(.0016, .015, .036), dn=(.0003, .003, .009), snow=1.2, beam=.9, shaft=.12),
 gate   =dict(c=(.023, .0100, .0078), up=(.075, .40, .56), mid=(.0030, .050, .108), dn=(.0003, .006, .020), snow=.8, beam=.8, shaft=.9),
 air    =dict(c=(0, 0, 0), up=(0, 0, 0), mid=(0, 0, 0), dn=(0, 0, 0), snow=0, beam=0, shaft=0))
def zone(z):
    if isinstance(z, str): return Z[z]
    a, b, k = z; A, B = Z[a], Z[b]; return {q: (np.array(A[q])*(1-k)+np.array(B[q])*k) for q in A}
def read_exr(p):
    import OpenEXR; o = {}
    with OpenEXR.File(p, separate_channels=True) as f:
        for q in f.parts:
            for n, c in q.channels.items(): o[n] = np.asarray(c.pixels, np.float32)
    g = lambda e: next(v for k, v in o.items() if k.endswith(e)); a, z = np.stack([g('Combined.R'), g('Combined.G'), g('Combined.B')], -1), next(v for k, v in o.items() if 'Depth' in k)
    q = p.replace('/plates/', '/livery/')
    if q != p and os.path.exists(q):        # capsule livery: a re-rendered patch, feathered into the finished plate
        b = json.load(open(q[:-4]+'.json'))['box']; H, W = z.shape; x0, y0, x1, y1 = [int(math.ceil(b[0]*W))+1, int(math.ceil((1-b[3])*H))+1, int(b[2]*W)-1, int((1-b[1])*H)-1]; B, zb = read_exr(q); k = np.zeros((H+2, W+2), np.uint8)
        k[(0 if y0 <= 3 else y0+1):(H+2 if y1 >= H-3 else y1+1), (0 if x0 <= 3 else x0+1):(W+2 if x1 >= W-3 else x1+1)] = 1; d = cv2.distanceTransform(cv2.copyMakeBorder(k, 20, 20, 20, 20, cv2.BORDER_REPLICATE), cv2.DIST_L2, 5)[21:-21, 21:-21]; w = np.clip(d/8., 0, 1).astype(np.float32); a = a*(1-w[..., None])+B*w[..., None]; z = np.where(w > .5, zb, z)
    return a, z
_c = {}
def shaft_tex(n=512, seed=4):
    if 'tex' not in _c:
        r = np.random.default_rng(seed); f = np.fft.fftfreq(n)*n; k = np.hypot(f[:, None], f[None]); a = np.exp(-((k-11)/7)**2)*(k > 0); q = [np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n)))*a)) for _ in range(4)]; _c['tex'] = [np.float32(x/x.std()) for x in q]
    return _c['tex']
def rays(cam, w, h):
    R, ty = np.array(cam['R']), cam['tan']; y, x = np.mgrid[0:h, 0:w]; dx = ((x+.5)/w*2-1)*ty*w/h; dy = (1-(y+.5)/h*2)*ty; return dx[..., None]*R[:, 0]+dy[..., None]*R[:, 1]-R[:, 2]      # planar-depth rays
def beam_at(P, beams, c):
    """Headlight irradiance at world points P (...,3), coloured by the water it crossed."""
    I = np.zeros(P.shape[:-1]+(3,), np.float32)
    for b in beams:
        v = P-np.array(b['o']); r2 = (v*v).sum(-1); r = np.sqrt(r2)+1e-6; ct = (v@np.array(b['d']))/r; o, i = math.cos(math.radians(b['a'])), math.cos(math.radians(b['a']*.45)); s = np.clip((ct-o)/(i-o), 0, 1); s = s*s*(3-2*s); g = b['e']*s/(r2+.35); I += (g[..., None]*np.exp(-r[..., None]*np.asarray(c)*.8)*np.array(b.get('col', (.86, .95, 1.)))).astype(np.float32)
    return I
def snow_field(t, cam, n, box, seed, fall=.05, drift=(.05, .03)):
    r = np.random.default_rng(seed); C = np.array(cam['loc']); p = r.random((n, 3)); w = r.random((n, 3))*6.28; q = p*box+np.array([drift[0], drift[1], -fall])*t*(.6+.8*p[:, ::-1])+box*.006*np.sin(t*.8+w); return (q-C) % box-box/2+C, r.random(n), r
def clean_depth(z):
    """Lens blur leaves a dithered depth edge. Returns (zt, zs): depth of the nearest thing for dimming its colour, and a tidy depth for haze and beams."""
    z = np.minimum(z, 1e4).astype(np.float32); ok = (z < 400).astype(np.float32); zs = cv2.medianBlur(cv2.medianBlur(z, 5), 5); iv = ok/np.maximum(z, 1e-3); zt = z.copy(); hole = ok < .5
    for sg in (2., 7., 24.):
        d = cv2.GaussianBlur(ok, (0, 0), sg); n = cv2.GaussianBlur(iv, (0, 0), sg); q = hole & (d > .004); zt[q] = (d/np.maximum(n, 1e-6))[q]; hole &= ~q
    iv = 1/np.maximum(zt, 1e-3); md = cv2.medianBlur(zt, 5); no = cv2.GaussianBlur((np.abs(zt-md) > .12*md).astype(np.float32), (0, 0), 3.); k = np.clip((no-.05)/.10, 0, 1); iv = iv*(1-k)+cv2.GaussianBlur(iv, (0, 0), 4.)*k; return 1/np.maximum(iv, 1e-6), zs
def comp(rgb, z, cam, meta, seed=0):
    zn = zone(meta['zone']); c = np.array(zn['c'], np.float32)*meta.get('fog', 1.); t = meta['t']; W, H = OUT; beams = meta.get('beams', []); C = np.array(cam['loc']); g = dict(meta.get('grade', {})); tcap = g.pop('tcap', 1e9)
    rgb = np.maximum(cv2.resize(rgb, OUT, interpolation=cv2.INTER_CUBIC), 0); zt, z0 = clean_depth(z); zt = cv2.resize(zt, OUT, interpolation=cv2.INTER_LINEAR); z = cv2.resize(z0, OUT, interpolation=cv2.INTER_LINEAR); D = rays(cam, W//4, H//4).astype(np.float32); ln = np.linalg.norm(D, axis=-1); up = D[..., 2]/ln
    if c.any():
        Lf = cv2.resize(ln, OUT); zi = np.maximum(z-meta.get('near', 0.), 0); T = np.exp(-(zi*Lf)[..., None]*c); u = np.clip(up, -1, 1)[..., None]; am = np.where(u > 0, np.array(zn['mid'])*(1-np.maximum(u, 0)**.8)+np.array(zn["up"])*np.maximum(u, 0)**.8, np.array(zn['mid'])*(1-np.maximum(-u, 0)**.7)+np.array(zn['dn'])*np.maximum(-u, 0)**.7)*meta.get('amb', 1.)
        Tc = np.exp(-(np.maximum(np.minimum(zt, tcap)-meta.get('near', 0.), 0)*Lf)[..., None]*c); x = rgb*Tc+cv2.resize(am.astype(np.float32), OUT)*cv2.GaussianBlur((1-T**.9).astype(np.float32), (0, 0), 1.6)
    else: x = rgb
    zq = cv2.resize(z0, (W//4, H//4), interpolation=cv2.INTER_AREA); acc = np.zeros(D.shape, np.float32); jit = np.random.default_rng(seed).random(zq.shape).astype(np.float32)
    bs = float(zn['beam'])*meta.get('beam', 1.)
    if beams and bs > 0:                                        # headlight single scattering
        far = meta.get('beamfar', 26.); N = 26; Tm = np.minimum(zq, far)
        for i in range(N):
            f0 = ((i+jit)/N); d = Tm*f0**1.6+.02; dd = Tm*1.6*np.maximum(f0, 1e-3)**.6/N*ln; Pp = C+D*d[..., None]; acc += beam_at(Pp, beams, c)*np.exp(-(d*ln)[..., None]*c)*dd[..., None]
        acc *= .016*bs
    sh = float(zn['shaft'])*meta.get('shaft', 1.)
    if sh > .01:                                                # sun shafts through a moving surface
        S = np.array(meta.get('sun', (.25, .35, -1.))); S = S/np.linalg.norm(S); surf = meta.get('surf', 12.); tex = shaft_tex(); n = 512; N = 30; Tm = np.minimum(zq, meta.get('shaftfar', 45.)); Tm = np.where(up > 1e-3, np.minimum(Tm, np.maximum(surf-C[2], 0)/np.maximum(D[..., 2], 1e-4)), Tm); mu = (D@S)/ln*-1; ph = .30+1.1*np.clip(mu, 0, 1)**5+.25*np.clip(-mu, 0, 1)**2; tile = meta.get('shafttile', 26.)
        for i in range(N):
            d = Tm*(i+jit)/N; Pp = C+D*d[..., None]; hh = surf-Pp[..., 2]; qx = Pp[..., 0]+hh*S[0]/-S[2]*-1; qy = Pp[..., 1]+hh*S[1]/-S[2]*-1; f = lambda k, sx, sy, sc: cv2.remap(tex[k], ((qx*sc/tile+sx*t) % 1*n).astype(np.float32), ((qy*sc/tile+sy*t) % 1*n).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            s = np.clip(f(0, .010, .004, 1.)+f(1, -.007, .009, 1.6)-1.2, 0, 3.)**1.25; e = np.exp(-(np.maximum(hh, 0)*.55+d*ln)[..., None]*c*.8); acc += (s*ph*Tm/N*ln)[..., None]*e*np.array((.55, .95, 1.))*.030*sh
    if bs > 0 or sh > .01: x = x+cv2.resize(cv2.GaussianBlur(acc, (0, 0), 2.2), OUT, interpolation=cv2.INTER_CUBIC)
    if meta.get('silt'):                                        # disturbed sediment, lit by the lamps
        R = np.array(cam['R']); w4, h4 = W//4, H//4; tex = shaft_tex()[2]; al = np.zeros((h4, w4), np.float32); col = np.zeros((h4, w4, 3), np.float32); PB = sorted(meta['silt'], key=lambda q: -np.dot(np.array(q[:3])-C, -R[:, 2]))
        for i, (px, py, pz, pr, pa) in enumerate(PB):
            v = (np.array([px, py, pz])-C)@R; dz = -v[2]
            if dz < .4: continue
            X = (v[0]/dz/(cam['tan']*W/H)*.5+.5)*w4; Y = (.5-v[1]/dz/cam['tan']*.5)*h4; q = pr*h4/(2*cam['tan'])/dz; x0, x1, y0, y1 = max(int(X-q*1.6), 0), min(int(X+q*1.6)+1, w4), max(int(Y-q*1.3), 0), min(int(Y+q*1.3)+1, h4)
            if x1 <= x0 or y1 <= y0: continue
            yy, xx = np.mgrid[y0:y1, x0:x1]; tx = tex[((yy-Y)*90/q+i*61+t*5).astype(int) % 512, ((xx-X)*90/q+i*37).astype(int) % 512]; g_ = np.exp(-(((xx-X)/q)**2+((yy-Y)/(q*.75))**2)*2.1)*np.clip(.62+.30*tx, 0, 1.4)*np.clip((zq[y0:y1, x0:x1]-dz)/pr+.6, 0, 1); k = np.clip(g_*pa, 0, .9); L = beam_at(np.array([[px, py, pz+.2*pr]]), beams, c)[0]*2.2*meta.get('siltgain', 1.)+np.array(zn['mid'])*1.5; co = L*np.array((.36, .31, .24))*math.exp(-dz*float(c.mean())); col[y0:y1, x0:x1] = col[y0:y1, x0:x1]*(1-k[..., None])+co*k[..., None]; al[y0:y1, x0:x1] = 1-(1-al[y0:y1, x0:x1])*(1-k)
        x = x*(1-cv2.resize(cv2.GaussianBlur(al, (0, 0), 1.5), OUT)[..., None])+cv2.resize(cv2.GaussianBlur(col, (0, 0), 1.5), OUT)
    dens = float(zn['snow'])*meta.get('snow', 1.)
    if dens > 0:                                                # marine snow at three scales
        R = np.array(cam['R']); lay = np.zeros((H, W, 3), np.float32); fine = np.zeros((H, W, 3), np.float32); amb = np.array(zn['mid'])*1.3*meta.get('amb', 1.)
        for k, (box, n, sz) in enumerate(meta.get('snowbox', ((2.2, 420, .0016), (7., 1500, .0030), (18., 2200, .0060)))):
            P, r, rg = snow_field(t, cam, int(n*dens), box, 11+k, meta.get('fall', .06), meta.get('drift', (.05, .03))); v = (P-C)@R; dz = -v[:, 2]; ok = dz > .10; P, r, v, dz = P[ok], r[ok], v[ok], dz[ok]; sx = (v[:, 0]/dz/(cam['tan']*W/H)*.5+.5)*W; sy = (.5-v[:, 1]/dz/cam['tan']*.5)*H; ok = (sx > -20) & (sx < W+20) & (sy > -20) & (sy < H+20); P, r, dz, sx, sy = P[ok], r[ok], dz[ok], sx[ok], sy[ok]
            zz = z[np.clip(sy, 0, H-1).astype(int), np.clip(sx, 0, W-1).astype(int)]; ok = dz < zz; P, r, dz, sx, sy = P[ok], r[ok], dz[ok], sx[ok], sy[ok]
            if not len(P): continue
            fd = meta.get('focus', 3.5); coc = np.abs(1/dz-1/fd)*meta.get('coc', 5.5); size = sz*(.35+1.5*r**3)*H/(2*cam['tan'])/dz; rad = np.sqrt((size*.5)**2+coc**2+.55**2); lit = beam_at(P, beams, c)*(1.9 if beams else 0)+amb; edge = np.clip((box/2-dz)/(box*.12), 0, 1)
            a = np.minimum(1.6, (size**2+.8)/(rad**2+.4))*(.35+.65*r)*edge; co = lit*np.exp(-dz[:, None]*c)*a[:, None]*meta.get('snowgain', 1.)*.8
            for i in range(len(P)):
                q = rad[i]; X, Y = sx[i], sy[i]
                if q < 1.15:
                    X0, Y0 = int(X), int(Y)
                    if 0 <= X0 < W-1 and 0 <= Y0 < H-1: fx, fy = X-X0, Y-Y0; fine[Y0, X0] += co[i]*(1-fx)*(1-fy)*4; fine[Y0, X0+1] += co[i]*fx*(1-fy)*4; fine[Y0+1, X0] += co[i]*(1-fx)*fy*4; fine[Y0+1, X0+1] += co[i]*fx*fy*4
                    continue
                e = int(min(q*2.2, 46))+1; x0, x1, y0, y1 = max(int(X)-e, 0), min(int(X)+e+1, W), max(int(Y)-e, 0), min(int(Y)+e+1, H)
                if x1 <= x0 or y1 <= y0: continue
                yy, xx = np.ogrid[y0:y1, x0:x1]; dd = ((xx-X)**2+(yy-Y)**2)/(q*q); lay[y0:y1, x0:x1] += (1/(1+np.exp((dd-1.6)*3.)))[..., None]*co[i]
        x = x+lay+cv2.GaussianBlur(fine, (0, 0), .75)
    return finish(x, seed, **g)
def finish(x, seed=0, exposure=1., contrast=1.10, sat=1.05, vig=.30, grain=.013, bloom=.10, tint=(1, 1, 1), lift=.0, sharp=.45, thr=.8, fade=1.):
    W, H = OUT; x = (x*exposure*np.array(tint)).astype(np.float32)
    s = cv2.resize(np.clip(x-thr, 0, 12), (W//4, H//4), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(s, (0, 0), 5)*.6+cv2.GaussianBlur(s, (0, 0), 16)*.45+cv2.GaussianBlur(s, (0, 0), 48)*.25; x = x+bloom*cv2.resize(b, OUT, interpolation=cv2.INTER_CUBIC)
    a = x*.80; y = np.clip((a*(2.51*a+.03))/(a*(2.43*a+.59)+.14), 0, 1); l = (y*np.array([.2126, .7152, .0722], np.float32)).sum(-1, keepdims=True); y = np.clip(l+(y-l)*sat, 0, 1)**(1/2.2)
    if sharp: y = y+sharp*(y-cv2.GaussianBlur(y, (0, 0), 1.5))
    y = (y-.42)*contrast+.42+lift; v, u = np.mgrid[-1:1:H*1j, -1:1:W*1j]; y = y*(1-vig*np.clip(u*u*.55+v*v*.75, 0, 1.3)[..., None]**1.4)*fade
    n = np.random.default_rng(seed+77).normal(0, 1, (H//1, W//1)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), .7)*1.6; y = y+n[..., None]*grain*(.35+.65*np.clip(1-y.mean(-1, keepdims=True), 0, 1)); return (np.clip(y, 0, 1)*255+.5).astype(np.uint8)
def tween(exr):
    """In-between plate for an odd frame, from the two rendered neighbours (dense optical flow, checked both ways)."""
    b, n = os.path.split(exr); f = int(n[:-4]); (a0, z0), (a1, z1) = read_exr(f"{b}/{f-1:04d}.exr"), read_exr(f"{b}/{f+1:04d}.exr"); g = lambda x: (255*np.clip(x.mean(-1)/(np.percentile(x.mean(-1), 99)+1e-6), 0, 1)**.45).astype(np.uint8); u, v = g(a0), g(a1); d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(0); F, G = d.calc(u, v, None), d.calc(v, u, None); H, W = u.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); w = lambda im, m, q=cv2.INTER_LINEAR: cv2.remap(im, xx+m[..., 0], yy+m[..., 1], q, borderMode=cv2.BORDER_REPLICATE)
    F2, G2 = w(F, -.5*F), w(G, -.5*G); A, B = np.maximum(w(a0, -.5*F2, cv2.INTER_LANCZOS4), 0), np.maximum(w(a1, -.5*G2, cv2.INTER_LANCZOS4), 0); eA = np.abs(F2+w(G, .5*F2)).sum(-1); eB = np.abs(G2+w(F, .5*G2)).sum(-1); kA, kB = np.exp(-eA/2)+1e-3, np.exp(-eB/2)+1e-3; k = cv2.GaussianBlur(np.clip((kA/(kA+kB)-.5)*5+.9, 0, 1).astype(np.float32), (0, 0), 1.);      # one side wherever both agree: averaging two frames would soften every other frame
    ZA, ZB = w(z0, -.5*F2, cv2.INTER_NEAREST), w(z1, -.5*G2, cv2.INTER_NEAREST); near = np.abs(ZA-ZB) < .1*np.minimum(ZA, ZB); M = A*k[..., None]+B*(1-k[..., None]); M = np.maximum(M+.06*(M-cv2.GaussianBlur(M, (0, 0), .9)), 0); M = np.maximum(M+cv2.resize(cv2.GaussianBlur(cv2.resize(.5*(A+B)-M, (W//8, H//8), interpolation=cv2.INTER_AREA), (0, 0), 2.), (W, H)), 0); return M, np.where(near, (ZA+ZB)/2, np.where(k > .5, ZA, ZB)).astype(np.float32)
def run(exr, meta, out):
    rgb, z = tween(exr) if meta.get('tween') and not os.path.exists(exr) else read_exr(exr)
    if meta.get('air'):
        x = np.maximum(cv2.resize(rgb, OUT, interpolation=cv2.INTER_CUBIC), 0)
        if meta.get('haze'): hc, hd = meta['haze']; zz = cv2.resize(np.minimum(z, 9000), OUT); k = 1-np.exp(-zz*hd*(1+(zz/900.)**2)); k = cv2.GaussianBlur(np.where(cv2.resize(z, OUT) > 5000, 0, k).astype(np.float32), (0, 0), 1.6)[..., None]; x = x*(1-k)+np.array(hc)*k
        if meta.get('haze'):        # soften the one-pixel seam where far sea meets sky; nearer objects keep their edges
            zn = cv2.resize(z, OUT, interpolation=cv2.INTER_NEAREST); sky, sea = (zn > 5000).astype(np.float32), ((zn > 400) & (zn <= 5000)).astype(np.float32); B = lambda q, s: cv2.GaussianBlur(q, (0, 0), s); w = np.clip(B(sky, 3.)*B(sea, 3.)*7, 0, 1)*(sky+sea); g = (sky+sea)*(1-np.clip(B(sky, 1.6)*B(sea, 1.6)*7, 0, 1)); G = B(x*g[..., None], 6.)/(B(g, 6.)[..., None]+1e-4); x = x*(1-w[..., None])+G*w[..., None]
        im = finish(x, meta['f'], **meta.get('grade', {}))
    else: im = comp(rgb, z, meta['cam'], meta, meta['f'])
    cv2.imwrite(out+".tmp.jpg", im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 96]); os.replace(out+".tmp.jpg", out)
if __name__ == "__main__":      # water.py PLATES OUT [shots]: composite every finished plate that has no frame yet
    import sys, glob; from concurrent.futures import ProcessPoolExecutor
    cv2.setNumThreads(1); P, O = sys.argv[1:3]; S = sys.argv[3].split(',') if len(sys.argv) > 3 else sorted(os.listdir(P)); J = []
    ok = lambda j: os.path.exists(j[:-5]+'.exr') or all(os.path.exists(f"{j[:-9]}{int(j[-9:-5])+k:04d}.json") for k in (-1, 1))
    for s in S:
        os.makedirs(f"{O}/{s}", exist_ok=True)
        for j in sorted(glob.glob(f"{P}/{s}/*.json")): q = f"{O}/{s}/{os.path.basename(j)[:-5]}.jpg"; J += [] if os.path.exists(q) and os.path.getmtime(q) > os.path.getmtime(j) else [(j[:-5]+".exr", json.load(open(j)), q)] if ok(j) else []
    with ProcessPoolExecutor(4) as ex: list(ex.map(run, *zip(*J))) if J else None
    print("COMP", len(J))
