"""Final reel cut to the owner's ElevenLabs voice-over (72.6 s), in the kinetic-typography style of the
reference they chose (heavy lowercase Poppins typing on, red highlight boxes, hand-drawn circles and
strike-throughs, pixel icons with depth, grey / black / red cards). Logo on every frame, no top bar.

Timings come from the voice-over itself (offline recognition of its English words, see BEATS).

  python3 tools/reel.py [--still SECONDS] [--out final/Just_KnowIt_phone_listening_reel.mp4]
"""
import argparse
import math
import os
import random
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finish as FZ  # noqa: E402

ROOT = FZ.ROOT
W, H, FPS = 1080, 1920, 24
VO = "/root/.claude/uploads/1908f8d3-a4ca-5b05-8aba-90592416a1fd/ec655009-ElevenLabs_2026-12-07T21_14_19_Adam_-_Compelling_pvc_s50_sim75_v4.mp3"
V1CLIP = "/root/.claude/uploads/1908f8d3-a4ca-5b05-8aba-90592416a1fd/c4a00eaa-scene_01_02_goa_burst.mp4"
DUR = 75.0
RED, REDD, INK, GREY = (232, 35, 28), (176, 18, 14), (16, 16, 18), (238, 238, 240)
CONF = [(232, 35, 28), (40, 110, 240), (255, 196, 0), (30, 180, 90), (16, 16, 18)]
_F = {}


def PF(size, w="ExtraBold"):
    k = (size, w)
    if k not in _F:
        _F[k] = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", f"Poppins-{w}.ttf"), size,
                                   layout_engine=ImageFont.Layout.RAQM)
    return _F[k]


def eo(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def eob(t):   # ease-out-back: a little overshoot
    t = max(0.0, min(1.0, t))
    c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


# ------------------------------------------------------------------ backgrounds
def card(kind, t):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.45) / H) ** 2)
    if kind == "grey":
        c0, c1 = np.array([248, 248, 250.]), np.array([214, 214, 218.])
    elif kind == "black":
        c0, c1 = np.array([34, 34, 38.]), np.array([6, 6, 8.])
    else:
        c0, c1 = np.array([246, 64, 48.]), np.array([186, 18, 12.])
    k = np.clip(r * 1.6, 0, 1)[..., None]
    a = c0 * (1 - k) + c1 * k
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


_CARD = {}


def card_cached(kind):
    if kind not in _CARD:
        _CARD[kind] = card(kind, 0)
    return _CARD[kind].copy()


def confetti(im, t, seed=1, n=26, dark=False):
    rnd = random.Random(seed)
    d = ImageDraw.Draw(im)
    for i in range(n):
        x0, y0 = rnd.random() * W, rnd.random() * H
        sp = 40 + rnd.random() * 90
        s = 8 + rnd.random() * 14
        x = x0 + math.sin(t * 0.8 + i) * 30
        y = (y0 + t * sp) % H
        col = CONF[i % len(CONF)] if not dark or i % 5 != 4 else (240, 240, 240)
        d.rectangle((x, y, x + s, y + s), fill=col)


# ------------------------------------------------------------------ type
def type_on(im, text, cx, cy, t, t0, size=120, col=INK, cps=16, w="ExtraBold", cursor=True, anchor="mm", shadow=False):
    """Text that types itself on, with a blinking cursor."""
    if t < t0:
        return None
    n = int((t - t0) * cps) + 1
    s = text[:n]
    f = PF(size, w)
    full_w = f.getlength(text)
    x = cx - full_w / 2 if anchor == "mm" else cx
    d = ImageDraw.Draw(im)
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x + 4, cy + 6), s, font=f, fill=(0, 0, 0, 170), anchor="lm")
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(im)
    d.text((x, cy), s, font=f, fill=col, anchor="lm")
    typing = n < len(text) or (t - t0 - len(text) / cps) < 0.6
    if cursor and typing and int(t * 3) % 2 == 0:
        cx2 = x + f.getlength(s) + 10
        d.rectangle((cx2, cy - size * 0.42, cx2 + 7, cy + size * 0.38), fill=col)
    return (x, cy - size * 0.55, x + f.getlength(text), cy + size * 0.45)


