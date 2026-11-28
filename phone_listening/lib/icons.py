"""Original line icons drawn with PIL (no third-party icon sets, no brand marks).

Every icon is drawn into a square box (x, y, s) with stroke width w and colour col.
Draw on a supersampled image for clean edges.
"""
import math

from PIL import ImageDraw


def _rr(d, box, r, col, w=0, fill=None):
    d.rounded_rectangle(box, r, outline=col if w else None, width=w, fill=fill)


def mic(d, x, y, s, col, w):
    cx = x + s / 2
    _rr(d, (cx - s * .16, y + s * .08, cx + s * .16, y + s * .58), s * .16, col, w)
    d.arc((cx - s * .3, y + s * .2, cx + s * .3, y + s * .72), 0, 180, fill=col, width=w)
    d.line((cx, y + s * .72, cx, y + s * .88), fill=col, width=w)
    d.line((cx - s * .16, y + s * .9, cx + s * .16, y + s * .9), fill=col, width=w)


def mic_off(d, x, y, s, col, w):
    mic(d, x, y, s, col, w)
    d.line((x + s * .15, y + s * .1, x + s * .85, y + s * .9), fill=col, width=w)


def pin(d, x, y, s, col, w):
    cx = x + s / 2
    d.arc((cx - s * .27, y + s * .08, cx + s * .27, y + s * .62), 140, 400, fill=col, width=w)
    d.line((cx - s * .22, y + s * .5, cx, y + s * .9), fill=col, width=w)
    d.line((cx + s * .22, y + s * .5, cx, y + s * .9), fill=col, width=w)
    d.ellipse((cx - s * .08, y + s * .27, cx + s * .08, y + s * .43), outline=col, width=w)


def person(d, x, y, s, col, w, fill=None):
    cx = x + s / 2
    d.ellipse((cx - s * .14, y + s * .14, cx + s * .14, y + s * .42), outline=col, width=w, fill=fill)
    d.chord((cx - s * .3, y + s * .5, cx + s * .3, y + s * 1.1), 180, 360, outline=col, width=w, fill=fill)


def people(d, x, y, s, col, w):
    person(d, x - s * .14, y + s * .04, s * .8, col, w)
    person(d, x + s * .34, y + s * .04, s * .8, col, w)


def crowd(d, x, y, s, col, w):
    for i, dx in enumerate((-.28, 0, .28)):
        sc = .62 if i != 1 else .72
        person(d, x + s * (.5 + dx) - s * sc / 2, y + s * (.2 if i != 1 else .1), s * sc, col, w)


def search(d, x, y, s, col, w):
    d.ellipse((x + s * .14, y + s * .14, x + s * .62, y + s * .62), outline=col, width=w)
    d.line((x + s * .56, y + s * .56, x + s * .86, y + s * .86), fill=col, width=int(w * 1.2))


def browser(d, x, y, s, col, w):
    _rr(d, (x + s * .1, y + s * .18, x + s * .9, y + s * .82), s * .1, col, w)
    d.line((x + s * .1, y + s * .36, x + s * .9, y + s * .36), fill=col, width=w)
    for i in range(3):
        cx = x + s * (.2 + i * .08)
        d.ellipse((cx - s * .025, y + s * .245, cx + s * .025, y + s * .295), fill=col)


def bag(d, x, y, s, col, w):
    d.polygon([(x + s * .18, y + s * .34), (x + s * .82, y + s * .34), (x + s * .86, y + s * .88),
               (x + s * .14, y + s * .88)], outline=col, width=w)
    d.arc((x + s * .33, y + s * .1, x + s * .67, y + s * .52), 180, 360, fill=col, width=w)


def cake(d, x, y, s, col, w):
    _rr(d, (x + s * .14, y + s * .5, x + s * .86, y + s * .86), s * .06, col, w)
    d.line((x + s * .14, y + s * .64, x + s * .86, y + s * .64), fill=col, width=w)
    d.line((x + s * .5, y + s * .3, x + s * .5, y + s * .5), fill=col, width=w)
    d.ellipse((x + s * .45, y + s * .14, x + s * .55, y + s * .28), fill=col)


def palm(d, x, y, s, col, w):
    # trunk
    pts = [(x + s * (.52 + .08 * math.sin(t * 1.6)), y + s * (.38 + .5 * t)) for t in [i / 10 for i in range(11)]]
    d.line(pts, fill=col, width=w, joint="curve")
    cx, cy = x + s * .52, y + s * .36
    for ang, L in ((200, .34), (240, .3), (300, .3), (340, .34), (160, .26)):
        a = math.radians(ang)
        ex, ey = cx + math.cos(a) * s * L, cy + math.sin(a) * s * L * .8
        mx, my = (cx + ex) / 2, (cy + ey) / 2 - s * .08
        d.line([(cx, cy), (mx, my), (ex, ey + s * .06)], fill=col, width=w, joint="curve")
    # sea
    d.arc((x + s * .06, y + s * .8, x + s * .36, y + s * .98), 200, 340, fill=col, width=w)
    d.arc((x + s * .64, y + s * .8, x + s * .94, y + s * .98), 200, 340, fill=col, width=w)


