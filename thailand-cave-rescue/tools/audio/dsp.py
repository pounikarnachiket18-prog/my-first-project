"""Small DSP toolkit for the original score and sound design (numpy/scipy only)."""
import numpy as np
from scipy import signal

SR = 48000
RNG = np.random.default_rng(2018)


def t_(dur):
    return np.arange(int(dur * SR)) / SR


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6,
        "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def n(name):
    """'D3' -> midi number."""
    p, o = (name[:2], name[2:]) if name[1:2] in "#b" else (name[:1], name[1:])
    return NOTE[p] + 12 * (int(o) + 1)


def env_adsr(N, a, d, s, r, sr=SR):
    a, d, r = int(a * sr), int(d * sr), int(r * sr)
    e = np.full(N, s, dtype=np.float32)
    a = min(a, N); e[:a] = np.linspace(0, 1, a, endpoint=False)
    d2 = min(d, max(0, N - a)); e[a:a + d2] = np.linspace(1, s, d2, endpoint=False)
    r = min(r, N); e[N - r:] *= np.linspace(1, 0, r)
    return e


def lp(x, fc, order=2):
    b, a = signal.butter(order, min(fc, SR * 0.45) / (SR / 2), "low")
    return signal.lfilter(b, a, x, axis=-1)


def hp(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), "high")
    return signal.lfilter(b, a, x, axis=-1)


def bp(x, f1, f2, order=2):
    b, a = signal.butter(order, [f1 / (SR / 2), min(f2, SR * 0.45) / (SR / 2)], "band")
    return signal.lfilter(b, a, x, axis=-1)


def noise(dur, color="white"):
    N = int(dur * SR)
    w = RNG.standard_normal(N).astype(np.float32)
    if color == "pink":
        b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
        a = [1, -2.494956002, 2.017265875, -0.522189400]
        w = signal.lfilter(b, a, w) * 4
    elif color == "brown":
        w = np.cumsum(w); w = hp(w, 20); w /= np.max(np.abs(w)) + 1e-9
    return w.astype(np.float32)


def additive(f0, dur, partials, phase_rand=True, detune_cents=0.0, vib=(0, 0)):
    """partials: list of (ratio, amp, decay_per_s or None)."""
    t = t_(dur)
    f = f0 * 2 ** (detune_cents / 1200)
    if vib[0]:
        ph_mod = (vib[1] / vib[0]) * np.sin(2 * np.pi * vib[0] * t)  # vibrato depth in Hz
    else:
        ph_mod = 0
    out = np.zeros_like(t, dtype=np.float32)
    for r, a, dec in partials:
        fr = f * r
        if fr > SR * 0.45: continue
        ph = RNG.uniform(0, 2 * np.pi) if phase_rand else 0
        s = np.sin(2 * np.pi * fr * t + ph + r * ph_mod) * a
        if dec: s *= np.exp(-dec * t)
        out += s.astype(np.float32)
    return out


def reverb_ir(seconds=2.5, damp=4000, pre=0.012, stereo=True):
    N = int(seconds * SR)
    t = np.arange(N) / SR
    chans = []
    for _ in range(2 if stereo else 1):
        ir = RNG.standard_normal(N) * np.exp(-6.9 * t / seconds)
        ir = lp(ir, damp, 1)
        ir[: int(pre * SR)] = 0
        chans.append(ir / np.sqrt(np.sum(ir ** 2)))
    return np.array(chans, dtype=np.float32)


_IR_CACHE = {}


def reverb(x, seconds=2.5, wet=0.3, damp=4000):
    """x mono or (2,N). returns (2,N) with tail kept within length + tail."""
    key = (round(seconds, 2), damp)
    if key not in _IR_CACHE: _IR_CACHE[key] = reverb_ir(seconds, damp)
    ir = _IR_CACHE[key]
    x2 = np.vstack([x, x]) if x.ndim == 1 else x
    tail = ir.shape[1]
    out = np.zeros((2, x2.shape[1] + tail), dtype=np.float32)
    out[:, : x2.shape[1]] = x2 * (1 - wet * 0.5)
    for c in range(2):
        cv = signal.fftconvolve(x2[c], ir[c])[: out.shape[1]]
        out[c, : len(cv)] += cv * wet
    return out


def pan(x, p):
    """p in [-1,1] -> (2,N), constant power."""
    a = (p + 1) * np.pi / 4
    return np.vstack([x * np.cos(a), x * np.sin(a)]).astype(np.float32)


class Bus:
    """A stereo timeline you can add clips into by time."""

    def __init__(self, dur):
        self.x = np.zeros((2, int(dur * SR) + SR * 8), dtype=np.float32)

    def add(self, t, clip, gain=1.0):
        if clip.ndim == 1: clip = np.vstack([clip, clip])
        i = int(t * SR)
        if i < 0: clip = clip[:, -i:]; i = 0
        j = min(self.x.shape[1], i + clip.shape[1])
        if j > i: self.x[:, i:j] += clip[:, : j - i] * gain

    def out(self, dur):
        return self.x[:, : int(dur * SR)]
