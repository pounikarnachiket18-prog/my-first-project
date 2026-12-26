"""Paints the jumbo's livery sheets: colour, height and lit windows. usage: python paint.py"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from shape import *
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = R + "/assets/gen/"; B = os.path.dirname(R) + "/konkan_aviation/assets/brand/"; os.makedirs(G, exist_ok=True); Image.MAX_IMAGE_PIXELS = None
RED = (176, 6, 16); DRED = (112, 4, 12); WHT = (240, 240, 238); GOLD = (214, 150, 48); GRY = (168, 173, 180); rng = np.random.default_rng(3)
F = lambda s, w="Bold": ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", s)
def cloud(w, h, sx, sy=None): a = rng.random((max(2, h // (sy or sx)), max(2, w // sx))); return np.asarray(Image.fromarray((a * 255).astype('uint8')).resize((w, h), Image.BICUBIC), float) / 255
def weather(im, amt=.05, streak=.06):
    a = np.asarray(im, float); h, w = a.shape[:2]; n = .5 * cloud(w, h, 300) + .3 * cloud(w, h, 70) + .2 * cloud(w, h, 14); s = np.clip(cloud(w, h, 260, 9) - .62, 0, 1); a = a * (1 - amt / 2 + amt * (n - .5) - streak * s)[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
logoH = Image.open(B + "jki_logo_white_horizontal.png"); lv = Image.open(B + "jki_logo_white.png"); brain = lv.crop((0, 0, lv.width, int(lv.height * .58))); brain = brain.crop(brain.getbbox())
def tint(l, c): o = Image.new("RGBA", l.size, (*c, 255)); o.putalpha(l.getchannel("A")); return o
def put(im, l, cx, cy, w, rot=0, sy=1.):
    l = l.resize((int(w), int(w * l.height / l.width * sy)), Image.LANCZOS); l = l.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else l; im.paste(l, (int(cx - l.width / 2), int(cy - l.height / 2)), l)
PX = 160; W, H = int((U1 - U0) * PX), int((V1 - V0) * PX); DOORS = (26.2, 14.6, 2.0, -10.2, -22.0); ZW = .62
def side(right):
    X = (lambda x: (x - U0) * PX) if right else (lambda x: W - (x - U0) * PX); Z = lambda z: (V1 - z) * PX
    im = Image.new("RGB", (W, H), WHT); d = ImageDraw.Draw(im); hm = Image.new("L", (W, H), 128); hd = ImageDraw.Draw(hm); lit = Image.new("RGB", (W, H), 0); ld = ImageDraw.Draw(lit)
    xs = np.linspace(33, -37, 300); up = lambda x: 1.0 * np.clip((-x - 8) / 22, 0, 1) ** 1.6
    d.polygon([(X(x), Z(-1.62 + 3.4 * up(x))) for x in xs] + [(X(-37), Z(-4)), (X(33), Z(-4))], fill=GRY)      # metal belly
    # red sweep that climbs from the belly line into the tail
    lo = lambda x: -1.62 + 3.4 * up(x); hi = lambda x: -.98 + 1.1 * np.clip((-x + 2) / 14, 0, 1) ** 1.5 + 8 * np.clip((-x - 13) / 20, 0, 1) ** 1.35
    d.polygon([(X(x), Z(hi(x))) for x in xs] + [(X(x), Z(lo(x))) for x in xs[::-1]], fill=RED)
    d.line([(X(x), Z(hi(x) + .13)) for x in xs], fill=GOLD, width=int(.13 * PX), joint="curve"); d.line([(X(x), Z(lo(x) - .02)) for x in xs], fill=DRED, width=int(.07 * PX), joint="curve")
    put(im, tint(logoH, RED), X(8.0), Z(1.98), 11.6 * PX); f = F(74, "Medium"); d.text((X(-24.6), Z(2.72)), "KK-747", font=f, fill=WHT, anchor="mm")
    line = (188, 190, 193)
    for x in np.arange(-33, 31, 2.54): hd.line([(X(x), 0), (X(x), H)], fill=70, width=4); d.line([(X(x), 0), (X(x), H)], fill=None, width=0)
    sh = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(sh)
    for x in np.arange(-33, 31, 2.54): sd.line([(X(x), 0), (X(x), H)], fill=46, width=3)
    for z in (4.1, 2.75, 1.25, -.35, -1.5, -2.6): sd.line([(0, Z(z)), (W, Z(z))], fill=34, width=3); hd.line([(0, Z(z)), (W, Z(z))], fill=86, width=4)
    im.paste((60, 62, 66), (0, 0), sh)
    def window(x, z, w=.27, h=.39, p=.80):
        q = [X(x) - w / 2 * PX, Z(z) - h / 2 * PX, X(x) + w / 2 * PX, Z(z) + h / 2 * PX]; o = .055 * PX; d.rounded_rectangle([q[0] - o, q[1] - o, q[2] + o, q[3] + o], .15 * PX, fill=(150, 153, 158)); d.rounded_rectangle(q, .11 * PX, fill=(16, 18, 24)); hd.rounded_rectangle(q, .11 * PX, fill=40)
        if rng.random() < p:
            g = rng.uniform(.55, 1.); sh_ = rng.choice([0, 0, 0, .35, .6]); c = tuple(int(v * g) for v in (255, 206, 138)); ld.rounded_rectangle([q[0], q[1] + sh_ * h * PX, q[2], q[3]], .10 * PX, fill=c)
    for x in np.arange(-26.5, 28.2, .508):
        if min(abs(x - q) for q in DOORS) > .85: window(x, ZW)
    for x in np.arange(12.6, 24.6, .508):
        if abs(x - 19.4) > .8: window(x, 3.28, .25, .34)
    for x in DOORS:
        q = [min(X(x - .53), X(x + .53)), Z(1.42), max(X(x - .53), X(x + .53)), Z(-.52)]; d.rounded_rectangle(q, .16 * PX, outline=(120, 123, 128), width=6); hd.rounded_rectangle(q, .16 * PX, outline=20, width=8); window(x, .72, .2, .3, .5); d.rounded_rectangle([X(x) - .13 * PX, Z(.30), X(x) + .13 * PX, Z(.22)], 4, fill=(130, 133, 138))
    q = [min(X(18.9), X(19.9)), Z(4.02), max(X(18.9), X(19.9)), Z(2.42)]; d.rounded_rectangle(q, .16 * PX, outline=(120, 123, 128), width=6); hd.rounded_rectangle(q, .16 * PX, outline=20, width=8)
    for a, b in ((15.5, 19.), (-14.5, -11.5)):              # cargo doors
        q = [min(X(a), X(b)), Z(-1.0), max(X(a), X(b)), Z(-2.7)]; d.rounded_rectangle(q, .12 * PX, outline=(110, 112, 118), width=5); hd.rounded_rectangle(q, .12 * PX, outline=20, width=8)
    n = "R" if right else "L"; weather(im).save(G + f"body_{n}.png"); hm.filter(ImageFilter.GaussianBlur(1.5)).save(G + f"body_{n}_h.png"); lit.filter(ImageFilter.GaussianBlur(1.2)).save(G + f"body_{n}_lit.png")
side(True); side(False)
# wing sheet: u = span fraction, v around the section (0 upper trailing edge, .5 leading edge, 1 lower trailing edge)
def wing():
    w, h = 6144, 3072; im = Image.new("RGB", (w, h), (178, 183, 190)); d = ImageDraw.Draw(im); hm = Image.new("L", (w, h), 128); hd = ImageDraw.Draw(hm); U = lambda y: (y - 1.2) / (SEMI - 1.2) * w
    d.rectangle([0, .10 * h, w, .43 * h], fill=(196, 199, 203)); d.rectangle([0, .455 * h, w, .545 * h], fill=(206, 209, 213))
    def seam(a, b, t=5): d.line([a, b], fill=(98, 102, 108), width=t); hd.line([a, b], fill=20, width=t + 3)
    for v in (.115, .172, .43, .545, .885): seam((0, v * h), (w, v * h))
    for v in (.24, .31, .37, .62, .70, .78): d.line([(0, v * h), (w, v * h)], fill=(160, 164, 170), width=3); hd.line([(0, v * h), (w, v * h)], fill=88, width=4)
    for y in np.arange(3, 29.5, 1.35): d.line([(U(y), 0), (U(y), h)], fill=(160, 164, 170), width=3); hd.line([(U(y), 0), (U(y), h)], fill=88, width=4)
    for y in (4.2, 9.9, 13., 19.6, 23.6, 28.6): seam((U(y), 0), (U(y), .172 * h)); seam((U(y), .885 * h), (U(y), h))
    for y in np.arange(6., 19., 2.15): seam((U(y), .115 * h), (U(y), .172 * h))
    for y in np.arange(5, 29, 2.9): seam((U(y), .43 * h), (U(y), .545 * h), 4)
    d.rectangle([U(28.4), 0, U(28.9), h], fill=RED); d.rectangle([U(28.95), 0, U(29.1), h], fill=GOLD)
    f = F(30, "Medium")
    for y in range(5, 28, 4): d.text((U(y), .196 * h), "NO STEP", font=f, fill=(150, 40, 40), anchor="mm")
    weather(im, .10, .16).save(G + "wing.png"); hm.filter(ImageFilter.GaussianBlur(1.5)).save(G + "wing_h.png")
wing()
# fin sheet: side view, x -36..-18 (u), z 2..15 (v); drawn nose to the right
def fin():
    p = 200; w, h = 18 * p, 13 * p; im = Image.new("RGB", (w, h), RED); d = ImageDraw.Draw(im); X = lambda x: (x + 36) * p; Z = lambda z: (15 - z) * p
    a = np.asarray(im, float); g = np.linspace(1.12, .72, h)[:, None, None]; im = Image.fromarray(np.clip(a * g, 0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    d.line([(X(-30.4), Z(3)), (X(-34.6), Z(14.4))], fill=(70, 3, 8), width=7); [d.line([(X(-36), Z(z)), (X(-29.5 - (z - 3) * .37), Z(z))], fill=(70, 3, 8), width=5) for z in (6.2, 10.4)]
    m = im.transpose(Image.FLIP_LEFT_RIGHT); put(im, brain, X(-29.6), Z(9.0), 4.7 * p); put(m, brain, w - X(-29.6), Z(9.0), 4.7 * p); weather(im, .06).save(G + "fin_R.png"); weather(m, .06).transpose(Image.FLIP_LEFT_RIGHT).save(G + "fin_L.png")
fin()
# nacelle sheet: u around, v along
im = Image.new("RGB", (4096, 1536), WHT); d = ImageDraw.Draw(im); d.rectangle([0, 0, 4096, 150], fill=(200, 203, 208)); d.rectangle([0, 1180, 4096, 1536], fill=RED); d.rectangle([0, 1140, 4096, 1172], fill=GOLD)
for v in (150, 640, 1130): d.line([(0, v), (4096, v)], fill=(120, 124, 130), width=5)
for u in (0, 2048): d.line([(u, 150), (u, 1536)], fill=(140, 144, 150), width=4)
for c, op in ((1024, Image.TRANSPOSE), (3072, Image.TRANSVERSE)): l = tint(brain, RED).resize((500, 760), Image.LANCZOS).transpose(op); im.paste(l, (c - l.width // 2, 660 - 0), l)   # sheet is seen sideways on the cowl
weather(im, .06, .12).save(G + "nacelle.png"); print("painted")