def sun(d, x, y, s, col, w):
    cx, cy = x + s / 2, y + s / 2
    d.ellipse((cx - s * .18, cy - s * .18, cx + s * .18, cy + s * .18), outline=col, width=w)
    for i in range(8):
        a = i * math.pi / 4
        d.line((cx + math.cos(a) * s * .28, cy + math.sin(a) * s * .28, cx + math.cos(a) * s * .4,
                cy + math.sin(a) * s * .4), fill=col, width=w)


def scooty(d, x, y, s, col, w):
    # two wheels, curved body, handle
    r = s * .13
    for cx in (x + s * .24, x + s * .76):
        d.ellipse((cx - r, y + s * .74 - r, cx + r, y + s * .74 + r), outline=col, width=w)
    d.line([(x + s * .24, y + s * .74), (x + s * .4, y + s * .58), (x + s * .64, y + s * .58),
            (x + s * .76, y + s * .74)], fill=col, width=w, joint="curve")
    d.line([(x + s * .64, y + s * .58), (x + s * .7, y + s * .3), (x + s * .6, y + s * .24)], fill=col, width=w,
           joint="curve")
    d.line([(x + s * .3, y + s * .5), (x + s * .5, y + s * .5)], fill=col, width=int(w * 1.4))


def eye(d, x, y, s, col, w):
    d.arc((x + s * .06, y + s * .22, x + s * .94, y + s * 1.0), 200, 340, fill=col, width=w)
    d.arc((x + s * .06, y + s * 0.0, x + s * .94, y + s * .78), 20, 160, fill=col, width=w)
    d.ellipse((x + s * .36, y + s * .36, x + s * .64, y + s * .64), outline=col, width=w)
    d.ellipse((x + s * .45, y + s * .45, x + s * .55, y + s * .55), fill=col)


def plane_(d, x, y, s, col, w, fill=None):
    cx, cy = x + s / 2, y + s / 2
    pts = [(0, -.42), (.06, -.3), (.06, -.08), (.4, .1), (.4, .18), (.06, .08), (.05, .3), (.16, .38), (.16, .43),
           (0, .39), (-.16, .43), (-.16, .38), (-.05, .3), (-.06, .08), (-.4, .18), (-.4, .1), (-.06, -.08),
           (-.06, -.3)]
    rot = math.radians(45)
    P = [(cx + (px * math.cos(rot) - py * math.sin(rot)) * s, cy + (px * math.sin(rot) + py * math.cos(rot)) * s)
         for px, py in pts]
    d.polygon(P, outline=col, width=w, fill=fill)


def bed(d, x, y, s, col, w):
    d.line((x + s * .12, y + s * .25, x + s * .12, y + s * .8), fill=col, width=w)
    d.line((x + s * .12, y + s * .62, x + s * .88, y + s * .62), fill=col, width=w)
    d.line((x + s * .88, y + s * .48, x + s * .88, y + s * .8), fill=col, width=w)
    _rr(d, (x + s * .4, y + s * .42, x + s * .88, y + s * .62), s * .05, col, w)
    d.ellipse((x + s * .18, y + s * .4, x + s * .34, y + s * .56), outline=col, width=w)


def chat(d, x, y, s, col, w):
    _rr(d, (x + s * .08, y + s * .14, x + s * .66, y + s * .56), s * .12, col, w)
    d.line((x + s * .2, y + s * .56, x + s * .16, y + s * .7), fill=col, width=w)
    _rr(d, (x + s * .36, y + s * .42, x + s * .92, y + s * .8), s * .12, col, w)


def play(d, x, y, s, col, w, fill=None):
    d.polygon([(x + s * .32, y + s * .22), (x + s * .78, y + s * .5), (x + s * .32, y + s * .78)], outline=col,
              width=w, fill=fill)


def check(d, x, y, s, col, w):
    d.line([(x + s * .18, y + s * .52), (x + s * .42, y + s * .74), (x + s * .84, y + s * .28)], fill=col, width=w,
           joint="curve")


def send(d, x, y, s, col, w, fill=None):
    d.polygon([(x + s * .1, y + s * .46), (x + s * .9, y + s * .12), (x + s * .62, y + s * .9), (x + s * .48, y + s * .56)],
              outline=col, width=w, fill=fill)


def chai(d, x, y, s, col, w):
    d.polygon([(x + s * .24, y + s * .2), (x + s * .76, y + s * .2), (x + s * .68, y + s * .88), (x + s * .32, y + s * .88)],
              outline=col, width=w)
    d.line((x + s * .27, y + s * .42, x + s * .73, y + s * .42), fill=col, width=w)


ICONS = {"mic": mic, "mic_off": mic_off, "pin": pin, "people": people, "crowd": crowd, "search": search,
         "browser": browser, "bag": bag, "cake": cake, "palm": palm, "sun": sun, "scooty": scooty, "eye": eye,
         "plane": plane_, "bed": bed, "chat": chat, "play": play, "check": check, "send": send, "chai": chai,
         "person": person}


def draw(img, name, x, y, s, col, w):
    d = ImageDraw.Draw(img)
    ICONS[name](d, x, y, s, col, max(1, int(w)))
