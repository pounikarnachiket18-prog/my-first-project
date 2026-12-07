"""45 s cut: the v2 shots retimed to the tightened voice-over, with the kinetic-typography layer (mg.py).

Usage: python3 assemble45.py OUT.mp4 [--preview] [--frames t1,t2,...]
Needs renders/vo45.wav + renders/vo45.json (from fit_vo45.py) and the v2 frames in renders/final/.
"""
import json
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv = sys.argv
sys.argv = ["assemble.py", "final", os.devnull]
import assemble as A          # reuse v2 timeline, grade, end card and sound bed
sys.argv = _argv
import mg

ROOT = A.ROOT
W, H, FPS = 1080, 1920, 30
DUR = 45.0
TOTAL = int(DUR * FPS)
VOJ = json.load(open(os.path.join(ROOT, "renders", "vo45.json")))
MAP, TEMPO = VOJ["map"], VOJ["tempo"]


def S(src):
    """Time in the original take -> time on the 45 s timeline."""
    p = max((m for m in MAP if m[0] <= src), key=lambda m: m[0])
    return p[1] + (src - p[0]) / TEMPO


# ------------------------------------------------------------------ picture: (shot, new start, new end)
OLD = {e[1]: (e[0], e[2]) for e in A.TIMELINE}     # shot -> (old start s, frames)
CUTS = [("s01", 0.0), ("s02", 3.40), ("s03", 5.52), ("s04", 8.20), ("s05", 11.81), ("s06", 13.56),
        ("s07", 16.00), ("s08", 18.54), ("s09", 21.47), ("s10", 22.94), ("s11", 25.07), ("s12", 27.20),
        ("s13", 31.09), ("s14", 32.06), ("s15", 35.00), ("s16", 38.60), ("end", 41.29)]
SECT = []
for k, (shot, t0) in enumerate(CUTS):
    t1 = CUTS[k + 1][1] if k + 1 < len(CUTS) else DUR
    SECT.append((shot, t0, t1, OLD[shot][1]))
DISS = {"s05", "s07", "end"}
DISSOLVE = 8


def raw(shot, fpos):
    """Shot frame at fractional frame position (0-based), blended between neighbours, float array."""
    n = OLD[shot][1]
    fpos = min(max(fpos, 0), n - 1)
    f0 = int(fpos)
    k = fpos - f0
    a = np.asarray(A.shot_frame(shot, f0 + 1), dtype=np.float32)
    if k > 0.02 and f0 + 1 < n:
        b = np.asarray(A.shot_frame(shot, f0 + 2), dtype=np.float32)
        a = a * (1 - k) + b * k
    return a


def grade(shot, a, i):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    a = np.asarray(im, dtype=np.float32) / 255.0
    if shot in A.LIFT:
        a = 1 - (1 - a) ** A.LIFT[shot]
    a = a * a * (3 - 2 * a) * 0.35 + a * 0.65
    a[..., 0] *= 1.03
    a[..., 2] *= 0.97
    a = a * 255.0 * A.vig_np
    g = A.GRAIN[i % len(A.GRAIN)]
    return a + np.repeat(np.repeat(g, 2, 0), 2, 1)


def picture(sec, t, i):
    shot, t0, t1, n = sec
    if shot == "end":
        return np.asarray(A.end_card(int(round((t - t0) * FPS)), 120), dtype=np.float32)
    speed = n / ((t1 - t0) * FPS)                  # source frames per output frame
    fpos = (t - t0) * FPS * speed
    if speed > 1.15:                               # faster than real time: average the frames covered (motion blur)
        a = (raw(shot, fpos) + raw(shot, fpos + (speed - 1) * 0.5) + raw(shot, fpos + (speed - 1))) / 3
    else:
        a = raw(shot, fpos)
    return grade(shot, a, i)


