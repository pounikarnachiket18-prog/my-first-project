"""Brand textures for Just KnowIt — ATM documentary.

Generates (into blender/textures/):
  jki_logo.png        channel logo, horizontal lockup (white, transparent)
  jki_logo_stacked.png  channel logo as supplied, stacked (white, transparent)
  jki_icon.png        brain icon only (white, transparent)
  jki_tile.png        logo on the channel red square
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
ACCENT = (226, 18, 32)   # on-dark version of the logo red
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


SRC = os.path.join(OUT, "source", "justknowit_logo_source.png")
LOGO_RED = (192, 1, 15)  # the channel's logo red (#C0010F)


def _white_alpha(box):
    """Cut the white artwork out of the red source logo -> white RGBA with soft alpha."""
    import numpy as np
    im = np.asarray(Image.open(SRC).convert("RGB").crop(box)).astype(float)
    a = np.clip((im[..., 1] - 25) / (235 - 25), 0, 1)
    out = np.zeros(im.shape[:2] + (4,), np.uint8)
    out[..., :3] = 255
    out[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def icon():
    return _white_alpha((540, 470, 745, 674))          # brain


def wordmark():
    return _white_alpha((250, 708, 1032, 803))          # "Just KnowIt"


def stacked():
    return _white_alpha((240, 460, 1040, 810))          # brain over wordmark


def logo(h=256, on_dark=True):
    """Horizontal lockup: brain + wordmark, white (used on screens and overlays)."""
    ic, wm = icon(), wordmark()
    ic = ic.resize((int(ic.width * h / ic.height), h), Image.LANCZOS)
    wh = int(h * 0.46)
    wm = wm.resize((int(wm.width * wh / wm.height), wh), Image.LANCZOS)
    gap = int(h * 0.22)
    im = Image.new("RGBA", (ic.width + gap + wm.width, h), (0, 0, 0, 0))
    im.paste(ic, (0, 0), ic)
    im.paste(wm, (ic.width + gap, (h - wh) // 2 + int(h * 0.04)), wm)
    return im


def tile(size=512):
    """The logo as supplied: white mark on the red square."""
    t = Image.new("RGBA", (size, size), LOGO_RED + (255,))
    st = stacked()
    w = int(size * 0.86)
    st = st.resize((w, int(st.height * w / st.width)), Image.LANCZOS)
    t.paste(st, ((size - st.width) // 2, (size - st.height) // 2), st)
    return t


def mark(size=512):
    return tile(size)


def topper():
    W, H = 1400, 300
    im = gradient((W, H), (30, 32, 44), (14, 15, 22)).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 760, H - 14], fill=LOGO_RED + (255,))
    lg = logo(150)
    im.paste(lg, ((760 - lg.width) // 2, (H - 14 - lg.height) // 2), lg)
    fa = font("black", 150)
    d.text((W - 70 - fa.getlength("ATM"), 50), "ATM", font=fa, fill=WHITE + (255,))
    d.rectangle([0, H - 14, W, H], fill=ACCENT + (255,))
    return im


def screen():
    W, H = 1024, 768
    im = gradient((W, H), (20, 26, 40), (8, 10, 16)).convert("RGBA")
    d = ImageDraw.Draw(im)
    # subtle grid glow
    d.rectangle([0, 0, W, 150], fill=LOGO_RED + (255,))
    lg = logo(96)
    im.paste(lg, ((W - lg.width) // 2, 27), lg)
    d.rectangle([0, 150, W, 153], fill=ACCENT + (255,))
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
    d.rounded_rectangle([cx - 120, cy - 70, cx + 120, cy + 70], radius=16, outline=ACCENT + (255,), width=6)
    d.rectangle([cx - 120, cy - 40, cx + 120, cy - 20], fill=ACCENT + (255,))
    d.rounded_rectangle([cx - 90, cy + 5, cx - 30, cy + 45], radius=6, fill=YELLOW + (255,))
    d.text((W - 300, H - 60), "Secure • Encrypted", font=font("reg", 26), fill=(120, 126, 140, 255))
    return im


def screen_error():
    """Overheat error screen (original design): red header, thermometer-in-triangle icon."""
    W, H = 1024, 768
    im = gradient((W, H), (40, 10, 12), (14, 4, 6)).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 150], fill=LOGO_RED + (255,))
    lg = logo(96)
    im.paste(lg, ((W - lg.width) // 2, 27), lg)
    # warning triangle with thermometer
    cx, cy = W // 2, 330
    d.polygon([(cx, cy - 130), (cx - 150, cy + 120), (cx + 150, cy + 120)], outline=YELLOW + (255,), width=12)
    d.rounded_rectangle([cx - 14, cy - 60, cx + 14, cy + 50], radius=14, outline=WHITE + (255,), width=6)
    d.ellipse([cx - 30, cy + 35, cx + 30, cy + 95], fill=ACCENT + (255,), outline=WHITE + (255,), width=6)
    d.rectangle([cx - 5, cy - 20, cx + 5, cy + 50], fill=ACCENT + (255,))
    t1 = font("bold", 60)
    msg = "SYSTEM OVERHEATED"
    d.text(((W - t1.getlength(msg)) / 2, 485), msg, font=t1, fill=WHITE + (255,))
    try:
        fdev = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSans.ttf", 40)
        sub = "मशीन बहुत गर्म हो गई है"
        d.text(((W - fdev.getlength(sub)) / 2, 570), sub, font=fdev, fill=(235, 200, 200, 255))
    except OSError:
        pass
    t3 = font("med", 30)
    m3 = "ERROR 0x0E7  •  Temporarily out of service"
    d.text(((W - t3.getlength(m3)) / 2, 650), m3, font=t3, fill=(200, 150, 150, 255))
    return im


def badge():
    W, H = 600, 120
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lg = logo(100)
    im.paste(lg, (0, 10), lg)
    return im


def main():
    tile(1024).save(os.path.join(OUT, "jki_tile.png"))
    logo(256).save(os.path.join(OUT, "jki_logo.png"))
    stacked().save(os.path.join(OUT, "jki_logo_stacked.png"))
    icon().save(os.path.join(OUT, "jki_icon.png"))
    topper().save(os.path.join(OUT, "atm_topper.png"))
    screen().save(os.path.join(OUT, "atm_screen.png"))
    screen_error().save(os.path.join(OUT, "atm_screen_error.png"))
    badge().save(os.path.join(OUT, "ac_badge.png"))
    print("textures ->", OUT)


if __name__ == "__main__":
    main()
