"""2D textures for v2: chalk menu board, clock face, phone screens, ad cards and data cards.
All apps/brands are fictional; all artwork is drawn here.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, "assets", "textures")
FD = os.path.join(ROOT, "assets", "fonts")
_F = {}


def F(name, size, wght=None):
    files = {"inter": "Inter.ttf", "dm": "DMSans[opsz,wght].ttf", "plex": "IBMPlexSans[wdth,wght].ttf",
             "mono": "IBMPlexMono-Medium.ttf", "monob": "IBMPlexMono-SemiBold.ttf", "caveat": "Caveat[wght].ttf",
             "play": "PlayfairDisplay[wght].ttf", "serif": "SourceSerif4[opsz,wght].ttf", "grot": "SpaceGrotesk[wght].ttf",
             "deva": "NotoSansDevanagari-Bold.ttf"}
    k = (name, size, wght)
    if k not in _F:
        f = ImageFont.truetype(os.path.join(FD, files[name]), size, layout_engine=ImageFont.Layout.RAQM)
        if wght is not None:
            try:
                axes = f.get_variation_axes()
                vals = []
                for ax in axes:
                    nm = ax.get("name", b"")
                    nm = nm.decode() if isinstance(nm, bytes) else str(nm)
                    if nm.lower().startswith("weight") or nm == "wght":
                        vals.append(wght)
                    else:
                        vals.append(ax.get("default", ax["minimum"]))
                f.set_variation_by_axes(vals)
            except Exception:
                pass
        _F[k] = f
    return _F[k]


def rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def shadowed(base, box, r, fill, blur=30, off=(0, 14), alpha=110):
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    b = (box[0] + off[0], box[1] + off[1], box[2] + off[0], box[3] + off[1])
    rr(sd, b, r, fill=(0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(sh)
    d = ImageDraw.Draw(base)
    rr(d, box, r, fill=fill)


# ------------------------------------------------------------------ cafe
def menu_board():
    W, H = 1440, 1000
    im = Image.new("RGB", (W, H), (28, 36, 32))
    rnd = random.Random(4)
    px = im.load()
    for _ in range(90000):   # chalk dust
        x, y = rnd.randrange(W), rnd.randrange(H)
        c = px[x, y]
        v = rnd.randint(0, 22)
        px[x, y] = (c[0] + v, c[1] + v, c[2] + v)
    smear = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(smear)
    for _ in range(40):
        x, y = rnd.randrange(W), rnd.randrange(H)
        sd.ellipse((x - 160, y - 30, x + 160, y + 30), fill=rnd.randint(8, 20))
    smear = smear.filter(ImageFilter.GaussianBlur(40))
    im = Image.composite(Image.new("RGB", (W, H), (70, 78, 74)), im, smear)
    d = ImageDraw.Draw(im)
    chalk = (232, 230, 220)
    d.text((W / 2, 110), "Irani Café", font=F("caveat", 120, 700), fill=chalk, anchor="mm")
    d.text((W / 2, 196), "since 1952", font=F("caveat", 52, 500), fill=(200, 196, 170), anchor="mm")
    items = [("Irani Chai", "20"), ("Bun Maska", "35"), ("Khari Biscuit", "15"), ("Osmania Biscuit", "10"),
             ("Kheema Pav", "90"), ("Mawa Cake", "30")]
    for i, (a, b) in enumerate(items):
        y = 300 + i * 105
        d.text((170, y), a, font=F("caveat", 74, 600), fill=chalk, anchor="lm")
        d.text((W - 170, y), "₹" + b, font=F("caveat", 74, 600), fill=(246, 214, 150), anchor="rm")
        for x in range(560, W - 300, 22):
            d.ellipse((x, y + 14, x + 5, y + 19), fill=(150, 150, 140))
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    im.save(os.path.join(T, "menu_board.png"))


def clock_face():
    S = 1024
    im = Image.new("RGB", (S, S), (236, 228, 208))
    d = ImageDraw.Draw(im)
    c = S / 2
    d.ellipse((30, 30, S - 30, S - 30), outline=(40, 32, 24), width=8)
    rom = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    for i, r in enumerate(rom):
        a = math.radians(i * 30 - 90)
        d.text((c + 360 * math.cos(a), c + 360 * math.sin(a)), r, font=F("play", 78, 600), fill=(30, 24, 18), anchor="mm")
    for i in range(60):
        a = math.radians(i * 6 - 90)
        r0 = 440 if i % 5 else 420
        d.line((c + r0 * math.cos(a), c + r0 * math.sin(a), c + 460 * math.cos(a), c + 460 * math.sin(a)),
               fill=(40, 32, 24), width=5 if i % 5 == 0 else 2)
    d.text((c, c + 150), "BOMBAY", font=F("play", 40, 500), fill=(90, 70, 50), anchor="mm")
    # hands at 6:38
    for ang, ln, wd in ((math.radians(6.63 * 30 - 90), 230, 18), (math.radians(38 * 6 - 90), 360, 10)):
        d.line((c, c, c + ln * math.cos(ang), c + ln * math.sin(ang)), fill=(20, 16, 12), width=wd)
    d.ellipse((c - 18, c - 18, c + 18, c + 18), fill=(20, 16, 12))
    vig = Image.new("L", (S, S), 0)
    ImageDraw.Draw(vig).ellipse((60, 60, S - 60, S - 60), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(120))
    im = Image.composite(im, Image.new("RGB", (S, S), (190, 170, 130)), vig)
    im.save(os.path.join(T, "clock_face.png"))


# ------------------------------------------------------------------ phone screens (1080 x 2340)
SW, SH = 1080, 2340
CR = 130


def _frame(img):
    """Black outside the rounded display + punch-hole camera."""
    mask = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(mask).rounded_rectangle((18, 18, SW - 18, SH - 18), CR, fill=255)
    out = Image.new("RGB", (SW, SH), (0, 0, 0))
    out.paste(img.convert("RGB"), (0, 0), mask)
    d = ImageDraw.Draw(out)
    d.ellipse((SW / 2 - 26, 62, SW / 2 + 26, 114), fill=(4, 4, 6))
    return out


def wallpaper(kind="dawn"):
    im = Image.new("RGB", (SW, SH))
    px = im.load()
    if kind == "dawn":
        top, mid, bot = (22, 40, 74), (226, 140, 104), (250, 214, 170)
    else:
        top, mid, bot = (12, 16, 30), (30, 44, 80), (60, 80, 120)
    for y in range(SH):
        t = y / SH
        if t < 0.55:
            k = t / 0.55
            c = tuple(int(top[i] + (mid[i] - top[i]) * k) for i in range(3))
        else:
            k = (t - 0.55) / 0.45
            c = tuple(int(mid[i] + (bot[i] - mid[i]) * k) for i in range(3))
        for x in range(0, SW):
            px[x, y] = c
    # soft hills
    d = ImageDraw.Draw(im, "RGBA")
    for k, (h, col) in enumerate(((1500, (40, 50, 80, 140)), (1700, (26, 32, 56, 190)), (1900, (16, 20, 36, 230)))):
        pts = [(0, SH)] + [(x, h + 90 * math.sin(x / 210 + k * 1.7) + 50 * math.sin(x / 90 + k)) for x in range(0, SW + 20, 20)] + [(SW, SH)]
        d.polygon(pts, fill=col)
    return im.filter(ImageFilter.GaussianBlur(2))


def status_bar(d, time_s="7:12", light=True, dot=None):
    col = (255, 255, 255) if light else (20, 20, 24)
    d.text((110, 92), time_s, font=F("inter", 44, 600), fill=col, anchor="lm")
    x = SW - 120
    for i in range(4):   # signal bars
        h = 12 + i * 7
        d.rounded_rectangle((x - 150 + i * 16, 104 - h, x - 140 + i * 16, 104), 2, fill=col)
    d.rounded_rectangle((x - 60, 78, x + 10, 106), 8, outline=col, width=3)
    d.rounded_rectangle((x - 55, 83, x - 8, 101), 4, fill=col)
    d.rectangle((x + 12, 87, x + 16, 97), fill=col)
    if dot:
        d.ellipse((SW / 2 + 70, 76, SW / 2 + 100, 106), fill=dot)


def app_icon(size, kind, bg):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, size - 1, size - 1), int(size * 0.23), fill=rgba(bg))
    s = size
    w = (255, 255, 255, 255)
    if kind == "plane":
        d.polygon([(s * .18, s * .52), (s * .82, s * .24), (s * .58, s * .80), (s * .48, s * .58)], fill=w)
        d.polygon([(s * .48, s * .58), (s * .82, s * .24), (s * .44, s * .66)], fill=(220, 230, 240, 255))
    elif kind == "pin":
        d.ellipse((s * .3, s * .18, s * .7, s * .58), fill=w)
        d.polygon([(s * .32, s * .45), (s * .68, s * .45), (s * .5, s * .84)], fill=w)
        d.ellipse((s * .42, s * .3, s * .58, s * .46), fill=rgba(bg))
    elif kind == "mic":
        d.rounded_rectangle((s * .4, s * .18, s * .6, s * .58), int(s * .1), fill=w)
        d.arc((s * .3, s * .3, s * .7, s * .68), 0, 180, fill=w, width=max(2, int(s * .05)))
        d.line((s * .5, s * .68, s * .5, s * .8), fill=w, width=max(2, int(s * .05)))
    elif kind == "search":
        d.ellipse((s * .22, s * .22, s * .62, s * .62), outline=w, width=max(2, int(s * .07)))
        d.line((s * .56, s * .56, s * .78, s * .78), fill=w, width=max(2, int(s * .08)))
    elif kind == "wave":
        for i in range(5):
            h = [0.2, 0.42, 0.6, 0.34, 0.16][i]
            x = s * (0.25 + i * 0.125)
            d.rounded_rectangle((x - s * .03, s * (.5 - h / 2), x + s * .03, s * (.5 + h / 2)), int(s * .03), fill=w)
    return im


def lock_screen(path, notif=True, time_big="7:12", date="Saturday, 14 June"):
    im = wallpaper("dawn").convert("RGBA")
    d = ImageDraw.Draw(im)
    status_bar(d, "7:12")
    d.text((SW / 2, 330), date, font=F("inter", 46, 500), fill=(255, 255, 255, 235), anchor="mm")
    d.text((SW / 2, 520), time_big, font=F("inter", 300, 300), fill=(255, 255, 255, 245), anchor="mm")
    if notif:
        box = (54, 820, SW - 54, 1120)
        card = Image.new("RGBA", im.size, (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        rr(cd, box, 56, fill=(250, 246, 240, 236))
        im.alpha_composite(card.filter(ImageFilter.GaussianBlur(0.5)))
        ic = app_icon(110, "plane", "#0E8C7F")
        im.alpha_composite(ic, (96, 862))
        d = ImageDraw.Draw(im)
        d.text((236, 882), "SKYWAYS", font=F("inter", 34, 600), fill=(90, 90, 96), anchor="lm")
        d.text((SW - 110, 882), "now", font=F("inter", 34, 500), fill=(120, 120, 126), anchor="rm")
        d.text((236, 950), "Goa flights from ₹3,499", font=F("inter", 50, 700), fill=(18, 18, 22), anchor="lm")
        d.text((236, 1020), "Weekend fares just dropped.", font=F("inter", 38, 450), fill=(60, 60, 66),
               anchor="lm")
    d.rounded_rectangle((SW / 2 - 140, SH - 70, SW / 2 + 140, SH - 58), 6, fill=(255, 255, 255, 220))
    _frame(im).save(path)


def permission_screen(path, state=0):
    """state 0: dialog shown; 1: 'While using the app' pressed; 2: dialog gone, mic in use (green dot)."""
    im = Image.new("RGBA", (SW, SH), (236, 238, 234, 255))
    d = ImageDraw.Draw(im)
    # a fictional voice-notes app ("Pathfinder Notes") underneath
    status_bar(d, "11:42", light=False, dot=(46, 204, 113) if state == 2 else None)
    d.text((80, 230), "Pathfinder", font=F("dm", 72, 700), fill=(20, 24, 30), anchor="lm")
    d.text((80, 300), "Voice notes", font=F("dm", 40, 500), fill=(110, 114, 120), anchor="lm")
    for i in range(5):
        y = 400 + i * 190
        rr(d, (60, y, SW - 60, y + 160), 36, fill=(255, 255, 255, 255))
        d.text((110, y + 55), ["Shopping list", "Ideas for trip", "Call back plumber", "Lecture recap", "Song hum"][i],
               font=F("dm", 44, 600), fill=(30, 32, 38), anchor="lm")
        d.text((110, y + 110), f"{i + 1}:{12 + i * 7:02d} · Yesterday", font=F("dm", 34, 400), fill=(130, 132, 138),
               anchor="lm")
    rr(d, (SW / 2 - 110, SH - 360, SW / 2 + 110, SH - 140), 110,
       fill=(226, 64, 64, 255) if state == 2 else (40, 44, 52, 255))
    ic = app_icon(150, "mic", "#E24040" if state == 2 else "#282C34")
    im.alpha_composite(ic, (int(SW / 2 - 75), SH - 325))
    if state == 2:
        d.text((SW / 2, SH - 430), "Recording  00:03", font=F("mono", 42), fill=(226, 64, 64), anchor="mm")
    if state < 2:
        dim = Image.new("RGBA", (SW, SH), (0, 0, 0, 120))
        im.alpha_composite(dim)
        box = (70, 760, SW - 70, 1650)
        shadowed(im, box, 70, (250, 250, 252, 255), blur=40, alpha=120)
        d = ImageDraw.Draw(im)
        ic = app_icon(120, "mic", "#3B5BDB")
        im.alpha_composite(ic, (int(SW / 2 - 60), 820))
        d.text((SW / 2, 1010), "Allow Pathfinder to", font=F("dm", 50, 600), fill=(20, 22, 28), anchor="mm")
        d.text((SW / 2, 1075), "record audio?", font=F("dm", 50, 600), fill=(20, 22, 28), anchor="mm")
        for i, lab in enumerate(("While using the app", "Only this time", "Don't allow")):
            y = 1180 + i * 145
            sel = state == 1 and i == 0
            rr(d, (130, y, SW - 130, y + 118), 59, fill=(59, 91, 219, 255) if sel else (232, 236, 246, 255))
            d.text((SW / 2, y + 59), lab, font=F("dm", 44, 600), fill=(255, 255, 255) if sel else (40, 70, 190),
                   anchor="mm")
    _frame(im).save(path)


def friend_search(path):
    im = Image.new("RGBA", (SW, SH), (248, 248, 246, 255))
    d = ImageDraw.Draw(im)
    status_bar(d, "6:41", light=False)
    rr(d, (50, 170, SW - 50, 290), 60, fill=(236, 237, 240, 255))
    ic = app_icon(70, "search", "#5F6368")
    im.alpha_composite(ic, (80, 195))
    d.text((180, 230), "goa hotels near baga beach", font=F("inter", 42, 500), fill=(30, 30, 34), anchor="lm")
    tabs = ["All", "Hotels", "Maps", "Images", "Flights"]
    for i, t in enumerate(tabs):
        x = 80 + i * 190
        d.text((x, 360), t, font=F("inter", 36, 600 if i == 1 else 450), fill=(26, 115, 232) if i == 1 else (90, 92, 96),
               anchor="lm")
    d.line((80, 395, 230, 395), fill=(26, 115, 232), width=6)
    hotels = [("SeaBreeze Inn, Baga", "4.4", "₹2,850 / night", "#7FB7BE"), ("Coastline Stays", "4.2", "₹3,400 / night", "#E2A85F"),
              ("Palm Lane Homestay", "4.6", "₹1,990 / night", "#8BAA6A"), ("The Shack House", "4.1", "₹2,200 / night", "#C77D6B")]
    for i, (n, r, p, col) in enumerate(hotels):
        y = 450 + i * 420
        rr(d, (50, y, SW - 50, y + 380), 40, fill=(255, 255, 255, 255))
        ph = Image.new("RGBA", (300, 300), rgba(col))
        pd = ImageDraw.Draw(ph)
        pd.rectangle((0, 190, 300, 300), fill=rgba("#E9D7B0"))
        pd.ellipse((200, 40, 260, 100), fill=(255, 240, 200, 255))
        pd.polygon([(30, 190), (60, 80), (90, 190)], fill=(40, 90, 60, 255))
        mask = Image.new("L", (300, 300), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 299, 299), 30, fill=255)
        im.paste(ph, (80, y + 40), mask)
        d.text((420, y + 80), n, font=F("inter", 44, 650), fill=(24, 24, 28), anchor="lm")
        d.text((420, y + 150), f"★ {r}  ·  Beachfront", font=F("inter", 36, 450), fill=(90, 90, 96), anchor="lm")
        d.text((420, y + 230), p, font=F("inter", 42, 650), fill=(20, 120, 70), anchor="lm")
    _frame(im).save(path)


def ad_screen(path):
    im = wallpaper("dawn").convert("RGBA")
    d = ImageDraw.Draw(im)
    status_bar(d, "7:12")
    box = (60, 500, SW - 60, 1700)
    shadowed(im, box, 70, (252, 250, 246, 255))
    d = ImageDraw.Draw(im)
    art = Image.new("RGBA", (SW - 120, 640), rgba("#0E8C7F"))
    ad = ImageDraw.Draw(art)
    for k in range(7):
        ad.ellipse((-200 + k * 160, 420 - k * 6, 300 + k * 160, 900), fill=(255, 255, 255, 18))
    ad.ellipse((640, 110, 820, 290), fill=(255, 214, 150, 255))
    ad.polygon([(0, 640), (0, 470), (300, 430), (620, 500), (960, 450), (960, 640)], fill=(240, 214, 160, 255))
    for x in (160, 760):
        ad.line((x, 470, x + 30, 260), fill=(70, 50, 30, 255), width=16)
        for a in range(6):
            ang = math.radians(a * 60 + 10)
            ad.line((x + 30, 260, x + 30 + 140 * math.cos(ang), 260 + 70 * math.sin(ang) - 20), fill=(30, 110, 70, 255),
                    width=14)
    ic = app_icon(150, "plane", "#0B6F65")
    art.alpha_composite(ic, (60, 60))
    mask = Image.new("L", art.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, art.width - 1, art.height + 80), 70, fill=255)
    im.paste(art, (60, 500), mask)
    d.text((120, 1230), "Sponsored · Skyways", font=F("inter", 36, 500), fill=(110, 110, 116), anchor="lm")
    d.text((120, 1320), "Goa this weekend?", font=F("inter", 74, 750), fill=(18, 18, 22), anchor="lm")
    d.text((120, 1410), "Flights from ₹3,499. Beaches included.", font=F("inter", 42, 450), fill=(60, 60, 66),
           anchor="lm")
    rr(d, (120, 1500, 520, 1610), 55, fill=(14, 140, 127, 255))
    d.text((320, 1555), "Book now", font=F("inter", 44, 650), fill=(255, 255, 255), anchor="mm")
    _frame(im).save(path)


# ------------------------------------------------------------------ ad cards (memory gallery) and data cards
ADS = [("Goa this weekend?", "Flights from ₹3,499", "#0E8C7F", "plane"),
       ("Run lighter.", "AeroStride shoes · 30% off", "#E2574C", "shoe"), ("Hear everything.", "Lumen Pods Pro", "#2D2F36", "buds"),
       ("Cook in half the time", "SteamChef 5L cooker", "#D98E04", "pot"), ("Learn Excel in 7 days", "SkillNest course", "#3B5BDB", "chart"),
       ("Term plan from ₹490/mo", "SafeHarbour Life", "#1C7C54", "shield"), ("Fresh mangoes, home", "OrchardBox", "#F08C00", "fruit"),
       ("Flat 50% on kurtas", "Rangrez Studio", "#A61E4D", "shirt"), ("Gaming laptop deals", "VoltBook 15", "#5F3DC4", "laptop"),
       ("Skin that glows", "Dew Lab serum", "#E599B4", "drop"), ("Sale ends tonight", "UrbanCart", "#1971C2", "bag"),
       ("Your next car", "Rapido Motors EV", "#495057", "car"), ("Learn guitar", "StrumUp app", "#C2255C", "music"),
       ("Pizza in 20 min", "Crust & Co", "#E8590C", "pizza"), ("New phone, no-cost EMI", "Nova X2", "#212529", "phone"),
       ("Gym membership ₹999", "IronHouse", "#2B8A3E", "dumbbell")]


def glyph(d, kind, cx, cy, s, col=(255, 255, 255, 255)):
    if kind == "plane":
        d.polygon([(cx - s, cy + s * .2), (cx + s, cy - s * .6), (cx + s * .3, cy + s * .9), (cx, cy + s * .3)], fill=col)
    elif kind in ("shoe",):
        d.rounded_rectangle((cx - s, cy - s * .1, cx + s, cy + s * .5), int(s * .3), fill=col)
        d.ellipse((cx - s, cy - s * .7, cx, cy + s * .3), fill=col)
    elif kind == "buds":
        d.ellipse((cx - s, cy - s * .5, cx - s * .1, cy + s * .4), fill=col)
        d.ellipse((cx + s * .1, cy - s * .5, cx + s, cy + s * .4), fill=col)
    elif kind == "pot":
        d.rounded_rectangle((cx - s, cy - s * .4, cx + s, cy + s * .8), int(s * .2), fill=col)
        d.rectangle((cx - s * .2, cy - s * .8, cx + s * .2, cy - s * .4), fill=col)
    elif kind == "chart":
        for i, h in enumerate((0.4, 0.8, 0.6, 1.2)):
            d.rectangle((cx - s + i * s * .55, cy + s * .8 - h * s, cx - s + i * s * .55 + s * .4, cy + s * .8), fill=col)
    elif kind == "shield":
        d.polygon([(cx, cy - s), (cx + s * .9, cy - s * .6), (cx + s * .6, cy + s * .6), (cx, cy + s),
                   (cx - s * .6, cy + s * .6), (cx - s * .9, cy - s * .6)], fill=col)
    elif kind in ("fruit", "drop", "pizza"):
        d.ellipse((cx - s * .8, cy - s * .7, cx + s * .8, cy + s * .9), fill=col)
    elif kind in ("shirt", "bag"):
        d.rounded_rectangle((cx - s * .8, cy - s * .6, cx + s * .8, cy + s), int(s * .15), fill=col)
        d.arc((cx - s * .4, cy - s * 1.1, cx + s * .4, cy - s * .2), 180, 360, fill=col, width=max(2, int(s * .15)))
    elif kind in ("laptop", "phone", "car"):
        d.rounded_rectangle((cx - s, cy - s * .6, cx + s, cy + s * .5), int(s * .15), fill=col)
    else:
        d.ellipse((cx - s * .7, cy - s * .7, cx + s * .7, cy + s * .7), fill=col)


def ad_card(i, path):
    t1, t2, col, kind = ADS[i % len(ADS)]
    W_, H_ = 600, 760
    im = Image.new("RGBA", (W_, H_), (250, 248, 244, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W_, 470), fill=rgba(col))
    glyph(d, kind, W_ / 2, 230, 120)
    d.text((40, 520), "Sponsored", font=F("inter", 26, 500), fill=(120, 120, 126), anchor="lm")
    d.text((40, 590), t1, font=F("inter", 40, 750), fill=(18, 18, 22), anchor="lm")
    d.text((40, 650), t2, font=F("inter", 30, 450), fill=(70, 70, 76), anchor="lm")
    im.convert("RGB").save(path)


DATA_CARDS = [("SEARCH", "goa hotels near baga beach", "#F2B544"), ("LOCATION", "Irani Café · 6:40 pm", "#5CC8A8"),
              ("BROWSING", "beach packing list", "#7EA6F2"), ("NEARBY", "1 known device · friend", "#E58BB0"),
              ("WI-FI", "IraniCafe_Guest", "#9C8CF2"), ("INTEREST", "travel · weekend trips", "#F28C6B"),
              ("AGE", "25–34", "#B7C4CF"), ("TIME", "Saturday evening", "#B7C4CF"), ("APP", "maps opened · 3×", "#7EA6F2"),
              ("PURCHASE", "sunscreen · last month", "#F2B544")]


def data_card(i, path, label=None, value=None, col=None):
    lab, val, c = DATA_CARDS[i % len(DATA_CARDS)] if label is None else (label, value, col)
    W_, H_ = 900, 500
    im = Image.new("RGB", (W_, H_), (236, 232, 222))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 26, H_), fill=rgba(c)[:3])
    d.text((70, 90), lab, font=F("monob", 46), fill=(70, 66, 60), anchor="lm")
    d.line((70, 140, W_ - 70, 140), fill=(180, 174, 160), width=3)
    words = val
    d.text((70, 250), words, font=F("plex", 64, 600), fill=(22, 22, 26), anchor="lm")
    d.text((70, 400), f"ID 7F3A-{1000 + i * 37:04d}  ·  confidence {0.62 + (i % 5) * 0.07:.2f}", font=F("mono", 32),
           fill=(120, 116, 108), anchor="lm")
    for k in range(18):       # paper fibres
        x = (k * 97) % W_
        d.line((x, 0, x + 30, H_), fill=(230, 226, 214), width=1)
    im.save(path)


def main():
    os.makedirs(T, exist_ok=True)
    menu_board()
    clock_face()
    Image.new("RGB", (SW, SH), (0, 0, 0)).save(os.path.join(T, "screen_off.png"))
    lock_screen(os.path.join(T, "screen_lock_notif.png"), True)
    lock_screen(os.path.join(T, "screen_lock.png"), False)
    for s in range(3):
        permission_screen(os.path.join(T, f"screen_perm{s}.png"), s)
    friend_search(os.path.join(T, "screen_friend_search.png"))
    ad_screen(os.path.join(T, "screen_ad.png"))
    os.makedirs(os.path.join(T, "ads"), exist_ok=True)
    for i in range(len(ADS)):
        ad_card(i, os.path.join(T, "ads", f"ad_{i:02d}.png"))
    os.makedirs(os.path.join(T, "data"), exist_ok=True)
    for i in range(len(DATA_CARDS)):
        data_card(i, os.path.join(T, "data", f"card_{i:02d}.png"))
    print("textures ok")


if __name__ == "__main__":
    main()
