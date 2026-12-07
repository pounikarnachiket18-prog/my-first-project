"""Fit the user's ElevenLabs take to the picture without changing its speed.

Each script line is cut out of the take at the pauses (found with ffmpeg silencedetect)
and dropped onto the timeline where its picture starts. Usage: python3 fit_vo.py IN.mp3 OUT.wav
"""
import subprocess
import sys
import wave
import numpy as np

SR = 48000
# (source start, source end, timeline start) — one entry per script line; cuts sit inside pauses
LINES = [
    (0.00, 3.50, 0.30),    # 147 करोड़ भारतीय… एक ही ट्रेन में!
    (3.55, 6.30, 3.69),    # पॉसिबल है? चलो हिसाब लगाते हैं।
    (6.30, 10.47, 5.91),   # एक कोच में 39 लोग… इंडियन स्टाइल में — 80 लोग।
    (10.47, 13.30, 10.06),  # मतलब… पूरे 2 करोड़ डिब्बे!
    (13.30, 16.90, 13.42),  # ये ट्रेन धरती से चाँद तक जाएगी… और उसके भी आगे!
    (16.90, 20.72, 17.69),  # और आख़िरी डिब्बा? वो अभी भी स्टेशन पर खड़ा है।
    (20.72, 25.63, 21.30),  # फाटक पर खड़े भाई साहब… ट्रेन 100 की स्पीड से निकल रही है…
    (25.63, 30.30, 26.21),  # 1 महीना… 5 महीने… पूरे 6 महीने बाद फाटक खुलेगा!
    (30.30, 35.78, 33.11),  # और घर से टिफ़िन लेकर पैदल चले अंकल… 10 साल बाद पहुँचेंगे!
    (35.78, 39.82, 39.39),  # सबसे लंबी ट्रेन… सबसे लंबा सफ़र।
    (39.82, 42.95, 43.81),  # फिर भी सीट पर — "भैया, थोड़ा खिसकना!"
    (42.95, 44.92, 49.53),  # और ऊपर से… आशीर्वाद भी मिल गया!
    (44.92, 47.08, 51.70),  # Follow करो — Just Know It.
]
DUR = 55.5


def main(src, dst):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    out = np.zeros(int(DUR * SR), np.float32)
    f = int(0.02 * SR)
    for a, b, t in LINES:
        seg = x[int(a * SR):int(b * SR)].copy()
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        i0 = int(t * SR)
        out[i0:i0 + len(seg)] += seg[:len(out) - i0]
    with wave.open(dst, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