def fly(im, text, cx, cy, t, t0, size=110, col=INK, w="ExtraBold", shadow=False):
    """Letters fly in one by one (rise + fade)."""
    if t < t0:
        return None
    f = PF(size, w)
    full = f.getlength(text)
    x = cx - full / 2
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, ch in enumerate(text):
        k = eob((t - t0 - i * 0.03) / 0.35)
        a = max(0.0, min(1.0, (t - t0 - i * 0.03) / 0.2))
        if a > 0:
            d.text((x, cy + (1 - k) * 70), ch, font=f, fill=(*col[:3], int(255 * a)), anchor="lm")
        x += f.getlength(ch)
    if shadow:
        sh = lay.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.6))
        shl = Image.new("RGBA", im.size, (0, 0, 0, 255))
        shl.putalpha(sh)
        im.alpha_composite(shl, (4, 6))
    im.alpha_composite(lay)
    return (cx - full / 2, cy - size * 0.55, cx + full / 2, cy + size * 0.45)


def red_box(im, text, cx, cy, t, t0, size=110, w="ExtraBold", fg=(255, 255, 255), bg=RED):
    """A red highlight box that sweeps open, white word inside (the reference's 'different')."""
    if t < t0:
        return
    f = PF(size, w)
    tw = f.getlength(text)
    k = eo((t - t0) / 0.28)
    x0, x1 = cx - tw / 2 - 26, cx + tw / 2 + 26
    y0, y1 = cy - size * 0.62, cy + size * 0.52
    d = ImageDraw.Draw(im)
    d.rectangle((x0, y0, x0 + (x1 - x0) * k, y1), fill=bg)
    if k > 0.6:
        d.text((cx, cy), text, font=f, fill=fg, anchor="mm")


def circle(im, box, t, t0, col=RED, width=9, seed=3):
    """Hand-drawn red loop around a word."""
    if t < t0 or not box:
        return
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2 + 34, (y1 - y0) / 2 + 26
    k = eo((t - t0) / 0.45)
    pts = []
    for i in range(int(90 * k) + 1):
        a = -2.2 + i / 90 * (2 * math.pi + 0.5)
        j = 1 + 0.04 * math.sin(a * 3 + seed)
        pts.append((cx + rx * j * math.cos(a), cy + ry * j * math.sin(a)))
    if len(pts) > 1:
        ImageDraw.Draw(im).line(pts, fill=col, width=width, joint="curve")


def strike(im, box, t, t0, col=RED, width=14):
    if t < t0 or not box:
        return
    x0, y0, x1, y1 = box
    k = eo((t - t0) / 0.3)
    y = (y0 + y1) / 2 + 6
    ImageDraw.Draw(im).line((x0 - 14, y + 8, x0 - 14 + (x1 - x0 + 28) * k, y - 8), fill=col, width=width)


# ------------------------------------------------------------------ pixel icons with depth
ICONS = {
    "search": ["..XXXX.....", ".X....X....", "X......X...", "X......X...", "X......X...", "X......X...",
               ".X....X....", "..XXXXXX...", ".......XX..", "........XX.", ".........XX"],
    "mic": ["...XXX...", "..XXXXX..", "..XXXXX..", "..XXXXX..", "..XXXXX..", "X.XXXXX.X", "X.XXXXX.X",
            ".X.XXX.X.", "..X...X..", "...XXX...", "....X....", "..XXXXX.."],
    "pin": ["..XXXXX..", ".XXXXXXX.", "XXX...XXX", "XX.....XX", "XXX...XXX", ".XXXXXXX.", "..XXXXX..",
            "...XXX...", "....X...."],
    "eye": ["....XXXXX....", "..XX.....XX..", ".X...XXX...X.", "X...XXXXX...X", ".X...XXX...X.",
            "..XX.....XX..", "....XXXXX...."],
    "phone": ["XXXXXXX", "X.....X", "X.....X", "X.....X", "X.....X", "X.....X", "X.....X", "X.....X",
              "X.....X", "X..X..X", "XXXXXXX"],
    "person": ["...XXX...", "..XXXXX..", "..XXXXX..", "...XXX...", ".........", ".XXXXXXX.", "XXXXXXXXX",
               "XXXXXXXXX", "XXXXXXXXX"],
    "chart": ["........XX", "........XX", ".....XX.XX", ".....XX.XX", "..XX.XX.XX", "..XX.XX.XX",
              "XXXXXXXXXX"],
    "wifi": [".XXXXXXX.", "X.......X", "..XXXXX..", ".X.....X.", "...XXX...", "....X...."],
}


