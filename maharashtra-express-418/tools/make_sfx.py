"""Cut the film's sound-effect kit from the user's train recordings.

Sources (assets/audio_src/, not in git):
  soundjay_train_a.mp3            SoundJay: close pass-by with wheel-joint clacks (0.6–7.7 s), distant horn (7.8–9.0 s)
  soundjay_train_b.mp3            SoundJay: double horn (0.62–1.30 s, 1.42–1.80 s, ~810 Hz), then approach + pass (1.9–21 s)
  dkfilms_inside_express_train.mp3  inside an express coach, 110 s mono rumble + clacks

Output: assets/audio/sfx/*.wav (48 kHz stereo). Run: python3 tools/make_sfx.py
"""
import os
import subprocess

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "audio_src")
OUT = os.path.join(ROOT, "assets", "audio", "sfx")
SR = 48000


def load(name, ss=0.0, t=None, mono=False):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)]
    if t:
        cmd += ["-t", str(t)]
    cmd += ["-i", os.path.join(SRC, name), "-ac", "1" if mono else "2", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, 1 if mono else 2).copy()


def save(name, x, peak_db=-1.0):
    os.makedirs(OUT, exist_ok=True)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    pk = np.abs(x).max() + 1e-9
    x = x * (10 ** (peak_db / 20) / pk)
    path = os.path.join(OUT, name)
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-c:a", "pcm_s16le", path], input=x.astype(np.float32).tobytes(), check=True)
    _ = p
    print("wrote", name, round(len(x) / SR, 2), "s")


def fade(x, fin=0.01, fout=0.05):
    n_in, n_out = int(fin * SR), int(fout * SR)
    w = np.ones(len(x))
    if n_in:
        w[:n_in] = np.linspace(0, 1, n_in) ** 2
    if n_out:
        w[-n_out:] = np.linspace(1, 0, n_out) ** 2
    return x * w[:, None]


def xfade_concat(parts, xf=0.04):
    n = int(xf * SR)
    out = parts[0]
    for p in parts[1:]:
        a = np.linspace(0, 1, n)[:, None]
        mid = out[-n:] * np.cos(a * np.pi / 2) + p[:n] * np.sin(a * np.pi / 2)
        out = np.concatenate([out[:-n], mid, p[n:]])
    return out


def long_blast(length):
    """One long horn blast of `length` seconds from the 810 Hz SoundJay horn:
    attack + steady part extended by overlapped grains + natural release."""
    h = load("soundjay_train_b.mp3", 0.0, 2.0)
    att = h[int(0.60 * SR):int(0.86 * SR)]
    sus = h[int(0.84 * SR):int(1.04 * SR)]
    rel = h[int(1.02 * SR):int(1.34 * SR)]
    need = int(max(0.0, length - 0.26 - 0.32) * SR)
    xf = int(0.03 * SR)
    glen = int(0.12 * SR)
    mono = sus.sum(1)

    def splice(out, seg_mono, seg):
        """WSOLA: start the next piece where it best matches the current tail, then crossfade."""
        tail = out[-xf:].sum(1)
        best, bk = -1e9, 0
        for k in range(0, len(seg_mono) - xf - 1, 2):
            c = float(np.dot(tail, seg_mono[k:k + xf])) / (np.linalg.norm(seg_mono[k:k + xf]) + 1e-9)
            if c > best:
                best, bk = c, k
        piece = seg[bk:]
        w = np.linspace(0, 1, xf)[:, None]
        mid = out[-xf:] * (1 - w) + piece[:xf] * w
        return np.concatenate([out[:-xf], mid, piece[xf:]])

    b = att.copy()
    grown = 0
    while grown < need:
        b0 = len(b)
        b = splice(b, mono[: len(mono) - glen // 2], sus[: len(sus)])
        b = b[: b0 - xf + glen]
        grown += glen - xf
    b = splice(b, rel.sum(1)[: int(0.02 * SR) + xf + 2], rel)
    # slight slow vibrato so the grains do not sound mechanical
    t = np.arange(len(b)) / SR
    b = b * (1 + 0.03 * np.sin(2 * np.pi * 4.3 * t))[:, None]
    return fade(b, 0.005, 0.06)


def echo(x, delays=(0.21, 0.47, 0.83, 1.31), gains=(0.42, 0.28, 0.17, 0.09), lp=None):
    tail = int((max(delays) + 0.5) * SR)
    y = np.concatenate([x, np.zeros((tail, x.shape[1]), np.float32)])
    for d, g in zip(delays, gains):
        k = int(d * SR)
        e = x.copy()
        if lp:
            e = lowpass(e, lp)
        # alternate the echo between channels for width
        if int(d * 100) % 2:
            e = e[:, ::-1]
        y[k:k + len(x)] += g * e
    return y


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = np.zeros(x.shape[1], np.float32)
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def lowpass_fast(x, fc):
    from scipy.signal import butter, sosfilt

    sos = butter(4, fc, "low", fs=SR, output="sos")
    return sosfilt(sos, x, axis=0).astype(np.float32)


def three_horns(lengths=(1.7, 1.7, 2.3), gap=0.55):
    parts = []
    for i, L in enumerate(lengths):
        parts.append(long_blast(L))
        if i < len(lengths) - 1:
            parts.append(np.zeros((int(gap * SR), 2), np.float32))
    return np.concatenate(parts)


def main():
    lowpass_ = lowpass_fast
    # --- the master horn: three long blasts (used every time the train passes milestone 418)
    h3 = three_horns()
    save("horn_x3_near.wav", echo(h3, gains=(0.25, 0.14, 0.07, 0.03)), -1.0)
    save("horn_x3_far.wav", echo(lowpass_(h3, 2200), gains=(0.45, 0.32, 0.2, 0.12), lp=None), -6.0)
    save("horn_x3_valley.wav", echo(lowpass_(h3, 3000), delays=(0.35, 0.9, 1.6, 2.5), gains=(0.5, 0.35, 0.22, 0.12)), -3.0)
    save("horn_single_long.wav", echo(long_blast(2.0), gains=(0.25, 0.14, 0.07, 0.03)), -1.0)
    # --- original distant horn from recording A (with its natural tail)
    save("horn_distant_orig.wav", fade(load("soundjay_train_a.mp3", 7.74, 2.6), 0.02, 0.6), -8.0)
    # --- close pass-by with wheel-joint clacks (shot 1.5) and the same, quieter, for 1.8
    pb = fade(load("soundjay_train_a.mp3", 0.55, 7.15), 0.3, 0.35)
    save("passby_close.wav", pb, -1.0)
    # --- approach and pass, horn cut away (shots 2.5, 4.5)
    ap = fade(load("soundjay_train_b.mp3", 1.95, 19.0), 1.5, 2.0)
    save("approach_pass.wav", ap, -2.0)
    # --- inside the train / cab rumble bed (5.3–5.6, 6.1–6.2, 9.5); 60 s loop with crossfade
    inn = load("dkfilms_inside_express_train.mp3", 2.0, 64.0, mono=True)
    n = int(4.0 * SR)
    a = np.linspace(0, 1, n)[:, None]
    loop = inn[:-n].copy()
    loop[:n] = inn[-n:] * np.cos(a * np.pi / 2) + inn[:n] * np.sin(a * np.pi / 2)
    save("cab_interior_loop.wav", loop, -3.0)
    save("cab_interior_muffled.wav", lowpass_(loop, 900), -6.0)


if __name__ == "__main__":
    main()
