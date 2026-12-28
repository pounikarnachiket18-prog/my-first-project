"""Paint for the red biplane: fuselage sides, wing sunburst, fin. usage: livery.py (any python with Pillow and numpy)"""
import os, numpy as np
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = H + "/textures/"; LOGO = Image.open(os.path.dirname(H) + "/konkan_aviation/assets/brand/jki_logo_white_horizontal.png").convert("RGBA")
RED, CREAM, NAVY = (168, 14, 16), (240, 226, 194), (16, 24, 52)
def logo(im, c, w, col=(255, 255, 255), rot=0):
    l = LOGO.resize((w, round(w * LOGO.height / LOGO.width)), Image.LANCZOS); q = Image.new("RGBA", l.size, (*col, 255)); q.putalpha(l.getchannel("A")); q = q.rotate(rot, expand=True, resample=Image.BICUBIC); im.paste(q, (round(c[0] - q.width / 2), round(c[1] - q.height / 2)), q)
def wear(im, seed, k=9):
    r = np.random.default_rng(seed); a = np.asarray(im, float); h, w = a.shape[:2]; n = np.asarray(Image.fromarray((r.random((h // 24 + 1, w // 24 + 1)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255 - .5; Image.fromarray((a + n[..., None] * k * 2 + r.normal(0, 1.6, (h, w, 1))).clip(0, 255).astype(np.uint8)).save(im.name)
# fuselage: x from -4.8 to 2.0 m, z from -.7 to .6 m
W, Hh = 4080, 780; X = lambda x: (x + 4.8) / 6.8 * W; Z = lambda z: (1 - (z + .7) / 1.3) * Hh
for side in "RL":
    f = (lambda x: X(x)) if side == "R" else (lambda x: W - X(x)); im = Image.new("RGB", (W, Hh), RED); d = ImageDraw.Draw(im); P = lambda *p: [(f(x), Z(z)) for x, z in p]
    d.polygon(P((2, .235), (.2, .235), (-2.4, .185), (-4.7, .10), (-4.7, .03), (-2.4, -.105), (.2, -.215), (2, -.235)), fill=CREAM); d.polygon(P((2, .20), (.2, .20), (-2.4, .152), (-4.7, .085), (-4.7, .045), (-2.4, -.072), (.2, -.18), (2, -.20)), fill=NAVY)
    logo(im, (f(-1.80), Z(.022)), 880); logo(im, (f(.62), Z(.0)), 900)
    for x in (1.28, .55): d.line(P((x, .6), (x, -.7)), fill=(96, 8, 10), width=5)
    for x in np.arange(-4.4, -.2, .42): d.line(P((x, .6), (x, -.7)), fill=(150, 12, 14), width=3)
    im.name = T + f"side_{side}.png"; wear(im, ord(side))
# wing: u along the span (root to tip), v around the section (0 trailing edge top, .5 leading edge, 1 trailing edge below)
W, Hh = 3072, 2048
for nm in ("upR", "upL", "loL", "loR"):
    im = Image.new("RGB", (W, Hh), RED); d = ImageDraw.Draw(im); top = nm[:2] == "up"
    if top:
        for k in range(7):                      # rays that open from the leading edge at the root towards the tip
            a0, a1 = [np.radians(4 + (k + e) * 12.4) for e in (.0, .5)]; o = (-60, Hh * .47); L = 6000; d.polygon([o, (o[0] + L * np.cos(a0), o[1] - L * np.sin(a0)), (o[0] + L * np.cos(a1), o[1] - L * np.sin(a1))], fill=CREAM)
        d.rectangle((0, Hh * .5, W, Hh), fill=RED)
    d.rectangle((0, Hh * .47, W, Hh * .53), fill=NAVY if top else RED); d.rectangle((W * .955, 0, W, Hh), fill=NAVY)
    if not top: d.rectangle((W * .91, 0, W * .94, Hh), fill=CREAM)
    im = im.transpose(Image.FLIP_TOP_BOTTOM)          # v grows upwards in the mesh
    if not top:                                       # read from below with the nose up
        l = Image.new("RGB", (2000, 340), RED); logo(l, (1000, 170), 1900); l = l.transpose(Image.FLIP_TOP_BOTTOM); l = l if nm == "loL" else l.transpose(Image.FLIP_LEFT_RIGHT); im.paste(l, (round(W * .13), round(Hh * .10)))
    im.name = T + f"wing_{nm}.png"; wear(im, 3)
im = Image.new("RGB", (900, 900), RED); d = ImageDraw.Draw(im)
for k in range(5): y = 120 + k * 150; d.polygon([(0, y), (900, y - 60), (900, y + 10), (0, y + 70)], fill=CREAM if k % 2 == 0 else NAVY)
im.name = T + "fin.png"; wear(im, 5)
# round sleeve badge: navy cloth, cream stitched edge, the stacked logo in white
N = 1024; im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((8, 8, N - 8, N - 8), fill=(*CREAM, 255)); d.ellipse((62, 62, N - 62, N - 62), fill=(*NAVY, 255)); d.ellipse((92, 92, N - 92, N - 92), outline=(*RED, 255), width=12)
l = Image.open(os.path.dirname(H) + "/konkan_aviation/assets/brand/jki_logo_white.png").convert("RGBA"); l = l.crop(l.getchannel("A").getbbox()); w = 700; l = l.resize((w, round(w * l.height / l.width)), Image.LANCZOS); q = Image.new("RGBA", l.size, (255, 255, 255, 255)); q.putalpha(l.getchannel("A")); im.paste(q, ((N - w) // 2, (N - l.height) // 2), q)
im.save(T + "badge.png")