def pixel_icon(im, name, cx, cy, t, t0, px=22, col=RED, depth=(205, 205, 210), bob=True):
    if t < t0:
        return
    g = ICONS[name]
    k = eob((t - t0) / 0.4)
    s = px * k
    if s < 1:
        return
    hgt, wid = len(g), len(g[0])
    dy = math.sin(t * 2.2) * 8 if bob else 0
    x0 = cx - wid * s / 2
    y0 = cy - hgt * s / 2 + dy
    d = ImageDraw.Draw(im)
    dd = s * 0.45
    for r, row in enumerate(g):            # extruded depth first
        for c, ch in enumerate(row):
            if ch == "X":
                d.rectangle((x0 + c * s + dd, y0 + r * s + dd, x0 + (c + 1) * s + dd, y0 + (r + 1) * s + dd),
                            fill=depth)
    for r, row in enumerate(g):
        for c, ch in enumerate(row):
            if ch == "X":
                d.rectangle((x0 + c * s, y0 + r * s, x0 + (c + 1) * s - 2, y0 + (r + 1) * s - 2), fill=col)


def count_grid(im, cx, cy, t, t0, t1, rows=10, cols=10, cell=46, gap=10, on=RED, off=(210, 210, 214)):
    if t < t0 - 0.3:
        return
    n = int(rows * cols * eo((t - t0) / max(0.1, t1 - t0)))
    x0 = cx - (cols * (cell + gap) - gap) / 2
    y0 = cy - (rows * (cell + gap) - gap) / 2
    d = ImageDraw.Draw(im)
    for i in range(rows * cols):
        r, c = divmod(i, cols)
        d.rectangle((x0 + c * (cell + gap), y0 + r * (cell + gap), x0 + c * (cell + gap) + cell,
                     y0 + r * (cell + gap) + cell), fill=on if i < n else off)


def bar(im, cx, cy, t, t0, t1, w=620, h=26, on=RED, off=(70, 70, 76)):
    if t < t0:
        return
    k = eo((t - t0) / max(0.1, t1 - t0))
    d = ImageDraw.Draw(im)
    d.rectangle((cx - w / 2, cy, cx + w / 2, cy + h), fill=off)
    d.rectangle((cx - w / 2, cy, cx - w / 2 + w * k, cy + h), fill=on)


def chip(im, text, x, y, t, t0, bg=(255, 255, 255), fg=INK, size=44, dot=RED):
    if t < t0:
        return
    k = eob((t - t0) / 0.35)
    f = PF(size, "Bold")
    tw = f.getlength(text)
    sc = max(0.0, k)
    w_, h_ = (tw + 96) * sc, (size + 38) * sc
    if w_ < 4:
        return
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x, y - h_ / 2, x + w_, y + h_ / 2), h_ / 2, fill=bg)
    if sc > 0.8:
        d.ellipse((x + 26, y - 9, x + 44, y + 9), fill=dot)
        d.text((x + 62, y), text, font=f, fill=fg, anchor="lm")


def scrim(im, top=0.0, bottom=0.55):
    """Soft dark gradient so white type reads over footage."""
    y = np.linspace(0, 1, H)[:, None]
    a = np.clip((y - 0.42) / 0.5, 0, 1) * bottom * 255 + np.clip((0.18 - y) / 0.18, 0, 1) * top * 255
    lay = np.zeros((H, W, 4), np.uint8)
    lay[..., 3] = np.repeat(a, W, 1).astype(np.uint8)
    im.alpha_composite(Image.fromarray(lay))


_LOGO = {}


def logo(size):
    if size not in _LOGO:
        im = Image.open(os.path.join(ROOT, "assets", "brand", "logo_white_transparent.png")).convert("RGBA")
        _LOGO[size] = im.resize((size, int(im.height * size / im.width)), Image.LANCZOS)
    return _LOGO[size]


def logo_bug(im, on_light=False):
    lg = logo(220)
    if on_light:
        red = Image.new("RGBA", lg.size, (*RED, 255))
        red.putalpha(lg.split()[3])
        lg = red
    else:
        sh = Image.new("RGBA", lg.size, (0, 0, 0, 255))
        sh.putalpha(lg.split()[3].point(lambda v: int(v * 0.55)))
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        lay.alpha_composite(sh, (W - 220 - 50 + 3, 64 + 4))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    im.alpha_composite(lg, (W - 220 - 50, 64))


