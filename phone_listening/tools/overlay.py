"""2D layer + edit: upscales the 3D frames, draws all UI on top and encodes the silent picture.

Usage: python3 tools/overlay.py [--shots S01_tapri_goa,S02_...] [--frames 1,40] [--still out.png]
Writes: renders/video_silent.mp4 (1080x1920, 30 fps) unless --still is given.

Layers per frame: 3D render (2x Lanczos + light sharpen, cut-in push) -> vignette -> tracked labels,
bubbles, cards, stamps -> top signal bar -> Hindi captions with word highlight + English line.
"""
import json
import math
import os
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from lib import icons  # noqa: E402
from lib.draw2d import draw_mixed, font, hexrgb, mixed_width, rounded_mask  # noqa: E402
import textures as TX  # noqa: E402

W, H = 1080, 1920
TL = json.load(open(os.path.join(ROOT, "assets", "timeline.json")))
FPS = TL["fps"]
FR = os.path.join(ROOT, "renders", "frames")
PINK, MINT, GOLD, CREAM = "#FF3D8B", "#3DFFC2", "#FFC14D", "#FBF4EA"
LILAC = "#B9A8DA"
SS = 2   # supersampling for sprites


# ================================================================ timing helpers
def shot_ctx(name):
    s = next(x for x in TL["shots"] if x["name"] == name)
    ln = next(x for x in TL["lines"] if x["shot"] == name)
    ph = [int(round((p["start"] - s["start"]) * FPS)) + 1 for p in ln["phrases"]]
    return s, ln, ph


def ease_out_back(t, k=1.7):
    t = max(0.0, min(1.0, t))
    return 1 + (k + 1) * (t - 1) ** 3 + k * (t - 1) ** 2


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def appear(f, f0, dur=8):
    """0..1 pop progress."""
    return 0.0 if f < f0 else min(1.0, (f - f0) / dur)


# ================================================================ sprites (cached)
def glow_layer(im, col, radius=18, strength=1.0):
    a = im.split()[3].filter(ImageFilter.GaussianBlur(radius))
    if strength != 1.0:
        a = a.point(lambda v: min(255, int(v * strength)))
    g = Image.new("RGBA", im.size, hexrgb(col))
    g.putalpha(a)
    return g


