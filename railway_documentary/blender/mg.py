"""Kinetic-typography motion graphics for the 45 s cut.

Elements: fly-in letters, typewriter with blinking cursor, red highlight-box "punch" with an RGB glitch,
strike-through, progress bar, confetti (ambient drift + bursts), and the "+ follow" pill with the logo.
Every element is drawn onto a transparent 1080x1920 RGBA overlay for time t (seconds).
"""
import math
import os
import random
import unicodedata
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
RED = (222, 28, 36)
WHITE = (255, 255, 255)
CONF = [RED, (37, 99, 235), (250, 204, 21), (255, 255, 255), (16, 185, 129), (139, 92, 246)]
_fonts = {}


def F(size, weight="ExtraBold"):
    k = (size, weight)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(os.path.join(ROOT, "fonts", "Poppins-%s.ttf" % weight), size,
                                       layout_engine=ImageFont.Layout.RAQM)
    return _fonts[k]


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def back(x, s=1.9):
    x = clamp(x)
    x -= 1
    return 1 + x * x * ((s + 1) * x + s)


def clusters(text):
    """Split into grapheme-like clusters so Devanagari conjuncts and matras stay together."""
    out = []
    for ch in text:
        if out and (unicodedata.category(ch) in ("Mn", "Mc") or out[-1].endswith("्") or ch == "़"):
            out[-1] += ch
        else:
            out.append(ch)
    return out