# ------------------------------------------------------------------ footage
def shot_frame(name, a, b, u, bright=1.0):
    f = int(round(a + (b - a) * max(0.0, min(1.0, u))))
    p = os.path.join(ROOT, "renders", "frames", name, f"{f:04d}.png")
    im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 60, 2))
    ex = FZ.extra(name)
    bs = ex.get("bulge")
    if bs and bs["f0"] <= f <= bs["f1"]:
        im = FZ.bulge_warp(im, f, bs)
    arr = np.asarray(im).astype(np.float32) / 255
    arr = FZ.grade(arr, FZ.LOOK.get(name.split("_")[0], "dark"))
    lum = arr.mean(2, keepdims=True)
    arr = lum + (arr - lum) * (1.12 + 0.2 * (bright - 1))      # punchier colour
    arr = arr * bright
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if bs:
        FZ.burst_cards(ov, f, bs)
    img.alpha_composite(ov)
    return img


_V1 = {}


def v1_frame(t_clip):
    """The owner's notification-burst clip: old top bar and captions cropped out, gentle push-in."""
    n = int(round(t_clip * 30))
    if n not in _V1:
        p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{n / 30:.4f}", "-i", V1CLIP, "-frames:v", "1",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        _V1.clear()
        _V1[n] = Image.frombytes("RGB", (1080, 1920), p)
    src = _V1[n]
    top, bot = 250, 1430
    hh = bot - top
    ww = int(hh * 9 / 16)
    x0 = (1080 - ww) // 2
    im = src.crop((x0, top, x0 + ww, bot)).resize((W, H), Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32) / 255
    lum = arr.mean(2, keepdims=True)
    arr = np.clip(lum + (arr - lum) * 1.25, 0, 1) * 1.08
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")


# ------------------------------------------------------------------ the edit (seconds on the voice-over clock)
SEG = [
    # (t0, t1, source)
    (0.0, 3.6, ("shot", "S1a_cafe_wide", 1, 93, 1.18)),          # bright café open
    (3.6, 6.0, ("shot", "S1c_bedside_overhead", 30, 91, 1.15)),   # chai + notifications bulge
    (6.0, 9.0, ("v1", 6.3, 9.6)),                                 # owner's notification burst clip
    (9.0, 11.5, ("card", "grey")),
    (11.5, 13.5, ("shot", "S1b_cafe_macro", 1, 48, 1.05)),
    (13.5, 16.4, ("shot", "S2a_port_track", 70, 138, 1.0)),
    (16.4, 20.3, ("card", "black")),
    (20.3, 25.6, ("shot", "S6a_lab", 1, 203, 1.0)),
    (25.6, 27.8, ("card", "red")),
    (27.8, 31.5, ("shot", "S5a_hall_crane", 1, 132, 1.0)),
    (31.5, 34.3, ("shot", "S5b_cards_track", 1, 63, 1.0)),
    (34.3, 38.4, ("shot", "S7a_reveal", 1, 120, 1.05)),
    (38.4, 42.4, ("shot", "S7b_close", 1, 110, 1.05)),
    (42.4, 48.0, ("shot", "S5c_auction", 1, 184, 1.0)),
    (48.0, 51.3, ("card", "grey")),
    (51.3, 56.3, ("card", "black")),
    (56.3, 59.0, ("shot", "S3a_diaphragm", 1, 108, 1.0)),
    (59.0, 64.0, ("shot", "S4a_permission", 1, 197, 1.0)),
    (64.0, 67.6, ("shot", "S6b_gallery", 1, 156, 1.0)),
    (67.6, 70.3, ("card", "black")),
    (70.3, DUR, ("card", "grey")),
]


