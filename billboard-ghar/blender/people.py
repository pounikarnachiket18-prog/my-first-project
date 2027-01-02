"""The cast of Hoarding Ghar. Bodies are sculpted from CC0 MakeHuman topology; clothes are re-textured CC0 garments.
python people.py NAME -> assets/build/NAME.blend   (collection CHR_<NAME>)"""
import sys, os, math, bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True) if __name__ == '__main__' else None
from lib.groom import *
from lib.groom import _rco, _BVH
from lib.characters import _keep
from lib.groom import SK, TMP
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = HERE+'/../assets/fonts/Mukta-ExtraBold.ttf'
BASE = dict(rough=.50, lash_col=(.015, .01, .008), lashes="12", hands=1.0, tone=.80, blush="#9c4a36", blush_amt=.22, lip="#87503f", lip_amt=.42, iris="#3a2012", scalp="#15100d", hair="#0a0706", hair_tip="#140c09", grey=0, skinmap=SK+"young_caucasian_male/young_lightskinned_male_diffuse.png")
S3 = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)], np.float32)
def tee_tex(dst, base, sleeve, trouser, front=None, back=None, stripes=None):
    """casualsuit04 layout: back panel | front panel | sleeves on top, two trouser panels below"""
    def f(a, u, v):
        l = (a@np.array([.3, .59, .11], np.float32))[..., None]; top = (v < .405)[..., None]; slv = (u > .66)[..., None]
        fold = np.ones_like(l); out = np.where(slv, S3(sleeve), S3(base))*np.ones_like(a)
        bands = np.zeros(u.shape, bool)
        for v0, v1, c in (stripes or ()):
            m = (v > v0) & (v < v1) & (u < .655); out = np.where(m[..., None], S3(c), out)
        H, W = u.shape; im = Image.fromarray((out*255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for spec, cx in ((back, .175), (front, .536)):
            if spec:
                for txt, size, cy, col in spec: d.text((cx*W, cy*H), txt, font=ImageFont.truetype(FONT, int(size*H)), fill=col, anchor='mm')
        out = np.asarray(im).astype(np.float32)/255; tr = S3(trouser)*np.clip((l/.34)**.42, .55, 1.18)
        return np.where(top, out*fold, tr)
    return retex("male_casualsuit04/male_casualsuit04_diffuse.png", dst, f)
def tee_hide(C, J, armw):
    hz = np.zeros(len(C), bool)
    for s in "lr":
        a, b = J[f"joint-{s}-shoulder"], J[f"joint-{s}-elbow"]; d = (b-a)/np.linalg.norm(b-a); hz |= ((C-a)@d > .055) & (armw > .5)
    return (C[:,2] < J["joint-neck"][2]-.075) & ~hz
def shoes(ctx, key, src, fn):
    o = ctx["worn"]["shoes"]; z = coords(o.data)[:,2]; _keep(o, z < .125)      # sock tops would poke through the trousers
    wear(ctx, "shoes", texmat(ctx["N"]+"_shoe", retex(src, key+"_shoe.png", fn), None, .6, .05))
def sneaker(body, accent):
    def f(a, u, v):
        l = (a@np.array([.3, .59, .11], np.float32))[..., None]; w = smoothstep(.34, .52, l); return S3(accent)*np.clip(.55+l*1.6, .4, 1.2)*(1-w)+S3(body)*np.clip(.35+.8*l, .4, 1.05)*w
    return f
def cargo(ctx, col):
    """patch pockets with flaps on the outside of both thighs, cut from the trouser surface so they follow every pose"""
    from mathutils.bvhtree import BVHTree
    o = ctx["worn"]["suit"]; c = coords(o.data); J = ctx["J"]; zt, zb = J["joint-l-upper-leg"][2], J["joint-l-knee"][2]; L = zt-zb; n = _n(o.data); mat = M.cloth(ctx["N"]+"_cargo", col, "plain", rough=.88)
    cen = {s: np.array([J[f"joint-{s}-knee"], J[f"joint-{s}-upper-leg"]]) for s in "lr"}
    T = BVHTree.FromPolygons([Vector(p) for p in c], [p.vertices[:] for p in o.data.polygons])
    for s, sg in (("l", 1), ("r", -1)):
        for nm, z0, z1, h, gro in (("pocket", zb+.10*L, zb+.50*L, .095, .010), ("flap", zb+.42*L, zb+.55*L, .102, .0145)):
            V, G = [], 9
            for j in range(G):
                for i in range(G):
                    z = z0+(z1-z0)*j/(G-1); k = (z-zb)/L; ax = cen[s][0]*(1-k)+cen[s][1]*k; th = (i/(G-1)-.5)*h*2/.085
                    d = Vector((sg*math.cos(th), -math.sin(th)*1.0, 0)); hit = T.ray_cast(Vector((ax[0], ax[1], z))+d*.3, -d); p = hit[0] or Vector((ax[0], ax[1], z))+d*.09
                    e = min(i, G-1-i, j, G-1-j); V.append(p+d*(gro if e else .001))
            q = solid(f"{nm}{s}", V, [(j*G+i, j*G+i+1, (j+1)*G+i+1, (j+1)*G+i) for j in range(G-1) for i in range(G-1)], mat, ctx, None, "upperleg02."+s.upper())
    for at in ():
        pass
def _n(me): a = np.empty(len(me.vertices)*3); me.vertices.foreach_get("normal", a); return a.reshape(-1, 3)
TEE, TN = "male_casualsuit04/", "male_casualsuit04/male_casualsuit04_normal.png"
# ------------------------------------------------ VEER, the hero
def veer_wardrobe(ctx):
    N = ctx["N"]; t = tee_tex("veer.png", "#ece6d8", "#0f6d74", "#5c5b3c", front=[("बिंदास", .060, .165, "#c8331f")], back=[("बिंदास", .070, .120, "#c8331f")], stripes=[(.225, .262, "#0f6d74"), (.272, .286, "#e39a1c"), (.296, .333, "#0f6d74")])
    wear(ctx, "suit", texmat(N+"_suit", t, TN, .85, .2, nstr=1.2)); cargo(ctx, "#56553a"); shoes(ctx, "veer", "shoes05/shoes05_diffuse.png", sneaker("#f1eee6", "#b3261c"))
    w, e = ctx["J"]["joint-l-hand"], ctx["J"]["joint-l-elbow"]; d = Vector(w-e).normalized(); a = d.orthogonal().normalized(); c = d.cross(a)      # red mauli thread on the wrist
    for i, k in enumerate((-.003, .002)): tube(ctx, f"mauli{i}", [Vector(w)-d*(.016+k)+(a*math.cos(q)*.034+c*math.sin(q)*.029) for q in np.linspace(0, 2*math.pi, 28, endpoint=False)], .0024, M.simple(N+"_mauli", M.srgb("#b3121a" if i else "#e0a020"), .8), "lowerarm02.L", True)
    _rco(ctx)
def groom(length, side, must=None, n=12000, rad=.00042, part=.02, back=.9, vol=1.1, wave=.3, recede=.15, beard=None, seed=11):
    def g(ctx):
        sp = ctx["sp"]; short_hair(ctx, n=n, part=part, length=length, side=side, vol=vol, back=back, sweep=.9, recede=recede, hl=.050, wave=wave, seed=seed, stick=.2, rad=rad)
        hm = M.hairmat(ctx["N"]+"_brow", sp["hair"], sp["hair"], sp["grey"]); brows(ctx, hm, n=320, thick=.0056, length=.0105, arch=.36, rad=.00028)
        if must: facial_hair(ctx, must, hm, n=2600, length=.0075, rad=.00028)
        if beard: facial_hair(ctx, "beard", hm, n=5000, length=.0016, rad=.00018)
    return g
VEER = dict(BASE, name="Veer", macro=dict(gender=1.0, age=.40, muscle=.56, weight=.44, proportions=.80, height=.58), head=1.08, eye=1.13, skin="#9a6a48", stubble=.30,
    face={"head/head-oval": .45, "chin/chin-bones-incr": .15, "cheek/l-cheek-bones-incr": .25, "nose/nose-scale-vert-incr": .10, "nose/nose-width1-decr": .15, "nose/nose-point-width-decr": .2, "eyes/l-eye-height2-incr": .25, "mouth/mouth-lowerlip-volume-incr": .25, "eyes/l-eye-bag-decr": .6, "head/head-age-decr": .2},
    assets={"suit": "clothes/male_casualsuit04/male_casualsuit04.mhclo", "shoes": "clothes/shoes05/shoes05.mhclo"}, hide=tee_hide, wardrobe=veer_wardrobe, groom=groom(.062, .012, beard=True))
# ------------------------------------------------ SANDEEP, the second man
def shirt_checks(dst, c1, c2, c3, trouser, shoe):
    def f(a, u, v):
        l = (a@np.array([.3, .59, .11], np.float32))[..., None]; tr = (u > .355) & (u < .715); sh = ((u < .31) & (v < .31)) | ((u > .71) & (u < .885) & (v < .2)); H = u.shape[0]; k = 34
        gx = ((u*k) % 1 < .42).astype(np.float32); gy = ((v*k) % 1 < .42).astype(np.float32); q = (gx+gy)[..., None]/2; line = ((((u*k) % 1 > .68) & ((u*k) % 1 < .76)) | (((v*k) % 1 > .68) & ((v*k) % 1 < .76)))[..., None]
        base = S3(c1)*(1-q)+S3(c2)*q; base = np.where(line, S3(c3), base)*np.clip((l/.27)**.5, .6, 1.12); out = np.where(tr[..., None], S3(trouser)*np.clip((l/.33)**.3, .7, 1.12), base); return np.where(sh[..., None], S3(shoe)*np.clip(l*2.4, .4, 1.5), out)
    return retex("male_casualsuit01/male_casualsuit01_diffuse.png", dst, f)
def sandeep_wardrobe(ctx):
    N = ctx["N"]; wear(ctx, "suit", texmat(N+"_suit", shirt_checks("sandeep.png", "#3f78b8", "#1d3f7c", "#e9e4d4", "#54504a", "#3a2415"), "male_casualsuit01/male_casualsuit01_normal.png", .82, .25, nstr=1.3))
    shoes(ctx, "sandeep", "shoes04/shoes04_diffuse.png", lambda a, u, v: a*np.array([1.9, 1.15, .8], np.float32)+np.array([.05, .02, .01], np.float32)); _rco(ctx)
SANDEEP = dict(BASE, name="Sandeep", macro=dict(gender=1.0, age=.56, muscle=.55, weight=.56, proportions=.62, height=.60), head=1.07, eye=1.08, skin="#85583b", stubble=.45,
    face={"head/head-square": .35, "chin/chin-width-incr": .25, "cheek/l-cheek-bones-incr": .2, "nose/nose-scale-horiz-incr": .25, "nose/nose-width3-incr": .2, "eyebrows/eyebrows-trans-down": .3, "eyes/l-eye-height2-incr": .1},
    assets={"suit": "clothes/male_casualsuit01/male_casualsuit01.mhclo", "shoes": "clothes/shoes04/shoes04.mhclo"}, hide=hide_under(-.125, -.004), wardrobe=sandeep_wardrobe, groom=groom(.040, .011, "moustache", back=1., vol=.8, wave=.1, recede=.4, seed=5))
# ------------------------------------------------ RAJU, the hoarding company's ladder man
def raju_wardrobe(ctx):
    N = ctx["N"]; t = tee_tex("raju.png", "#e2661a", "#e2661a", "#4a4338", back=[("जाहिरात", .062, .17, "#fff3d8")], stripes=[(.25, .28, "#f4e14a")]); wear(ctx, "suit", texmat(N+"_suit", t, TN, .85, .2)); shoes(ctx, "raju", "shoes05/shoes05_diffuse.png", sneaker("#3a3a3a", "#151515"))
    v, top, cen = head_frame(ctx); e, hs = ctx["eyeL"], ctx["sp"]["head"]; y = M.simple(N+"_helmet", M.srgb("#f2c018"), .35); A = 40; rx, ry, z0 = .088*hs, .112*hs, e[2]+.045*hs; H = top-z0+.028; pr = [(1.28, -.006), (1.24, 0), (1.03, .004)]+[(math.cos(q)**.6, H*math.sin(q)) for q in np.linspace(.08, 1.52, 12)]
    V = [Vector((math.sin(2*math.pi*i/A)*rx*k, cen[1]-math.cos(2*math.pi*i/A)*ry*k, z0+z)) for k, z in pr for i in range(A)]; solid("helmet", V, [(j*A+i, j*A+(i+1) % A, (j+1)*A+(i+1) % A, (j+1)*A+i) for j in range(len(pr)-1) for i in range(A)]+[tuple((len(pr)-1)*A+i for i in range(A))], y, ctx, .003); _rco(ctx)
RAJU = dict(BASE, name="Raju", macro=dict(gender=1.0, age=.62, muscle=.5, weight=.6, proportions=.55, height=.52), head=1.08, eye=1.08, skin="#7d5236", stubble=.5, face={"head/head-round": .4, "nose/nose-scale-horiz-incr": .3},
    assets={"suit": "clothes/male_casualsuit04/male_casualsuit04.mhclo", "shoes": "clothes/shoes05/shoes05.mhclo"}, hide=tee_hide, wardrobe=raju_wardrobe, groom=groom(.03, .010, "moustache", n=5000, seed=3))
# ------------------------------------------------ KAKA, who runs the tea stall
def kaka_wardrobe(ctx):
    N = ctx["N"]; wear(ctx, "suit", texmat(N+"_suit", shirt_checks("kaka.png", "#efe9dc", "#e6dfcf", "#e6dfcf", "#b9a98a", "#4a2e1a"), "male_casualsuit01/male_casualsuit01_normal.png", .85, .2, nstr=1.3))
    shoes(ctx, "kaka", "shoes04/shoes04_diffuse.png", lambda a, u, v: a*np.array([1.9, 1.15, .8], np.float32)+np.array([.05, .02, .01], np.float32))
    v, top, cen = head_frame(ctx); e, hs = ctx["eyeL"], ctx["sp"]["head"]; rx, ry, z0 = .083*hs, .106*hs, e[2]+.068*hs; A = 36; H = top-z0+.020; pr = [(1.0, 0), (1.06, .004), (1.05, H*.55), (.90, H*.92), (.5, H*1.02), (.05, H*1.03)]      # white Gandhi topi
    V = [Vector((math.sin(2*math.pi*i/A)*rx*k*1.05, cen[1]-math.cos(2*math.pi*i/A)*ry*k*1.05, z0+z+.018*math.cos(2*math.pi*i/A)*(-1))) for k, z in pr for i in range(A)]; solid("topi", V, [(j*A+i, j*A+(i+1) % A, (j+1)*A+(i+1) % A, (j+1)*A+i) for j in range(len(pr)-1) for i in range(A)]+[tuple((len(pr)-1)*A+i for i in range(A))], M.cloth(N+"_topi", "#f4f0e6", "plain", rough=.9), ctx, .003); _rco(ctx)
KAKA = dict(SANDEEP, name="Kaka", hair="#5a5652", hair_tip="#8a8680", grey=.6, macro=dict(gender=1.0, age=.78, muscle=.42, weight=.62, proportions=.5, height=.50), skin="#7a4f34", face={"head/head-round": .5, "nose/nose-scale-horiz-incr": .35, "cheek/l-cheek-bones-incr": .2}, wardrobe=kaka_wardrobe, groom=groom(.022, .008, "moustache", n=4000, back=1., vol=.5, recede=.5, seed=8))
CAST = dict(Kaka=KAKA, Veer=VEER, Sandeep=SANDEEP, Raju=RAJU)
def main(n):
    from lib.characters import build
    bpy.context.scene.render.engine = 'CYCLES'; build(CAST[n]); d = HERE+'/../assets/build'; os.makedirs(d, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'{d}/{n}.blend'), compress=True); print('BUILT', n, flush=True)
if __name__ == '__main__': main(sys.argv[1])
