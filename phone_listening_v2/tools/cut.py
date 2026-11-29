"""The final edit, exactly as the channel owner ordered it (silent, no voice):

  1. Raju and Sharma talking at the café table.
  2. The chai glass and the phone; the notifications bulge out.
  3. The reference video's script, lines 2 and 4-16, unchanged, as English captions with Hinglish under them.

Bright grade, Just KnowIt branding (logo bug, name tags, red end card), labels and 2D motion graphics.

  python3 tools/cut.py [--still N] [--out final/Just_KnowIt_phone_listening.mp4] [--workers 4]
"""
import argparse
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finish as FZ  # noqa: E402  (grade, halation, fonts, bulge, labels)

ROOT = FZ.ROOT
W, H, FPS = FZ.W, FZ.H, 24
F = FZ.F
BRAND = (192, 1, 16)
CORAL, TEAL, AMBER, VIOLET, CREAM, INK = (255, 90, 78), (18, 181, 166), (255, 176, 32), (108, 92, 231), (255, 246, 234), (24, 22, 30)

# ------------------------------------------------------------------ the script (reference lines 2, 4-16)
L = {
    2: ("So, is your phone secretly listening to you?",
        "Toh kya aapka phone chupke se aapki baatein sun raha hai?"),
    4: ("That night, you see an air fryer ad. You never searched for it.",
        "Usi raat aapko air fryer ka ad dikhta hai. Aapne kabhi search nahi kiya."),
    5: ("It feels like your phone must have been listening.",
        "Lagta hai phone zaroor sun raha tha."),
    "6a": ("But researchers who've studied thousands of apps",
           "Lekin hazaaron apps study karne wale researchers ko"),
    "6b": ("haven't found evidence of apps secretly recording conversations for ads.",
           "ads ke liye chupke se baatein record karne ka koi saboot nahi mila."),
    7: ("And big tech companies like Google and Meta say they don't.",
        "Aur Google aur Meta jaisi badi tech companies kehti hain ki woh aisa nahi karti."),
    8: ("So how did the ad know? Here's what's really going on.",
        "Toh ad ko pata kaise chala? Asli baat yeh hai."),
    9: ("Your phone knows where you are, and it knows who you were with: your friend.",
        "Aapka phone jaanta hai aap kahan ho, aur kiske saath the: aapka dost."),
    10: ("If your phones were in the same café, ad systems can guess you're connected.",
         "Agar dono phone ek hi café mein the, toh ad systems samajh jaate hain ki aap jude ho."),
    11: ("So when your friend searched for air fryers, they decided you might be interested too.",
         "Toh jab dost ne air fryer search kiya, system ne socha aapko bhi interest hoga."),
    "12a": ("Add in your browsing, your shopping, your age,",
            "Aapki browsing, shopping, umar,"),
    "12b": ("and what people like you buy, and the guesses get scarily good.",
            "aur aap jaise log kya khareedte hain, sab milake andaza darawna had tak sahi."),
    "13a": ("But here's the twist. Ad systems don't need to hear you.",
            "Lekin twist yeh hai: ad systems ko aapko sunne ki zaroorat hi nahi."),
    "13b": ("They often already know enough about you to predict what you'll talk about.",
            "Woh aksar pehle se itna jaante hain ki aap kya baat karoge, andaza laga lete hain."),
    "14a": ("And if an app is using your microphone,",
            "Aur agar koi app aapka mic use kar raha hai,"),
    "14b": ("most modern phones show a small coloured dot at the top of the screen.",
            "toh zyadatar naye phones screen ke upar ek chhota rangeen dot dikhate hain."),
    "15a": ("So that ad that seemed to read your mind probably wasn't listening.",
            "Toh jo ad aapka mann padh raha tha, woh shayad sun nahi raha tha."),
    "15b": ("It was watching everything else.",
            "Woh baaki sab kuch dekh raha tha."),
    "16a": ("Have you ever seen an ad after just talking about something?",
            "Kya aapne kabhi baat karte hi koi ad dekha hai?"),
    "16b": ("Maybe your friend who's convinced their phone is listening to them.",
            "Shayad aapka woh dost, jo maanta hai ki uska phone sunta hai."),
}

