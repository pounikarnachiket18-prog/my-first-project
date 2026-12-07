"""Assemble the reel: shot frames -> 1080x1920 with Hindi typography, logo, grade, end card, sound bed.

Usage: python3 assemble.py QUALITY OUT.mp4 [VO.mp3]
"""
import os
import sys
import math
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = sys.argv[1]
OUT = sys.argv[2]
VO = sys.argv[3] if len(sys.argv) > 3 else None
W, H, FPS = 1080, 1920, 30
RED = (192, 1, 15)

# (start seconds, shot, frames, transition-in)
TIMELINE = [
    (0.0, "s01", 120, "fadein"), (4.0, "s02", 60, "cut"), (6.0, "s03", 75, "cut"), (8.5, "s04", 105, "cut"),
    (12.0, "s05", 75, "dissolve"), (14.5, "s06", 105, "cut"), (18.0, "s07", 60, "dissolve"), (20.0, "s08", 120, "cut"),
    (24.0, "s09", 60, "cut"), (26.0, "s10", 90, "cut"), (29.0, "s11", 90, "cut"), (32.0, "s12", 180, "cut"),
    (38.0, "s13", 45, "cut"), (39.5, "s14", 105, "cut"), (43.0, "s15", 150, "cut"), (48.0, "s16", 105, "cut"),
    (51.5, "end", 120, "dissolve"),
]
END_T = 51.5            # end card starts
DUR = END_T + 4.0       # total running time (s)
DISSOLVE = 10  # frames
LIFT = {"s05": 1.45, "s06": 1.45}  # shots kept from v1 (rendered at the darker exposure)
TOTAL = int(round(DUR * FPS))

# (start, end, text) — headline stats
TEXTS = [
    (0.3, 4.0, "147 करोड़ लोग"), (4.2, 6.0, "1 ट्रेन ?"), (6.4, 8.4, "39 लोग"), (8.4, 9.9, "80 लोग"),
    (16.3, 18.0, "चाँद के पार"), (18.2, 20.0, "आख़िरी डिब्बा"), (24.1, 26.0, "100 km/h"),
    (26.3, 27.3, "1 महीना"), (27.3, 28.4, "5 महीने"), (28.4, 30.6, "6 महीने"),
    (32.0, 33.6, "2 साल"), (33.6, 34.8, "4 साल"), (34.8, 36.0, "7 साल"), (36.0, 37.0, "9 साल"), (37.0, 39.5, "10 साल"),
]
COUNTER = (9.7, 12.6, 18375000)  # 147 crore / 80 per coach
# (start, end, lines, bubble centre, tail tip)
BUBBLES = [(45.5, 47.8, ["भैया,", "थोड़ा खिसकना!"], (690, 610), (900, 900)),
           (49.7, 51.4, ["जीते रहो!", "भगवान भला करे"], (430, 430), (380, 640))]

font = lambda size: ImageFont.truetype(os.path.join(ROOT, "fonts/Hind-Bold.ttf"), size, layout_engine=ImageFont.Layout.RAQM)
F_HEAD = font(124)
F_SUB = font(64)
F_BUB = font(62)


