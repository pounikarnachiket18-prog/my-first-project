"""Compositing pass: rendered frames (720x1280) -> final 1080x1920 frames -> H.264 with the reference audio.

    /root/bpyenv/bin/python tools/composite.py            # every rendered frame, then encode
    FRAMES=0-120 NOENCODE=1 /root/bpyenv/bin/python tools/composite.py

Adds: Maharashtra route-map intro (0-1.4 s), road-layer cutaway labels, crash / fix markers, the
keep-distance cue and the end card. No on-screen logo (the user wants it only on the car's number
plate); SCREEN_LOGO=1 brings back the top-left watermark and end-card logo.

Map outlines: Natural Earth 1:50m admin-1 (public domain). The route line is stylised: it runs
through the districts the expressway serves, not along its surveyed alignment.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json, os, glob, math, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "renders/frames")
OUT = os.path.join(ROOT, "renders/final")
W, H = 1080, 1920
FPS = 30
N = 2380
F_MR = os.path.join(ROOT, "assets/fonts/Mukta-ExtraBold.ttf")
F_MR_SB = os.path.join(ROOT, "assets/fonts/Mukta-Bold.ttf")
F_EN = os.path.join(ROOT, "assets/fonts/Poppins-ExtraBold.ttf")
F_EN_SB = os.path.join(ROOT, "assets/fonts/Poppins-SemiBold.ttf")
RED = (214, 30, 36)
GREEN = (30, 185, 85)
WHITE = (255, 255, 255)
INK = (18, 22, 30)
MAP_END, MAP_FADE = 30, 42            # map holds to frame 30, then zooms and dissolves into the render
END0 = 2332                           # end card from here (last ~1.6 s)
MAP_INTRO = os.environ.get("MAP_INTRO") == "1"       # off: user asked to remove the opening map
SCREEN_LOGO = os.environ.get("SCREEN_LOGO") == "1"   # off: logo only on the number plate (user's choice)

_fonts = {}


def font(path, px):
    key = (path, int(px))
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, int(px), layout_engine=ImageFont.Layout.RAQM)
    return _fonts[key]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def text(d, xy, s, f, fill, anchor="la", lang=None, stroke=0, stroke_fill=None):
    kw = {"language": lang} if lang else {}
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill, **kw)


# ----------------------------------------------------------------------------------------- logo
def logo_image(width):
    path = os.environ.get("JKI_LOGO") or os.path.join(ROOT, "assets/brand/jki_logo_white.png")
    if path and os.path.exists(path):
        # the user's logo, white on transparent; a soft dark shadow keeps it readable on sky/grass
        lg = Image.open(path).convert("RGBA")
        s = width / lg.width
        lg = lg.resize((int(lg.width * s), int(lg.height * s)), Image.LANCZOS)
        pad = max(4, width // 30)
        out = Image.new("RGBA", (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0))
        sh = Image.new("RGBA", lg.size, (0, 0, 0, 0))
        sh.putalpha(lg.getchannel("A").point(lambda v: int(v * 0.55)))
        out.alpha_composite(sh, (pad + max(1, width // 150), pad + max(1, width // 150)))
        out = out.filter(ImageFilter.GaussianBlur(max(1.5, width / 110)))
        out.alpha_composite(lg, (pad, pad))
        return out
    # stand-in badge (same design as the number plate) until the real artwork is supplied
    w, h = width, int(width * 0.28)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(h * 0.22), fill=(192, 1, 15, 235))
    d.rounded_rectangle([4, 4, w - 5, h - 5], radius=int(h * 0.2), outline=(255, 255, 255, 255), width=max(2, h // 22))
    r = int(h * 0.3)
    cx, cy = int(h * 0.55), h // 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=WHITE, width=max(2, h // 16))
    d.line([cx, cy - r + 4, cx, cy + r - 4], fill=WHITE, width=max(2, h // 20))
    f = font(F_EN, h * 0.42)
    text(d, (int(h * 1.0) + (w - int(h * 1.0)) // 2, h // 2), "Just KnowIt", f, WHITE, anchor="mm")
    return im


# ----------------------------------------------------------------------------------------- map intro
ROUTE = [  # (lon, lat): districts the expressway passes, Nagpur -> Thane (stylised line)
    (79.09, 21.15), (78.60, 20.74), (77.95, 20.70), (77.49, 20.48), (76.57, 20.15), (75.88, 19.84),
    (75.34, 19.88), (74.48, 19.77), (74.00, 19.85), (73.56, 19.70), (73.10, 19.30)]
NAGPUR, MUMBAI = (79.09, 21.15), (72.88, 19.08)


class MapIntro:
    def __init__(self):
        geo = json.load(open(os.path.join(ROOT, "assets/map/maharashtra_region.json")))
        self.geo = {k: v for k, v in geo.items() if not k.startswith("_")}
        mh = self.geo["Maharashtra"][0]
        xs, ys = [p[0] for p in mh], [p[1] for p in mh]
        self.c = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2 + 0.2)
        self.k = math.cos(math.radians(self.c[1]))
        self.scale = (W * 0.86) / ((max(xs) - min(xs)) * self.k)
        self.base = self._draw_base()

    def xy(self, lon, lat, s=None):
        s = s or self.scale
        return (W / 2 + (lon - self.c[0]) * self.k * s, H * 0.47 - (lat - self.c[1]) * s)

    def _draw_base(self):
        im = Image.new("RGB", (W, H), (14, 52, 78))
        d = ImageDraw.Draw(im)
        for y in range(H):              # soft vertical gradient
            t = y / H
            d.line([(0, y), (W, y)], fill=(int(12 + 10 * t), int(46 + 18 * t), int(72 + 14 * t)))
        for name, polys in self.geo.items():
            if name == "Maharashtra":
                continue
            for poly in polys:
                d.polygon([self.xy(*p) for p in poly], fill=(34, 84, 104), outline=(60, 116, 136))
        for poly in self.geo["Maharashtra"]:
            pts = [self.xy(*p) for p in poly]
            sh = [(x + 10, y + 14) for x, y in pts]
            d.polygon(sh, fill=(8, 30, 46))
            d.polygon(pts, fill=(244, 196, 84), outline=(255, 236, 170))
            d.line(pts + [pts[0]], fill=(255, 240, 190), width=4)
        text(d, (W / 2, 210), "महाराष्ट्र", font(F_MR, 96), WHITE, anchor="mm", lang="mr")
        text(d, (W / 2, 300), "MAHARASHTRA", font(F_EN_SB, 40), (200, 226, 240), anchor="mm")
        return im

    def _route_pts(self):
        # Catmull-Rom through the district points
        P = [self.xy(*p) for p in ROUTE]
        P = [P[0]] + P + [P[-1]]
        out = []
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            for k in range(12):
                t = k / 12
                out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                        + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(2)))
        out.append(P[-2])
        return out

    def frame(self, f):
        im = self.base.copy()
        d = ImageDraw.Draw(im)
        pts = self._route_pts()
        prog = ease((f - 4) / 20.0)
        n = max(2, int(len(pts) * prog))
        if prog > 0:
            d.line(pts[:n], fill=(150, 20, 24), width=22, joint="curve")
            d.line(pts[:n], fill=RED, width=14, joint="curve")
            hx, hy = pts[n - 1]
            d.ellipse([hx - 16, hy - 16, hx + 16, hy + 16], fill=WHITE, outline=RED, width=6)
        for (lon, lat), mr, en, side in ((NAGPUR, "नागपूर", "Nagpur", 1), (MUMBAI, "मुंबई", "Mumbai", -1)):
            x, y = self.xy(lon, lat)
            d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=INK, outline=WHITE, width=7)
            a = ease((f - (2 if side > 0 else 20)) / 6.0)
            if a > 0:
                ty = y - 70 if side > 0 else y + 64
                text(d, (x, ty), mr, font(F_MR, 64), WHITE, anchor="mm", lang="mr", stroke=6, stroke_fill=INK)
                text(d, (x, ty + (44 if side > 0 else 48)), en, font(F_EN_SB, 30), WHITE, anchor="mm", stroke=4,
                     stroke_fill=INK)
        a = ease((f - 14) / 8.0)
        if a > 0:
            box_y = int(H * 0.73)
            d.rounded_rectangle([W / 2 - 330, box_y, W / 2 + 330, box_y + 190], radius=30, fill=(255, 255, 255))
            text(d, (W / 2, box_y + 66), "समृद्धी महामार्ग", font(F_MR, 76), INK, anchor="mm", lang="mr")
            text(d, (W / 2, box_y + 142), "SAMRUDDHI MAHAMARG  ·  701 km", font(F_EN, 34), RED, anchor="mm")
        return im


# ----------------------------------------------------------------------------------------- overlays
LAYERS = [("काँक्रीट पृष्ठभाग", "Pavement Quality Concrete (PQC)"),
          ("ड्राय लीन काँक्रीट", "Dry Lean Concrete (DLC)"),
          ("खडीचा उप-आधार", "Granular Sub-base (GSB)"),
          ("मूळ माती थर", "Subgrade (compacted soil)")]


def load_anchors():
    A = {}
    for p in glob.glob(os.path.join(ROOT, "renders/overlay/anchors_*.json")):
        for fg, keys in json.load(open(p)).items():
            A.setdefault(int(fg), {}).update(keys)
    return A


def runs(A):
    """first frame of each contiguous run of an anchor key, for animating markers in"""
    start = {}
    for fg in sorted(A):
        for k in A[fg]:
            if not (fg - 1 in A and k in A[fg - 1]):
                start[(k, fg)] = fg
    first = {}
    for fg in sorted(A):
        for k in A[fg]:
            s = fg
            while s - 1 in A and k in A[s - 1]:
                s -= 1
            first[(k, fg)] = s
    return first


def to_px(a):
    x, y, z = a
    return x * W, (1 - y) * H, z


def warn_marker(ov, x, y, s):
    d = ImageDraw.Draw(ov)
    r = 78 * s
    tri = [(x, y - r), (x + r * 0.95, y + r * 0.7), (x - r * 0.95, y + r * 0.7)]
    d.polygon([(px + 6, py + 8) for px, py in tri], fill=(0, 0, 0, 90))
    d.polygon(tri, fill=RED + (255,))
    inner = [(x, y - r * 0.62), (x + r * 0.62, y + r * 0.48), (x - r * 0.62, y + r * 0.48)]
    d.polygon(inner, fill=WHITE + (255,))
    text(d, (x, y + r * 0.12), "!", font(F_EN, max(8, 74 * s)), RED + (255,), anchor="mm")


def ok_marker(ov, x, y, s):
    d = ImageDraw.Draw(ov)
    r = 66 * s
    d.ellipse([x - r + 6, y - r + 8, x + r + 6, y + r + 8], fill=(0, 0, 0, 90))
    d.ellipse([x - r, y - r, x + r, y + r], fill=GREEN + (255,), outline=WHITE + (255,), width=max(2, int(8 * s)))
    d.line([(x - r * 0.45, y + r * 0.02), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)],
           fill=WHITE + (255,), width=max(3, int(16 * s)), joint="curve")


def keep_distance(ov, x, y, a):
    d = ImageDraw.Draw(ov)
    al = int(255 * a)
    w = 360
    by = y - 170
    d.rounded_rectangle([x - w / 2, by - 58, x + w / 2, by + 58], radius=26, fill=(255, 205, 40, al))
    text(d, (x, by - 18), "सुरक्षित अंतर ठेवा", font(F_MR, 44), INK + (al,), anchor="mm", lang="mr")
    text(d, (x, by + 30), "KEEP SAFE DISTANCE", font(F_EN, 24), INK + (al,), anchor="mm")
    d.line([(x, by + 58), (x, y - 20)], fill=(255, 205, 40, al), width=6)
    for sx in (-1, 1):                   # double-headed gap arrow
        d.line([(x - 70, y), (x + 70, y)], fill=(255, 205, 40, al), width=8)
        d.polygon([(x + sx * 92, y), (x + sx * 64, y - 18), (x + sx * 64, y + 18)], fill=(255, 205, 40, al))


def layer_labels(ov, anchors, a):
    d = ImageDraw.Draw(ov)
    al = int(255 * a)
    for i, (mr, en) in enumerate(LAYERS):
        k = f"layer_{i}"
        if k not in anchors:
            continue
        x, y, z = to_px(anchors[k])
        if z <= 0:
            continue
        lx, ly = 70, 1020 + i * 150
        d.line([(lx + 470, ly + 40), (x, y)], fill=(255, 255, 255, al), width=4)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 255, 255, al))
        d.rounded_rectangle([lx, ly - 8, lx + 470, ly + 100], radius=18, fill=(18, 22, 30, int(al * 0.82)))
        text(d, (lx + 22, ly + 30), mr, font(F_MR, 46), (255, 214, 90, al), anchor="lm", lang="mr")
        text(d, (lx + 22, ly + 76), en, font(F_EN_SB, 24), (255, 255, 255, al), anchor="lm")


# ----------------------------------------------------------------------------------------- main
def upscale(im):
    im = im.resize((W, H), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=55, threshold=2))


def compose(f, intro, A, first, logo, logo_big):
    src = os.path.join(SRC, f"f{f:04d}.png")
    if not os.path.exists(src):
        return None
    im = upscale(Image.open(src).convert("RGB"))
    if MAP_INTRO and f < MAP_FADE:
        m = intro.frame(f)
        if f >= MAP_END:                 # push into the map, dissolve into the aerial
            t = ease((f - MAP_END) / (MAP_FADE - MAP_END))
            z = 1 + 2.5 * t
            cx, cy = intro.xy(77.3, 20.3)
            cw, ch = W / z, H / z
            box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
            m = m.crop(tuple(int(v) for v in box)).resize((W, H), Image.LANCZOS)
            im = Image.blend(m, im, t)
        else:
            im = m
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    anchors = A.get(f, {})
    for k, a in anchors.items():
        x, y, z = to_px(a)
        if z <= 0 or not (-200 < x < W + 200 and -200 < y < H + 200):
            continue
        age = f - first.get((k, f), f)
        pop = ease(age / 5.0)
        s = pop * (1.0 + 0.08 * math.sin(age * 0.6))
        if k == "crash":
            warn_marker(ov, x, y - 90, max(s, 0.01))
        elif k == "fix":
            ok_marker(ov, x, y - 80, max(s, 0.01))
        elif k == "keepdist":
            keep_distance(ov, x, y, pop)
    if any(k.startswith("layer_") for k in anchors):
        age = f - min(first.get((k, f), f) for k in anchors if k.startswith("layer_"))
        end = max(g for g in A if any(k.startswith("layer_") for k in A[g]))
        layer_labels(ov, anchors, ease(age / 8.0) * ease((end - f) / 6.0 + 0.01))
    # on-screen logo is off: the user wants a clean frame, logo only on the car's number plate
    if SCREEN_LOGO and f >= 12 and f < END0 + 10:
        la = ease((f - 12) / 8.0) * (1 - ease((f - END0) / 10.0))
        lg = logo.copy()
        lg.putalpha(lg.getchannel("A").point(lambda v: int(v * la)))
        ov.alpha_composite(lg, (42, 64))
    im = im.convert("RGBA")
    im.alpha_composite(ov)
    if f >= END0:                        # end card over the night grid
        t = ease((f - END0) / 14.0)
        dim = Image.new("RGBA", (W, H), (8, 12, 22, int(200 * t)))
        im.alpha_composite(dim)
        card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        y0 = H * 0.46
        if SCREEN_LOGO:
            lg = logo_big.copy()
            lg.putalpha(lg.getchannel("A").point(lambda v: int(v * t)))
            card.alpha_composite(lg, ((W - lg.width) // 2, int(H * 0.40)))
            y0 = H * 0.40 + lg.height + 20
        d = ImageDraw.Draw(card)
        al = int(255 * ease((f - END0 - 8) / 12.0))
        text(d, (W / 2, y0 + 70), "समृद्धी महामार्ग", font(F_MR, 70), (255, 214, 90, al), anchor="mm", lang="mr")
        text(d, (W / 2, y0 + 140), "Nagpur – Mumbai  ·  701 km", font(F_EN_SB, 36), (255, 255, 255, al), anchor="mm")
        im.alpha_composite(card)
    return im.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = os.environ.get("FRAMES")
    frames = range(N)
    if rng:
        a, b = rng.split("-")
        frames = range(int(a), int(b) + 1)
    intro = MapIntro()
    A = load_anchors()
    first = runs(A)
    logo, logo_big = logo_image(300), logo_image(720)
    done = 0
    for f in frames:
        dst = os.path.join(OUT, f"f{f:04d}.jpg")
        if os.path.exists(dst) and not os.environ.get("FORCE"):
            done += 1
            continue
        im = compose(f, intro, A, first, logo, logo_big)
        if im is None:
            continue
        im.save(dst, quality=93)
        done += 1
    print("composited", done, "frames")
    if done == N and not os.environ.get("NOENCODE"):
        mp4 = os.path.join(ROOT, "renders/samruddhi_just_know_it.mp4")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(OUT, "f%04d.jpg"),
               "-i", os.path.join(ROOT, "reference/reference.mp4"), "-map", "0:v", "-map", "1:a",
               "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
               "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4]
        subprocess.run(cmd, check=True)
        print(mp4)


if __name__ == "__main__":
    main()