# ------------------------------------------------------------------ the edit
# ("shot", name, first_frame, last_frame, speed) or ("gfx", kind, n_frames)
# beats: list of (local_frame_start, caption_key); labels: list of (local_frame, text, x, y, colour)
EDIT = [
    dict(src=("shot", "S1a_cafe_wide", 1, 93, 1.0), beats=[],
         chips=[(8, "Irani Café · evening", 0.08, 0.13, AMBER)],
         names=[(14, "RAJU", 0.24, 0.36), (22, "SHARMA", 0.62, 0.40)]),
    dict(src=("shot", "S1b_cafe_macro", 1, 74, 1.0), beats=[], chips=[(4, "Talking about Goa", 0.08, 0.13, CORAL)]),
    dict(src=("shot", "S1c_bedside_overhead", 1, 91, 1.0), beats=[], chips=[(4, "Next morning", 0.08, 0.13, TEAL)]),
    dict(src=("shot", "S2a_port_track", 62, 138, 1.0), beats=[(0, 2)]),
    dict(src=("gfx", "ad", 110), beats=[(0, 4)]),
    dict(src=("shot", "S2b_mems_orbit", 25, 102, 1.0), beats=[(0, 5)], chips=[(10, "Microphone", 0.08, 0.13, TEAL)]),
    dict(src=("shot", "S6a_lab", 1, 203, 1.0), beats=[(0, "6a"), (100, "6b")],
         counter=dict(text="apps studied", start=0, end=17000, suffix="+", f0=8, f1=80, x=0.5, y=0.09),
         chips=[(110, "No evidence found", 0.08, 0.20, TEAL)]),
    dict(src=("gfx", "bigtech", 96), beats=[(0, 7)]),
    dict(src=("shot", "S5a_hall_crane", 37, 132, 1.0), beats=[(0, 8)], chips=[(10, "Here's what's really going on", 0.08, 0.13, AMBER)]),
    dict(src=("shot", "S7a_reveal", 1, 120, 1.0), beats=[(0, 9)],
         chips=[(12, "Location: Irani Café", 0.08, 0.13, TEAL), (40, "With: your friend", 0.08, 0.19, CORAL)]),
    dict(src=("shot", "S7b_close", 1, 110, 1.0), beats=[(0, 10)], chips=[(10, "Same café · same Wi-Fi", 0.08, 0.13, VIOLET)]),
    dict(src=("shot", "S5b_cards_track", 1, 63, 0.6), beats=[(0, 11)], chips=[(8, "Friend searched: air fryer", 0.08, 0.13, AMBER)]),
    dict(src=("shot", "S5c_auction", 1, 184, 1.0), beats=[(0, "12a"), (92, "12b")],
         chips=[(6, "Browsing", 0.08, 0.13, TEAL), (24, "Shopping", 0.08, 0.19, CORAL), (42, "Age", 0.08, 0.25, AMBER),
                (100, "People like you", 0.08, 0.31, VIOLET)]),
    dict(src=("shot", "S3a_diaphragm", 1, 108, 1.0), beats=[(0, "13a")], chips=[(16, "Listening: not needed", 0.08, 0.13, CORAL)]),
    dict(src=("gfx", "predict", 110), beats=[(0, "13b")]),
    dict(src=("shot", "S4a_permission", 1, 197, 1.0), beats=[(0, "14a"), (98, "14b")]),
    dict(src=("shot", "S6b_gallery", 1, 156, 0.8), beats=[(0, "15a"), (110, "15b")], chips=[(118, "Watching, not listening", 0.08, 0.13, AMBER)]),
    dict(src=("shot", "S7a_reveal", 121, 177, 0.5), beats=[(0, "16a")]),
    dict(src=("gfx", "share", 100), beats=[(0, "16b")]),
    dict(src=("gfx", "end", 84), beats=[]),
]