@lru_cache(maxsize=64)
def sprite_bubble(icon, col=PINK, size=150, text=None):
    pad = 60
    S = (size + pad * 2) * SS
    im = Image.new("RGBA", (S, S + 40 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = pad * SS, pad * SS, (pad + size) * SS, (pad + size) * SS
    d.rounded_rectangle((x0, y0, x1, y1), 34 * SS, fill=hexrgb("#22133A", 235), outline=hexrgb(col), width=5 * SS)
    d.polygon([(x0 + 40 * SS, y1 - 3 * SS), (x0 + 78 * SS, y1 - 3 * SS), (x0 + 44 * SS, y1 + 30 * SS)],
              fill=hexrgb("#22133A", 235))
    d.line([(x0 + 40 * SS, y1), (x0 + 44 * SS, y1 + 30 * SS), (x0 + 78 * SS, y1)], fill=hexrgb(col), width=5 * SS)
    if text:
        d.text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=font(96 * SS, "Black"), fill=hexrgb(col), anchor="mm")
    else:
        icons.ICONS[icon](d, x0 + size * .2 * SS, y0 + size * .2 * SS, size * .6 * SS, hexrgb(col), 7 * SS)
    im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(glow_layer(im, col, 16, 0.8))
    out.alpha_composite(im)
    return out


@lru_cache(maxsize=64)
def sprite_tag(text, col=LILAC, size=34, fill="#170C28", border=None):
    w = int(mixed_width(text, size, "SemiBold")) + 36
    h = size + 28
    im = Image.new("RGBA", ((w + 8) * SS, (h + 8) * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4 * SS, 4 * SS, (w + 4) * SS, (h + 4) * SS), 14 * SS, fill=hexrgb(fill, 215),
                        outline=hexrgb(border or "#4C3B72"), width=2 * SS)
    draw_mixed(d, ((w / 2 + 4) * SS, (h / 2 + 4 + size * 0.36) * SS), text, size * SS, hexrgb(col), "SemiBold", "m")
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


@lru_cache(maxsize=32)
def sprite_icon_circle(icon, col, size=150, fill="#22133A"):
    pad = 50
    S = (size + 2 * pad) * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c0, c1 = pad * SS, (pad + size) * SS
    d.ellipse((c0, c0, c1, c1), fill=hexrgb(fill, 235), outline=hexrgb(col), width=6 * SS)
    icons.ICONS[icon](d, c0 + size * .22 * SS, c0 + size * .22 * SS, size * .56 * SS, hexrgb(col), 7 * SS)
    im = im.resize((S // SS, S // SS), Image.LANCZOS)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(glow_layer(im, col, 22, 1.1))
    out.alpha_composite(im)
    return out


@lru_cache(maxsize=4)
def sprite_ad_card(kind="scooty"):
    w, h = 560, 640
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), 40 * SS, fill=hexrgb(CREAM))
    ill = (TX.illus_scooty if kind == "scooty" else TX.illus_goa)(w * SS, 330 * SS)
    ill.putalpha(rounded_mask(w * SS, 330 * SS, 40 * SS))
    im.alpha_composite(ill, (0, 0))
    d.rectangle((0, 290 * SS, w * SS, 330 * SS), fill=hexrgb(CREAM))
    draw_mixed(d, (36 * SS, 372 * SS), "Sponsored", 26 * SS, hexrgb("#7A6A96"), "Medium")
    title, sub, btn = ("नई स्कूटी", "EMI सिर्फ़ ₹1,999/महीना", "Shop now") if kind == "scooty" else \
        ("Goa is calling", "Beach stays from ₹1,499", "Book now")
    draw_mixed(d, (36 * SS, 450 * SS), title, 58 * SS, hexrgb("#1A1026"))
    draw_mixed(d, (36 * SS, 505 * SS), sub, 30 * SS, hexrgb("#4C3B72"), "Medium")
    d.rounded_rectangle((36 * SS, 540 * SS, 236 * SS, 604 * SS), 32 * SS, fill=hexrgb("#1A1026"))
    d.text((136 * SS, 572 * SS), btn, font=font(28 * SS, "Bold"), fill=(255, 255, 255, 255), anchor="mm")
    im = im.resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((40, 56, w + 40, h + 56), 40, fill=(8, 2, 16, 170))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    out.alpha_composite(im, (40, 40))
    return out


@lru_cache(maxsize=16)
def sprite_search_pill(text, cursor):
    w, h = 470, 92
    im = Image.new("RGBA", ((w + 60) * SS, (h + 60) * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = 30 * SS
    d.rounded_rectangle((o, o, o + w * SS, o + h * SS), 46 * SS, fill=hexrgb("#170C28", 235), outline=hexrgb(MINT),
                        width=4 * SS)
    icons.search(d, o + 26 * SS, o + 22 * SS, 48 * SS, hexrgb(MINT), 5 * SS)
    d.text((o + 92 * SS, o + h * SS / 2), text, font=font(44 * SS, "SemiBold"), fill=(255, 255, 255, 255), anchor="lm")
    if cursor:
        x = o + 92 * SS + font(44 * SS, "SemiBold").getlength(text) + 6 * SS
        d.line((x, o + 24 * SS, x, o + (h - 24) * SS), fill=hexrgb(MINT), width=4 * SS)
    im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(glow_layer(im, MINT, 14, 0.6))
    out.alpha_composite(im)
    return out


@lru_cache(maxsize=4)
def vignette():
    v = Image.new("L", (W // 4, H // 4), 0)
    d = ImageDraw.Draw(v)
    d.ellipse((-W // 8, -H // 10, W // 4 + W // 8, H // 4 + H // 10), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(60)).resize((W, H), Image.BILINEAR)
    a = v.point(lambda x: int((255 - x) * 0.55))
    im = Image.new("RGBA", (W, H), (10, 4, 20, 0))
    im.putalpha(a)
    # caption backdrop: dark band at the bottom
    band = Image.new("L", (1, H), 0)
    for y in range(H):
        k = max(0.0, (y - H * 0.70) / (H * 0.18))
        band.putpixel((0, y), int(min(1.0, k) * 175))
    band = band.resize((W, H))
    b = Image.new("RGBA", (W, H), (14, 6, 26, 0))
    b.putalpha(band)
    im.alpha_composite(b)
    return im


def place(canvas, spr, cx, cy, scale=1.0, alpha=1.0, anchor="c"):
    if scale <= 0.01 or alpha <= 0.01:
        return
    s = spr
    if abs(scale - 1) > 0.01:
        s = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    if alpha < 0.999:
        s = s.copy()
        s.putalpha(s.split()[3].point(lambda v: int(v * alpha)))
    if anchor == "c":
        x, y = cx - s.width / 2, cy - s.height / 2
    elif anchor == "b":   # bottom-left tail point
        x, y = cx - s.width * 0.28, cy - s.height
    else:
        x, y = cx, cy
    canvas.alpha_composite(s, (int(round(x)), int(round(y))))


# ================================================================ signal bar
BAR = ["mic", "pin", "people", "search", "browser", "bag", "cake", "crowd"]


def bar_state(shot, f):
    """Return dict icon -> 'pink' | 'mint' | 'off' | 'dim'."""
    names = [s["name"] for s in TL["shots"]]
    i = names.index(shot)
    st = {k: "dim" for k in BAR}

    def reached(sname, phrase_i, extra=0):
        j = names.index(sname)
        if i > j:
            return True
        if i < j:
            return False
        return f >= shot_ctx(sname)[2][phrase_i] + extra

    st["mic"] = "pink"
    if reached("S07_app_grid", 4):
        st["mic"] = "off"
    if shot == "S15_mic_dot" and f >= shot_ctx(shot)[2][1]:
        st["mic"] = "pink"
    if i > names.index("S15_mic_dot"):
        st["mic"] = "off"
    if reached("S10_city_pins", 1):
        st["pin"] = "mint"
    if reached("S11_tapri_circle", 1):
        st["people"] = "mint"
    if reached("S12_friend_search", 1):
        st["search"] = "mint"
    if reached("S13_data_web", 0, 20):
        st["browser"] = "mint"
    if reached("S13_data_web", 1, 4):
        st["bag"] = "mint"
    if reached("S13_data_web", 1, 22):
        st["cake"] = "mint"
    if reached("S13_data_web", 2, 6):
        st["crowd"] = "mint"
    return st


@lru_cache(maxsize=64)
def sprite_chip(icon, state):
    s = 92
    pad = 26
    S = (s + 2 * pad) * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = {"pink": PINK, "mint": MINT, "off": "#8A7AA8", "dim": "#5E4E7E"}[state]
    fill = {"pink": "#3A1030", "mint": "#0F2E2A", "off": "#1E1233", "dim": "#1A0F2C"}[state]
    o = pad * SS
    d.ellipse((o, o, o + s * SS, o + s * SS), fill=hexrgb(fill, 230), outline=hexrgb(col), width=3 * SS)
    ic = "mic_off" if (icon == "mic" and state == "off") else icon
    icons.ICONS[ic](d, o + s * .24 * SS, o + s * .24 * SS, s * .52 * SS, hexrgb(col), 4 * SS)
    im = im.resize((S // SS, S // SS), Image.LANCZOS)
    if state in ("pink", "mint"):
        out = Image.new("RGBA", im.size, (0, 0, 0, 0))
        out.alpha_composite(glow_layer(im, col, 12, 0.9))
        out.alpha_composite(im)
        return out
    return im


def draw_bar(canvas, shot, f, gf):
    st = bar_state(shot, f)
    n = len(BAR)
    gap = 120
    x0 = W / 2 - gap * (n - 1) / 2
    for k, ic in enumerate(BAR):
        spr = sprite_chip(ic, st[ic])
        sc = 1.0
        if st[ic] == "pink":
            sc = 1.0 + 0.05 * math.sin(gf * 0.25)
        place(canvas, spr, x0 + k * gap, 150, sc)


# ================================================================ captions
def draw_captions(canvas, shot, f):
    s, ln, ph = shot_ctx(shot)
    t = s["start"] + (f - 1) / FPS
    phrases = ln["phrases"]
    cur = None
    for i, p in enumerate(phrases):
        nxt = phrases[i + 1]["start"] if i + 1 < len(phrases) else ln["end"] + 0.45
        if p["start"] - 0.08 <= t < nxt:
            cur = p
    if cur is None:
        return
    d = ImageDraw.Draw(canvas)
    size = 64
    words = cur["words"]
    tw = sum(mixed_width(w["w"] + " ", size, "Bold") for w in words)
    k = ease(min(1.0, (t - cur["start"] + 0.08) / 0.16))
    y = 1555 + (1 - k) * 18
    x = W / 2 - tw / 2
    layer = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for w in words:
        on = t >= w["start"] - 0.03
        col = (255, 255, 255, int(255 * k)) if on else hexrgb("#9C8BC0", int(150 * k))
        ww = draw_mixed(ld, (x, 110), w["w"], size, col, "Bold")
        x += ww + mixed_width(" ", size, "Bold")
    sh = layer.split()[3].filter(ImageFilter.GaussianBlur(10))
    shl = Image.new("RGBA", layer.size, (8, 2, 16, 0))
    shl.putalpha(sh.point(lambda v: int(v * 0.8)))
    canvas.alpha_composite(shl, (0, int(y - 110 + 6)))
    canvas.alpha_composite(layer, (0, int(y - 110)))
    # English line for the whole sentence
    ka = ease(min(1.0, (t - ln["start"] + 0.1) / 0.3)) * (1 - ease((t - ln["end"] - 0.35) / 0.2))
    if ka > 0:
        en = ln["en"]
        f_en = font(30, "Medium")
        lines = wrap(en, f_en, 900)
        for j, l in enumerate(lines):
            d.text((W / 2, 1640 + j * 40), l, font=f_en, fill=hexrgb("#CFC3E8", int(205 * ka)), anchor="ma")


def wrap(text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) > maxw and cur:
            out.append(cur)
            cur = w
        else:
            cur = t
    out.append(cur)
    return out


# ================================================================ per-shot overlays
def trk(tracks, name, f):
    seq = tracks.get(name)
    if not seq:
        return None
    x, y, vis, _ = seq[min(len(seq) - 1, f - 1)]
    return (x * W, y * H) if vis else None


def tag(canvas, tracks, name, f, text, f0=1, dy=-30, col=LILAC):
    p = trk(tracks, name, f)
    if p is None:
        return
    a = appear(f, f0, 8)
    place(canvas, sprite_tag(text, col), p[0], p[1] + dy, 0.9 + 0.1 * a, a)


def bubble(canvas, tracks, name, f, f0, icon, col=PINK, dx=40, dy=-60, text=None, f_off=None):
    p = trk(tracks, name, f)
    if p is None or f < f0:
        return
    sc = ease_out_back((f - f0) / 9)
    al = 1.0
    if f_off and f >= f_off:
        al = max(0.0, 1 - (f - f_off) / 6)
    place(canvas, sprite_bubble(icon, col, text=text), p[0] + dx, p[1] + dy, sc, al, anchor="b")


def people_tags(canvas, tracks, f, f0=1):
    tag(canvas, tracks, "You_TRK", f, "आप", f0, dy=-40)
    tag(canvas, tracks, "Friend_TRK", f, "दोस्त", f0, dy=-40)


def ov_S01(c, f, ph, T, N):
    people_tags(c, T, f, 4)
    bubble(c, T, "You_TRK", f, ph[1] - 4, "palm", PINK, dx=10, dy=-80)


def ov_S03(c, f, ph, T, N):
    p = trk(T, "Phone_TRK", f)
    if p and f >= ph[0] + 4:
        sc = ease_out_back((f - ph[0] - 4) / 10) * (1 + 0.04 * math.sin(f * 0.3))
        place(c, sprite_icon_circle("mic", PINK, 170), p[0], p[1] - 40, sc)


def ov_S04(c, f, ph, T, N):
    people_tags(c, T, f, 1)
    bubble(c, T, "You_TRK", f, ph[0] + 10, "chai", GOLD, dx=0, dy=-80, f_off=ph[2])
    bubble(c, T, "Friend_TRK", f, ph[3] - 2, "scooty", PINK, dx=0, dy=-80)


def ov_S05(c, f, ph, T, N):
    p = trk(T, "Phone_TRK", f)
    if p and f >= ph[1]:
        sc = ease_out_back((f - ph[1]) / 10)
        place(c, sprite_ad_card("scooty"), W / 2 + 40, 560 + (1 - sc) * 60, 0.95 * sc)


def ov_S06(c, f, ph, T, N):
    pass


def ov_S07(c, f, ph, T, N):
    d = ImageDraw.Draw(c)
    if f >= ph[0] + 4:
        a = appear(f, ph[0] + 4, 10)
        d.text((60, 1440), "Northeastern University study, 2018", font=font(28, "Medium"),
               fill=hexrgb("#B9A8DA", int(220 * a)))
    if f >= ph[1]:
        a = appear(f, ph[1], 8)
        n = int(17000 * ease(min(1.0, (f - ph[1]) / 30)))
        spr = sprite_tag(f"{n:,}+ apps", MINT, 40, border=MINT)
        place(c, spr, W / 2, 330, 1.0, a)
    if f >= ph[4]:
        a = ease_out_back((f - ph[4]) / 8)
        spr = sprite_stamp()
        place(c, spr, W / 2, 900, a * 1.0)


@lru_cache(maxsize=2)
def sprite_stamp():
    w, h = 720, 190
    im = Image.new("RGBA", ((w + 80) * SS, (h + 80) * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = 40 * SS
    d.rounded_rectangle((o, o, o + w * SS, o + h * SS), 26 * SS, fill=hexrgb("#0F2E2A", 235), outline=hexrgb(MINT),
                        width=5 * SS)
    draw_mixed(d, (o + w * SS / 2, o + 95 * SS), "कोई सबूत नहीं मिला", 66 * SS, hexrgb(MINT), "Bold", "m")
    d.text((o + w * SS / 2, o + 150 * SS), "NO EVIDENCE FOUND", font=font(30 * SS, "SemiBold"), fill=hexrgb("#9FF5DA"),
           anchor="mm")
    im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(glow_layer(im, MINT, 18, 0.7))
    out.alpha_composite(im)
    return out


def ov_S08(c, f, ph, T, N):
    for i, nm in enumerate(("Tower0_TRK", "Tower1_TRK")):
        p = trk(T, nm, f)
        if p is None:
            continue
        f0 = ph[0] + 8 + i * 6
        if f >= f0:
            off = f >= ph[1]
            sc = ease_out_back((f - f0) / 9)
            spr = sprite_icon_circle("mic_off" if off else "mic", "#B9A8DA" if off else PINK, 120)
            place(c, spr, p[0], p[1] - 40, sc)


def ov_S10(c, f, ph, T, N):
    tag(c, T, "PinYou_TRK", f, "आप", ph[1] + 6, dy=-50, col=MINT)
    tag(c, T, "PinFriend_TRK", f, "दोस्त", ph[2] + 6, dy=-50, col=PINK)


def ov_S11(c, f, ph, T, N):
    people_tags(c, T, f, 1)
    chips = [("एक ही जगह", 250, 420), ("एक ही समय", 820, 470), ("एक ही Wi-Fi", 540, 1240)]
    for i, (txt, x, y) in enumerate(chips):
        f0 = ph[1] + 6 + i * 14
        if f >= f0:
            sc = ease_out_back((f - f0) / 8)
            place(c, sprite_tag(txt, MINT, 40, border=MINT), x, y, sc)


def ov_S12(c, f, ph, T, N):
    people_tags(c, T, f, 1)
    p = trk(T, "PhoneFriend_TRK", f)
    if p and f >= ph[0]:
        full = "new scooty"
        n = int(min(len(full), max(0, (f - ph[0] - 4) / 2.2)))
        spr = sprite_search_pill(full[:n], (f // 8) % 2 == 0 or n < len(full))
        a = appear(f, ph[0], 6)
        place(c, spr, min(W - 280, p[0] + 60), p[1] - 170, 0.9 + 0.1 * a, a)


def ov_S13(c, f, ph, T, N):
    labels = [("Browse_TRK", "ब्राउज़िंग", ph[0] + 20), ("Bag_TRK", "शॉपिंग", ph[1] + 4),
              ("Cake_TRK", "उम्र", ph[1] + 22), ("Crowd_TRK", "आप जैसे लोग", ph[2] + 6)]
    for nm, txt, f0 in labels:
        p = trk(T, nm, f)
        if p is None:
            continue
        on = f >= f0
        place(c, sprite_tag(txt, MINT if on else "#7A6A96", 36, border=MINT if on else "#4C3B72"), p[0], p[1] - 40,
              1.0 + (0.08 * (1 - appear(f, f0, 6)) if on else 0))


def ov_S14(c, f, ph, T, N):
    # timeline slider: the ad lands *before* the talk
    if f < ph[3] - 4:
        return
    a = appear(f, ph[3] - 4, 10)
    d = ImageDraw.Draw(c)
    y = 1250
    x0, x1 = 170, 910
    d.line((x0, y, x1, y), fill=hexrgb("#7A6A96", int(255 * a)), width=4)
    talk_x = 720
    k = ease(min(1.0, max(0.0, (f - ph[4]) / 26)))
    ad_x = talk_x + (360 - talk_x) * k
    place(c, sprite_tag("बात", PINK, 38, border=PINK), talk_x, y - 58, 1.0, a)
    place(c, sprite_tag("ऐड", MINT, 38, border=MINT), ad_x, y + 58, 1.0, a)
    d.ellipse((talk_x - 12, y - 12, talk_x + 12, y + 12), fill=hexrgb(PINK, int(255 * a)))
    d.ellipse((ad_x - 12, y - 12, ad_x + 12, y + 12), fill=hexrgb(MINT, int(255 * a)))
    if k >= 1:
        d.text((W / 2, y + 140), "पहले ऐड → फिर बात", font=font(36, hindi=True), fill=hexrgb(LILAC), anchor="mm")


def ov_S16(c, f, ph, T, N):
    p = trk(T, "Eye_TRK", f)
    if p and f >= ph[3]:
        sc = ease_out_back((f - ph[3]) / 10)
        place(c, sprite_icon_circle("eye", MINT, 190), p[0], p[1] - 80, sc)


def ov_S17(c, f, ph, T, N):
    people_tags(c, T, f, 1)
    bubble(c, T, "You_TRK", f, ph[0] + 2, None, PINK, dx=0, dy=-80, text="?")


def ov_S18(c, f, ph, T, N):
    people_tags(c, T, f, 1)
    land = ph[2] + 12
    p = trk(T, "PhoneFriend_TRK", f)
    if p and f >= land:
        sc = ease_out_back((f - land) / 9)
        spr = sprite_shared()
        place(c, spr, p[0] + 40, p[1] - 150, sc)


@lru_cache(maxsize=1)
def sprite_shared():
    w, h = 300, 84
    im = Image.new("RGBA", ((w + 40) * SS, (h + 40) * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = 20 * SS
    d.rounded_rectangle((o, o, o + w * SS, o + h * SS), 42 * SS, fill=hexrgb(CREAM))
    icons.send(d, o + 22 * SS, o + 18 * SS, 48 * SS, hexrgb(PINK), 4 * SS, fill=hexrgb(PINK))
    d.text((o + 88 * SS, o + h * SS / 2), "Shared", font=font(40 * SS, "Bold"), fill=hexrgb("#1A1026"), anchor="lm")
    icons.check(d, o + 232 * SS, o + 18 * SS, 48 * SS, hexrgb("#1BB98A"), 6 * SS)
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


# ---------------------------------------------------------------- S15: fully 2D (mic indicator)
@lru_cache(maxsize=1)
def s15_bg():
    from lib.draw2d import vgrad_fast
    return vgrad_fast(W, H, "#21123A", "#0E0719")


@lru_cache(maxsize=8)
def sprite_status(label, clock="10:15"):
    w, h = 820, 300
    im = Image.new("RGBA", ((w + 60) * SS, (h + 60) * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = 30 * SS
    d.rounded_rectangle((o, o, o + w * SS, o + h * SS), 70 * SS, fill=hexrgb("#2E1D4D", 250),
                        outline=hexrgb("#6D5A93"), width=5 * SS)
    d.text((o + 70 * SS, o + 70 * SS), clock, font=font(52 * SS, "SemiBold"), fill=(255, 255, 255, 255))
    d.text((o + 70 * SS, o + 170 * SS), label, font=font(46 * SS, "SemiBold"), fill=hexrgb("#CFC3E8"))
    # signal bars + battery
    bx = o + (w - 210) * SS
    for i in range(4):
        hh = (12 + i * 8) * SS
        d.rounded_rectangle((bx + i * 16 * SS, o + 110 * SS - hh, bx + i * 16 * SS + 10 * SS, o + 110 * SS), 3 * SS,
                            fill=(255, 255, 255, 255))
    d.rounded_rectangle((bx + 84 * SS, o + 80 * SS, bx + 150 * SS, o + 112 * SS), 9 * SS, outline=(255, 255, 255, 255),
                        width=3 * SS)
    d.rounded_rectangle((bx + 90 * SS, o + 86 * SS, bx + 136 * SS, o + 106 * SS), 5 * SS, fill=(255, 255, 255, 255))
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def ov_S15(c, f, ph, T, N):
    c.alpha_composite(s15_bg())
    # drifting dust
    d = ImageDraw.Draw(c)
    for i in range(40):
        x = (i * 131 + f * (0.6 + (i % 5) * 0.2)) % W
        y = (i * 337 + f * 0.4 * (1 + i % 3)) % H
        d.ellipse((x, y, x + 3, y + 3), fill=hexrgb("#6D5A93", 120))
    a1 = ease_out_back((f - 2) / 12)
    a2 = ease_out_back((f - 10) / 12)
    y1, y2 = 520, 880
    place(c, sprite_status("iPhone"), W / 2, y1, a1)
    place(c, sprite_status("Android"), W / 2, y2, a2)
    on = ph[3]
    if f >= ph[1]:
        # phone mic icons light up at "माइक इस्तेमाल करे"
        pass
    if f >= on:
        k = ease_out_back((f - on) / 9)
        # orange dot (top card) and green mic pill (bottom card), each circled
        dot_x, dot_y = W / 2 + 160, y1 - 52
        pulse = 1 + 0.08 * math.sin((f - on) * 0.35)
        d.ellipse((dot_x - 14 * k, dot_y - 14 * k, dot_x + 14 * k, dot_y + 14 * k), fill=hexrgb("#FF9F1C"))
        r = 56 * k * pulse
        d.ellipse((dot_x - r, dot_y - r, dot_x + r, dot_y + r), outline=hexrgb("#FF9F1C"), width=5)
        px, py = W / 2 + 150, y2 - 52
        if f >= on + 8:
            k2 = ease_out_back((f - on - 8) / 9)
            d.rounded_rectangle((px - 34 * k2, py - 22 * k2, px + 34 * k2, py + 22 * k2), 22, fill=hexrgb("#2BD46B"))
            spr = Image.new("RGBA", (60, 60), (0, 0, 0, 0))
            icons.mic(ImageDraw.Draw(spr), 14, 10, 32, (255, 255, 255, 255), 4)
            place(c, spr, px, py, k2)
            r2 = 64 * k2 * pulse
            d.ellipse((px - r2, py - r2, px + r2, py + r2), outline=hexrgb("#2BD46B"), width=5)
        if f >= on + 16:
            place(c, sprite_tag("माइक चालू  •  Mic in use", GOLD, 34, border=GOLD), W / 2, y2 + 260,
                  ease_out_back((f - on - 16) / 9))


OV = {k[3:]: v for k, v in globals().items() if k.startswith("ov_")}


# ================================================================ frame composition
_TRACKS = {}


def tracks_for(shot):
    if shot not in _TRACKS:
        p = os.path.join(FR, shot, "track.json")
        _TRACKS[shot] = json.load(open(p)) if os.path.exists(p) else {}
    return _TRACKS[shot]


def base_frame(shot, f, nf):
    if shot == "S15_mic_dot":
        return Image.new("RGBA", (W, H), (14, 7, 25, 255))
    p = os.path.join(FR, shot, f"{f:04d}.png")
    if not os.path.exists(p):
        # fall back to the nearest rendered frame (preview while rendering)
        avail = sorted(x for x in os.listdir(os.path.join(FR, shot)) if x[0].isdigit()) if os.path.isdir(
            os.path.join(FR, shot)) else []
        if not avail:
            im = Image.new("RGBA", (W, H), (23, 12, 40, 255))
            ImageDraw.Draw(im).text((W / 2, H / 2), f"{shot} not rendered", font=font(40), fill=(255, 255, 255, 120),
                                    anchor="mm")
            return im
        p = os.path.join(FR, shot, min(avail, key=lambda x: abs(int(x[:4]) - f)))
    im = Image.open(p).convert("RGB")
    # cut-in push: 1.05 -> 1.0 over the first 10 frames
    z = 1.0 + 0.05 * (1 - ease(min(1.0, (f - 1) / 10)))
    big = im.resize((int(W * z), int(H * z)), Image.LANCZOS)
    x0, y0 = (big.width - W) // 2, (big.height - H) // 2
    big = big.crop((x0, y0, x0 + W, y0 + H))
    big = big.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))
    return big.convert("RGBA")


def compose(args):
    shot, f, gf = args
    s, ln, ph = shot_ctx(shot)
    N = s["frames"]
    c = base_frame(shot, f, N)
    c.alpha_composite(vignette())
    fn = OV.get(shot.split("_")[0])
    if fn:
        fn(c, f, ph, tracks_for(shot), N)
    draw_bar(c, shot, f, gf)
    draw_captions(c, shot, f)
    # flash on the burst
    if shot == "S02_notif_burst" and 155 <= f <= 162:
        k = 1 - (f - 155) / 7
        fl = Image.new("RGBA", (W, H), (255, 210, 235, int(120 * k)))
        c.alpha_composite(fl)
    return c.convert("RGB").tobytes()


def jobs(shots=None):
    gf = 0
    out = []
    for s in TL["shots"]:
        for f in range(1, s["frames"] + 1):
            gf += 1
            if shots is None or s["name"] in shots:
                out.append((s["name"], f, gf))
    return out


def main():
    args = sys.argv[1:]
    shots = None
    if "--shots" in args:
        shots = set(args[args.index("--shots") + 1].split(","))
    if "--still" in args:
        out = args[args.index("--still") + 1]
        frames = [int(x) for x in args[args.index("--frames") + 1].split(",")]
        J = [j for j in jobs(shots) if j[1] in frames]
        ims = [Image.frombytes("RGB", (W, H), compose(j)) for j in J]
        sheet = Image.new("RGB", (len(ims) * 540, 960))
        for i, im in enumerate(ims):
            sheet.paste(im.resize((540, 960), Image.LANCZOS), (i * 540, 0))
        sheet.save(out)
        print("still ->", out)
        return
    J = jobs(shots)
    outp = args[args.index("--out") + 1] if "--out" in args else os.path.join(ROOT, "renders", "video_silent.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                           "-pix_fmt", "yuv420p", outp], stdin=subprocess.PIPE)
    workers = int(os.environ.get("OV_WORKERS", "4"))
    with Pool(workers) as pool:
        for i, buf in enumerate(pool.imap(compose, J, chunksize=4)):
            ff.stdin.write(buf)
            if i % 150 == 0:
                print(f"overlay {i}/{len(J)}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("->", outp)


if __name__ == "__main__":
    main()