def overlays(im, t, kind):
    """All kinetic graphics, keyed to the voice-over clock t."""
    L = (kind == "grey")
    # 0: hook question on the bright café
    if t < 3.6:
        scrim(im, bottom=0.55)
        b = type_on(im, "kya aapka phone", W / 2, 1300, t, 0.15, size=92, col=(255, 255, 255), shadow=True)
        b2 = fly(im, "sun raha hai?", W / 2, 1430, t, 1.2, size=118, col=(255, 255, 255), shadow=True)
        if b2:
            f = PF(118)
            x0 = W / 2 - f.getlength("sun raha hai?") / 2
            circle(im, (x0, 1430 - 60, x0 + f.getlength("sun"), 1430 + 50), t, 1.9)
        for nm, x, y, t0 in (("RAJU", 0.24, 0.36, 0.5), ("SHARMA", 0.62, 0.40, 0.8)):
            chip(im, nm, x * W - 70, y * H, t, t0, bg=RED, fg=(255, 255, 255), size=34, dot=(255, 255, 255))
    elif t < 6.0:
        scrim(im, bottom=0.45)
        fly(im, "agli subah...", W / 2, 1420, t, 3.75, size=104, col=(255, 255, 255), shadow=True)
    elif t < 9.0:
        scrim(im, bottom=0.5)
        red_box(im, "goa ads", W / 2, 1360, t, 6.15, size=120)
        fly(im, "everywhere.", W / 2, 1500, t, 6.6, size=96, col=(255, 255, 255), shadow=True)
    elif t < 11.5:
        confetti(im, t, 4)
        pixel_icon(im, "search", W / 2, 640, t, 9.05, px=24)
        d = ImageDraw.Draw(im)
        k = eo((t - 9.2) / 0.3)
        if k > 0:
            d.rounded_rectangle((130, 930, 130 + 820 * k, 1050), 60, fill=(255, 255, 255))
        sb = type_on(im, "goa trip", 210, 990, t, 9.5, size=64, col=INK, anchor="lm", cps=12)
        strike(im, sb, t, 10.4)
        type_on(im, "kabhi search", W / 2, 1230, t, 10.5, size=96, cps=22)
        red_box(im, "nahi kiya.", W / 2, 1360, t, 10.9, size=96)
    elif t < 13.5:
        scrim(im, bottom=0.55)
        fly(im, "bas baatein", W / 2, 1300, t, 11.6, size=110, col=(255, 255, 255), shadow=True)
        red_box(im, "ki thi.", W / 2, 1440, t, 12.2, size=110)
    elif t < 16.4:
        scrim(im, bottom=0.5)
        pixel_icon(im, "mic", W / 2, 560, t, 13.7, px=26, depth=(90, 20, 18))
        b = type_on(im, "sun raha tha?", W / 2, 1400, t, 14.0, size=112, col=(255, 255, 255), shadow=True)
        circle(im, b, t, 15.2)
    elif t < 20.3:
        confetti(im, t, 7, dark=True)
        type_on(im, "google.", W / 2, 700, t, 16.6, size=150, col=(255, 255, 255))
        type_on(im, "meta.", W / 2, 880, t, 17.8, size=150, col=(255, 255, 255))
        fly(im, "tech companies kehti hain:", W / 2, 1120, t, 18.6, size=58, col=(200, 200, 206), w="SemiBold")
        red_box(im, "secretly nahi sunte.", W / 2, 1250, t, 19.3, size=80)
    elif t < 25.6:
        scrim(im, bottom=0.6)
        d = ImageDraw.Draw(im)
        k = eo((t - 20.4) / 0.3)
        if k > 0:
            d.rounded_rectangle((W / 2 - 360, 170, W / 2 - 360 + 720 * k, 760), 40, fill=(255, 255, 255, 235))
        count_grid(im, W / 2, 440, t, 20.6, 23.0, rows=8, cols=10, cell=50, gap=12)
        type_on(im, "1000s of apps tested", W / 2, 700, t, 20.8, size=50, col=INK, cps=24, w="Bold")
        b = fly(im, "secret recording?", W / 2, 1330, t, 22.2, size=96, col=(255, 255, 255), shadow=True)
        strike(im, b, t, 23.6)
        red_box(im, "no proof.", W / 2, 1480, t, 24.0, size=100)
    elif t < 27.8:
        confetti(im, t, 9)
        type_on(im, "toh asli", W / 2, 860, t, 25.7, size=140, col=(255, 255, 255), cps=14)
        fly(im, "game?", W / 2, 1040, t, 26.4, size=190, col=(255, 255, 255))
    elif t < 31.5:
        scrim(im, bottom=0.5)
        fly(im, "data.", W / 2, 1380, t, 28.2, size=200, col=(255, 255, 255), shadow=True)
        bar(im, W / 2, 1520, t, 28.6, 31.3, w=560, off=(255, 255, 255))
    elif t < 34.3:
        scrim(im, bottom=0.55)
        d = ImageDraw.Draw(im)
        k = eo((t - 31.6) / 0.3)
        if k > 0:
            d.rounded_rectangle((110, 1240, 110 + 860 * k, 1360), 60, fill=(255, 255, 255))
        type_on(im, "goa hotels near baga", 190, 1300, t, 32.2, size=56, col=INK, anchor="lm", cps=18)
        fly(im, "dost ne search kiya.", W / 2, 1480, t, 32.8, size=78, col=(255, 255, 255), shadow=True)
    elif t < 38.4:
        scrim(im, bottom=0.45)
        pixel_icon(im, "pin", W / 2, 420, t, 34.4, px=24)
        for i, (txt, t0) in enumerate((("location", 34.5), ("patterns", 35.1), ("interests", 35.7),
                                       ("online activity", 36.6))):
            chip(im, txt, 120 + (i % 2) * 70, 1010 + i * 120, t, t0, size=46)
        red_box(im, "= signals", W / 2, 1560, t, 37.8, size=100)
    elif t < 42.4:
        scrim(im, bottom=0.5)
        fly(im, "ad systems", W / 2, 1290, t, 38.6, size=100, col=(255, 255, 255), shadow=True)
        red_box(im, "connect karte hain", W / 2, 1430, t, 40.3, size=80)
        for nm, x, t0 in (("RAJU", 250, 40.6), ("SHARMA", 640, 40.9)):
            chip(im, nm, x, 1600, t, t0, bg=RED, fg=(255, 255, 255), size=34, dot=(255, 255, 255))
        if t > 41.2:
            k = eo((t - 41.2) / 0.4)
            ImageDraw.Draw(im).line((430, 1600, 430 + 200 * k, 1600), fill=(255, 255, 255), width=6)
    elif t < 48.0:
        scrim(im, top=0.0, bottom=0.62)
        for i, (txt, t0) in enumerate((("browsing history", 42.9), ("shopping habits", 43.9), ("age group", 45.0),
                                       ("preferences", 46.9))):
            y = 1090 + i * 140
            if i == 3:
                red_box(im, txt, W / 2, y, t, t0, size=76)
            else:
                fly(im, txt, W / 2, y, t, t0, size=76, col=(255, 255, 255), shadow=True)
    elif t < 51.3:
        confetti(im, t, 12)
        pixel_icon(im, "person", W / 2, 560, t, 48.1, px=30)
        for i, (txt, t0) in enumerate((("location", 48.3), ("searches", 48.6), ("friends", 48.9))):
            chip(im, txt, 150 + i * 260, 860, t, t0, bg=INK, fg=(255, 255, 255), size=38)
        type_on(im, "aapka", W / 2, 1120, t, 49.0, size=96, cps=18)
        red_box(im, "digital profile", W / 2, 1270, t, 49.4, size=100)
    elif t < 56.3:
        confetti(im, t, 15, dark=True)
        pixel_icon(im, "chart", W / 2, 520, t, 51.4, px=30, depth=(70, 18, 14))
        type_on(im, "algorithm", W / 2, 860, t, 52.4, size=140, col=(255, 255, 255), cps=16)
        fly(im, "aapka next interest", W / 2, 1060, t, 53.6, size=70, col=(200, 200, 206), w="SemiBold")
        red_box(im, "predict karta hai", W / 2, 1200, t, 54.5, size=90)
        bar(im, W / 2, 1340, t, 54.6, 56.1, w=600)
    elif t < 59.0:
        scrim(im, bottom=0.55)
        b = fly(im, "microphone?", W / 2, 1380, t, 56.8, size=120, col=(255, 255, 255), shadow=True)
        strike(im, b, t, 57.9)
        fly(im, "zaroorat hi nahi.", W / 2, 1520, t, 58.1, size=72, col=(255, 255, 255), shadow=True)
    elif t < 64.0:
        scrim(im, bottom=0.55)
        red_box(im, "microphone access", W / 2, 1330, t, 60.2, size=84)
        type_on(im, "sirf permission se.", W / 2, 1480, t, 62.6, size=72, col=(255, 255, 255), shadow=True, cps=20)
    elif t < 67.6:
        scrim(im, bottom=0.5)
        fly(im, "har ad, har click", W / 2, 1380, t, 64.6, size=92, col=(255, 255, 255), shadow=True)
        red_box(im, "track hota hai.", W / 2, 1520, t, 65.8, size=86)
    elif t < 70.3:
        confetti(im, t, 18, dark=True)
        pixel_icon(im, "eye", W / 2, 620, t, 67.7, px=34, depth=(80, 18, 14))
        type_on(im, "sunta nahi.", W / 2, 960, t, 67.9, size=120, col=(255, 255, 255), cps=18)
        red_box(im, "dekhta hai.", W / 2, 1120, t, 68.7, size=120)
        fly(im, "your digital behavior", W / 2, 1300, t, 69.0, size=56, col=(200, 200, 206), w="SemiBold")
    else:
        confetti(im, t, 21)
        lg = logo(640)
        red = Image.new("RGBA", lg.size, (*RED, 255))
        red.putalpha(lg.split()[3].point(lambda v: int(v * eo((t - 70.4) / 0.5))))
        im.alpha_composite(red, (int(W / 2 - 320), int(700 + (1 - eo((t - 70.4) / 0.5)) * 30)))
        # follow button, clicked by a cursor
        if t > 71.0:
            k = eob((t - 71.0) / 0.35)
            press = 0.92 if 72.2 < t < 72.45 else 1.0
            bw, bh = 420 * k * press, 120 * k * press
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((W / 2 - bw / 2, 1180 - bh / 2, W / 2 + bw / 2, 1180 + bh / 2), bh / 2,
                                fill=RED if t < 72.3 else INK)
            if k > 0.8:
                d.text((W / 2, 1180), "follow" if t < 72.3 else "following", font=PF(52, "Bold"),
                       fill=(255, 255, 255), anchor="mm")
        if t > 71.3:
            u = eo((t - 71.3) / 0.9)
            cx, cy = 900 + (W / 2 + 40 - 900) * u, 1560 + (1205 - 1560) * u
            d = ImageDraw.Draw(im)
            d.polygon([(cx, cy), (cx, cy + 62), (cx + 16, cy + 48), (cx + 30, cy + 78), (cx + 42, cy + 72),
                       (cx + 28, cy + 44), (cx + 50, cy + 44)], fill=INK, outline=(255, 255, 255))
        fly(im, "just know it.", W / 2, 1420, t, 72.6, size=70, col=INK, w="Bold")


