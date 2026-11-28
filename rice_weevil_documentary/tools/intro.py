"""Branded motion-graphics opener that plays before the film.

Spoken hook (same Kokoro voice as the narration): भाई, इसमें ग्रॉट नहीं भर सकते, पहले ये सुन ले।

Picture (composited here at the 540x960 work resolution, then graded/upscaled with the film):
  frames 1-4    two brand-red panels slam in from the sides
  frames 4-11   they split apart diagonally, revealing a blurred, red-toned sealed jar
  frames 5-14   the Just KnowIt brain stamps in with a shockwave ring, the wordmark wipes on
  voice         an equalizer driven by the real voice envelope pulses under the type;
                the type itself is kinetic ASS typography (tools/assemble.py, intro events)
  last 7 frames whip zoom + light flash straight into the film's first frame
Sound: logo impact + sub drop, whooshes into each phrase, a riser into the film's opening crack.

Usage: python tools/intro.py <kokoro_model_dir>   -> assets/audio/{intro,outro}.wav + .json
The outro (after the film's title) says: फॉलो कर, Just KnowIt — logo stamp + FOLLOW button tap.
Frames are produced on the fly by compose(i) during tools/assemble.py.
"""
import json
import math
import os
import sys

import numpy as np
from scipy import ndimage, signal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
OUT_WAV = os.path.join(ROOT, "assets", "audio", "intro.wav")
OUT_JSON = os.path.join(ROOT, "assets", "audio", "intro.json")
FPS = 30
W, H = 540, 960
LINE = [("भाई,", "Bro,"),
        ("इसमें ग्रॉट नहीं भर सकते,", "you can't fill this with grain yet —"),
        ("पहले ये सुन ले।", "listen to this first.")]
LEAD, TAIL = 0.38, 0.30
GAPS = [0.12, 0.09]
BRAND = np.array([214, 18, 32], np.float32) / 255.0


# --------------------------------------------------------------------------- audio
def place(buf, x, t0, sr):
    """Add x into buf at t0 seconds; tolerates sounds that start before 0 or run past the end."""
    i = int(round(t0 * sr))
    if x.ndim == 1 and buf.ndim == 2:
        x = np.stack([x, x], 1)
    if i < 0:
        x, i = x[-i:], 0
    j = min(buf.shape[0], i + x.shape[0])
    if j > i:
        buf[i:j] += x[: j - i]


