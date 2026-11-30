"""Finishing: upscale, per-scene grade, halation, vignette, grain, transitions, typography -> MP4 (silent).

  python3 tools/finish.py [--shots S1a_cafe_wide,...] [--out renders/video_silent.mp4] [--still N] [--workers 2]

Typography is deliberately quiet: one subtitle style (Roman Hinglish, current word brighter),
tracked callout labels, thin-rule lower thirds, and a serif title for the closing line.
"""
import argparse
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = json.load(open(os.path.join(ROOT, "assets", "timeline.json")))
FPS = TL["fps"]
W, H = 1080, 1920
FD = os.path.join(ROOT, "assets", "fonts")
_F = {}


def F(name, size, wght=None):
    files = {"inter": "Inter.ttf", "dm": "DMSans[opsz,wght].ttf", "plex": "IBMPlexSans[wdth,wght].ttf",
             "mono": "IBMPlexMono-Medium.ttf", "play": "PlayfairDisplay[wght].ttf", "playi": "PlayfairDisplay-Italic[wght].ttf"}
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
                    vals.append(wght if (nm.lower().startswith("weight") or nm == "wght") else ax.get("default", ax["minimum"]))
                f.set_variation_by_axes(vals)
            except Exception:
                pass
        _F[k] = f
    return _F[k]


# ------------------------------------------------------------------ look
GRADE = {   # rgb gain, saturation, contrast, split-tone shadows rgb, highlights rgb
    "cafe": ((1.05, 1.0, 0.9), 1.04, 1.06, (0.0, 0.004, 0.012), (0.02, 0.008, -0.01)),
    "bed": ((1.03, 1.0, 0.96), 0.98, 1.05, (0.0, 0.004, 0.012), (0.015, 0.006, -0.006)),
    "micro": ((0.96, 1.0, 1.06), 0.96, 1.08, (0.0, 0.006, 0.016), (0.01, 0.005, 0.0)),
    "signal": ((1.0, 1.0, 1.02), 0.95, 1.08, (0.0, 0.004, 0.012), (0.012, 0.006, 0.0)),
    "night": ((1.0, 1.0, 1.0), 1.0, 1.08, (0.0, 0.01, 0.02), (0.02, 0.008, -0.008)),
    "board": ((0.97, 1.0, 1.04), 0.96, 1.08, (0.0, 0.006, 0.014), (0.012, 0.006, 0.0)),
    "hall": ((0.97, 1.0, 1.04), 0.94, 1.1, (0.0, 0.006, 0.016), (0.02, 0.01, -0.004)),
    "gold": ((1.04, 1.0, 0.93), 1.0, 1.08, (0.0, 0.004, 0.01), (0.02, 0.01, -0.006)),
    "lab": ((0.99, 1.0, 1.02), 0.92, 1.04, (0.0, 0.003, 0.008), (0.006, 0.004, 0.0)),
    "dark": ((1.0, 1.0, 1.0), 1.0, 1.06, (0.0, 0.004, 0.01), (0.012, 0.006, 0.0)),
}
LOOK = {"S1a": "cafe", "S1b": "cafe", "S1c": "bed", "S1d": "bed", "S2a": "bed", "S2b": "micro", "S3a": "micro",
        "S3b": "signal", "S4a": "night", "S4b": "board", "S5a": "hall", "S5b": "hall", "S5c": "gold", "S6a": "lab",
        "S6b": "dark", "S7a": "cafe", "S7b": "cafe", "S7c": "dark"}
DIP = {("S1b", "S1c"): (6, 8), ("S2a", "S2b"): (10, 6), ("S4b", "S5a"): (4, 5), ("S6b", "S7a"): (6, 8),
       ("S7b", "S7c"): (14, 10), ("S3a", "S3b"): (3, 4)}
NO_SUBS = {"S7b", "S7c"}