def compose(i):
    t = i / FPS
    seg = next(s for s in SEG if s[0] <= t < s[1]) if t < DUR else SEG[-1]
    t0, t1, src = seg
    u = (t - t0) / (t1 - t0)
    if src[0] == "shot":
        _, name, a, b, br = src
        im = shot_frame(name, a, b, u, br)
        kind = "shot"
    elif src[0] == "v1":
        im = v1_frame(src[1] + (src[2] - src[1]) * u)
        kind = "shot"
    else:
        kind = src[1]
        im = card_cached(kind)
    # quick punch-in on every cut (keeps it lively)
    if kind == "shot" and t - t0 < 0.25:
        z = 1.06 - 0.06 * eo((t - t0) / 0.25)
        cw, ch = int(W / z), int(H / z)
        im = im.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
    overlays(im, t, kind)
    if not (kind == "grey" and t >= 70.3):
        logo_bug(im, on_light=(kind == "grey"))
    # a 3-frame white flash on the hard cuts between footage and cards
    if t - t0 < 2 / FPS and t0 > 0:
        im = Image.blend(im.convert("RGB"), Image.new("RGB", (W, H), (255, 255, 255)), 0.35).convert("RGBA")
    return np.asarray(im.convert("RGB")).tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "final", "Just_KnowIt_phone_listening_reel.mp4"))
    ap.add_argument("--still", type=float, default=None)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.still is not None:
        Image.frombytes("RGB", (W, H), compose(int(a.still * FPS))).save(a.out)
        print("->", a.out)
        return
    n = int(DUR * FPS)
    silent = a.out.replace(".mp4", "_silent.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    with Pool(a.workers) as pool:
        for k, buf in enumerate(pool.imap(compose, range(n), chunksize=6)):
            ff.stdin.write(buf)
            if k % 300 == 0:
                print(f"reel {k}/{n}", flush=True)
    ff.stdin.close()
    ff.wait()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", VO, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "apad,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{DUR}", "-movflags", "+faststart", a.out], check=True)
    os.remove(silent)
    print("->", a.out)


if __name__ == "__main__":
    main()
