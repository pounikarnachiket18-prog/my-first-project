"""Generate every texture used in the 3D scenes (all original, fictional apps only).

Usage: python3 tools/textures.py      -> assets/textures/*.png
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from lib import icons  # noqa: E402
from lib.draw2d import draw_mixed, font, hexrgb, rounded_mask, vgrad_fast  # noqa: E402

OUT = os.path.join(ROOT, "assets", "textures")
os.makedirs(OUT, exist_ok=True)

# fictional apps: plain names, original icons, own colours
APPS = {
    "travel": ("Travel", "plane", "#FFB547", "#FF6A5B"),
    "stays": ("Stays", "bed", "#B07CFF", "#FF5FA2"),
    "rides": ("Rides", "scooty", "#3DFFC2", "#1BB98A"),
    "shop": ("Shop", "bag", "#FF3D8B", "#B5179E"),
    "videos": ("Videos", "play", "#FF8A3D", "#E0245E"),
    "social": ("Social", "chat", "#8F7CFF", "#5B3FD9"),
}

NOTIFS = [
    ("travel", "Goa flights from ₹2,999", "Fly this December. Few seats left!"),
    ("stays", "Beach resort in Goa · 40% off", "Sea-view rooms for your trip"),
    ("rides", "Scooty on rent in Goa", "From ₹399/day · Pickup at airport"),
    ("shop", "Beach-ready?", "Sunscreen & flip-flops sale is live"),
    ("videos", "Top 10 Goa beaches", "You can't miss no. 7"),
    ("travel", "Price drop! Mumbai → Goa", "Fares fell by ₹1,200 today"),
    ("stays", "Your Goa villa is waiting", "Private pool · Free cancellation"),
    ("social", "Plans for December?", "People near you are going to Goa"),
]


def app_icon(key, size=256):
    name, glyph, c1, c2 = APPS[key]
    ss = 3
    S = size * ss
    im = vgrad_fast(S, S, c1, c2)
    d = ImageDraw.Draw(im)
    icons.ICONS[glyph](d, S * .2, S * .2, S * .6, (255, 255, 255, 255), max(2, int(S * .055)))
    im = im.resize((size, size), Image.LANCZOS)
    im.putalpha(rounded_mask(size, size, int(size * .24)))
    return im


def notif_card(i, w=1200, h=300):
    key, title, body = NOTIFS[i]
    ss = 2
    W, H = w * ss, h * ss
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 70 * ss, fill=hexrgb("#FBF4EA"))
    ic = app_icon(key, 150 * ss)
    im.alpha_composite(ic, (40 * ss, (H - 150 * ss) // 2))
    d.text((230 * ss, 62 * ss), APPS[key][0].upper(), font=font(30 * ss, "SemiBold"), fill=hexrgb("#7A6A96"))
    d.text((w * ss - 50 * ss, 62 * ss), "now", font=font(30 * ss, "Medium"), fill=hexrgb("#9A8BB5"), anchor="ra")
    d.text((230 * ss, 112 * ss), title, font=font(52 * ss, "Bold"), fill=hexrgb("#1A1026"))
    d.text((230 * ss, 186 * ss), body, font=font(38 * ss, "Medium"), fill=hexrgb("#4C3B72"))
    return im.resize((w, h), Image.LANCZOS)


def phone_canvas(w=600, h=1300):
    return Image.new("RGBA", (w, h), (0, 0, 0, 255))


def screen_generic(dark=False):
    w, h = 600, 1300
    bg = "#FBF4EA" if not dark else "#241638"
    im = Image.new("RGBA", (w, h), hexrgb(bg))
    d = ImageDraw.Draw(im)
    fg = "#D9CCEB" if not dark else "#3A2560"
    d.rounded_rectangle((40, 90, 560, 520), 40, fill=hexrgb(fg))
    d.ellipse((380, 150, 480, 250), fill=hexrgb("#FFFFFF" if not dark else "#5A4580"))
    for i, ww in enumerate((440, 380, 460, 300)):
        d.rounded_rectangle((40, 580 + i * 70, 40 + ww, 616 + i * 70), 18, fill=hexrgb(fg))
    d.rounded_rectangle((40, 1000, 300, 1090), 45, fill=hexrgb("#FF3D8B"))
    return im


def screen_lock(morning=True):
    w, h = 600, 1300
    if morning:
        im = vgrad_fast(w, h, "#3A1C6B", "#FF7A6B")
    else:
        im = vgrad_fast(w, h, "#120A1F", "#2B1A47")
    d = ImageDraw.Draw(im)
    if morning:
        # soft sun + sea horizon
        d.ellipse((330, 860, 530, 1060), fill=hexrgb("#FFC14D", 210))
        d.rectangle((0, 1000, w, h), fill=hexrgb("#5B2A7A", 255))
        for i in range(6):
            y = 1030 + i * 40
            d.line((60 + i * 18, y, 540 - i * 25, y), fill=hexrgb("#FF9E7A", 120), width=5)
    d.text((w // 2, 120), "शनिवार, 6 दिसंबर", font=font(34, hindi=True), fill=(255, 255, 255, 230), anchor="ma")
    d.text((w // 2, 175), "8:42" if morning else "11:58", font=font(170, "SemiBold"), fill=(255, 255, 255, 245),
           anchor="ma")
    return im


def illus_goa(w, h):
    im = vgrad_fast(w, h, "#FF6A5B", "#FFC14D")
    d = ImageDraw.Draw(im)
    d.ellipse((w * .55, h * .18, w * .85, h * .18 + w * .3), fill=hexrgb("#FFF1C9"))
    d.rectangle((0, h * .62, w, h), fill=hexrgb("#6B2C91"))
    for i in range(5):
        y = h * .66 + i * h * .06
        d.line((w * .1 + i * 10, y, w * .9 - i * 14, y), fill=hexrgb("#FF8FB1", 140), width=max(2, int(h * .012)))
    for px, sc in ((.16, 1.0), (.33, .75)):
        icons.palm(d, w * px - w * .14 * sc, h * .2 + (1 - sc) * h * .3, w * .34 * sc, hexrgb("#2A0E3A"),
                   max(3, int(w * .02 * sc)))
    return im


def illus_scooty(w, h):
    im = vgrad_fast(w, h, "#3DFFC2", "#1E9C8A")
    d = ImageDraw.Draw(im)
    d.ellipse((w * .2, h * .12, w * .8, h * .12 + w * .6), fill=hexrgb("#FFFFFF", 70))
    icons.scooty(d, w * .22, h * .14, w * .56, hexrgb("#1A1026"), max(4, int(w * .035)))
    return im


def screen_ad(kind):
    w, h = 600, 1300
    im = Image.new("RGBA", (w, h), hexrgb("#FBF4EA"))
    d = ImageDraw.Draw(im)
    ill = illus_goa(520, 560) if kind == "goa" else illus_scooty(520, 560)
    ill.putalpha(rounded_mask(520, 560, 40))
    im.alpha_composite(ill, (40, 110))
    d.text((40, 710), "Sponsored", font=font(30, "Medium"), fill=hexrgb("#7A6A96"))
    title = "Goa is calling" if kind == "goa" else "नई स्कूटी"
    sub = "Beach stays from ₹1,499" if kind == "goa" else "EMI सिर्फ़ ₹1,999/महीना"
    draw_mixed(d, (40, 815), title, 62, hexrgb("#1A1026"))
    draw_mixed(d, (40, 885), sub, 34, hexrgb("#4C3B72"), "Medium")
    d.rounded_rectangle((40, 1000, 330, 1090), 45, fill=hexrgb("#1A1026"))
    d.text((185, 1045), "Book now" if kind == "goa" else "Shop now", font=font(36, "Bold"), fill=(255, 255, 255, 255),
           anchor="mm")
    return im


def screen_search():
    w, h = 600, 1300
    im = Image.new("RGBA", (w, h), hexrgb("#EDE4F7"))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 110, 570, 210), 50, fill=hexrgb("#FFFFFF"), outline=hexrgb("#CBB8E6"), width=4)
    icons.search(d, 60, 128, 64, hexrgb("#7A6A96"), 6)
    d.line((150, 135, 150, 185), fill=hexrgb("#FF3D8B"), width=5)
    d.text((165, 160), "Search", font=font(40, "Medium"), fill=hexrgb("#B3A3CC"), anchor="lm")
    d.text((40, 270), "Recent searches", font=font(36, "SemiBold"), fill=hexrgb("#7A6A96"))
    d.text((300, 640), "कुछ नहीं", font=font(40, hindi=True), fill=hexrgb("#B3A3CC"), anchor="mm")
    return im


def screen_shared():
    w, h = 600, 1300
    im = vgrad_fast(w, h, "#2B1A47", "#170C28")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 380, 540, 860), 50, fill=hexrgb("#FBF4EA"))
    icons.play(d, 200, 480, 200, hexrgb("#FF3D8B"), 8, fill=hexrgb("#FF3D8B"))
    d.text((300, 760), "ये वीडियो देख!", font=font(40, hindi=True), fill=hexrgb("#1A1026"), anchor="mm")
    return im


def tapri_sign():
    """Hand-painted style board for the chai stall (generic, no brand)."""
    w, h = 1024, 256
    im = Image.new("RGBA", (w, h), hexrgb("#FFC14D"))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, w - 10, h - 10), outline=hexrgb("#B5179E"), width=10)
    draw_mixed(d, (w // 2, h // 2 + 38), "कटिंग चाय  ₹15", 104, hexrgb("#4A0D3A"), anchor="m")
    return im


def awning():
    w, h = 512, 256
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    n = 8
    for i in range(n):
        d.rectangle((i * w / n, 0, (i + 1) * w / n, h), fill=hexrgb("#FF3D8B" if i % 2 else "#FBF4EA"))
    return im


def windows_tex():
    """Lit / unlit windows for the night city (tiling)."""
    rnd = random.Random(3)
    w, h = 512, 512
    im = Image.new("RGBA", (w, h), hexrgb("#1E1233"))
    d = ImageDraw.Draw(im)
    for gy in range(8):
        for gx in range(8):
            lit = rnd.random() < 0.3
            col = hexrgb(rnd.choice(["#FFC14D", "#FFD98A", "#FF9EC4"])) if lit else hexrgb("#2D1D4A")
            d.rectangle((gx * 64 + 14, gy * 64 + 12, gx * 64 + 50, gy * 64 + 50), fill=col)
    return im


def screen_stack():
    """Lock screen with the notification pile, used to texture the inflating bulge."""
    w, h = 600, 1300
    im = screen_lock(True)
    for k in range(7):
        i = 8 - k
        card = notif_card(i % len(NOTIFS)).resize((560, 140), Image.LANCZOS)
        y = int(h / 2 - (0.98 / 2 - 0.27 - k * 0.108) / 0.94 * h - 70)
        im.alpha_composite(card, (20, max(0, y)))
    return im


def main():
    for k in APPS:
        app_icon(k, 512).save(os.path.join(OUT, f"icon_{k}.png"))
    for i in range(len(NOTIFS)):
        notif_card(i).save(os.path.join(OUT, f"notif_{i}.png"))
    screen_generic().save(os.path.join(OUT, "screen_generic.png"))
    screen_generic(True).save(os.path.join(OUT, "screen_generic_dark.png"))
    screen_lock(True).save(os.path.join(OUT, "screen_lock_morning.png"))
    screen_lock(False).save(os.path.join(OUT, "screen_lock_night.png"))
    screen_ad("goa").save(os.path.join(OUT, "screen_ad_goa.png"))
    screen_ad("scooty").save(os.path.join(OUT, "screen_ad_scooty.png"))
    screen_search().save(os.path.join(OUT, "screen_search.png"))
    screen_shared().save(os.path.join(OUT, "screen_shared.png"))
    screen_stack().save(os.path.join(OUT, "screen_stack.png"))
    tapri_sign().save(os.path.join(OUT, "tapri_sign.png"))
    awning().save(os.path.join(OUT, "awning.png"))
    windows_tex().save(os.path.join(OUT, "windows.png"))
    print("textures ->", OUT, len(os.listdir(OUT)))


if __name__ == "__main__":
    main()