# ------------------------------------------------------------------ motion graphics, timed to the words
def elements():
    E = []
    end = {c[0]: c[1] for c in CUTS}
    # hook
    E.append(mg.Confetti(0.0, 3.40, "drift", 40, seed=3))
    E.append(mg.Fly(0.05, 3.40, "147 करोड़ लोग", 360, 150, seed=4))
    E.append(mg.Punch(S(2.40), 3.40, "1 ट्रेन में?", 650, 132))
    # possible?
    E.append(mg.Typewriter(S(3.76), end["s03"], "पॉसिबल है?", 360, 118))
    E.append(mg.Typewriter(S(4.72), end["s03"], "चलो हिसाब लगाते हैं", 540, 64))
    # 39 -> 80
    E.append(mg.Typewriter(S(6.59), S(10.45), "1 कोच = 39 लोग", 360, 104))
    E.append(mg.Strike(S(8.64), S(10.45), 427, *mg.span("1 कोच = 39 लोग", 104, "39 लोग")))
    E.append(mg.Typewriter(S(8.64), S(10.45), "इंडियन स्टाइल में…", 545, 64))
    E.append(mg.Punch(S(9.67), S(10.45), "80 लोग", 770, 140))
    # count of coaches
    E.append(mg.Typewriter(S(10.61), S(11.85), "147 करोड़ ÷ 80 =", 330, 74))
    E.append(Counter(S(10.75), S(11.85), 18375000, 520))
    E.append(mg.Punch(S(11.85), S(13.45), "≈ 2 करोड़ डिब्बे", 470, 116))
    E.append(mg.Confetti(S(11.85), S(13.45), "burst", 48, (540, 470), seed=11))
    # to the Moon and beyond
    E.append(mg.Typewriter(S(13.48), S(16.95), "धरती से चाँद तक", 330, 96))
    E.append(mg.Bar(S(13.48), S(16.95), 470, [(S(13.6), 0.55), (S(14.9), 1.0)]))
    E.append(mg.Punch(S(15.73), S(16.95), "चाँद के पार!", 640, 128))
    E.append(mg.Confetti(S(15.73), S(16.95) + 0.3, "burst", 44, (540, 640), seed=12))
    # last coach
    E.append(mg.Typewriter(S(17.01), S(20.75), "आख़िरी डिब्बा?", 360, 112))
    E.append(mg.Typewriter(S(19.08), S(20.75), "अभी भी स्टेशन पर!", 560, 70, hl="स्टेशन पर!"))
    # the crossing
    E.append(mg.Typewriter(S(20.87), S(23.42), "फाटक पर भाई साहब…", 360, 84))
    E.append(mg.Punch(S(23.42), S(25.72), "100 km/h", 380, 150))
    # months
    E.append(mg.Typewriter(S(25.79), S(26.72), "1 महीना.", 360, 120, dur=0.25))
    E.append(mg.Typewriter(S(26.72), S(27.79), "5 महीने.", 360, 120, dur=0.25))
    E.append(mg.Punch(S(27.79), S(30.45), "6 महीने!", 380, 140))
    E.append(mg.Bar(S(25.79), S(30.45), 520, [(S(25.8), 1 / 6), (S(26.72), 5 / 6), (S(27.79), 1.0)]))
    E.append(mg.Typewriter(S(28.9), S(30.45), "…तब खुलेगा फाटक", 600, 64))
    # uncle with the tiffin
    E.append(mg.Typewriter(S(30.49), S(35.95), "टिफ़िन लेकर पैदल…", 330, 76))
    E.append(Years(S(31.28), S(34.11), 590))
    E.append(mg.Bar(S(31.28), S(35.95), 700, [(S(31.28) + k * 0.28, (k + 1) / 10) for k in range(9)] + [(S(34.11), 1.0)]))
    E.append(mg.Punch(S(34.11), S(35.95), "10 साल!", 590, 150))
    E.append(mg.Confetti(S(34.11), S(35.95) + 0.2, "burst", 44, (540, 590), seed=13))
    # longest train, longest journey
    E.append(mg.Typewriter(S(35.99), S(39.9), "सबसे लंबी ट्रेन…", 360, 96))
    E.append(mg.Punch(S(37.75), S(39.9), "सबसे लंबा सफ़र।", 540, 112))
    # seat
    E.append(mg.Typewriter(S(40.01), S(41.43), "फिर भी सीट पर…", 360, 92))
    return E


class Counter:
    """Coach count ticking up on a red box."""

    def __init__(self, t0, t1, target, y):
        self.t0, self.t1, self.target, self.y = t0, t1, target, y

    def draw(self, ov, t):
        if not (self.t0 <= t < self.t1):
            return
        p = mg.ease((t - self.t0) / (self.t1 - self.t0 - 0.05))
        im = mg.shadowed(mg.text_img(A.indian(self.target * p), 120, box=mg.RED))
        mg.place(ov, im, W / 2, self.y, 0.7 + 0.3 * mg.back((t - self.t0) / 0.25), mg.fade(t, self.t0, self.t1, 0.06, 0.05))


class Years:
    """'1 साल.' ... '9 साल.' ticking while the uncle walks."""

    def __init__(self, t0, t1, y):
        self.t0, self.t1, self.y = t0, t1, y

    def draw(self, ov, t):
        if not (self.t0 <= t < self.t1):
            return
        k = min(9, 1 + int((t - self.t0) / ((self.t1 - self.t0) / 9)))
        u = (t - self.t0) % ((self.t1 - self.t0) / 9)
        im = mg.shadowed(mg.text_img("%d साल." % k, 120))
        mg.place(ov, im, W / 2, self.y, 0.9 + 0.1 * mg.back(u / 0.15), mg.fade(t, self.t0, self.t1, 0.06, 0.05))


BLESS = 38.60 + (48 / 30) / (OLD["s16"][1] / ((41.29 - 38.60) * FPS))
BUBBLES = [(S(41.43), 38.55, ["भैया,", "थोड़ा खिसकना!"], (690, 610), (900, 900)),
           (BLESS, 41.25, ["जीते रहो!", "भगवान भला करे"], (430, 430), (380, 640))]