def grade(a, look):
    gain, sat, con, sh, hi = GRADE[look]
    a = a * np.array(gain, np.float32) * 1.02
    a = np.clip(a, 0, 1)
    sat = sat * 1.15                                    # vivid colours
    con = con * 1.08                                    # deeper, cinematic contrast
    sh = (sh[0], sh[1] + 0.008, sh[2] + 0.016)          # teal in the shadows
    lum = (a * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(2, keepdims=True)
    a = lum + (a - lum) * sat
    a = (a - 0.5) * con + 0.5
    l2 = np.clip(lum, 0, 1)
    a = a + (1 - l2) * np.array(sh, np.float32) + l2 * np.array(hi, np.float32)
    return a


def halation(img, strength=0.16):
    small = img.resize((W // 4, H // 4), Image.BILINEAR)
    a = np.asarray(small).astype(np.float32) / 255
    lum = a.mean(2, keepdims=True)
    hi = np.clip((lum - 0.72) / 0.28, 0, 1) * a
    hi = hi * np.array([1.0, 0.82, 0.62], np.float32)      # warm film halation
    him = Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))
    return np.asarray(him.resize((W, H), Image.BILINEAR)).astype(np.float32) / 255 * strength


_VIG = None


def vignette():
    global _VIG
    if _VIG is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 * 0.8 + ((y - H / 2) / (H / 2)) ** 2)
        _VIG = (1 - 0.32 * np.clip(d - 0.45, 0, 1) ** 1.6)[..., None]
    return _VIG


# ------------------------------------------------------------------ typography helpers
def shadow_text(base, xy, text, font, fill=(255, 255, 255, 255), anchor="mm", blur=6, shadow_alpha=150):
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0], xy[1] + 2), text, font=font, fill=(0, 0, 0, shadow_alpha), anchor=anchor)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(base).text(xy, text, font=font, fill=fill, anchor=anchor)


def wrap(words, font, maxw):
    lines, cur = [], []
    for w in words:
        trial = " ".join([x["w"] for x in cur + [w]])
        if cur and font.getlength(trial) > maxw:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def subtitles(ov, t):
    """Phrase-level Roman Hinglish subtitle; the word being spoken is brighter."""
    for ln in TL["lines"]:
        if ln["shot"].split("_")[0] in NO_SUBS:
            continue
        for p in ln["phrases"]:
            if p["start"] - 0.06 <= t <= p["end"] + 0.18:
                f = F("dm", 58, 650)
                lines = wrap(p["words"], f, 860)
                y0 = 1470 - (len(lines) - 1) * 36
                a_in = min(1.0, (t - (p["start"] - 0.06)) / 0.1)
                for li, words in enumerate(lines):
                    text = " ".join(w["w"] for w in words)
                    tw = f.getlength(text)
                    x = W / 2 - tw / 2
                    y = y0 + li * 72
                    sh = Image.new("RGBA", ov.size, (0, 0, 0, 0))
                    ImageDraw.Draw(sh).text((W / 2, y + 3), text, font=f, fill=(0, 0, 0, int(170 * a_in)), anchor="mm")
                    ov.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
                    d = ImageDraw.Draw(ov)
                    for w in words:
                        cur = w["start"] <= t <= w["end"] + 0.05
                        al = int((255 if cur or t > w["end"] else 175) * a_in)
                        col = (255, 247, 232, al) if cur else (255, 255, 255, al)
                        d.text((x, y), w["w"], font=f, fill=col, anchor="lm")
                        x += f.getlength(w["w"] + " ")
                return


