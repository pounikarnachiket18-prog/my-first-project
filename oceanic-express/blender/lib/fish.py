"""Freshwater fish with separate anatomy per species: common carp, European perch, roach, wels catfish.
Bodies are lofted from measured-style profiles; skins are painted per species; swimming is a travelling body wave."""
import bpy, math, os
import numpy as np
from core import *
TEXD = os.path.join(ROOT, "assets", "fish")
# u: snout→tail root. top/bot/half-width as fraction of body length
SP = dict(
 carp=dict(L=.62, u=[0, .03, .10, .20, .34, .50, .68, .84, 1], top=[.010, .045, .095, .140, .172, .160, .115, .068, .055], bot=[-.018, -.045, -.085, -.118, -.138, -.132, -.098, -.056, -.050], w=[.012, .038, .066, .084, .092, .084, .058, .030, .014],
   eye=(.088, .030, .0125), dorsal=[(.36, .0), (.39, .125), (.45, .105), (.58, .075), (.72, .062), (.78, .0)], anal=[(.74, 0), (.76, .085), (.80, .07), (.835, 0)], tail=(.215, .175, .55), pelv=(.47, .10), pect=(.225, .125), fin=(.16, .075, .03), barbel=[(.025, .035), (.04, .055)]),
 perch=dict(L=.30, u=[0, .03, .10, .20, .33, .48, .66, .82, 1], top=[.008, .035, .078, .122, .152, .140, .098, .056, .046], bot=[-.012, -.036, -.070, -.098, -.115, -.110, -.082, -.046, -.040], w=[.010, .032, .055, .068, .072, .066, .046, .024, .012],
   eye=(.098, .036, .0175), dorsal=[(.30, .0), (.33, .115), (.38, .135), (.46, .115), (.56, .055), (.585, .012), (.60, .095), (.66, .085), (.74, .04), (.76, 0)], anal=[(.66, 0), (.68, .085), (.73, .065), (.77, 0)], tail=(.165, .125, .25), pelv=(.32, .115), pect=(.255, .115), fin=(.62, .13, .02), dfin=(.10, .11, .05), barbel=[]),
 roach=dict(L=.22, u=[0, .03, .10, .20, .34, .50, .68, .84, 1], top=[.008, .034, .072, .108, .136, .126, .088, .050, .042], bot=[-.012, -.036, -.072, -.104, -.126, -.118, -.082, -.044, -.038], w=[.010, .030, .048, .058, .062, .056, .038, .020, .010],
   eye=(.090, .018, .0195), dorsal=[(.46, 0), (.49, .125), (.54, .09), (.60, .05), (.61, 0)], anal=[(.70, 0), (.72, .09), (.77, .055), (.82, .035), (.83, 0)], tail=(.20, .165, .60), pelv=(.46, .095), pect=(.225, .11), fin=(.50, .075, .02), dfin=(.13, .10, .06), barbel=[]),
  # --- Mid-Atlantic species named or implied by the narration ---
 seabass=dict(L=.46, u=[0, .03, .10, .20, .33, .48, .66, .82, 1], top=[.010, .042, .092, .138, .160, .146, .104, .062, .052], bot=[-.014, -.042, -.080, -.112, -.130, -.122, -.090, -.052, -.046], w=[.012, .038, .062, .076, .080, .072, .050, .028, .014],
   eye=(.105, .052, .0165), dorsal=[(.29, 0), (.31, .06), (.36, .095), (.48, .085), (.58, .075), (.66, .115), (.74, .105), (.80, .03), (.81, 0)], anal=[(.62, 0), (.65, .075), (.72, .09), (.78, .03), (.785, 0)], tail=(.185, .135, .02), pelv=(.31, .12), pect=(.25, .15), fin=(.045, .055, .065), dfin=(.05, .06, .07), barbel=[]),
 cunner=dict(L=.24, u=[0, .03, .10, .20, .34, .50, .68, .84, 1], top=[.008, .034, .074, .108, .128, .122, .098, .066, .056], bot=[-.012, -.034, -.068, -.096, -.112, -.106, -.084, -.054, -.048], w=[.010, .032, .052, .062, .066, .058, .042, .026, .014],
   eye=(.105, .036, .0165), dorsal=[(.27, 0), (.29, .065), (.45, .07), (.60, .075), (.72, .10), (.79, .05), (.80, 0)], anal=[(.56, 0), (.58, .06), (.70, .085), (.78, .04), (.785, 0)], tail=(.155, .105, -.08), pelv=(.30, .10), pect=(.24, .13), fin=(.55, .26, .05), dfin=(.48, .22, .05), barbel=[]),
 scup=dict(L=.26, u=[0, .03, .10, .20, .33, .48, .66, .82, 1], top=[.004, .046, .118, .176, .200, .176, .112, .054, .042], bot=[-.016, -.046, -.092, -.128, -.148, -.138, -.094, -.044, -.036], w=[.010, .028, .046, .056, .060, .052, .036, .020, .010],
   eye=(.115, .060, .0215), dorsal=[(.27, 0), (.31, .10), (.40, .10), (.60, .06), (.76, .045), (.80, 0)], anal=[(.60, 0), (.62, .06), (.76, .04), (.79, 0)], tail=(.21, .165, .55), pelv=(.33, .11), pect=(.25, .19), fin=(.30, .34, .34), dfin=(.26, .32, .33), barbel=[]),
 tuna=dict(L=2.0, u=[0, .03, .10, .20, .34, .50, .68, .84, .95, 1], top=[.004, .032, .072, .108, .130, .126, .086, .036, .013, .011], bot=[-.010, -.034, -.070, -.104, -.128, -.122, -.080, -.032, -.012, -.010], w=[.006, .028, .058, .082, .094, .088, .058, .026, .016, .008],
   eye=(.085, .012, .0125), dorsal=[(.30, 0), (.325, .10), (.40, .06), (.50, .028), (.525, .01), (.54, .11), (.565, .105), (.59, .02), (.62, .008), (.625, 0)], anal=[(.575, 0), (.60, .095), (.625, .10), (.645, .015), (.66, 0)], tail=(.145, .175, .86), pelv=(.325, .07), pect=(.26, .20), fin=(.05, .065, .085), dfin=(.09, .09, .05), finlets=True, barbel=[]),
 shark=dict(L=1.9, u=[0, .03, .08, .16, .26, .40, .56, .74, .90, 1], top=[.004, .020, .040, .062, .082, .088, .066, .040, .026, .022], bot=[-.004, -.016, -.034, -.054, -.070, -.074, -.054, -.030, -.018, -.014], w=[.012, .034, .056, .070, .078, .074, .052, .028, .014, .008],
   eye=(.075, .006, .0060), dorsal=[(.33, 0), (.37, .075), (.405, .125), (.42, .118), (.43, .05), (.455, .02), (.46, 0)], dorsal2=[(.74, 0), (.765, .035), (.775, .03), (.785, .008), (.795, 0)], anal=[(.75, 0), (.775, .038), (.785, .032), (.80, 0)], tail=(.20, .20, .72), hetero=True, pelv=(.60, .06), pect=(.27, .19), fin=(.15, .155, .15), dfin=(.15, .155, .15), solid=True, barbel=[]),
 catfish=dict(L=1.15, u=[0, .025, .08, .16, .26, .40, .60, .80, 1], top=[.010, .028, .048, .064, .078, .074, .058, .042, .026], bot=[-.014, -.030, -.050, -.070, -.092, -.084, -.052, -.036, -.022], w=[.030, .060, .086, .094, .084, .062, .042, .024, .008],
   eye=(.075, .030, .0055), dorsal=[(.30, 0), (.315, .055), (.335, .045), (.35, 0)], anal=[(.46, 0), (.49, .042), (.65, .046), (.85, .042), (.965, .026), (.975, 0)], tail=(.085, .048, -.15), pelv=(.42, .06), pect=(.20, .095), fin=(.035, .035, .025), barbel=[(.022, .24), (.05, .06), (.055, .05)]))