EL = elements()
# soft dark gradient behind the top-third typography (0.42 at the top edge -> 0 at y=1000)
_g = Image.linear_gradient("L").transpose(Image.FLIP_TOP_BOTTOM).resize((W, 1000)).point(lambda v: int(v * 0.42))
_a = Image.new("L", (W, H), 0)
_a.paste(_g, (0, 0))
SCRIM = Image.new("RGBA", (W, H), (0, 0, 0, 255))
SCRIM.putalpha(_a)
PILL = mg.Pill(os.path.join(ROOT, "assets/justknowit-white.png"))


def frame(i):
    t = i / FPS
    k = max(j for j, s in enumerate(SECT) if s[1] <= t + 1e-6)
    sec = SECT[k]
    a = picture(sec, t, i)
    local = int(round((t - sec[1]) * FPS))
    if sec[0] in DISS and local < DISSOLVE and k > 0:
        b = picture(SECT[k - 1], t, i)
        m = A.ease((local + 1) / (DISSOLVE + 1))
        a = b * (1 - m) + a * m
    if k == 0 and local < 6:
        a = a * (0.45 + 0.55 * local / 6)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    if sec[0] == "end":
        return img.convert("RGB")
    img.alpha_composite(SCRIM)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for e in EL:
        e.draw(ov, t)
    img.alpha_composite(ov)
    for bub in BUBBLES:
        if bub[0] <= t < bub[1]:
            A.draw_bubble(img, t, bub)
    ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    PILL.draw(ov2, t)
    img.alpha_composite(ov2)
    return img.convert("RGB")


# ------------------------------------------------------------------ sound: v2 bed retimed section by section
def bed45(path):
    old_bed = os.path.join(ROOT, "renders", "soundbed_v2.wav")
    A.sound_bed(old_bed)
    sr = 48000
    raw_b = subprocess.run(["ffmpeg", "-v", "error", "-i", old_bed, "-f", "f32le", "-ac", "2", "-"],
                           capture_output=True, check=True).stdout
    x = np.frombuffer(raw_b, np.float32).reshape(-1, 2)
    out = np.zeros((int(DUR * sr) + sr, 2), np.float32)
    xf = int(0.04 * sr)
    for shot, t0, t1, n in SECT:
        o0 = OLD[shot][0]
        o1 = o0 + (4.0 if shot == "end" else n / FPS)
        f = (o1 - o0) / (t1 - t0)
        seg = x[int(o0 * sr):int(o1 * sr) + int(0.04 * f * sr)]
        p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", "-af",
                            "atempo=%.4f" % f, "-f", "f32le", "-"], input=seg.tobytes(), capture_output=True, check=True)
        y = np.frombuffer(p.stdout, np.float32).reshape(-1, 2).copy()
        y[:xf] *= np.linspace(0, 1, xf)[:, None]
        y[-xf:] *= np.linspace(1, 0, xf)[:, None]
        i0 = int(t0 * sr)
        L = min(len(y), len(out) - i0)
        out[i0:i0 + L] += y[:L]
    out = out[:int(DUR * sr)]
    out[-int(0.6 * sr):] *= np.linspace(1, 0, int(0.6 * sr))[:, None]
    import wave
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())


def main():
    args = sys.argv[1:]
    if "--frames" in args:
        outdir = args[0]
        os.makedirs(outdir, exist_ok=True)
        for ts in args[args.index("--frames") + 1].split(","):
            frame(int(round(float(ts) * FPS))).save(os.path.join(outdir, "t%05.2f.jpg" % float(ts)), quality=88)
        return
    OUT = args[0]
    bed = os.path.join(ROOT, "renders", "soundbed45.wav")
    bed45(bed)
    mez = OUT + ".mez.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "10",
                          "-pix_fmt", "yuv420p", mez], stdin=subprocess.PIPE)
    for i in range(TOTAL):
        p.stdin.write(frame(i).tobytes())
        if i % 150 == 0:
            print("frame", i, flush=True)
    p.stdin.close()
    p.wait()
    vid = OUT + ".video.mp4"
    base = ["ffmpeg", "-v", "error", "-y", "-i", mez, "-c:v", "libx264", "-preset", "slow", "-profile:v", "high",
            "-b:v", "4300k", "-maxrate", "6500k", "-bufsize", "9000k", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-movflags", "+faststart", "-passlogfile", OUT + ".x264"]
    subprocess.run(base + ["-pass", "1", "-an", "-f", "mp4", os.devnull], check=True)
    subprocess.run(base + ["-pass", "2", vid], check=True)
    os.remove(mez)
    for f in os.listdir(os.path.dirname(OUT) or "."):
        if f.startswith(os.path.basename(OUT) + ".x264"):
            os.remove(os.path.join(os.path.dirname(OUT) or ".", f))
    vo = os.path.join(ROOT, "renders", "vo45.wav")
    filt = ("[2:a]aresample=48000,asplit=2[v1][v2];[1:a]volume=0.55[b];[b][v1]sidechaincompress=threshold=0.05:ratio=4[bd];"
            "[bd][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", bed, "-i", vo, "-filter_complex", filt,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", str(DUR),
                    "-movflags", "+faststart", OUT], check=True)
    os.remove(vid)
    print("WROTE", OUT)


if __name__ == "__main__":
    main()