def label(ov, pt, text, a, right=True):
    x, y = pt[0] * W, pt[1] * H
    d = ImageDraw.Draw(ov)
    col = (255, 255, 255, int(235 * a))
    dx = 120 if right else -120
    if x + dx + 300 > W - 40:
        dx = -120
    if x + dx - 300 < 40 and dx < 0:
        dx = 120
    ex, ey = x + dx, y - 90
    d.ellipse((x - 7, y - 7, x + 7, y + 7), outline=col, width=3)
    d.ellipse((x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill=col)
    d.line((x + (5 if dx > 0 else -5), y - 5, ex, ey), fill=col, width=2)
    d.line((ex, ey, ex + (40 if dx > 0 else -40), ey), fill=col, width=2)
    f = F("plex", 32, 600)
    shadow_text(ov, (ex + (52 if dx > 0 else -52), ey), text, f, col, anchor="lm" if dx > 0 else "rm", blur=5,
                shadow_alpha=int(160 * a))


def lower_third(ov, title, sub, a):
    d = ImageDraw.Draw(ov)
    x, y = 72, 236
    d.line((x, y, x + int(70 * a), y), fill=(255, 214, 160, int(255 * a)), width=4)
    shadow_text(ov, (x, y + 46), title, F("dm", 46, 700), (255, 255, 255, int(255 * a)), anchor="lm", blur=6,
                shadow_alpha=int(150 * a))
    shadow_text(ov, (x, y + 98), sub, F("dm", 32, 450), (230, 230, 230, int(215 * a)), anchor="lm", blur=6,
                shadow_alpha=int(140 * a))


def fade(f, f0, dur=8, hold=None, out=8):
    if f < f0:
        return 0.0
    a = min(1.0, (f - f0) / dur)
    if hold is not None and f > f0 + hold:
        a *= max(0.0, 1 - (f - f0 - hold) / out)
    return a


def bulge_warp(img, f, spec):
    """Radial bulge: the centre swells outward, then relaxes. Strength eases in and out."""
    u = (f - spec["f0"]) / max(1, spec["f1"] - spec["f0"])
    k = spec["s"] * math.sin(math.pi * min(1.0, max(0.0, u))) ** 0.8
    if k <= 0:
        return img
    a = np.asarray(img).astype(np.float32)
    cx, cy = spec["x"] * W, spec["y"] * H
    R = spec["R"] * W
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - cx, yy - cy
    r2 = (dx * dx + dy * dy) / (R * R)
    g = np.exp(-r2)
    sx = cx + dx * (1 - k * g)
    sy = cy + dy * (1 - k * g)
    ix = np.clip(np.rint(sx).astype(np.int32), 0, W - 1)
    iy = np.clip(np.rint(sy).astype(np.int32), 0, H - 1)
    out = a[iy, ix]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGB")


def burst_cards(ov, f, spec):
    """Notification cards that fly out of the bulge and fade."""
    f0 = spec["f0"] + spec.get("burst_at", 14)
    if f < f0:
        return
    t = min(1.0, (f - f0) / 14)
    ease = 1 - (1 - t) ** 3
    cx, cy = spec["x"] * W, spec["y"] * H
    a_fade = 1.0 - max(0.0, (t - 0.7) / 0.3)
    for i, card in enumerate(spec.get("cards", [])):
        ang = math.radians(card["angle"])
        dist = card["dist"] * W * ease
        x = cx + math.cos(ang) * dist
        y = cy + math.sin(ang) * dist
        im = Image.open(os.path.join(ROOT, "assets", card["img"])).convert("RGBA")
        w = int(card.get("w", 0.36) * W)
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        im = im.rotate(card.get("rot", 0) * ease, expand=True, resample=Image.BICUBIC)
        alpha = im.split()[3].point(lambda v: int(v * a_fade))
        im.putalpha(alpha)
        ov.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))


def counter_box(ov, f, spec, fps=FPS):
    """Animated number: counts from `start` to `end` between frames f0 and f1, with an ease-out.
    spec = {"text": "Apps tested", "start": 0, "end": 17000, "suffix": "+", "f0": n, "f1": n, "x": 0.5, "y": 0.42}"""
    f0, f1 = spec["f0"], spec["f1"]
    if f < f0:
        return
    u = min(1.0, (f - f0) / max(1, f1 - f0))
    e = 1 - (1 - u) ** 3
    val = int(round(spec["start"] + (spec["end"] - spec["start"]) * e))
    a = fade(f, f0, 6)
    cx, cy = spec["x"] * W, spec["y"] * H
    d = ImageDraw.Draw(ov)
    num = f"{val:,}{spec.get('suffix', '')}"
    shadow_text(ov, (cx, cy), num, F("plex", 84, 650), (255, 255, 255, int(255 * a)), blur=8, shadow_alpha=int(150 * a))
    shadow_text(ov, (cx, cy + 60), spec["text"], F("mono", 26, 500), (235, 235, 240, int(220 * a)), blur=5,
                shadow_alpha=int(140 * a))
    w_ = int(200 * e)
    d.line((cx - 100, cy + 96, cx - 100 + w_, cy + 96), fill=(255, 255, 255, int(230 * a)), width=2)


