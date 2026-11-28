"""PIL helpers shared by the texture generator and the overlay renderer."""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
_CACHE = {}


def font(size, weight="Bold", hindi=False):
    key = (int(size), weight, hindi)
    if key not in _CACHE:
        if hindi:
            f = ImageFont.truetype(os.path.join(FONTS, "NotoSansDevanagari-%s.ttf" %
                                                ("Bold" if weight in ("Bold", "ExtraBold", "Black", "SemiBold") else "Regular")),
                                   int(size), layout_engine=ImageFont.Layout.RAQM)
        else:
            f = ImageFont.truetype(os.path.join(FONTS, "Inter.ttf"), int(size), layout_engine=ImageFont.Layout.RAQM)
            f.set_variation_by_name(weight)
        _CACHE[key] = f
    return _CACHE[key]


def has_deva(s):
    return any("ऀ" <= c <= "ॿ" for c in s)


def tfont(text, size, weight="Bold"):
    return font(size, weight, hindi=has_deva(text))


def hexrgb(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def text_size(text, f):
    b = f.getbbox(text)
    return b[2] - b[0], b[3] - b[1], b


def draw_text(d, xy, text, f, fill, anchor="la"):
    d.text(xy, text, font=f, fill=fill, anchor=anchor)


def vgrad(w, h, top, bot):
    """Vertical gradient RGBA image."""
    im = Image.new("RGBA", (w, h))
    t, b = hexrgb(top) if isinstance(top, str) else top, hexrgb(bot) if isinstance(bot, str) else bot
    px = im.load()
    for y in range(h):
        k = y / max(1, h - 1)
        c = tuple(int(t[i] + (b[i] - t[i]) * k) for i in range(4))
        for x in range(w):
            px[x, y] = c
    return im


def vgrad_fast(w, h, top, bot):
    col = vgrad(1, h, top, bot)
    return col.resize((w, h), Image.NEAREST)


def rounded_mask(w, h, r, ss=3):
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), r * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def shadow(size, box, r, blur=24, alpha=120, offset=(0, 10)):
    sh = Image.new("RGBA", size, (0, 0, 0, 0))
    x0, y0, x1, y1 = box
    ImageDraw.Draw(sh).rounded_rectangle((x0 + offset[0], y0 + offset[1], x1 + offset[0], y1 + offset[1]), r,
                                         fill=(8, 2, 16, alpha))
    return sh.filter(ImageFilter.GaussianBlur(blur))


def paste_rgba(dst, src, xy):
    dst.alpha_composite(src, (int(xy[0]), int(xy[1])))


def runs(text):
    """Split text into (segment, is_devanagari) runs; spaces/punct stick to the current run."""
    out = []
    for ch in text:
        dv = "ऀ" <= ch <= "ॿ"
        neutral = ch in " ,.!?…:।-"
        if out and (neutral or out[-1][1] == dv):
            out[-1][0] += ch
        else:
            out.append([ch, dv])
    return [(s, d) for s, d in out]


def mixed_width(text, size, weight="Bold"):
    return sum(font(size, weight, hindi=d).getlength(s) for s, d in runs(text))


def draw_mixed(d, xy, text, size, fill, weight="Bold", anchor="l"):
    """Draw Hindi+Latin text on one baseline. anchor: l / m / r (x), y is the baseline."""
    x, y = xy
    w = mixed_width(text, size, weight)
    if anchor == "m":
        x -= w / 2
    elif anchor == "r":
        x -= w
    for s, dv in runs(text):
        f = font(size, weight, hindi=dv)
        d.text((x, y), s, font=f, fill=fill, anchor="ls")
        x += f.getlength(s)
    return w