def seg_len(seg):
    s = seg["src"]
    if s[0] == "gfx":
        return s[2]
    _, name, a, b, sp = s
    return int(round((b - a + 1) / sp))


TIMELINE = []          # (segment index, local frame)
for i, seg in enumerate(EDIT):
    for k in range(seg_len(seg)):
        TIMELINE.append((i, k))


# ------------------------------------------------------------------ drawing helpers
def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def pill(ov, x, y, text, col, a, size=34):
    """A clean label chip: coloured dot, white text on a dark frosted pill. Slides in from the left."""
    if a <= 0:
        return
    f = F("dm", size, 650)
    tw = f.getlength(text)
    pad = 26
    w_ = tw + pad * 2 + 30
    h_ = size + 30
    x = x * W - (1 - a) * 40
    y = y * H
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x, y, x + w_, y + h_), h_ / 2, fill=(14, 14, 18, int(175 * a)))
    d.ellipse((x + pad - 4, y + h_ / 2 - 8, x + pad + 12, y + h_ / 2 + 8), fill=(*col, int(255 * a)))
    d.text((x + pad + 30, y + h_ / 2), text, font=f, fill=(255, 255, 255, int(255 * a)), anchor="lm")
    ov.alpha_composite(lay)


def name_tag(ov, x, y, name, a):
    if a <= 0:
        return
    f = F("dm", 36, 750)
    x, y = x * W, y * H - (1 - a) * 20
    tw = f.getlength(name)
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((x - tw / 2 - 22, y - 30, x + tw / 2 + 22, y + 30), 30, fill=(*BRAND, int(235 * a)))
    d.text((x, y), name, font=f, fill=(255, 255, 255, int(255 * a)), anchor="mm")
    d.polygon([(x - 10, y + 29), (x + 10, y + 29), (x, y + 44)], fill=(*BRAND, int(235 * a)))


def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if cur and f.getlength(t) > maxw:
            lines.append(cur)
            cur = w_
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def caption(ov, key, a, rise):
    """English line (white) with the Hinglish line under it (amber). Fades and rises in."""
    if a <= 0:
        return
    en, hi = L[key]
    fe, fh = F("dm", 54, 700), F("dm", 40, 550)
    le, lh = wrap(en, fe, 930), wrap(hi, fh, 930)
    blk = len(le) * 66 + 18 + len(lh) * 50
    y = 1600 - blk + (1 - rise) * 22
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((60, y - 26, W - 60, y + blk + 18), 34, fill=(10, 10, 14, int(150 * a)))
    ov.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))
    d = ImageDraw.Draw(ov)
    for line in le:
        d.text((W / 2, y + 30), line, font=fe, fill=(255, 255, 255, int(255 * a)), anchor="mm")
        y += 66
    y += 18
    for line in lh:
        d.text((W / 2, y + 22), line, font=fh, fill=(255, 209, 102, int(255 * a)), anchor="mm")
        y += 50


_LOGO = {}


def logo(size, white=True):
    k = (size, white)
    if k not in _LOGO:
        p = "logo_white_transparent.png" if white else "logo_justknowit.png"
        im = Image.open(os.path.join(ROOT, "assets", "brand", p)).convert("RGBA")
        _LOGO[k] = im.resize((size, int(im.height * size / im.width)), Image.LANCZOS)
    return _LOGO[k]


def bug(ov, on_bright=False):
    """Small Just KnowIt logo, top-right, on every shot (red on bright backgrounds, white on footage)."""
    lg = logo(170)
    if on_bright:
        red = Image.new("RGBA", lg.size, (*BRAND, 255))
        red.putalpha(lg.split()[3])
        lg = red
    a = lg.split()[3].point(lambda v: int(v * 0.85))
    lg2 = lg.copy()
    lg2.putalpha(a)
    ov.alpha_composite(lg2, (W - 170 - 54, 70))


