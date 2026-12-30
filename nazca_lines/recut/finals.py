"""Headline, drawing labels, subtitles and closing words on the finished pictures.
usage: finals.py still <second> <picture in> <out.jpg>  |  finals.py film <clip list> <sound.wav> <out.mp4>  |  finals.py cover <picture in> <out.jpg>"""
import sys, subprocess, re, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from cut import new, AT, LEN, END
from script import SUBS
import os
H = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); DEV = H + "/konkan_aviation/assets/fonts/mukta-dev-800.ttf"; LAT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; YEL, WHT, INK = (255, 214, 10), (255, 255, 255), (10, 10, 12); W, Hh = 1080, 1920
T0 = [0.] + [new(t) - .04 for t, _ in SUBS[1:]]; T1 = T0[1:] + [END]
F = lambda p, s: ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
def runs(s, col=WHT): return [(p, YEL if i % 2 else col) for i, p in enumerate(s.split("*")) if p]
def line(im, sh, x, y, rs, sz, st, mid=True, bg=.66):
    """a line of coloured runs; Hindi and Latin letters each in their own font."""
    parts = []
    for tx, c in rs:
        for q in re.findall(r"[\u0900-\u097F]+(?: +[\u0900-\u097F]+)*|[^\u0900-\u097F]+", tx): parts.append((q, c, F(DEV, sz) if re.search("[\u0900-\u097F]", q) else F(LAT, round(sz * .84))))
    L = [f.getlength(q) for q, c, f in parts]; x0 = x - sum(L) / 2 if mid else x; d, s = ImageDraw.Draw(im), ImageDraw.Draw(sh); X = x0
    for (q, c, f), l in zip(parts, L): s.text((X + 2, y + 5), q, font=f, fill=(0, 0, 0, round(255 * bg)), stroke_width=st + 5, stroke_fill=(0, 0, 0, round(255 * bg)), anchor="ls"); X += l
    X = x0
    for (q, c, f), l in zip(parts, L): d.text((X, y), q, font=f, fill=INK, stroke_width=st, stroke_fill=INK, anchor="ls"); X += l
    X = x0
    for (q, c, f), l in zip(parts, L): d.text((X, y), q, font=f, fill=c, anchor="ls"); X += l
    return sum(L)
def width(rs, sz): im = Image.new("RGBA", (8, 8)); return line(im, im.copy(), 0, 0, rs, sz, 0)
C = {}
def card(key, h, draw):
    if key not in C: im, sh = Image.new("RGBA", (W, h)), Image.new("RGBA", (W, h)); draw(im, sh); C[key] = np.asarray(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), im)).astype(np.float32)
    return C[key]
def sub(k):
    rs = runs(SUBS[k][1]); sz = 104
    while width(rs, sz) > 900: sz -= 3
    return card(("s", k), 220, lambda im, sh: line(im, sh, W / 2, 140, rs, sz, 8))
def head(im, sh, col=(WHT, WHT, YEL, YEL), tx=("2,000 SAAL PURANI", "DRAWING...", "SIRF AASMAN SE", "DIKHTI HAI!"), sz=118):
    for i, (t, c) in enumerate(zip(tx, col)): line(im, sh, W / 2, 118 + i * round(sz * 1.02), [(t, c)], sz * 1.0, 10)
def pill(tx):
    def d(im, sh):
        a, b = tx.split(" — "); w = width([(a, WHT)], 62) + width([(" — ", WHT)], 62) + width([(b, YEL)], 62); q = ImageDraw.Draw(im); q.rounded_rectangle((W / 2 - w / 2 - 34, 14, W / 2 + w / 2 + 34, 104), 45, fill=(12, 12, 14, 205), outline=(255, 214, 10, 255), width=4); line(im, Image.new("RGBA", im.size), W / 2, 77, [(a + " — ", WHT), (b, YEL)], 62, 0)
    return card(("p", tx), 120, d)