def build_audio(model_dir):
    import soundfile as sf
    import build_audio as ba
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(model_dir, "kokoro-v1.0.onnx"),
               os.path.join(model_dir, "voices-v1.0.bin"))
    SR = ba.SR
    parts = []
    for h, _e in LINE:
        s, sr = k.create(h, voice=ba.VOICE, speed=1.15, lang="hi")
        parts.append(signal.resample_poly(ba.trim(np.asarray(s, np.float64)), SR, sr))
    t, phrases = LEAD, []
    for i, ((h, e), p) in enumerate(zip(LINE, parts)):
        d = len(p) / SR
        phrases.append(dict(start=round(t, 3), end=round(t + d, 3), hi=h, en=e))
        t += d + (GAPS[i] if i < len(GAPS) else 0)
    total = t + TAIL
    n_frames = int(math.ceil(total * FPS))
    total = n_frames / FPS
    N = int(total * SR)
    vo = np.zeros(N)
    for ph, p in zip(phrases, parts):
        place(vo, p, ph["start"], SR)
    # same broadcast voice chain as the film narration
    vo = ba.hp(vo, 85)
    vo = vo + 0.25 * ba.bp(vo, 2500, 5000)
    env = ba.lp(np.abs(signal.hilbert(vo)), 12)
    vo = vo * np.where(env > 0.25, (0.25 / np.maximum(env, 1e-6)) ** 0.5, 1.0)
    vo = vo / (np.abs(vo).max() + 1e-9) * 0.9
    vo_st = ba.reverb(vo, seconds=0.6, mix=0.08, seed=3, damp=6000)
    # sound design
    fx = np.zeros((N, 2))
    ev = [ba.boom(0.17, 0.9, 90, 28, 2.0), ba.shock(0.18, 0.4), ba.sub_drop(0.17, 0.5, 1.2),
          ba.whoosh(0.12, 0.35, sec=0.5, direction=1)]
    for ph in phrases[1:]:
        ev.append(ba.whoosh(ph["start"] + 0.05, 0.16, sec=0.45))
    ev.append(ba.riser(total, min(1.6, total - 0.6), 0.22))
    ev.append(ba.whoosh(total - 0.02, 0.38, sec=0.7, direction=-1))
    for t0, st in ev:
        place(fx, st, t0, SR)
    fx = ba.reverb(fx, seconds=1.2, mix=0.15, seed=11)
    # tense low pad under it (same key as the score)
    tt = np.arange(N) / SR
    pad = sum(np.sin(2 * np.pi * ba.NOTE(m) * tt) for m in (38, 45, 50)) * 0.2
    pad *= np.interp(tt, [0, 0.3, total - 0.3, total], [0, 1, 1, 0.6])
    pad = np.stack([pad, np.roll(pad, 900)], 1)
    v_env = ba.lp(np.abs(vo), 6)
    v_env = np.clip(v_env / (v_env.max() + 1e-9) * 6, 0, 1)
    fx = fx * (1 - 0.45 * v_env)[:, None]
    pad = pad * (1 - 0.6 * v_env)[:, None]

    def norm(x, peak):
        return x / (np.abs(x).max() + 1e-9) * peak

    mix = norm(vo_st, 0.9) + norm(fx, 0.62) + norm(pad, 0.1)
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix *= np.interp(tt, [0, 0.01, total], [0, 1, 1])[:, None]
    sf.write(OUT_WAV, mix.astype(np.float32), SR, subtype="PCM_24")
    # per-frame voice level for the equalizer
    lvl = [float(np.sqrt(np.mean(vo[int(i / FPS * SR):int((i + 1) / FPS * SR)] ** 2)))
           for i in range(n_frames)]
    m = max(lvl) or 1.0
    json.dump(dict(frames=n_frames, seconds=total, phrases=phrases,
                   level=[round(v / m, 3) for v in lvl]),
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("intro", n_frames, "frames,", round(total, 2), "s;", phrases)


# --------------------------------------------------------------------------- picture
_META = None
_BG = None
_LOGO = None
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def meta():
    global _META
    if _META is None:
        _META = json.load(open(OUT_JSON, encoding="utf-8"))
    return _META


def n_frames():
    return meta()["frames"] if os.path.exists(OUT_JSON) else 0


def background():
    global _BG
    if _BG is None:
        import finish
        img = finish.load(40)                        # the sealed jar, before the lid moves
        img = ndimage.gaussian_filter(img, (9, 9, 0))
        lum = img @ np.array([0.3, 0.6, 0.1], np.float32)
        tone = lum[..., None] * np.array([1.0, 0.35, 0.32], np.float32)   # red-toned
        _BG = np.clip(tone * 0.55 + img * 0.12, 0, 1)
    return _BG


def logo():
    global _LOGO
    if _LOGO is None:
        import brand
        b, t = brand.load_logo()
        _LOGO = (brand.resize(b, 118), brand.resize(t, 26))
    return _LOGO


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ease_back(t, s=1.7):
    t = min(1.0, max(0.0, t)) - 1
    return t * t * ((s + 1) * t + s) + 1


def paste(dst_a, src, cx, cy, s=1.0):
    """Alpha-paste a matte scaled by s, centred at (cx, cy); returns updated alpha plane."""
    if s != 1.0:
        src = np.clip(ndimage.zoom(src, s, order=1), 0, 1)
    h, w = src.shape
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa < xb and ya < yb:
        dst_a[ya:yb, xa:xb] = np.maximum(dst_a[ya:yb, xa:xb], src[ya - y0:yb - y0, xa - x0:xb - x0])
    return dst_a


def compose(i):
    """Intro frame i (1-based) -> uint8 RGB at the work resolution."""
    m = meta()
    N = m["frames"]
    t = (i - 1) / FPS
    # background: slow push-in on the blurred jar, drifting red light streak, vignette
    z = 1.0 + 0.10 * (i / N)
    bg = background()
    ys, xs = H / 2 + (YY - H / 2) / z, W / 2 + (XX - W / 2) / z
    img = np.stack([ndimage.map_coordinates(bg[..., c], [ys, xs], order=1, mode="nearest")
                    for c in range(3)], -1)
    d = XX * 0.6 + YY * 0.35 - (-200 + 900 * ((t * 0.55) % 1.0))
    img = img + np.exp(-(d / 60.0) ** 2)[..., None] * BRAND * 0.35
    r = np.sqrt((XX - W / 2) ** 2 + (YY - H * 0.45) ** 2) / (H * 0.62)
    img = img * np.clip(1.15 - r ** 2, 0.25, 1)[..., None]
    # brand panels: slam in (1-4), split diagonally (4-11)
    if i <= 11:
        cover = ease(i / 4.0)
        split = ease((i - 4) / 7.0)
        u = (XX - W / 2) + (YY - H / 2) * 0.35          # diagonal seam
        left = u < -split * W * 0.9
        right = u > split * W * 0.9
        reach = cover * W * 0.75
        lm = left & (XX < reach)
        rm = right & (XX > W - reach)
        mask = (lm | rm).astype(np.float32)[..., None]
        panel = BRAND * (0.85 + 0.15 * (YY / H))[..., None]
        img = img * (1 - mask) + panel * mask
        edge = np.exp(-((np.abs(u) - split * W * 0.9) / 3.0) ** 2) * (split > 0) * (split < 1)
        img = img + edge[..., None] * 0.9
    # logo stamp + shockwave ring
    brain, word = logo()
    cy = 300
    s = 0.0 if i < 5 else 0.35 + 0.65 * ease_back((i - 5) / 9.0)
    a = np.zeros((H, W), np.float32)
    if s > 0:
        a = paste(a, brain, W / 2, cy, s)
        glow = ndimage.gaussian_filter(a, 8) * (1.0 + 1.5 * math.exp(-((i - 9) / 5.0) ** 2))
        img = 1 - (1 - img) * (1 - np.clip(glow, 0, 1)[..., None] * np.array([1.0, 0.55, 0.5]))
        img = img * (1 - a[..., None]) + a[..., None]
    if i >= 7:
        R = 18 * (i - 6) ** 1.15
        ring = np.exp(-((np.sqrt((XX - W / 2) ** 2 + (YY - cy) ** 2) - R) / (3 + 0.25 * (i - 6))) ** 2)
        img = img + ring[..., None] * np.array([1.0, 0.5, 0.45]) * max(0.0, 1 - (i - 7) / 16.0)
    if i >= 10:  # wordmark wipes on under the brain
        wa = np.zeros((H, W), np.float32)
        wa = paste(wa, word, W / 2, cy + 86)
        wipe = np.clip(((i - 10) / 9.0 * (W * 0.7) + W * 0.15 - XX) / 10.0, 0, 1)
        wa = wa * wipe
        img = img * (1 - wa[..., None]) + wa[..., None]
    # equalizer driven by the real voice level
    lvl = m["level"][min(i - 1, len(m["level"]) - 1)]
    nb, bw, gap = 23, 6, 5
    x0 = W / 2 - (nb * bw + (nb - 1) * gap) / 2
    ey = 675
    rng = np.random.default_rng(i)
    for b in range(nb):
        shape = math.exp(-((b - nb / 2) / (nb / 3.2)) ** 2)
        hgt = 3 + 46 * lvl * shape * (0.55 + 0.45 * rng.random())
        xa, xb = int(x0 + b * (bw + gap)), int(x0 + b * (bw + gap) + bw)
        ya, yb = int(ey - hgt), int(ey + hgt * 0.35)
        col = np.array([1.0, 1.0, 1.0]) if b % 4 else BRAND * 1.2
        img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * 0.2 + col * 0.8
    # whip into the film: zoom blur + flash over the last 7 frames
    if i > N - 7:
        u = (i - (N - 7)) / 7.0
        acc = np.zeros_like(img)
        for j in range(6):
            zz = 1 + 0.35 * u * u * (j / 5.0)
            ys, xs = H / 2 + (YY - H / 2) / zz, W / 2 + (XX - W / 2) / zz
            acc += np.stack([ndimage.map_coordinates(img[..., c], [ys, xs], order=1,
                                                     mode="nearest") for c in range(3)], -1)
        img = acc / 6
        img = 1 - (1 - img) * (1 - 0.85 * u ** 2)
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


def compose_bytes(i):
    return compose(i).tobytes()




# =========================================================================== outro
# "फॉलो कर, Just KnowIt" end card after the film's title (same voice, same brand language).
OUTRO_WAV = os.path.join(ROOT, "assets", "audio", "outro.wav")
OUTRO_JSON = os.path.join(ROOT, "assets", "audio", "outro.json")
OUTRO_LINE = [("फॉलो कर,", "Follow,"), ("जस्ट नो इट।", "Just KnowIt.")]
O_LEAD, O_TAIL, O_GAP = 0.30, 0.75, 0.10
_OMETA = None
_OBG = None


def build_outro_audio(model_dir=None, vo_file=None):
    """Outro sound. vo_file: use the recorded voice fitted by tools/voiceover.py (vo_outro.wav +
    vo_outro.json) instead of synthesising the line."""
    import soundfile as sf
    import build_audio as ba
    SR = ba.SR
    if vo_file:
        meta_in = json.load(open(vo_file.replace(".wav", ".json"), encoding="utf-8"))
        x, sr = sf.read(vo_file, always_2d=True)
        x = x.mean(1)
        if sr != SR:
            x = signal.resample_poly(x, SR, sr)
        phrases = meta_in["phrases"]
        n_frames = int(math.ceil(max(meta_in["seconds"], phrases[-1]["end"] + O_TAIL) * FPS))
        total = n_frames / FPS
        N = int(total * SR)
        vo = np.concatenate([x, np.zeros(max(0, N - len(x)))])[:N]
    else:
        from kokoro_onnx import Kokoro
        k = Kokoro(os.path.join(model_dir, "kokoro-v1.0.onnx"),
                   os.path.join(model_dir, "voices-v1.0.bin"))
        parts = []
        for h, _e in OUTRO_LINE:
            s, sr = k.create(h, voice=ba.VOICE, speed=1.05, lang="hi")
            parts.append(signal.resample_poly(ba.trim(np.asarray(s, np.float64)), SR, sr))
        t, phrases = O_LEAD, []
        for (h, e), p in zip(OUTRO_LINE, parts):
            d = len(p) / SR
            phrases.append(dict(start=round(t, 3), end=round(t + d, 3), hi=h, en=e))
            t += d + O_GAP
        n_frames = int(math.ceil((t - O_GAP + O_TAIL) * FPS))
        total = n_frames / FPS
        N = int(total * SR)
        vo = np.zeros(N)
        for ph, p in zip(phrases, parts):
            place(vo, p, ph["start"], SR)
    vo = ba.hp(vo, 85)
    vo = vo + 0.25 * ba.bp(vo, 2500, 5000)
    env = ba.lp(np.abs(signal.hilbert(vo)), 12)
    vo = vo * np.where(env > 0.25, (0.25 / np.maximum(env, 1e-6)) ** 0.5, 1.0)
    vo = vo / (np.abs(vo).max() + 1e-9) * 0.9
    vo_st = ba.reverb(vo, seconds=0.6, mix=0.08, seed=3, damp=6000)
    fx = np.zeros((N, 2))
    tap = phrases[1]["start"] - 0.05
    ev = [ba.whoosh(0.05, 0.3, sec=0.5, direction=-1), ba.boom(0.12, 0.6, 80, 30, 1.6),
          ba.snap(tap, 0.2)[1], ba.plop(tap + 0.02, 0.22), ba.shimmer(tap + 0.05, 1.2, 0.05)]
    for t0, st in ev:
        place(fx, st, t0, SR)
    fx = ba.reverb(fx, seconds=1.4, mix=0.2, seed=13)
    tt = np.arange(N) / SR
    chord = sum(np.sin(2 * np.pi * ba.NOTE(m) * tt) for m in (50, 57, 62, 66)) * 0.2  # D major
    chord *= np.interp(tt, [0, 0.4, total - 0.5, total], [0, 1, 0.8, 0])
    chord = np.stack([chord, np.roll(chord, 1200)], 1)
    v_env = np.clip(ba.lp(np.abs(vo), 6) / (np.abs(vo).max() + 1e-9) * 6, 0, 1)
    fx = fx * (1 - 0.4 * v_env)[:, None]

    def norm(x, peak):
        return x / (np.abs(x).max() + 1e-9) * peak

    mix = norm(vo_st, 0.9) + norm(fx, 0.5) + norm(chord, 0.12)
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix *= np.interp(tt, [0, 0.01, total - 0.3, total], [0, 1, 1, 0])[:, None]
    sf.write(OUTRO_WAV, mix.astype(np.float32), SR, subtype="PCM_24")
    json.dump(dict(frames=n_frames, seconds=total, phrases=phrases, tap=round(tap, 3)),
              open(OUTRO_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("outro", n_frames, "frames,", round(total, 2), "s;", phrases)


def outro_meta():
    global _OMETA
    if _OMETA is None:
        _OMETA = json.load(open(OUTRO_JSON, encoding="utf-8"))
    return _OMETA


def outro_frames():
    return outro_meta()["frames"] if os.path.exists(OUTRO_JSON) else 0


def outro_background():
    global _OBG
    if _OBG is None:
        import finish
        img = finish.load(1500)                      # the film's last (title) frame
        img = ndimage.gaussian_filter(img, (10, 10, 0))
        lum = img @ np.array([0.3, 0.6, 0.1], np.float32)
        _OBG = np.clip(lum[..., None] * np.array([1.0, 0.35, 0.32], np.float32) * 0.5, 0, 1)
    return _OBG


def compose_outro(i):
    m = outro_meta()
    N = m["frames"]
    z = 1.08 - 0.08 * (i / N)                        # gentle pull-back
    bg = outro_background()
    ys, xs = H / 2 + (YY - H / 2) / z, W / 2 + (XX - W / 2) / z
    img = np.stack([ndimage.map_coordinates(bg[..., c], [ys, xs], order=1, mode="nearest")
                    for c in range(3)], -1)
    r = np.sqrt((XX - W / 2) ** 2 + (YY - H * 0.42) ** 2) / (H * 0.6)
    img = img * np.clip(1.1 - r ** 2, 0.2, 1)[..., None]
    if i <= 5:                                       # cut in on a flash from the title
        img = 1 - (1 - img) * (1 - 0.8 * (1 - i / 6.0))
    brain, word = logo()
    cy = 330
    s = 0.35 + 0.65 * ease_back((i - 2) / 9.0) if i >= 2 else 0.0
    if s > 0:
        a = paste(np.zeros((H, W), np.float32), brain, W / 2, cy, s)
        glow = ndimage.gaussian_filter(a, 8) * (1.0 + 1.5 * math.exp(-((i - 6) / 5.0) ** 2))
        img = 1 - (1 - img) * (1 - np.clip(glow, 0, 1)[..., None] * np.array([1.0, 0.55, 0.5]))
        img = img * (1 - a[..., None]) + a[..., None]
    if i >= 4:
        R = 18 * (i - 3) ** 1.15
        ring = np.exp(-((np.sqrt((XX - W / 2) ** 2 + (YY - cy) ** 2) - R) / (3 + 0.25 * (i - 3))) ** 2)
        img = img + ring[..., None] * np.array([1.0, 0.5, 0.45]) * max(0.0, 1 - (i - 4) / 16.0)
    if i >= 6:
        wa = paste(np.zeros((H, W), np.float32), word, W / 2, cy + 86)
        wa = wa * np.clip(((i - 6) / 9.0 * (W * 0.7) + W * 0.15 - XX) / 10.0, 0, 1)
        img = img * (1 - wa[..., None]) + wa[..., None]
    if i > N - 9:                                    # fade to black to end the video
        img = img * (1 - (i - (N - 9)) / 9.0) ** 1.5
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


def compose_outro_bytes(i):
    return compose_outro(i).tobytes()


if __name__ == "__main__":
    if sys.argv[1].startswith("--outro-from-vo="):
        build_outro_audio(vo_file=sys.argv[1].split("=", 1)[1])
    else:
        build_audio(sys.argv[1])
        build_outro_audio(sys.argv[1])