# ------------------------------------------------------------------ element images
def text_img(text, size, fill=WHITE, box=None, pad=26, weight="ExtraBold", maxw=980):
    """Tight RGBA image of `text`; with box=(r,g,b) the text sits on a rounded highlight box."""
    f = F(size, weight)
    tmp = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    b = tmp.textbbox((0, 0), text, font=f)
    while b[2] - b[0] + 2 * pad > maxw and size > 40:
        size -= 6
        f = F(size, weight)
        b = tmp.textbbox((0, 0), text, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    bx = 30 if box else 0
    by = 16 if box else 0
    im = Image.new("RGBA", (tw + 2 * (pad + bx), th + 2 * (pad + by)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if box:
        d.rounded_rectangle((pad, pad, im.width - pad, im.height - pad), 18, fill=box + (255,))
    d.text((pad + bx - b[0], pad + by - b[1]), text, font=f, fill=fill + (255,))
    return im


def shadowed(im, blur=14, alpha=0.55, dy=8):
    sh = im.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha))
    out = Image.new("RGBA", (im.width, im.height + dy), (0, 0, 0, 0))
    s = Image.new("RGBA", im.size, (0, 0, 0, 255))
    s.putalpha(sh)
    out.alpha_composite(s, (0, dy))
    out.alpha_composite(im, (0, 0))
    return out


def place(ov, im, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if alpha <= 0.01 or scale <= 0.01:
        return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot:
        im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        im = im.copy()
        im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    ov.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def fade(t, t0, t1, fin=0.12, fout=0.15):
    return min(ease((t - t0) / fin), ease((t1 - t) / fout))


# ------------------------------------------------------------------ elements
class Typewriter:
    """Text typed cluster by cluster with a blinking cursor."""

    def __init__(self, t0, t1, text, y, size=86, dur=None, hl=None):
        self.t0, self.t1, self.text, self.y, self.size = t0, t1, text, y, size
        self.cl = clusters(text)
        self.dur = dur if dur is not None else min(0.75, 0.045 * len(self.cl) + 0.12)
        self.hl = hl            # substring to put on a red box once typed
        self.full = text_img(text, size)

    def draw(self, ov, t):
        if not (self.t0 <= t < self.t1):
            return
        a = fade(t, self.t0, self.t1, 0.05)
        n = int(len(self.cl) * clamp((t - self.t0) / self.dur) + 0.999)
        shown = "".join(self.cl[:n])
        typing = t - self.t0 < self.dur + 0.7
        cur = typing and (int((t - self.t0) * 4) % 2 == 0 or t - self.t0 < self.dur)
        f = F(self.size)
        d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        fb = d0.textbbox((0, 0), self.text, font=f)
        x0 = (W - (fb[2] - fb[0])) / 2 - fb[0]
        lay = Image.new("RGBA", (W, self.size * 2 + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        top = 20
        if self.hl and n == len(self.cl):
            i = self.text.index(self.hl)
            pre = self.text[:i]
            xa = x0 + (d.textlength(pre, font=f) if pre else 0)
            xb = xa + d.textlength(self.hl, font=f)
            k = back((t - self.t0 - self.dur) / 0.22)
            if k > 0:
                cy = top + (fb[1] + fb[3]) / 2
                hh = (fb[3] - fb[1]) / 2 + 16
                cxm = (xa + xb) / 2
                hw = (xb - xa) / 2 + 22
                d.rounded_rectangle((cxm - hw * k, cy - hh, cxm + hw * k, cy + hh), 14, fill=RED + (255,))
        d.text((x0, top), shown, font=f, fill=WHITE + (255,))
        if cur:
            xc = x0 + (d.textlength(shown, font=f) if shown else 0) + 8
            d.rectangle((xc, top + fb[1] - 4, xc + max(5, self.size // 14), top + fb[3] + 4), fill=WHITE + (255,))
        lay = shadowed(lay)
        if a < 1:
            lay.putalpha(lay.split()[3].point(lambda v: int(v * a)))
        ov.alpha_composite(lay, (0, int(self.y - top)))


class Punch:
    """Word on a red highlight box that pops in with overshoot and an RGB-split glitch."""

    def __init__(self, t0, t1, text, y, size=130, box=RED, glitch=True):
        self.t0, self.t1, self.y, self.glitch = t0, t1, y, glitch
        self.im = shadowed(text_img(text, size, box=box))

    def draw(self, ov, t):
        if not (self.t0 <= t < self.t1):
            return
        u = t - self.t0
        s = 0.55 + 0.45 * back(u / 0.28)
        a = fade(t, self.t0, self.t1, 0.06)
        if self.glitch and u < 0.2:
            g = int(26 * (1 - u / 0.2))
            for dx, col in ((-g, (0, 255, 255)), (g, (255, 0, 80))):
                tint = Image.new("RGBA", self.im.size, col + (0,))
                tint.putalpha(self.im.split()[3].point(lambda v: int(v * 0.55)))
                place(ov, tint, W / 2 + dx, self.y, s, a)
        place(ov, self.im, W / 2, self.y, s, a)


class Fly:
    """Letters fly in from scattered positions, spin and land into the line."""

    def __init__(self, t0, t1, text, y, size=150, seed=1):
        self.t0, self.t1, self.y = t0, t1, y
        f = F(size)
        self.cl = clusters(text)
        d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        fb = d.textbbox((0, 0), text, font=f)
        x0 = (W - (fb[2] - fb[0])) / 2 - fb[0]
        rnd = random.Random(seed)
        self.parts = []
        pre = ""
        for c in self.cl:
            xa = x0 + (d.textlength(pre, font=f) if pre else 0)
            wc = d.textlength(c, font=f)
            pre += c
            if not c.strip():
                continue
            im = Image.new("RGBA", (int(wc) + 80, size * 2), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((40, size // 2), c, font=f, fill=WHITE + (255,))
            im = shadowed(im, 10, 0.5, 6)
            tx, ty = xa + wc / 2, y
            self.parts.append((im, tx, ty, rnd.uniform(-420, 420), rnd.uniform(-520, 520), rnd.uniform(-110, 110),
                               rnd.uniform(0.0, 0.25)))

    def draw(self, ov, t):
        if not (self.t0 <= t < self.t1):
            return
        a_out = ease((self.t1 - t) / 0.15)
        for im, tx, ty, ox, oy, r, delay in self.parts:
            k = clamp((t - self.t0 - delay) / 0.5)
            if k <= 0:
                continue
            e = back(k, 1.3)
            ox_k = ox * (1 - e)
            oy_k = oy * (1 - e)
            place(ov, im, tx + ox_k, ty + oy_k + im.height / 2 - 75, 0.6 + 0.4 * e, min(ease(k * 3), a_out), r * (1 - ease(k)))


def span(text, size, sub):
    """x range of `sub` inside `text` when the line is centred at `size`."""
    f = F(size)
    d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    fb = d.textbbox((0, 0), text, font=f)
    x0 = (W - (fb[2] - fb[0])) / 2 - fb[0]
    i = text.index(sub)
    xa = x0 + (d.textlength(text[:i], font=f) if i else 0)
    return xa - 10, xa + d.textlength(sub, font=f) + 10


class Strike:
    def __init__(self, t0, t1, y, xa, xb, color=RED):
        self.t0, self.t1, self.y, self.xa, self.xb, self.c = t0, t1, y, xa, xb, color

    def draw(self, ov, t):
        if not (self.t0 <= t < self.t1):
            return
        k = ease((t - self.t0) / 0.22)
        a = fade(t, self.t0, self.t1, 0.01)
        d = ImageDraw.Draw(ov)
        d.rounded_rectangle((self.xa, self.y - 8, self.xa + (self.xb - self.xa) * k, self.y + 8), 6,
                            fill=self.c + (int(255 * a),))


class Bar:
    """Progress bar; keys = [(time, fraction)] eased between."""

    def __init__(self, t0, t1, y, keys, w=600):
        self.t0, self.t1, self.y, self.keys, self.w = t0, t1, y, keys, w

    def value(self, t):
        v = 0.0
        prev_t, prev_v = self.t0, 0.0
        for kt, kv in self.keys:
            if t >= kt:
                v = prev_v + (kv - prev_v) * ease((t - kt) / 0.35)
                prev_v = kv
                prev_t = kt
        return v

    def draw(self, ov, t):
        if not (self.t0 <= t < self.t1):
            return
        a = fade(t, self.t0, self.t1)
        d = ImageDraw.Draw(ov)
        x0 = (W - self.w) / 2
        d.rounded_rectangle((x0, self.y, x0 + self.w, self.y + 18), 9, fill=(255, 255, 255, int(90 * a)))
        v = self.value(t)
        if v > 0.01:
            d.rounded_rectangle((x0, self.y, x0 + self.w * v, self.y + 18), 9, fill=RED + (int(255 * a),))


class Confetti:
    """Ambient drifting squares (mode 'drift') or a burst from a point (mode 'burst')."""

    def __init__(self, t0, t1, mode="drift", n=36, origin=(W / 2, 600), seed=7):
        self.t0, self.t1, self.mode, self.origin = t0, t1, mode, origin
        rnd = random.Random(seed)
        self.p = []
        for _ in range(n):
            self.p.append(dict(x=rnd.uniform(40, W - 40), y=rnd.uniform(150, H - 300), vx=rnd.uniform(-30, 30),
                               vy=rnd.uniform(20, 70), ang=rnd.uniform(0, 6.28), sp=rnd.uniform(-3, 3),
                               s=rnd.uniform(9, 19), c=rnd.choice(CONF), dir=rnd.uniform(0, 6.28),
                               v=rnd.uniform(500, 1300)))

    def draw(self, ov, t):
        if not (self.t0 <= t < self.t1):
            return
        u = t - self.t0
        a = fade(t, self.t0, self.t1, 0.2, 0.4)
        d = ImageDraw.Draw(ov)
        for q in self.p:
            if self.mode == "drift":
                x = q["x"] + q["vx"] * u
                y = q["y"] + q["vy"] * u
            else:
                dv = q["v"] * (1 - math.exp(-u * 4)) / 4
                x = self.origin[0] + math.cos(q["dir"]) * dv
                y = self.origin[1] + math.sin(q["dir"]) * dv + 260 * u * u
            ang = q["ang"] + q["sp"] * u
            s = q["s"]
            pts = [(x + s * math.cos(ang + k * math.pi / 2), y + s * math.sin(ang + k * math.pi / 2) * 0.6) for k in range(4)]
            d.polygon(pts, fill=q["c"] + (int(235 * a),))


class Pill:
    """'+ follow | Just KnowIt' pill at the top of every frame."""

    def __init__(self, logo_path):
        lg = Image.open(logo_path).convert("RGBA")
        lh = 60
        lg = lg.resize((int(lg.width * lh / lg.height), lh), Image.LANCZOS)
        chip = text_img("+ follow", 34, box=RED, pad=0, weight="SemiBold")
        chip = chip.resize((int(chip.width * 0.95), int(chip.height * 0.95)), Image.LANCZOS)
        pw = 22 + chip.width + 22 + lg.width + 26
        ph = 92
        im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, pw - 1, ph - 1), ph // 2, fill=(10, 10, 14, 150), outline=(255, 255, 255, 90), width=2)
        im.alpha_composite(chip, (18, (ph - chip.height) // 2))
        im.alpha_composite(lg, (18 + chip.width + 22, (ph - lh) // 2))
        self.im = shadowed(im, 10, 0.35, 4)

    def draw(self, ov, t):
        k = back(t / 0.4)
        place(ov, self.im, W / 2, 112, 0.7 + 0.3 * k, ease(t / 0.25))
