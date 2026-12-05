"""Brand textures for JUST KNOW IT — ATM documentary.

Generates (into blender/textures/):
  jki_logo.png        original JUST KNOW IT mark + wordmark (transparent)
  jki_mark.png        mark only (transparent)
  atm_topper.png      illuminated header panel for the ATM
  atm_screen.png      ATM screen UI ("Please insert your card")
  ac_badge.png        small AC front badge
Run:  python3 make_textures.py
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "textures")
os.makedirs(OUT, exist_ok=True)

ORANGE = (249, 115, 22)
RED = (239, 68, 68)
YELLOW = (250, 204, 21)
GRAPHITE = (23, 25, 35)
WHITE = (245, 245, 240)

F = "/usr/share/fonts/opentype/inter/"
def font(w, size):
    return ImageFont.truetype(F + {"black": "Inter-Black.otf", "bold": "Inter-Bold.otf",
                                   "semi": "Inter-SemiBold.otf", "med": "Inter-Medium.otf",
                                   "reg": "Inter-Regular.otf"}[w], size)


def gradient(size, c1, c2, horizontal=False):
    w, h = size
    g = Image.new("RGB", size)
    px = g.load()
    for y in range(h):
        for x in range(w):
            t = (x / (w - 1)) if horizontal else (y / (h - 1))
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return g


def mark(size=512):
    """Original mark: rounded square, orange->red gradient, white 'eye of knowledge' —
    a lens ring with a yellow spark — reads well tiny and large."""
    s = size
    m = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    grad = gradient((s, s), ORANGE, RED).convert("RGBA")
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.24), fill=255)
    m.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(m)
    # lens ring
    r1, r2 = s * 0.30, s * 0.19
    c = s / 2
    d.ellipse([c - r1, c - r1, c + r1, c + r1], fill=WHITE + (255,))
    d.ellipse([c - r2, c - r2, c + r2, c + r2], fill=(0, 0, 0, 0))
    # spark (4-point star) inside, yellow
    k = s * 0.12
    pts = [(c, c - k), (c + k * 0.28, c - k * 0.28), (c + k, c), (c + k * 0.28, c + k * 0.28),
           (c, c + k), (c - k * 0.28, c + k * 0.28), (c - k, c), (c - k * 0.28, c - k * 0.28)]
    d.polygon(pts, fill=YELLOW + (255,))
    # handle -> magnifier: knowledge / curiosity
    w = s * 0.075
    d.line([(c + r1 * 0.72, c + r1 * 0.72), (c + s * 0.40, c + s * 0.40)], fill=WHITE + (255,), width=int(w))
    return m


def logo(h=256, on_dark=True):
    mk = mark(h)
    ft = font("black", int(h * 0.36))
    fs = font("semi", int(h * 0.14))
    txt = "JUST KNOW IT"
    tw = int(ft.getlength(txt))
    W = h + int(h * 0.18) + tw + 10
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    im.paste(mk, (0, 0), mk)
    d = ImageDraw.Draw(im)
    x0 = h + int(h * 0.18)
    col = WHITE if on_dark else GRAPHITE
    d.text((x0, int(h * 0.12)), txt, font=ft, fill=col + (255,))
    d.text((x0 + 4, int(h * 0.62)), "CURIOSITY STARTS HERE", font=fs, fill=ORANGE + (255,))
    return im


def topper():
    W, H = 1400, 300
    im = gradient((W, H), (30, 32, 44), (14, 15, 22)).convert("RGBA")
    d = ImageDraw.Draw(im)
    lg = logo(190)
    im.paste(lg, (60, 55), lg)
    fa = font("black", 150)
    d.text((W - 60 - fa.getlength("ATM"), 50), "ATM", font=fa, fill=WHITE + (255,))
    d.rectangle([0, H - 14, W, H], fill=ORANGE + (255,))
    return im


def screen():
    W, H = 1024, 768
    im = gradient((W, H), (20, 26, 40), (8, 10, 16)).convert("RGBA")
    d = ImageDraw.Draw(im)
    # subtle grid glow
    lg = logo(84)
    im.paste(lg, ((W - lg.width) // 2, 44), lg)
    d.rectangle([0, 150, W, 153], fill=ORANGE + (255,))
    t1 = font("bold", 64)
    msg = "Please insert your card"
    d.text(((W - t1.getlength(msg)) / 2, 250), msg, font=t1, fill=WHITE + (255,))
    t2 = font("med", 34)
    sub = "कृपया अपना कार्ड डालें"
    try:
        fdev = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSans.ttf", 38)
        d.text(((W - fdev.getlength(sub)) / 2, 340), sub, font=fdev, fill=(200, 205, 215, 255))
    except OSError:
        pass
    # card icon
    cx, cy = W // 2, 520
    d.rounded_rectangle([cx - 120, cy - 70, cx + 120, cy + 70], radius=16, outline=ORANGE + (255,), width=6)
    d.rectangle([cx - 120, cy - 40, cx + 120, cy - 20], fill=ORANGE + (255,))
    d.rounded_rectangle([cx - 90, cy + 5, cx - 30, cy + 45], radius=6, fill=YELLOW + (255,))
    d.text((W - 300, H - 60), "Secure • Encrypted", font=font("reg", 26), fill=(120, 126, 140, 255))
    return im


def badge():
    W, H = 600, 120
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lg = logo(100)
    im.paste(lg, (0, 10), lg)
    return im


def main():
    mark(1024).save(os.path.join(OUT, "jki_mark.png"))
    logo(256).save(os.path.join(OUT, "jki_logo.png"))
    logo(256, on_dark=False).save(os.path.join(OUT, "jki_logo_dark.png"))
    topper().save(os.path.join(OUT, "atm_topper.png"))
    screen().save(os.path.join(OUT, "atm_screen.png"))
    badge().save(os.path.join(OUT, "ac_badge.png"))
    print("textures ->", OUT)


if __name__ == "__main__":
    main()