def fbm(h, w, cells, seed, oct=5):
    import cv2; r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32)
    for k in range(oct): o += cv2.resize(r.random((cells[0]*2**k+2, cells[1]*2**k+2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)*.5**k
    return (o-o.min())/np.ptp(o)
def paint(sp):
    """Skin (sRGB png) and relief for one species. rows: v=0 belly → 1 back; cols: u=0 snout → 1 tail root"""
    import cv2; os.makedirs(TEXD, exist_ok=True); H, W = 640, 1600; v, u = np.mgrid[0:1:H*1j, 0:1:W*1j]; n, f = fbm(H, W, (4, 9), 1), fbm(H, W, (30, 80), 2, 3)
    ss = lambda a, b, x: np.clip((x-a)/(b-a), 0, 1)**2*(3-2*np.clip((x-a)/(b-a), 0, 1)); mix = lambda a, b, t: np.asarray(a)*(1-t[..., None])+np.asarray(b)*t[..., None]
    g = dict(carp=(30, 13), perch=(66, 26), roach=(44, 17), catfish=(0, 0), seabass=(40, 17), cunner=(46, 18), scup=(48, 20), tuna=(0, 0), shark=(0, 0))[sp]; body = ss(.235, .26, u + .05*(v-.5)**2)      # behind the gill cover
    rim = np.zeros((H, W)); dome = np.zeros((H, W)); vary = np.zeros((H, W))
    if g[0]:
        best = np.full((H, W), 9.)                              # overlapping imbricate scales, forward scale on top
        X, Y = 1.45*u**1.45*g[0], v*g[1]                       # scales shrink toward the tail
        for di in range(2, -2, -1):
            i = np.floor(X)+di; odd = (i % 2)*.5; j = np.round(Y-odd); d = np.hypot((X-i+.15)/1.05, (Y-j-odd)/.62); hit = (d < 1) & (X >= i-.2) ; take = hit & (best > 8)
            best[take] = d[take]; vary[take] = (np.sin(i*12.9898+j*78.233)*43758.5 % 1)[take]
        d = np.where(best > 8, 1, best); rim = ss(.72, .98, d)*body; dome = (1-d**2)*body
    if sp == 'carp':
        c = mix((186, 166, 122), (132, 104, 58), ss(.12, .5, v)); c = mix(c, (56, 50, 32), ss(.50, .95, v)); c = c*(.80+.34*vary*body+.22*(1-body))[..., None]; c = mix(c, (38, 28, 12), rim*.72); c = mix(c, (210, 170, 96), np.clip(dome-.55, 0, 1)*.5*ss(.15, .4, v))
    elif sp == 'perch':
        c = mix((214, 206, 178), (150, 146, 72), ss(.18, .50, v)); c = mix(c, (52, 62, 26), ss(.55, .95, v)); bar = np.zeros((H, W))
        for k, (x, l) in enumerate([(.27, .30), (.39, .20), (.51, .24), (.63, .20), (.75, .28), (.88, .30)]): wv = .012*np.sin(v*9+k*2)+.03*(n-.5); bar = np.maximum(bar, np.exp(-((u-x+wv)/(.020+.018*v))**4)*ss(l, l+.22, v)*(.75+.25*n))
        c = mix(c, (20, 28, 14), bar*.86); c *= (.90+.18*vary)[..., None]; c = mix(c, (40, 42, 20), rim*.42)
    elif sp == 'roach':
        c = mix((226, 228, 220), (176, 190, 190), ss(.25, .55, v)); c = mix(c, (52, 72, 74), ss(.62, .92, v)); c *= (.86+.24*vary*body+.1*(1-body))[..., None]; c = mix(c, (70, 84, 82), rim*.55); c = mix(c, (244, 246, 236), np.clip(dome-.6, 0, 1)*.7)
    elif sp == 'seabass':                                   # smoky blue-black, pale scale centres in rows
        c = mix((104, 108, 112), (44, 50, 60), ss(.10, .42, v)); c = mix(c, (17, 20, 27), ss(.5, .9, v)); c *= (.8+.3*vary)[..., None]; c = mix(c, (176, 190, 198), np.clip(dome-.42, 0, 1)**1.3*1.25*ss(.05, .3, v)*(.6+.4*n)); c = mix(c, (8, 9, 14), rim*.8)
        c = mix(c, (10, 12, 16), ss(.55, .75, n)*.35)
    elif sp == 'cunner':
        c = mix((222, 176, 104), (196, 116, 38), ss(.12, .5, v)); c = mix(c, (112, 62, 22), ss(.55, .95, v)); c *= (.84+.3*vary*body+.1*(1-body))[..., None]; c = mix(c, (92, 48, 18), rim*.5); c = mix(c, (242, 196, 112), np.clip(dome-.55, 0, 1)*.7); c = mix(c, (88, 50, 24), ss(.58, .78, n)*.45)
    elif sp == 'scup':
        c = mix((232, 234, 232), (188, 196, 200), ss(.2, .55, v)); c = mix(c, (96, 104, 112), ss(.68, .97, v)); c *= (.88+.2*vary)[..., None]; c = mix(c, (108, 114, 118), rim*.42); c = mix(c, (150, 190, 205), np.clip(dome-.55, 0, 1)*.8*ss(.5, .8, v))
    elif sp == 'tuna':
        c = mix((222, 226, 228), (168, 180, 190), ss(.25, .52, v)); c = mix(c, (22, 40, 72), ss(.56, .68, v+.03*np.sin(u*9))); c = mix(c, (12, 20, 38), ss(.75, .97, v)); c *= (.94+.1*f)[..., None]; c = mix(c, (235, 238, 238), ss(.7, .95, f)*.22*(1-ss(.4, .55, v)))
    elif sp == 'shark':
        c = mix((222, 222, 214), (134, 134, 128), ss(.36, .50, v+.05*(n-.5))); c = mix(c, (84, 84, 80), ss(.6, .95, v)); c *= (.90+.14*n+.06*f)[..., None]
    else:
        c = mix((176, 164, 134), (84, 78, 52), ss(.16, .36, v+.14*(n-.5))); c = mix(c, (24, 25, 17), ss(.35, .75, v)); c = mix(c, (108, 100, 62), ss(.52, .72, n)*(.35+.4*f)*ss(.2, .4, v)); c *= (.85+.3*f)[..., None]
    c0 = c; e = np.abs(u-(.235-.05*(2*(v-.47))**2)); gill = np.exp(-(e/.0045)**2)*(v > .08)*(v < .82); hd = 1-body
    c = mix(c, (30, 22, 14), gill*.8); c = mix(c, (120, 60, 40), np.exp(-((e-.008)/.006)**2)*.25*(v < .8)*(v > .1)); ml = (.40 if sp != 'catfish' else .42)
    if sp == 'shark':
        gill = sum(np.exp(-((u-.185-k*.016-.02*(v-.45)**2)/.0016)**2) for k in range(5))*(v > .30)*(v < .60); c = c0; c = mix(c, (30, 28, 26), gill*.85)
    mouth = np.exp(-((v-ml+u*1.6)/.012)**2)*(u < (.05 if sp != 'catfish' else .075)); c = mix(c, (24, 14, 10), mouth*.9)
    lat = np.exp(-((v-.53+.05*np.sin(u*3))/.006)**2)*(np.sin(u*W/ (W/ (g[0] or 40))*6.28) > -.1)*body; c = mix(c, (34, 30, 18), lat*(.5 if g[0] else 0)); c = c*(.93+.14*f)[..., None]
    h = .5+.35*dome-.25*rim-.4*gill-.4*mouth-.12*lat+.10*f+.12*hd*n
    cv2.imwrite(f"{TEXD}/{sp}_skin.png", np.clip(c, 0, 255)[::-1, :, ::-1].astype(np.uint8)); cv2.imwrite(f"{TEXD}/{sp}_relief.png", (np.clip(h, 0, 1)[::-1]*65535).astype(np.uint16))

def mats(sp):
    q = SP[sp]
    if not os.path.exists(f"{TEXD}/{sp}_relief.png"): paint(sp)
    m, t, out = new_mat("Skin_"+sp); uv = t.n('ShaderNodeUVMap').outputs[0]; r = t.n('ShaderNodeObjectInfo').outputs['Random']; c = t.img(f"{TEXD}/{sp}_skin.png", uv).outputs[0]
    c = t.n('ShaderNodeHueSaturation', {'Hue': t.ramp(r, 0, 1, .485, .515), 'Saturation': t.ramp(r, 0, 1, .85, 1.12), 'Value': t.ramp(t.math('FRACT', t.math('MULTIPLY', r, 7.3)), 0, 1, .78, 1.14), 'Color': c}).outputs[0]
    b = t.n('ShaderNodeBump', {'Height': t.img(f"{TEXD}/{sp}_relief.png", uv, True).outputs[0], 'Strength': .55, 'Distance': .0016*q['L']/.3})
    si = dict(carp=.32, perch=.25, roach=.62, catfish=0., seabass=.22, cunner=.3, scup=.62, tuna=.5, shark=0.)[sp]
    t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Metallic': si, 'Roughness': .34, 'Normal': b, 'Coat Weight': .35, 'Coat Roughness': .18, 'Subsurface Weight': .05, 'Subsurface Scale': .01})); L = [m]
    for n in ('fin', 'dfin'):
        col = q.get(n, q['fin']); m, t, out = new_mat(f"{n}_{sp}"); uv = t.n('ShaderNodeSeparateXYZ', {0: t.n('ShaderNodeUVMap').outputs[0]}); ray = t.math('ABSOLUTE', t.math('SINE', t.math('MULTIPLY', uv.outputs[0], 3.14159)))
        th = t.math('MULTIPLY', t.ramp(ray, .30, .0), t.ramp(uv.outputs[1], 1.1, .2, .45, 1)); c = t.mix(th, col, [k*.35 for k in col]); al = t.math('ADD', t.math('MULTIPLY', th, .5), t.ramp(uv.outputs[1], 0, 1, .92, .60), clamp=True)
        if q.get('solid'): c, al = col, 1.
        d = t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .35}); s = t.n('ShaderNodeMixShader', {0: .5, 1: d, 2: t.n('ShaderNodeBsdfTranslucent', {0: [min(1, k*1.5) for k in col]})})
        t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: al, 1: t.n('ShaderNodeBsdfTransparent'), 2: s})); L.append(m)
    ir = dict(carp=(.45, .26, .06), perch=(.55, .32, .05), roach=(.62, .10, .02), catfish=(.10, .09, .05), seabass=(.30, .16, .06), cunner=(.5, .22, .05), scup=(.55, .5, .35), tuna=(.35, .36, .33), shark=(.20, .22, .14))[sp]
    L += [simple("Iris_"+sp, ir, .25, .4, **{'Coat Weight': 1.}), simple("Pupil_"+sp, (.003, .003, .004), .05, 0, **{'Coat Weight': 1.})]; return L