MK, SP, HB = "Bandar — 93 metre", "Makdi — 46 metre", "Hummingbird — 93 metre"
A = AT; E = lambda n: AT[n] + LEN[n]
LABEL = [(new(2.826) - .1, E("ha_monkey"), MK, 1450), (A["hf_monkey"], E("hf_monkey"), MK, 420), (A["hg_spider"], E("hg_spider"), SP, 420), (A["hh_bird"], E("hh_bird"), HB, 420), (A["ho_rope"] + .5, E("ho_rope"), SP, 300), (A["photo"] + .25, E("photo"), HB, 300)]
def lay(im, c, y, a=1., s=1.):
    if s != 1.: h, w = c.shape[:2]; q = np.asarray(Image.fromarray(c.astype(np.uint8)).resize((round(w * s), round(h * s)), Image.BICUBIC)).astype(np.float32); c = np.zeros_like(c); y0, x0 = (h - q.shape[0]) // 2, (w - q.shape[1]) // 2; c[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = q
    k = c[..., 3:] / 255 * a; h = min(c.shape[0], Hh - y); im[y:y + h] = (im[y:y + h] * (1 - k[:h]) + c[:h, :, :3] * k[:h] + .5).astype(np.uint8)
pop = lambda u: .88 + .12 * (1 - (1 - min(u / .12, 1)) ** 3)
def draw(im, t):
    e = E("ha_monkey")
    if t < e: lay(im, card("head", 560, head), 170)
    for a, b, tx, y in LABEL:
        if a <= t < b: lay(im, pill(tx), y, 1., pop(t - a))
    if A["photo"] + .25 <= t < E("photo"): lay(im, card("cr", 60, lambda i, s: line(i, s, W / 2, 42, [("Asli photo: Diego Delso, CC BY-SA", WHT)], 38, 3)), 425)
    q = new(52.552) - .05
    if t >= q: lay(im, card("ask", 420, lambda i, s: [line(i, s, W / 2, 110 + 128 * j, [(x, c)], 124, 10) for j, (x, c) in enumerate((("Insaan,", WHT), ("ya kuch aur?", WHT), ("Comment karo!", YEL)))]), 190, 1., pop(t - q))
    q = new(55.026) - .05
    if t >= q: lay(im, card("fol", 90, lambda i, s: line(i, s, W / 2, 62, [("Follow @justknowit.co", WHT)], 58, 5)), 600, min((t - q) / .15, 1))
    k = next((k for k in range(len(SUBS)) if T0[k] <= t < T1[k]), None)
    if k is not None: lay(im, sub(k), 1300, 1., pop(t - T0[k]) if k else 1.)
    return im
load = lambda p: np.asarray(Image.open(p).convert("RGB").resize((W, Hh), Image.LANCZOS)).copy()
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "still": Image.fromarray(draw(load(sys.argv[3]), float(sys.argv[2]))).save(sys.argv[4], quality=94)
    elif m == "cover": im = load(sys.argv[2]); lay(im, card("cover", 560, lambda i, s: head(i, s, (YEL,) * 3, ("SIRF", "AASMAN SE", "DIKHTI HAI!"), 172)), 200); Image.fromarray(im).save(sys.argv[3], quality=95)
    else:
        print("subtitles", len(SUBS), "too short:", [(s[1], round(b - a, 2)) for s, a, b in zip(SUBS, T0, T1) if b - a < .4], "over 6 words:", [s for _, s in SUBS if len(s.split()) > 6]); r = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", sys.argv[2], "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-i", sys.argv[3], "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "15M", "-bufsize", "30M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", sys.argv[4]], stdin=subprocess.PIPE); k = 0
        while len(b := r.stdout.read(W * Hh * 3)) == W * Hh * 3: p.stdin.write(draw(np.frombuffer(b, np.uint8).reshape(Hh, W, 3).copy(), k / 30).tobytes()); k += 1
        p.stdin.close(); p.wait(); print("frames", k)