# ------------------------------------------------------------------ 2D motion-graphic scenes (bright)
def bright_bg(k, c1=(255, 236, 214), c2=(255, 201, 186)):
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array(c1, np.float32) * (1 - y) + np.array(c2, np.float32) * y
    a = np.repeat(a, W, 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((xx - W * (0.3 + 0.1 * math.sin(k / 30))) / 600) ** 2 + ((yy - 700) / 700) ** 2))[..., None]
    a = a + g * 18
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def phone_frame(im, cx, cy, w, scale=1.0):
    w = int(w * scale)
    h = int(w * 2.08)
    d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((cx - w / 2 + 10, cy - h / 2 + 24, cx + w / 2 + 10, cy + h / 2 + 24), 70, fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 70, fill=INK)
    d.rounded_rectangle((cx - w / 2 + 16, cy - h / 2 + 16, cx + w / 2 - 16, cy + h / 2 - 16), 58, fill=(250, 250, 252))
    d.ellipse((cx - 12, cy - h / 2 + 36, cx + 12, cy - h / 2 + 60), fill=INK)
    return (cx - w / 2 + 16, cy - h / 2 + 16, cx + w / 2 - 16, cy + h / 2 - 16)


def gfx(kind, k, n):
    im = bright_bg(k)
    d = ImageDraw.Draw(im)
    t = k / max(1, n - 1)
    if kind == "ad":
        e = ease_out(k / 14)
        scr = phone_frame(im, W / 2, 780 + (1 - e) * 60, 470)
        d = ImageDraw.Draw(im)
        x0, y0, x1, y1 = scr
        d.text((x0 + 40, y0 + 70), "11:47 PM", font=F("dm", 34, 650), fill=INK, anchor="lm")
        ec = ease_out((k - 10) / 14)
        if ec > 0:   # the ad card slides up into the screen and stays inside it
            card = Image.new("RGBA", im.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(card)
            cy_end = y0 + 440
            cy = (y1 + 320) - ((y1 + 320) - cy_end) * ec
            d.rounded_rectangle((x0 + 24, cy - 300, x1 - 24, cy + 160), 36, fill=(255, 255, 255))
            d.rounded_rectangle((x0 + 24, cy - 300, x1 - 24, cy - 30), 36, fill=CORAL)
            d.rectangle((x0 + 24, cy - 66, x1 - 24, cy - 30), fill=CORAL)
            bx, by = (x0 + x1) / 2, cy - 165   # a simple air-fryer drawing
            d.rounded_rectangle((bx - 90, by - 80, bx + 90, by + 90), 40, fill=(255, 255, 255))
            d.rounded_rectangle((bx - 60, by - 20, bx + 60, by + 50), 18, fill=(40, 40, 46))
            d.ellipse((bx - 14, by - 64, bx + 14, by - 36), fill=CORAL)
            d.text((x0 + 50, cy + 10), "Sponsored", font=F("dm", 28, 500), fill=(120, 120, 126), anchor="lm")
            d.text((x0 + 50, cy + 62), "CrispPot Air Fryer", font=F("dm", 40, 750), fill=INK, anchor="lm")
            d.text((x0 + 50, cy + 112), "Crispy, with 80% less oil", font=F("dm", 30, 500), fill=(70, 70, 76), anchor="lm")
            mask = Image.new("L", im.size, 0)
            ImageDraw.Draw(mask).rounded_rectangle((x0, y0, x1, y1), 58, fill=255)
            card.putalpha(Image.fromarray(np.minimum(np.asarray(card.split()[3]), np.asarray(mask))))
            im.alpha_composite(card)
            d = ImageDraw.Draw(im)
        es = ease_out((k - 40) / 14)
        if es > 0:   # the search history is empty
            y = 1180 + (1 - es) * 30
            d.rounded_rectangle((170, y, W - 170, y + 118), 59, fill=(255, 255, 255, int(255 * es)))
            d.text((235, y + 59), "Recent searches:  none", font=F("dm", 38, 600), fill=(90, 90, 96, int(255 * es)), anchor="lm")
            d.line((W - 330, y + 40, W - 260, y + 78), fill=(*BRAND, int(255 * es)), width=6)
            d.line((W - 330, y + 78, W - 260, y + 40), fill=(*BRAND, int(255 * es)), width=6)
    elif kind == "bigtech":
        for j, (cx, col) in enumerate(((W * 0.30, TEAL), (W * 0.70, VIOLET))):
            e = ease_out((k - j * 6) / 16)
            h = 820 * e
            d.rounded_rectangle((cx - 150, 1180 - h, cx + 150, 1180), 30, fill=col)
            for r in range(9):
                yy = 1180 - h + 60 + r * 80
                if yy < 1150:
                    for cxx in (-90, -30, 30, 90):
                        d.rounded_rectangle((cx + cxx - 18, yy, cx + cxx + 18, yy + 34), 6, fill=(255, 255, 255, 120))
            d.text((cx, 1230), "BIG TECH", font=F("dm", 38, 800), fill=INK, anchor="mm")
            em = ease_out((k - 24 - j * 6) / 12)
            if em > 0:   # a mic, then a red line through it
                my = 1180 - h - 120
                d.ellipse((cx - 70, my - 70, cx + 70, my + 70), fill=(255, 255, 255, int(255 * em)))
                d.rounded_rectangle((cx - 20, my - 44, cx + 20, my + 14), 20, fill=(*INK, int(255 * em)))
                d.arc((cx - 36, my - 20, cx + 36, my + 34), 0, 180, fill=(*INK, int(255 * em)), width=7)
                d.line((cx, my + 34, cx, my + 50), fill=(*INK, int(255 * em)), width=7)
                es = ease_out((k - 40 - j * 6) / 10)
                if es > 0:
                    d.line((cx - 60, my - 60, cx - 60 + 120 * es, my - 60 + 120 * es), fill=BRAND, width=12)
    elif kind == "predict":
        e = ease_out(k / 14)
        cx, cy = W / 2, 420
        d.ellipse((cx - 110 * e, cy - 110 * e, cx + 110 * e, cy + 110 * e), fill=VIOLET)
        d.text((cx, cy), "R", font=F("dm", 110, 800), fill=(255, 255, 255), anchor="mm")
        d.text((cx, cy + 160), "Raju · 25–34 · Mumbai", font=F("dm", 40, 650), fill=INK, anchor="mm")
        chips = [("Location", TEAL, -1), ("Friend nearby", CORAL, 1), ("Searches", AMBER, -1), ("Browsing", VIOLET, 1)]
        for j, (txt, col, sd) in enumerate(chips):
            ej = ease_out((k - 10 - j * 6) / 12)
            if ej <= 0:
                continue
            x = cx + sd * (300 + (1 - ej) * 200) - (0 if sd > 0 else 0)
            y = 700 + j * 70
            f = F("dm", 34, 650)
            tw = f.getlength(txt)
            d.rounded_rectangle((x - tw / 2 - 30, y - 30, x + tw / 2 + 30, y + 30), 30, fill=(*col, int(255 * ej)))
            d.text((x, y), txt, font=f, fill=(255, 255, 255, int(255 * ej)), anchor="mm")
        ep = ease_out((k - 46) / 30)
        if ep > 0:
            y = 1060
            d.text((cx, y - 70), "Predicted next topic", font=F("dm", 36, 600), fill=(80, 80, 86), anchor="mm")
            d.text((cx, y), "Air fryer", font=F("dm", 72, 800), fill=INK, anchor="mm")
            d.rounded_rectangle((cx - 300, y + 70, cx + 300, y + 100), 15, fill=(255, 255, 255))
            d.rounded_rectangle((cx - 300, y + 70, cx - 300 + 600 * 0.87 * ep, y + 100), 15, fill=BRAND)
            d.text((cx + 330, y + 85), f"{int(87 * ep)}%", font=F("dm", 36, 750), fill=INK, anchor="lm")
    elif kind == "share":
        e1 = ease_out(k / 12)
        a = phone_frame(im, W * 0.30, 820, 330, 0.9 + 0.1 * e1)
        b = phone_frame(im, W * 0.72, 820 + (1 - e1) * 40, 330)
        d = ImageDraw.Draw(im)
        d.text(((a[0] + a[2]) / 2, a[3] + 70), "RAJU", font=F("dm", 36, 800), fill=BRAND, anchor="mm")
        d.text(((b[0] + b[2]) / 2, b[3] + 70), "SHARMA", font=F("dm", 36, 800), fill=BRAND, anchor="mm")
        es = ease_out((k - 18) / 30)   # the ad card flies from Raju's phone to Sharma's
        x = (a[0] + a[2]) / 2 + ((b[0] + b[2]) / 2 - (a[0] + a[2]) / 2) * es
        y = 760 - 160 * math.sin(math.pi * es)
        d.rounded_rectangle((x - 120, y - 80, x + 120, y + 80), 24, fill=(255, 255, 255))
        d.rounded_rectangle((x - 120, y - 80, x + 120, y - 10), 24, fill=CORAL)
        d.text((x, y + 30), "Air fryer ad", font=F("dm", 28, 700), fill=INK, anchor="mm")
        ed = ease_out((k - 52) / 10)
        if ed > 0:
            x2 = (b[0] + b[2]) / 2
            d.rounded_rectangle((x2 - 120, 540 - (1 - ed) * 20, x2 + 120, 610 - (1 - ed) * 20), 35, fill=(*TEAL, int(255 * ed)))
            d.text((x2, 575 - (1 - ed) * 20), "Shared ✓", font=F("dm", 34, 750), fill=(255, 255, 255, int(255 * ed)), anchor="mm")
    elif kind == "end":
        im = Image.new("RGBA", (W, H), (*BRAND, 255))
        lg = logo(720)
        e = ease_out(k / 16)
        lg2 = lg.copy()
        lg2.putalpha(lg.split()[3].point(lambda v: int(v * e)))
        im.alpha_composite(lg2, (int(W / 2 - 360), int(760 + (1 - e) * 30)))
        d = ImageDraw.Draw(im)
        e2 = ease_out((k - 14) / 14)
        d.text((W / 2, 1180), "Follow Just KnowIt for more.", font=F("dm", 52, 650), fill=(255, 255, 255, int(255 * e2)), anchor="mm")
    return im


# ------------------------------------------------------------------ one output frame
def compose(gi):
    si, k = TIMELINE[gi]
    seg = EDIT[si]
    src = seg["src"]
    n = seg_len(seg)
    if src[0] == "gfx":
        img = gfx(src[1], k, n)
        orig_f, name = None, None
    else:
        _, name, a, b, sp = src
        orig_f = min(b, a + int(k * sp))
        p = os.path.join(ROOT, "renders", "frames", name, f"{orig_f:04d}.png")
        im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 55, 2))
        ex = FZ.extra(name)
        bspec = ex.get("bulge")
        if bspec and bspec["f0"] <= orig_f <= bspec["f1"]:
            im = FZ.bulge_warp(im, orig_f, bspec)
        arr = np.asarray(im).astype(np.float32) / 255
        arr = FZ.grade(arr, FZ.LOOK.get(name.split("_")[0], "dark"))
        arr = arr * 1.04 + FZ.halation(im, 0.12)
        arr = arr * FZ.vignette()
        rng = np.random.default_rng(gi * 7919)
        gr = np.repeat(np.repeat(rng.normal(0, 0.012, (H // 2, W // 2, 1)).astype(np.float32), 2, 0), 2, 1)
        arr = arr + gr
        img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if name:
        ex = FZ.extra(name)
        tr = ex.get("tracks", {})
        for tn, text, f0 in ex.get("labels", []):            # labels pinned to the 3D (MEMS parts, mic dot)
            if tn in tr and orig_f - 1 < len(tr[tn]):
                pt = tr[tn][orig_f - 1]
                if pt[2] > 0 and 0.05 < pt[0] < 0.95 and 0.18 < pt[1] < 0.66:
                    a_ = FZ.fade(orig_f, f0, 8)
                    if a_ > 0:
                        FZ.label(ov, pt, text, a_)
        if ex.get("bulge"):
            FZ.burst_cards(ov, orig_f, ex["bulge"])
        if "link" in ex and name == "S7a_reveal":
            n1, n2, f0 = ex["link"]
            if n1 in tr and n2 in tr and orig_f >= f0:
                p1, p2 = tr[n1][orig_f - 1], tr[n2][orig_f - 1]
                kk = min(1.0, (orig_f - f0) / 16)
                a_ = np.array([p1[0] * W, p1[1] * H])
                b_ = np.array([p2[0] * W, p2[1] * H])
                m = (a_ + b_) / 2 + np.array([0, -160])
                pts = [(1 - u) ** 2 * a_ + 2 * (1 - u) * u * m + u ** 2 * b_ for u in np.linspace(0, kk, 60)]
                dd = ImageDraw.Draw(ov)
                for j in range(0, len(pts) - 1, 2):
                    dd.line((*pts[j], *pts[j + 1]), fill=(255, 209, 102, 230), width=5)
    if "counter" in seg:
        c = seg["counter"]
        a_ = ease_out((k - c["f0"]) / 6)
        if a_ > 0:
            plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(plate).rounded_rectangle((W / 2 - 260, c["y"] * H - 70, W / 2 + 260, c["y"] * H + 120), 40,
                                                    fill=(12, 12, 16, int(170 * a_)))
            ov.alpha_composite(plate)
        FZ.counter_box(ov, k, c)
    for f0, text, x, y, col in seg.get("chips", []):
        pill(ov, x, y, text, col, ease_out((k - f0) / 8))
    for f0, nm, x, y in seg.get("names", []):
        name_tag(ov, x, y, nm, ease_out((k - f0) / 8))
    beats = seg.get("beats", [])
    for j, (b0, key) in enumerate(beats):
        b1 = beats[j + 1][0] if j + 1 < len(beats) else n
        if b0 <= k < b1:
            a_in = ease_out((k - b0) / 8)
            a_out = min(1.0, (b1 - k) / 6)
            caption(ov, key, min(a_in, a_out), a_in)
    if not (src[0] == "gfx" and src[1] == "end"):
        bug(ov, on_bright=src[0] == "gfx")
    img.alpha_composite(ov)
    # short dips to black between scenes 1, 2 and the explanation
    dim = 1.0
    if si in (1, 2) and k >= n - 5:
        dim = (n - k) / 6
    if si in (2, 3) and k < 5:
        dim = min(dim, (k + 1) / 6)
    out = img.convert("RGB")
    if dim < 1:
        out = Image.fromarray((np.asarray(out).astype(np.float32) * dim).astype(np.uint8))
    return np.asarray(out).tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "final", "Just_KnowIt_phone_listening.mp4"))
    ap.add_argument("--still", type=int, default=None)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.still is not None:
        Image.frombytes("RGB", (W, H), compose(a.still)).save(a.out)
        print("->", a.out)
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with Pool(a.workers) as pool:
        for i, buf in enumerate(pool.imap(compose, range(len(TIMELINE)), chunksize=4)):
            ff.stdin.write(buf)
            if i % 300 == 0:
                print(f"cut {i}/{len(TIMELINE)}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("->", a.out, f"{len(TIMELINE) / FPS:.1f}s")


if __name__ == "__main__":
    main()