def mesh(sp, phase=0., turn=0., amp=1., M=None, mouth=0.):
    """One posed fish. Nose points +X, back +Z, origin mid-body. phase: tail-beat phase in turns; turn: body curvature."""
    q = SP[sp]; L = q['L']; M = M or mats(sp); nu, nv = 64, 32
    u = np.linspace(0, 1, nu)**1.15
    def cr(a, x):                                                  # smooth profile interpolation
        k = np.array(q['u']); a = np.array(a); d = np.gradient(a, k); i = np.clip(np.searchsorted(k, x)-1, 0, len(k)-2); h = k[i+1]-k[i]; s = (x-k[i])/h
        return (2*s**3-3*s**2+1)*a[i]+(s**3-2*s**2+s)*h*d[i]+(-2*s**3+3*s**2)*a[i+1]+(s**3-s**2)*h*d[i+1]
    top, bot, wid = lambda x: cr(q['top'], x), lambda x: cr(q['bot'], x), lambda x: np.maximum(cr(q['w'], x), .002)
    V, F, UV, MI = [], [], [], []
    th = np.linspace(-np.pi/2, 1.5*np.pi, nv, endpoint=False); T, B_, Wd = top(u), bot(u), wid(u); mid = (T+B_)/2+.012*(1-u); e = np.sqrt(np.clip(1-((u-.93)/.0701).clip(0, 1)**2, .0, 1))   # rounded into the caudal fin
    T, B_, Wd = mid+(T-mid)*(.25+.75*e), mid+(B_-mid)*(.25+.75*e), Wd*e+.0006
    for i in range(nu):
        s, c = np.sin(th), np.cos(th); zz = np.where(s > 0, mid[i]+(T[i]-mid[i])*s, mid[i]+(mid[i]-B_[i])*s); yy = Wd[i]*np.sign(c)*np.abs(c)**.88
        for j in range(nv): V.append((u[i], yy[j], zz[j])); UV.append((u[i], .5+.5*math.sin(th[j])*(.98)))
    for i in range(nu-1):
        for j in range(nv): F.append((i*nv+j, i*nv+(j+1) % nv, (i+1)*nv+(j+1) % nv, (i+1)*nv+j)); MI.append(0)
    F.append(tuple(range(nv))); MI.append(0); F.append(tuple(range((nu-1)*nv, nu*nv))[::-1]); MI.append(0)
    def fin(base, tip, m, rays, rows=5, lag=.0):
        k = len(base); o = len(V); s = np.linspace(0, 1, rows)
        for r in s:
            for a in range(k): V.append(tuple(np.array(base[a])*(1-r)+np.array(tip[a])*r+np.array([0, lag*r*r, 0]))); UV.append((a/(k-1)*rays, r))
        for i in range(rows-1):
            for a in range(k-1): F.append((o+i*k+a, o+i*k+a+1, o+(i+1)*k+a+1, o+(i+1)*k+a)); MI.append(m)
    def ridge(P, up, m, rays):
        x = np.linspace(P[0][0], P[-1][0], 26); hh = np.interp(x, [p[0] for p in P], [p[1] for p in P]); z = (top(x)-.006) if up else (bot(x)+.006); sg = 1 if up else -1; sw = .42
        e = hh*(1+.05*np.sin(np.arange(26)*2.4)); fin(np.stack([x, 0*x, z], 1), np.stack([x+sw*hh, 0*x, z+sg*e], 1), m, rays, lag=.006*sg)
    ridge(q['dorsal'], True, 2, 17); ridge(q['anal'], False, 1, 10 if sp != 'catfish' else 40)
    if 'dorsal2' in q: ridge(q['dorsal2'], True, 2, 8)
    if q.get('finlets'):
        for k in range(8):
            for up in (True, False): x = .655+.036*k; ridge([(x, 0), (x+.008, .020), (x+.016, 0)], up, 1, 3)
    tl, thh, fork = q['tail']; a = np.linspace(-1, 1, 30); zb = np.interp(a, [-1, 1], [bot(1.)*.92, top(1.)*.92]); ln = tl*(1-fork*(1-np.abs(a)**1.3))*(1-.12*np.abs(a)**6)
    fin(np.stack([0*a+.945, 0*a, zb], 1), np.stack([.965+ln, 0*a, a*thh*(1-.0*np.abs(a))], 1), 1, 22, 7)
    for s in (-1, 1):
        x, l = q['pect']; z0 = bot(np.array([x]))[0]*.52; y0 = float(wid(np.array([x]))[0])*.90; a = np.linspace(0, 1, 12); fl = .5+.18*math.sin(phase*3.1)
        b = np.stack([x+.004*a, s*(y0+0*a), z0-.022*a], 1); d = np.stack([l*(.98-.45*a), s*l*fl*(.9-.2*a), -l*(.10+.62*a)], 1)*(1-.25*np.abs(a-.3))[:, None]; fin(b, b+d, 1, 12)
        x, l = q['pelv']; z0 = bot(np.array([x]))[0]*.93; b = np.stack([x+.022*a, s*(.018+0*a), z0+0*a], 1); d = np.stack([l*(.80-.35*a), s*l*(.34-.1*a), -l*(.72-.25*a)], 1); fin(b, b+d, 1, 8)
        ex, ez, er = q['eye']; ey = float(wid(np.array([ex]))[0]); zt, zm = float(top(np.array([ex]))[0]), float((top(np.array([ex]))+bot(np.array([ex])))[0]/2+.012*(1-ex)); sn = np.clip((ez-zm)/(zt-zm), 0, .95); ey *= math.sqrt(1-sn**2)**.88
        for rr, off, mi in ((er, -.42*er, 3), (er*.62, .16*er, 4)):
            o = len(V)
            for i in range(9):
                ph = math.pi*i/8
                for j in range(14): t = 2*math.pi*j/14; V.append((ex+rr*math.sin(ph)*math.cos(t), s*(ey+off+rr*math.cos(ph)*(.92 if mi == 3 else .62)), ez+rr*math.sin(ph)*math.sin(t))); UV.append((0, 0))
            for i in range(8):
                for j in range(14): F.append((o+i*14+j, o+i*14+(j+1) % 14, o+(i+1)*14+(j+1) % 14, o+(i+1)*14+j)); MI.append(mi)
        for bx, bl in q['barbel']:
            o = len(V); y0 = float(wid(np.array([bx]))[0])*.9; z0 = float(bot(np.array([bx]))[0])*.55; k = 14
            for i in range(k):
                e = i/(k-1); c = np.array([bx-.35*bl*e+.9*bl*e*e, s*(y0+bl*(.55*e-.1*e*e)), z0-bl*(.42*e+.05*math.sin(5*e+phase*6))]); rr = .0042*(1-.8*e)*(1.4 if bl > .1 else .8)
                for j in range(6): V.append((c[0], c[1]+rr*math.cos(j*1.047), c[2]+rr*math.sin(j*1.047))); UV.append((.02, .9))
                if i:
                    for j in range(6): F.append((o+(i-1)*6+j, o+(i-1)*6+(j+1) % 6, o+i*6+(j+1) % 6, o+i*6+j)); MI.append(0)
    V = np.array(V, float); x = V[:, 0]; wl = 1.05 if sp != 'catfish' else 1.35; amp = amp*(.62 if sp in ('tuna', 'shark') else 1.)                # travelling wave; head steady, tail leads thrust
    A = amp*(.012-.02*x+.092*x*x); y = A*np.sin(2*np.pi*(x/wl-phase)) + turn*.45*(x-.35)**2*np.sign(x-.35)*(x > .35)
    dy = np.gradient(y[np.argsort(x)], np.sort(x)+np.arange(len(x))*1e-9) if 0 else amp*((-.02+.184*x)*np.sin(2*np.pi*(x/wl-phase))+A/max(amp, 1e-6)*2*np.pi/wl*np.cos(2*np.pi*(x/wl-phase)))
    V[:, 0] -= dy*V[:, 1]*.9; V[:, 1] += y; V[:, 0] = .5-V[:, 0]; V *= L; V[:, 1] *= 1
    me = bpy.data.meshes.new(f"{sp}_{phase:.2f}"); me.from_pydata(V, [], F)
    for m in M: me.materials.append(m)
    me.polygons.foreach_set("material_index", MI); me.polygons.foreach_set("use_smooth", [True]*len(F)); l = me.uv_layers.new(); li = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", li); l.data.foreach_set("uv", np.array(UV)[li].ravel()); fix_normals(me); return me

class School:
    """Pose library: 12 tail-beat phases × 3 body curvatures per species, instanced so no two neighbours match."""
    def __init__(s, sp, phases=12, turns=(-.5, 0, .5)):
        M = mats(sp); s.sp, s.P = sp, phases; s.m = {(i, k): mesh(sp, i/phases, c, 1., M) for i in range(phases) for k, c in enumerate(turns)}
    def put(s, loc, yaw, pitch=0., phase=0., turn=0, scale=1., roll=0.):
        o = bpy.data.objects.new(s.sp, s.m[(int(phase*s.P) % s.P, turn+1)]); o.location = loc; o.rotation_euler = (roll, -pitch, yaw); o.scale = (scale,)*3; bpy.context.scene.collection.objects.link(o); return o