def typed(ov, f, spec):
    """Typewriter text: reveals one character every 1/cps seconds from frame f0."""
    f0 = spec["f0"]
    if f < f0:
        return
    n = int((f - f0) / FPS * spec.get("cps", 14))
    txt = spec["text"][:n]
    if not txt:
        return
    shadow_text(ov, (spec["x"] * W, spec["y"] * H), txt, F("mono", spec.get("size", 40), 500),
                (255, 255, 255, int(255 * fade(f, f0, 4))), anchor="lm", blur=5, shadow_alpha=150)


def closing_title(ov, t, ln):
    """S7b: the closing line as a serif title, each phrase revealed with the voice."""
    for i, p in enumerate(ln["phrases"]):
        if t >= p["start"] - 0.1:
            a = min(1.0, (t - p["start"] + 0.1) / 0.45)
            f = F("play", 76 if i == 0 else 64, 600 if i == 0 else 500)
            y = 760 + i * 110
            shadow_text(ov, (W / 2, y + (1 - a) * 18), p["text"], f, (255, 248, 236, int(255 * a)), blur=10,
                        shadow_alpha=int(170 * a))


def endcard(t0, t):
    im = Image.new("RGB", (W, H), (12, 13, 16))
    a = np.asarray(im).astype(np.float32) / 255
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((x - W / 2) / 700) ** 2 + ((y - 900) / 600) ** 2))[..., None]
    a = a + g * np.array([0.05, 0.02, 0.06], np.float32)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    k = min(1.0, max(0.0, (t - t0) / 0.6))
    logo = Image.open(os.path.join(ROOT, "assets", "brand", "logo_white_transparent.png")).convert("RGBA")
    lw = 420
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.alpha_composite(logo.point(lambda v: int(v * k)) if k < 1 else logo, (int(W / 2 - lw / 2), 760 + int((1 - k) * 18)))
    k2 = min(1.0, max(0.0, (t - t0 - 0.35) / 0.6))
    d = ImageDraw.Draw(im)
    d.line((W / 2 - 60, 1000, W / 2 + 60, 1000), fill=(192, 1, 16, int(255 * k2)), width=4)
    d.text((W / 2, 1060), "Follow Just KnowIt for more.", font=F("dm", 46, 500), fill=(235, 235, 238, int(255 * k2)),
           anchor="mm")
    return im


# ------------------------------------------------------------------ frame assembly
def shot_frames():
    seq = []
    for s in TL["shots"]:
        for i in range(s["frames"]):
            seq.append((s["name"], i + 1, s["frames"]))
    return seq


_EXTRA = {}


def extra(name):
    if name not in _EXTRA:
        p = os.path.join(ROOT, "renders", f"{name}_extra.json")
        _EXTRA[name] = json.load(open(p)) if os.path.exists(p) else {}
    return _EXTRA[name]