def indian(n):
    s = str(int(n))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def draw_headline(img, text, t0, t1, t, y=330, fnt=F_HEAD, fill=(255, 238, 210), underline=True):
    a_in = ease((t - t0) / 0.27)
    a_out = ease((t1 - t) / 0.2)
    a = min(a_in, a_out)
    if a <= 0:
        return
    rise = int((1 - a_in) * 28)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    b = d.textbbox((0, 0), text, font=fnt)
    x = (W - (b[2] - b[0])) // 2 - b[0]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x, y + rise + 8), text, font=fnt, fill=(0, 0, 0, int(175 * a)))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    d.text((x, y + rise), text, font=fnt, fill=fill + (int(255 * a),))
    uy = y + rise + (b[3] - b[1]) + b[1] + 34
    wbar = int(140 * a_in) if underline else 0
    if wbar > 0:
        d.rounded_rectangle((W // 2 - wbar // 2, uy, W // 2 + wbar // 2, uy + 9), 4, fill=RED + (int(255 * a),))
    img.alpha_composite(sh)
    img.alpha_composite(layer)


def draw_counter(img, t):
    t0, t1, target = COUNTER
    if not (t0 <= t < t1):
        return
    p = ease((t - t0) / 2.3)
    if p < 0.999:
        draw_headline(img, indian(target * p), t0, t1, t, y=300, underline=False)
        draw_headline(img, "डिब्बे", t0, t1, t, y=470, fnt=F_SUB, fill=(230, 230, 230))
    else:
        draw_headline(img, "≈ 2 करोड़ डिब्बे", t0 + 2.3 - 0.27, t1, t, y=300)


def draw_bubble(img, t, bub):
    t0, t1, lines, (cx, cy), tip = bub
    a = min(ease((t - t0) / 0.2), ease((t1 - t) / 0.2))
    if a <= 0:
        return
    sc = 0.85 + 0.15 * ease((t - t0) / 0.18)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    bw = 60 + max(d.textbbox((0, 0), ln, font=F_BUB)[2] for ln in lines)
    bw = max(bw, 460)
    bh = 230
    box = (cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2)
    d.rounded_rectangle(box, 46, fill=(255, 255, 255, int(245 * a)))
    bx = max(cx - bw // 2 + 60, min(cx + bw // 2 - 60, tip[0]))
    d.polygon([(bx + 40, cy + bh // 2 - 4), tip, (bx - 40, cy + bh // 2 - 4)], fill=(255, 255, 255, int(245 * a)))
    for i, ln in enumerate(lines):
        b = d.textbbox((0, 0), ln, font=F_BUB)
        d.text((cx - (b[2] - b[0]) // 2 - b[0], cy - 82 + i * 82 - b[1] + 10), ln, font=F_BUB, fill=(20, 20, 20, int(255 * a)))
    if sc < 1:
        layer = layer.resize((int(W * sc), int(H * sc)), Image.LANCZOS)
        pad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pad.alpha_composite(layer, (int(cx * (1 - sc)), int(cy * (1 - sc))))
        layer = pad
    sh = layer.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.35))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.putalpha(sh)
    img.alpha_composite(shadow, (0, 10))
    img.alpha_composite(layer)


# ------------------------------------------------------------------ static layers
logo = Image.open(os.path.join(ROOT, "assets/justknowit-white.png")).convert("RGBA")
lw = 210
logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
logo.putalpha(logo.split()[3].point(lambda v: int(v * 0.85)))

vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).ellipse((-W * 0.35, -H * 0.2, W * 1.35, H * 1.2), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(W * 0.18))
vig_np = (np.asarray(vig, dtype=np.float32) / 255.0 * 0.38 + 0.62)[..., None]
rng = np.random.default_rng(3)
GRAIN = [rng.normal(0, 5.0, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]

src = Image.open(os.path.join(ROOT, "assets/justknowit-logo-source.png")).convert("RGB")
bg_col = src.getpixel((40, 40))


def end_card(i, n):
    t = i / FPS
    img = Image.new("RGB", (W, H), bg_col)
    s = 1.18 - 0.1 * ease(t / 1.2)
    side = int(W * s)
    im = src.resize((side, side), Image.LANCZOS)
    a = ease(t / 0.6)
    img.paste(im, ((W - side) // 2, (H - side) // 2 - 60))
    d = ImageDraw.Draw(img)
    # light streak sweeping across
    sx = int(-400 + (W + 800) * ease((t - 0.3) / 1.2))
    streak = Image.new("L", (W, H), 0)
    ImageDraw.Draw(streak).polygon([(sx, 0), (sx + 120, 0), (sx - 280, H), (sx - 400, H)], fill=70)
    streak = streak.filter(ImageFilter.GaussianBlur(40))
    img = Image.composite(Image.new("RGB", (W, H), (255, 255, 255)), img, streak)
    d = ImageDraw.Draw(img)
    ta = ease((t - 1.0) / 0.5)
    if ta > 0:
        for k, (txt, f, y) in enumerate((("Curiosity starts here.", font(52), 1420), ("Follow करो — Just Know It", font(58), 1510))):
            b = d.textbbox((0, 0), txt, font=f)
            col = tuple(int(bg_col[c] + (255 - bg_col[c]) * ta) for c in range(3))
            d.text(((W - (b[2] - b[0])) // 2 - b[0], y), txt, font=f, fill=col)
    return img


def shot_frame(shot, f):
    d = os.path.join(ROOT, "renders", Q, shot)
    for k in range(f, 0, -1):
        p = os.path.join(d, "%04d.png" % k)
        if os.path.exists(p):
            return Image.open(p).convert("RGB")
    return Image.new("RGB", (W, H), (0, 0, 0))


def graded(shot, local, i):
    """Graded picture (float RGB array) of `shot` at local frame index `local` (0-based)."""
    if shot == "end":
        return np.asarray(end_card(local, 120), dtype=np.float32)
    im = shot_frame(shot, local + 1).resize((W, H), Image.LANCZOS)
    if Q != "preview":
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    a = np.asarray(im, dtype=np.float32)
    # grade: gentle S-curve + warm highlights, vignette, grain
    a = a / 255.0
    if shot in LIFT:
        a = 1 - (1 - a) ** LIFT[shot]
    a = a * a * (3 - 2 * a) * 0.35 + a * 0.65
    a[..., 0] *= 1.03
    a[..., 2] *= 0.97
    a = a * 255.0 * vig_np
    g = GRAIN[i % len(GRAIN)]
    a += np.repeat(np.repeat(g, 2, 0), 2, 1)
    return a


def frame(i):
    t = i / FPS
    idx = max(j for j, e in enumerate(TIMELINE) if e[0] * FPS <= i)
    start, shot, n, trans = TIMELINE[idx]
    local = i - int(round(start * FPS))
    a = graded(shot, local, i)
    # transitions: cross-dissolve from the previous shot (no dips to black)
    if trans == "dissolve" and local < DISSOLVE and idx > 0:
        pstart, pshot = TIMELINE[idx - 1][0], TIMELINE[idx - 1][1]
        b = graded(pshot, i - int(round(pstart * FPS)), i)
        k = ease((local + 1) / (DISSOLVE + 1))
        a = b * (1 - k) + a * k
    if trans == "fadein" and local < 6:
        a = a * (0.45 + 0.55 * local / 6)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    if shot == "end":
        return img.convert("RGB")
    for t0, t1, txt in TEXTS:
        if t0 <= t < t1:
            draw_headline(img, txt, t0, t1, t)
    draw_counter(img, t)
    for bub in BUBBLES:
        if bub[0] <= t < bub[1]:
            draw_bubble(img, t, bub)
    img.alpha_composite(logo, (48, 64))
    return img.convert("RGB")

# ------------------------------------------------------------------ sound bed (original, synthesised)


def sound_bed(path):
    sr = 48000
    n = int(DUR * sr)
    t = np.arange(n) / sr
    out = np.zeros((n, 2), np.float32)
    rng = np.random.default_rng(1)

    def env(a, b, fade=0.4):
        e = np.zeros(n, np.float32)
        i0, i1 = int(a * sr), int(b * sr)
        e[i0:i1] = 1
        k = int(fade * sr)
        ramp = np.linspace(0, 1, k)
        e[i0:i0 + k] *= ramp[: len(e[i0:i0 + k])]
        e[max(i1 - k, 0):i1] *= ramp[::-1][: len(e[max(i1 - k, 0):i1])]
        return e

    def lowpass(x, a):
        y = np.empty_like(x)
        acc = 0.0
        # one-pole, vectorised via cumulative trick is unstable; do in chunks with scipy-like loop in numpy
        from scipy.signal import lfilter
        return lfilter([1 - a], [1, -a], x).astype(np.float32)

    # music: warm pad (Am - F - C - G), slow, quiet
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [261.63, 329.63, 392.0], [196.0, 246.94, 293.66]]
    pad = np.zeros(n, np.float32)
    for k in range(int(DUR // 4) + 1):
        ch = chords[k % 4]
        e = env(k * 4.0, k * 4.0 + 4.4, 1.2)
        for f in ch:
            pad += e * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t + 0.3)) * 0.05
    pad += 0.06 * np.sin(2 * np.pi * 55 * t) * env(0, DUR, 2)
    # pulse that builds during the stats
    pulse = (np.sin(2 * np.pi * 2.0 * t) > 0.9).astype(np.float32)
    pulse = lowpass(pulse, 0.995) * np.sin(2 * np.pi * 65 * t) * 0.5 * env(4, 12, 0.5)
    music = (pad + pulse) * env(0, DUR - 0.5, 1.5)
    # train rumble + clacks during train shots
    brown = lowpass(rng.normal(0, 1, n).astype(np.float32), 0.995) * 6
    clk = np.zeros(n, np.float32)
    for k in np.arange(20.0, 29.0, 0.22):
        i0 = int(k * sr)
        L = int(0.05 * sr)
        clk[i0:i0 + L] += np.exp(-np.linspace(0, 8, L)) * rng.normal(0, 1, L) * 0.5
    rumble = brown * (0.25 * env(0, 4) + 0.45 * env(20.3, 29) + 0.2 * env(32, 39.5) + 0.25 * env(39.5, 43)) + clk * env(20.5, 29)
    # crossing bell (20-23 s)
    bell = np.zeros(n, np.float32)
    for k in np.arange(20.0, 23.0, 0.5):
        i0 = int(k * sr)
        L = int(0.45 * sr)
        tt = np.arange(L) / sr
        bell[i0:i0 + L] += (np.sin(2 * np.pi * 1180 * tt) + 0.5 * np.sin(2 * np.pi * 2360 * tt)) * np.exp(-tt * 9) * 0.12
    # whooshes at key cuts
    wh = np.zeros(n, np.float32)
    for c in (4.0, 6.0, 8.5, 12.0, 14.5, 18.0, 20.0, 24.0, 26.0, 29.0, 32.0, 39.5, 43.0, 48.0, END_T):
        i0 = int((c - 0.35) * sr)
        L = int(0.6 * sr)
        nz = rng.normal(0, 1, L).astype(np.float32)
        shape = np.sin(np.linspace(0, np.pi, L)) ** 2
        wh[i0:i0 + L] += lowpass(nz, 0.9) * shape * 0.5
    # space: low drone + shimmer
    space = (np.sin(2 * np.pi * 41 * t) * 0.18 + lowpass(rng.normal(0, 1, n).astype(np.float32), 0.98) * 0.8) * env(12.2, 18.2, 0.6)
    # station murmur
    mur = lowpass(rng.normal(0, 1, n).astype(np.float32), 0.97) * 0.6 * (env(0, 8.5) + env(18, 20) + env(43, END_T))
    # logo sting
    sting = np.zeros(n, np.float32)
    i0 = int((END_T + 0.2) * sr)
    tt = np.arange(int(2.5 * sr)) / sr
    for f in (523.25, 659.25, 783.99):
        sting[i0:i0 + len(tt)] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 1.6) * 0.07
    # footsteps: soft heel thud + grit, one step every 0.4 s (12 frames) while characters walk
    steps = np.zeros(n, np.float32)
    for a0, a1, gain in ((18.05, 20.0, 0.9), (32.0, 38.0, 1.0), (44.0, 45.5, 0.8), (48.0, 49.6, 0.8)):
        for k in np.arange(a0, a1, 0.4):
            i0 = int(k * sr)
            L = int(0.12 * sr)
            tt = np.arange(L) / sr
            thud = np.sin(2 * np.pi * (90 - 300 * tt) * tt) * np.exp(-tt * 40)
            grit = lowpass(rng.normal(0, 1, L).astype(np.float32), 0.6) * np.exp(-tt * 55) * 0.5
            steps[i0:i0 + L] += (thud + grit) * 0.35 * gain * rng.uniform(0.8, 1.1)
    # claps (taali) as the kinnar walks down the coach
    for k in np.arange(48.2, 49.6, 0.4):
        i0 = int(k * sr)
        L = int(0.07 * sr)
        tt = np.arange(L) / sr
        nz = rng.normal(0, 1, L).astype(np.float32)
        steps[i0:i0 + L] += (nz - lowpass(nz, 0.7)) * np.exp(-tt * 70) * 0.45
    # railway ambience: distant rail hum under the station and travelling shots, plus soft joint clacks
    hum = lowpass(rng.normal(0, 1, n).astype(np.float32), 0.985) * 1.5
    amb = hum * (0.35 * env(0, 12, 0.8) + 0.3 * env(18, 20) + 0.25 * env(29, 43, 0.6))
    clk2 = np.zeros(n, np.float32)
    for k in list(np.arange(0.5, 4.0, 0.6)) + list(np.arange(39.6, 43.0, 0.3)):
        i0 = int(k * sr)
        L = int(0.04 * sr)
        clk2[i0:i0 + L] += np.exp(-np.linspace(0, 8, L)) * rng.normal(0, 1, L) * 0.3
    # two-tone horn as the Rajdhani pulls in (1.2 s)
    horn = np.zeros(n, np.float32)
    i0 = int(1.2 * sr)
    tt = np.arange(int(1.1 * sr)) / sr
    he = np.minimum(1, tt / 0.08) * np.minimum(1, (1.1 - tt) / 0.25)
    for f in (311.1, 370.0):
        horn[i0:i0 + len(tt)] += (np.sign(np.sin(2 * np.pi * f * tt)) * 0.3 + np.sin(2 * np.pi * f * tt)) * he * 0.05
    horn = lowpass(horn, 0.6)
    # user-supplied train recordings (audio/sfx): real horn, pass-by, wheel clacks, coach interior
    real = np.zeros(n, np.float32)

    def load(name):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, "audio", "sfx", name),
                              "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32).copy()

    def place(src, s0, s1, t0, rms, fin=0.08, fout=0.6, t1=None):
        seg = src[int(s0 * sr):int(s1 * sr)].copy()
        if t1 is not None:
            seg = seg[:int((t1 - t0) * sr)]
        seg *= rms / (np.sqrt(np.mean(seg ** 2)) + 1e-9)
        a, b = int(fin * sr), int(fout * sr)
        seg[:a] *= np.linspace(0, 1, a)[:len(seg[:a])]
        seg[-b:] *= np.linspace(1, 0, b)[-len(seg[-b:]):]
        i0 = int(t0 * sr)
        L = min(len(seg), n - i0)
        real[i0:i0 + L] += seg[:L]

    hp = load("horn_passby.mp3")      # horn 0.75-1.9 s, then a train passing 5.5-14 s
    wc = load("wheel_clacks.mp3")     # wheel-over-joint clacks 1.4-8.0 s
    ci = load("coach_interior.mp3")   # running coach interior, 110 s
    place(hp, 0.55, 3.4, 0.65, 0.10, fout=0.9)                 # horn as the Rajdhani pulls into Delhi Cantt
    place(hp, 4.8, 14.5, 20.3, 0.16, fin=0.6, fout=1.2)        # loco thunders past the crossing
    place(wc, 1.3, 8.0, 23.7, 0.13, fin=0.3, fout=0.8)         # coaches streak past at 100 km/h
    place(hp, 6.5, 13.8, 29.0 - 3.0, 0.05, fin=0.8, fout=1.5, t1=29.6)  # train still passing as months go by
    place(ci, 10.0, 13.0, 6.0, 0.07, fin=0.15, fout=0.3)       # inside the crowded coach
    place(ci, 30.0, 39.0, 43.0, 0.07, fin=0.3, fout=0.6)       # bench squeeze + kinnar
    mono = (music * 0.9 + rumble * 0.25 + bell + wh * 0.6 + space * 0.5 + mur * 0.35 + sting
            + steps + amb * 0.5 + clk2 * 0.5 + real)
    out[:, 0] = mono + 0.02 * np.roll(pad, 300)
    out[:, 1] = mono + 0.02 * np.roll(pad, -300)
    peak = np.max(np.abs(out)) + 1e-9
    out = out / peak * 0.5  # leaves headroom for the voice-over
    import wave
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((out * 32767).astype(np.int16).tobytes())


def main():
    bed = os.path.join(ROOT, "renders", "soundbed.wav")
    sound_bed(bed)
    tmp = OUT + ".video.mp4"
    mez = OUT + ".mez.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast",
                          "-crf", "26" if Q == "preview" else "10", "-pix_fmt", "yuv420p", mez], stdin=subprocess.PIPE)
    for i in range(TOTAL):
        p.stdin.write(frame(i).tobytes())
        if i % 150 == 0:
            print("frame", i, flush=True)
    p.stdin.close()
    p.wait()
    # two-pass, bitrate-capped encode so the delivery stays well under 30 MB (55.5 s x ~3.6 Mbit/s video)
    base = ["ffmpeg", "-v", "error", "-y", "-i", mez, "-c:v", "libx264", "-preset", "slow", "-profile:v", "high",
            "-b:v", "3600k", "-maxrate", "5500k", "-bufsize", "8000k", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-movflags", "+faststart", "-passlogfile", OUT + ".x264"]
    subprocess.run(base + ["-pass", "1", "-an", "-f", "mp4", os.devnull], check=True)
    subprocess.run(base + ["-pass", "2", tmp], check=True)
    os.remove(mez)
    for f in os.listdir(os.path.dirname(OUT) or "."):
        if f.startswith(os.path.basename(OUT) + ".x264"):
            os.remove(os.path.join(os.path.dirname(OUT) or ".", f))
    if VO:
        filt = "[2:a]asplit=2[v1][v2];[1:a]volume=0.55[b];[b][v1]sidechaincompress=threshold=0.05:ratio=4[bd];[bd][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", bed, "-i", VO, "-filter_complex", filt, "-map", "0:v", "-map", "[a]"]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", bed, "-map", "0:v", "-map", "1:a"]
    subprocess.run(cmd + ["-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    os.remove(tmp)
    print("WROTE", OUT)


if __name__ == "__main__":
    main()
