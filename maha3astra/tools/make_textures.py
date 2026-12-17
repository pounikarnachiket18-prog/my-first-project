"""Render every text / graphic texture used in the MAHA3ASTRA scenes.

Marathi text is shaped with Pillow + libraqm (proper Devanagari conjuncts and
matra placement) using the Mukta font. Nothing here is AI-generated.
Run:  /home/user/venv_bpy/bin/python tools/make_textures.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

assert features.check("raqm"), "libraqm needed for Devanagari shaping"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
OUT = os.path.join(ROOT, "assets", "tex")
os.makedirs(OUT, exist_ok=True)

NAVY = (18, 39, 90)
SAFFRON = (242, 140, 27)
WHITE = (255, 255, 255)
CREAM = (250, 244, 228)


def font(size, weight="Bold"):
    return ImageFont.truetype(os.path.join(FONTS, f"Mukta-{weight}.ttf"), size,
                              layout_engine=ImageFont.Layout.RAQM)


def text_c(d, cx, cy, s, f, fill, **kw):
    """Draw text centred on (cx, cy) using real glyph bounds."""
    box = d.textbbox((0, 0), s, font=f, **kw)
    w, h = box[2] - box[0], box[3] - box[1]
    d.text((cx - w / 2 - box[0], cy - h / 2 - box[1]), s, font=f, fill=fill, **kw)
    return w


def wordmark(d, cx, cy, size, main=WHITE, accent=SAFFRON):
    """MAHA3ASTRA wordmark, the '3' in the accent colour."""
    f = font(size, "ExtraBold")
    parts = [("MAHA", main), ("3", accent), ("ASTRA", main)]
    widths = [d.textbbox((0, 0), p, font=f)[2] for p, _ in parts]
    total = sum(widths)
    x = cx - total / 2
    box = d.textbbox((0, 0), "MAHA3ASTRA", font=f)
    y = cy - (box[3] - box[1]) / 2 - box[1]
    for (p, col), w in zip(parts, widths):
        d.text((x, y), p, font=f, fill=col)
        x += w
    return total


def save(img, name):
    img.save(os.path.join(OUT, name))


def board(w, h, bg, border=None, bw=0, radius=0):
    img = Image.new("RGBA", (w, h), bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rounded_rectangle((bw / 2, bw / 2, w - bw / 2, h - bw / 2), radius=radius,
                            outline=border, width=bw)
    return img, d


# ---------------------------------------------------------------- brand ----
def make_brand():
    # transparent wordmark (light on dark)
    img = Image.new("RGBA", (2048, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    wordmark(d, 1024, 200, 300)
    save(img, "logo_light.png")
    # wordmark dark (navy) on transparent
    img = Image.new("RGBA", (2048, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    wordmark(d, 1024, 200, 300, main=NAVY)
    save(img, "logo_dark.png")

    # yard signboard: navy board, saffron border
    img, d = board(2400, 1000, NAVY, SAFFRON, 36, 30)
    wordmark(d, 1200, 300, 300)
    d.rectangle((260, 520, 2140, 530), fill=SAFFRON)
    text_c(d, 1200, 680, "सुरक्षित ट्रक पार्किंग", font(220), WHITE)
    text_c(d, 1200, 880, "२४ × ७  •  सीसीटीव्ही  •  चौकीदार", font(110, "SemiBold"), (255, 214, 150))
    save(img, "sign_parking.png")

    # truck visor board (above windscreen)
    img, d = board(2048, 360, NAVY)
    d.rectangle((0, 0, 2048, 30), fill=SAFFRON)
    d.rectangle((0, 330, 2048, 360), fill=SAFFRON)
    wordmark(d, 1024, 190, 210)
    save(img, "visor.png")

    # container side livery (cream background)
    img, d = board(4096, 1024, CREAM)
    d.rectangle((0, 760, 4096, 860), fill=SAFFRON)
    d.rectangle((0, 860, 4096, 1024), fill=NAVY)
    wordmark(d, 2048, 380, 520, main=NAVY)
    text_c(d, 2048, 940, "महाराष्ट्राची विश्वासू वाहतूक", font(140), WHITE)
    save(img, "container_cream.png")
    img, d = board(4096, 1024, (232, 236, 240))
    d.rectangle((0, 760, 4096, 860), fill=SAFFRON)
    d.rectangle((0, 860, 4096, 1024), fill=NAVY)
    wordmark(d, 2048, 380, 520, main=NAVY)
    text_c(d, 2048, 940, "महाराष्ट्राची विश्वासू वाहतूक", font(140), WHITE)
    save(img, "container_silver.png")
    # rear tailboard
    img, d = board(1600, 600, (250, 200, 40))
    d.rectangle((0, 0, 1600, 60), fill=(200, 30, 40))
    d.rectangle((0, 540, 1600, 600), fill=(200, 30, 40))
    text_c(d, 800, 220, "हॉर्न वाजवा", font(230), (180, 20, 30))
    wordmark(d, 800, 430, 150, main=NAVY, accent=(200, 30, 40))
    save(img, "tailboard.png")


# ---------------------------------------------------------------- signs ----
def make_signs():
    # crematorium
    img, d = board(1600, 500, (238, 236, 228), (60, 60, 60), 24, 10)
    text_c(d, 800, 250, "स्मशानभूमी", font(300), (40, 40, 40))
    save(img, "sign_smashan.png")

    # heavy vehicles no entry
    img, d = board(1800, 1100, (200, 24, 32), WHITE, 30, 30)
    text_c(d, 900, 290, "अवजड वाहनांना", font(250), WHITE)
    text_c(d, 900, 560, "प्रवेश बंद", font(270), WHITE)
    # no-entry roundel
    d.ellipse((300, 740, 520, 960), fill=WHITE)
    d.ellipse((318, 758, 502, 942), fill=(200, 24, 32))
    d.rectangle((340, 830, 480, 870), fill=WHITE)
    text_c(d, 1060, 850, "रात्री ११ वाजेपर्यंत", font(150), WHITE)
    save(img, "sign_noentry.png")

    # highway direction board
    img, d = board(2000, 1000, (18, 110, 60), WHITE, 26, 26)
    text_c(d, 760, 300, "नागपूर", font(300), WHITE)
    # arrow up
    d.polygon([(1500, 150), (1660, 330), (1560, 330), (1560, 470), (1440, 470), (1440, 330), (1340, 330)],
              fill=WHITE)
    d.rectangle((120, 560, 1880, 572), fill=WHITE)
    text_c(d, 1000, 760, "राष्ट्रीय महामार्ग", font(220), WHITE)
    save(img, "sign_highway.png")

    # tea stall
    img, d = board(2400, 700, (180, 30, 40), (255, 210, 60), 30, 20)
    text_c(d, 1200, 230, "चहा  •  भाकरी  •  नाश्ता", font(250), (255, 236, 160))
    wordmark(d, 1200, 520, 170, main=WHITE, accent=(255, 210, 60))
    save(img, "sign_chai.png")

    # office
    img, d = board(2000, 600, NAVY, SAFFRON, 24, 16)
    text_c(d, 1000, 210, "वाहतूक कार्यालय", font(230), WHITE)
    wordmark(d, 1000, 450, 150)
    save(img, "sign_office.png")

    # police
    img = Image.new("RGBA", (2400, 500), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    text_c(d, 1200, 250, "महाराष्ट्र पोलीस", font(330), (20, 40, 120))
    save(img, "police_side.png")
    img, d = board(1200, 300, (240, 240, 240))
    text_c(d, 600, 150, "पोलीस", font(220), (20, 40, 120))
    save(img, "police_bar.png")
    # small shoulder title, khaki uniform
    img, d = board(800, 240, (150, 120, 70))
    text_c(d, 400, 120, "महाराष्ट्र पोलीस", font(120), (250, 240, 210))
    save(img, "police_flash.png")
    img, d = board(800, 200, (30, 30, 30))
    text_c(d, 400, 100, "RATHOD", font(150), WHITE)
    save(img, "nameplate.png")


def make_plates():
    letters = ["MA", "AS", "TR", "AH", "SM", "RA", "HT", "AM"]
    for i in range(8):
        img, d = board(1040, 230, (250, 205, 30), (20, 20, 20), 12, 12)
        text_c(d, 520, 120, f"MH 00 {letters[i]} {1000 + 137 * i:04d}", font(118, "ExtraBold"), (15, 15, 15))
        save(img, f"plate_{i}.png")
    img, d = board(1040, 230, WHITE, (20, 20, 20), 12, 12)
    text_c(d, 520, 120, "MH 00 PO 0100", font(118, "ExtraBold"), (15, 15, 15))
    save(img, "plate_police.png")


# ------------------------------------------------------------- surfaces ----
def make_ground(name, seed, tracks=True, base=(176, 150, 112), grass=0):
    rnd = random.Random(seed)
    W = 2048
    img = Image.new("RGB", (W, W), base)
    px = img.load()
    # low-frequency mottling
    small = Image.new("L", (32, 32))
    sp = small.load()
    for y in range(32):
        for x in range(32):
            sp[x, y] = rnd.randint(0, 255)
    small = small.resize((W, W), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))
    fine = Image.effect_noise((W, W), 40)
    mot = small.load()
    fn = fine.load()
    for y in range(W):
        for x in range(W):
            k = (mot[x, y] - 128) / 128.0 * 0.10 + (fn[x, y] - 128) / 128.0 * 0.05
            r, g, b = base
            px[x, y] = (int(r * (1 + k)), int(g * (1 + k)), int(b * (1 + k * 1.1)))
    d = ImageDraw.Draw(img, "RGBA")
    if tracks:
        for _ in range(26):
            cx, cy = rnd.uniform(0, W), rnd.uniform(0, W)
            rad = rnd.uniform(300, 1100)
            a0 = rnd.uniform(0, 360)
            a1 = a0 + rnd.uniform(40, 140)
            for off in (0, 42):
                for t in range(3):
                    rr = rad + off + t * 3
                    d.arc((cx - rr, cy - rr, cx + rr, cy + rr), a0, a1,
                          fill=(70, 55, 40, 38), width=9)
    for _ in range(grass):
        x, y = rnd.uniform(0, W), rnd.uniform(0, W)
        r = rnd.uniform(6, 26)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(96, 104, 52, 120))
    img = img.filter(ImageFilter.GaussianBlur(0.8))
    save(img, name)


def make_sky():
    W, H = 4096, 2048
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H  # 0 top ... 1 bottom
        if t < 0.5:
            k = t / 0.5
            col = (int(6 + 18 * k), int(10 + 26 * k), int(28 + 48 * k))
        else:
            col = (24, 36, 76)
        d.line((0, y, W, y), fill=col)
    rnd = random.Random(7)
    for _ in range(1400):
        x = rnd.uniform(0, W)
        y = rnd.uniform(0, H * 0.46)
        b = rnd.uniform(120, 255)
        r = rnd.choice([0.6, 0.8, 1.0, 1.4])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(int(b), int(b), int(b * 0.95)))
    save(img, "sky_night.png")
    # dawn sky
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        if t < 0.5:
            k = t / 0.5
            col = (int(70 + 120 * k ** 2), int(105 + 70 * k ** 2), int(160 + 30 * k))
        else:
            col = (190, 175, 190)
        d.line((0, y, W, y), fill=col)
    save(img, "sky_dawn.png")


def make_misc():
    # CCTV monitor wall: 2x3 green-tinted feeds
    img = Image.new("RGB", (1200, 800), (10, 12, 10))
    d = ImageDraw.Draw(img)
    rnd = random.Random(3)
    for gy in range(2):
        for gx in range(3):
            x0, y0 = 20 + gx * 393, 20 + gy * 390
            d.rectangle((x0, y0, x0 + 373, y0 + 370), fill=(30, 70, 40))
            for _ in range(7):  # little truck rectangles
                tx, ty = x0 + rnd.uniform(20, 300), y0 + rnd.uniform(60, 320)
                d.rectangle((tx, ty, tx + 50, ty + 22), fill=(120, 190, 130))
            d.rectangle((x0, y0, x0 + 373, y0 + 30), fill=(20, 40, 25))
            d.text((x0 + 8, y0 + 2), f"CAM {gy * 3 + gx + 1}", fill=(170, 240, 170),
                   font=font(26))
    save(img, "monitor.png")
    # register page
    img = Image.new("RGB", (800, 560), (246, 242, 226))
    d = ImageDraw.Draw(img)
    for y in range(40, 560, 26):
        d.line((20, y, 780, y), fill=(150, 170, 200), width=2)
    d.line((400, 0, 400, 560), fill=(120, 110, 100), width=4)
    for y in range(60, 540, 26):
        for side in (40, 430):
            w = rnd.uniform(120, 300)
            d.line((side, y, side + w, y), fill=(40, 50, 120), width=3)
    save(img, "register.png")
    # tarpaulin (woven blue-green)
    img = Image.new("RGB", (512, 512), (30, 92, 70))
    d = ImageDraw.Draw(img)
    for i in range(0, 512, 8):
        d.line((i, 0, i, 512), fill=(26, 84, 64), width=2)
        d.line((0, i, 512, i), fill=(34, 98, 76), width=1)
    save(img, "tarp.png")
    # wooden truck side panel with painted pattern (Indian truck art, abstract)
    for name, base, stripe in (("body_orange", (214, 112, 30), (250, 210, 60)),
                               ("body_yellow", (226, 182, 34), (200, 40, 40)),
                               ("body_green", (40, 130, 80), (250, 210, 60)),
                               ("body_blue", (36, 80, 160), (250, 250, 250)),
                               ("body_maroon", (120, 26, 40), (250, 200, 60))):
        img = Image.new("RGB", (1024, 256), base)
        d = ImageDraw.Draw(img)
        for y in (60, 128, 196):
            d.line((0, y, 1024, y), fill=tuple(int(c * 0.82) for c in base), width=5)
        d.rectangle((0, 0, 1024, 14), fill=stripe)
        d.rectangle((0, 242, 1024, 256), fill=stripe)
        for x in range(30, 1024, 120):
            d.polygon([(x, 20), (x + 14, 38), (x, 56), (x - 14, 38)], fill=stripe)
        save(img, name + ".png")


if __name__ == "__main__":
    make_brand()
    make_signs()
    make_plates()
    make_sky()
    make_misc()
    make_ground("ground_yard.png", 11, tracks=True)
    make_ground("ground_barren.png", 23, tracks=True, base=(150, 132, 100), grass=260)
    print("textures ->", OUT)


def make_field(name, row_col, soil, seed, dots=False):
    rnd = random.Random(seed)
    W = 1024
    img = Image.new("RGB", (W, W), soil)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 32):
        for y in range(0, W, 10):
            r = rnd.uniform(6, 11)
            c = tuple(int(v * rnd.uniform(0.8, 1.15)) for v in row_col)
            d.ellipse((x + 8 - r, y - r, x + 8 + r, y + r), fill=c)
            if dots and rnd.random() < 0.25:
                d.ellipse((x + 8 - 3, y - 3, x + 8 + 3, y + 3), fill=(240, 240, 235))
    save(img.filter(ImageFilter.GaussianBlur(1)), name)


if __name__ == "__main__":
    make_field("field_soy.png", (70, 120, 50), (92, 70, 50), 4)
    make_field("field_cotton.png", (60, 100, 52), (88, 66, 48), 5, dots=True)


def make_ghat_signs():
    img, d = board(1500, 500, (238, 236, 228), (60, 60, 60), 20, 10)
    text_c(d, 750, 250, "लाकूड साठा", font(260), (60, 40, 20))
    save(img, "sign_lakud.png")
    img, d = board(1500, 550, (30, 60, 120), WHITE, 20, 10)
    text_c(d, 750, 275, "शांतता राखा", font(270), WHITE)
    save(img, "sign_shantata.png")


if __name__ == "__main__":
    make_ghat_signs()


def _packet(d, x, y, w, h, bg, band, word, flavour):
    """one pillow-shaped chips packet (generic, no real brand)."""
    d.rounded_rectangle((x, y, x + w, y + h), radius=int(w * 0.12), fill=bg)
    for k in range(0, w, 14):  # crimped top/bottom seals
        d.rectangle((x + k, y, x + k + 7, y + 14), fill=tuple(max(0, c - 40) for c in bg))
        d.rectangle((x + k, y + h - 14, x + k + 7, y + h), fill=tuple(max(0, c - 40) for c in bg))
    d.rectangle((x, y + int(h * 0.58), x + w, y + int(h * 0.80)), fill=band)
    cx = x + w // 2
    d.ellipse((cx - w * 0.28, y + h * 0.20, cx + w * 0.28, y + h * 0.50), fill=(250, 210, 90),
              outline=(200, 140, 40), width=4)  # chips illustration
    for k in range(3):
        d.ellipse((cx - w * 0.2 + k * w * 0.13, y + h * 0.28, cx - w * 0.1 + k * w * 0.13, y + h * 0.40),
                  fill=(235, 180, 60))
    text_c(d, cx, y + h * 0.66, word, font(int(w * 0.24), "ExtraBold"), WHITE)
    text_c(d, cx, y + h * 0.88, flavour, font(int(w * 0.15), "SemiBold"), WHITE)


def make_dhaba():
    img, d = board(2400, 760, (150, 24, 30), (255, 206, 60), 34, 24)
    text_c(d, 1200, 290, "राजूचा ढाबा", font(330, "ExtraBold"), (255, 228, 120))
    d.rectangle((300, 500, 2100, 510), fill=(255, 206, 60))
    text_c(d, 1200, 620, "चहा  •  भाकरी  •  नाश्ता  •  थंड पेय", font(150), WHITE)
    save(img, "sign_dhaba.png")
    variants = [((40, 90, 200), (230, 60, 40), "मसाला"), ((30, 140, 70), (250, 200, 40), "खारट"),
                ((220, 50, 40), (40, 40, 40), "टोमॅटो")]
    for i, (bg, band, fl) in enumerate(variants):
        w, h, n = 300, 400, 6
        img = Image.new("RGBA", (w + 40, n * (h + 16) + 60), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rectangle((w // 2 + 14, 0, w // 2 + 26, n * (h + 16) + 60), fill=(200, 200, 205))  # strip
        for k in range(n):
            _packet(d, 20, 50 + k * (h + 16), w, h, bg, band, "चिप्स", fl)
        save(img, f"chips_{i}.png")
    img = Image.new("RGBA", (800, 1000), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cols = [((110, 50, 30), (240, 200, 80)), ((150, 30, 50), (250, 230, 200)), ((40, 40, 40), (230, 170, 60))]
    for r in range(5):
        for c in range(3):
            bg, fg = cols[(r + c) % 3]
            x, y = 20 + c * 260, 20 + r * 196
            d.rounded_rectangle((x, y, x + 240, y + 176), radius=14, fill=bg)
            d.rectangle((x, y + 60, x + 240, y + 116), fill=fg)
            text_c(d, x + 120, y + 88, "चॉकलेट", font(48, "ExtraBold"), bg)
    save(img, "choco_rack.png")


if __name__ == "__main__":
    make_dhaba()


def make_decor():
    # gate arch board: MAHA3ASTRA wordmark + Marathi line, saffron with marigold border
    img, d = board(3600, 520, (242, 140, 27), (255, 214, 60), 26, 18)
    d.rectangle((40, 40, 3560, 480), outline=(150, 40, 20), width=8)
    mr = "सुरक्षित ट्रक पार्किंग"
    fm = font(200, "ExtraBold")
    wm_w = d.textbbox((0, 0), "MAHA3ASTRA", font=font(230, "ExtraBold"))[2]
    mr_w = d.textbbox((0, 0), mr, font=fm)[2]
    gap = 160
    x0 = 1800 - (wm_w + gap + mr_w) / 2
    wordmark(d, x0 + wm_w / 2, 260, 230, main=(18, 39, 90), accent=(255, 255, 255))
    d.ellipse((x0 + wm_w + gap / 2 - 18, 242, x0 + wm_w + gap / 2 + 18, 278), fill=(150, 40, 20))
    text_c(d, x0 + wm_w + gap + mr_w / 2, 255, mr, fm, (18, 39, 90))
    for x in (80, 3520):  # little kalash-like motifs at the ends
        d.ellipse((x - 40, 200, x + 40, 300), fill=(150, 40, 20))
    save(img, "gate_arch.png")
    # rangoli (circular, symmetric)
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = S // 2
    rings = [(500, (230, 60, 50)), (440, (250, 200, 40)), (380, (40, 150, 80)), (320, (240, 120, 30)),
             (250, (200, 40, 120)), (170, (250, 230, 120)), (90, (230, 60, 50))]
    for r, col in rings:
        d.ellipse((c - r, c - r, c + r, c + r), fill=col)
    import math as _m
    for k in range(16):  # petals
        a = k * _m.pi / 8
        for r, col, pr in ((410, (255, 255, 240), 46), (300, (60, 110, 200), 40), (210, (255, 255, 240), 30)):
            x, y = c + r * _m.cos(a), c + r * _m.sin(a)
            d.ellipse((x - pr, y - pr, x + pr, y + pr), fill=col)
    for k in range(48):  # white dot border
        a = k * _m.pi / 24
        x, y = c + 480 * _m.cos(a), c + 480 * _m.sin(a)
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(255, 255, 255))
    save(img, "rangoli.png")


if __name__ == "__main__":
    make_decor()


def make_hw_dhaba():
    img, d = board(2400, 500, (20, 80, 50), (255, 206, 60), 26, 18)
    text_c(d, 1200, 190, "हॉटेल घाटमाथा", font(230, "ExtraBold"), (255, 230, 130))
    text_c(d, 1200, 395, "शुद्ध शाकाहारी  •  चहा  •  जेवण  •  ट्रक पार्किंग", font(120), WHITE)
    save(img, "sign_hwdhaba.png")


if __name__ == "__main__":
    make_hw_dhaba()