def compose(idx):
    seq = SEQ
    name, f, N = seq[idx]
    key = name.split("_")[0]
    t = idx / FPS
    sh = next(s for s in TL["shots"] if s["name"] == name)
    if key == "S7c":
        img = endcard(sh["start"] + 0.3, t)
    else:
        p = os.path.join(ROOT, "renders", "frames", name, f"{f:04d}.png")
        if not os.path.exists(p):
            img = Image.new("RGBA", (W, H), (20, 20, 22, 255))
            ImageDraw.Draw(img).text((W / 2, H / 2), f"{name} {f} (not rendered)", font=F("mono", 34), fill=(120, 120, 120),
                                     anchor="mm")
        else:
            src = Image.open(p).convert("RGB")
            img = src.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 55, 2))
            bspec = extra(name).get("bulge")
            if bspec and bspec["f0"] <= f <= bspec["f1"]:
                img = bulge_warp(img, f, bspec)
            a = np.asarray(img).astype(np.float32) / 255
            a = grade(a, LOOK.get(key, "dark"))
            a = a + halation(img)
            a = a * vignette()
            rng = np.random.default_rng(idx * 7919)
            grain = rng.normal(0, 0.016, (H // 2, W // 2, 1)).astype(np.float32)
            grain = np.repeat(np.repeat(grain, 2, 0), 2, 1)
            lum = a.mean(2, keepdims=True)
            a = a + grain * (0.6 + 0.8 * lum * (1 - lum))
            img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    # dips between scenes
    names = [s["name"].split("_")[0] for s in TL["shots"]]
    i = names.index(key)
    dim = 1.0
    if i + 1 < len(names) and (key, names[i + 1]) in DIP:
        k = DIP[(key, names[i + 1])][0]
        if f > N - k:
            dim = min(dim, (N - f) / k)
    if i > 0 and (names[i - 1], key) in DIP:
        k = DIP[(names[i - 1], key)][1]
        if f <= k:
            dim = min(dim, (f - 1) / k)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ex = extra(name)
    tr = ex.get("tracks", {})
    for lab in ex.get("labels", []):
        tn, text, f0 = lab
        if tn in tr and f - 1 < len(tr[tn]):
            pt = tr[tn][f - 1]
            if pt[2] > 0 and 0.03 < pt[0] < 0.97 and 0.05 < pt[1] < 0.75:
                a = fade(f, f0, 8)
                if a > 0:
                    label(ov, pt, text, a)
    if "lower_third" in ex:
        t1, t2, f0 = ex["lower_third"]
        a = fade(f, f0, 10, hold=80, out=12)
        if a > 0:
            lower_third(ov, t1, t2, a)
    if "note" in ex:
        txt, f0 = ex["note"]
        a = fade(f, f0, 10)
        if a > 0:
            shadow_text(ov, (W - 70, 1330), txt, F("mono", 26), (230, 230, 230, int(190 * a)), anchor="rm", blur=4,
                        shadow_alpha=int(140 * a))
    if ex.get("bulge"):
        burst_cards(ov, f, ex["bulge"])
    for spec in ex.get("counters", []):
        counter_box(ov, f, spec)
    for spec in ex.get("typed", []):
        typed(ov, f, spec)
    if "link" in ex:
        n1, n2, f0 = ex["link"]
        if n1 in tr and n2 in tr and f >= f0:
            p1, p2 = tr[n1][f - 1], tr[n2][f - 1]
            k = min(1.0, (f - f0) / 16)
            a_ = np.array([p1[0] * W, p1[1] * H])
            b_ = np.array([p2[0] * W, p2[1] * H])
            m = (a_ + b_) / 2 + np.array([0, -160])
            pts = [(1 - u) ** 2 * a_ + 2 * (1 - u) * u * m + u ** 2 * b_ for u in np.linspace(0, k, 60)]
            d = ImageDraw.Draw(ov)
            for j in range(0, len(pts) - 1, 2):
                d.line((*pts[j], *pts[j + 1]), fill=(255, 226, 184, 220), width=4)
            for q in (a_, b_ if k >= 1 else None):
                if q is not None:
                    d.ellipse((q[0] - 12, q[1] - 12, q[0] + 12, q[1] + 12), outline=(255, 226, 184, 230), width=3)
    if key == "S7b":
        ln = next(l for l in TL["lines"] if l["shot"] == name)
        closing_title(ov, t, ln)
    subtitles(ov, t)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    if dim < 1.0:
        out = Image.fromarray((np.asarray(out).astype(np.float32) * max(0.0, dim)).astype(np.uint8))
    return np.asarray(out).tobytes()


SEQ = shot_frames()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default=None)
    ap.add_argument("--out", default=os.path.join(ROOT, "renders", "video_silent.mp4"))
    ap.add_argument("--still", type=int, default=None)
    ap.add_argument("--workers", type=int, default=int(os.environ.get("OV_WORKERS", 2)))
    a = ap.parse_args()
    idxs = list(range(len(SEQ)))
    if a.shots:
        want = set(a.shots.split(","))
        idxs = [i for i in idxs if SEQ[i][0] in want]
    if a.still is not None:
        Image.frombytes("RGB", (W, H), compose(a.still)).save(a.out)
        print("->", a.out)
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with Pool(a.workers) as pool:
        for k, buf in enumerate(pool.imap(compose, idxs, chunksize=4)):
            ff.stdin.write(buf)
            if k % 200 == 0:
                print(f"finish {k}/{len(idxs)}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("->", a.out)


if __name__ == "__main__":
    main()
