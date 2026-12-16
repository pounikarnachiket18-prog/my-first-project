"""Build the SFX track for the voiceover edit: public/audio/sfx_edit.wav (48 kHz stereo).

Each segment's sounds come from the bed written for its picture: sfx_bed.wav (original
timeline shots), recut_sfx.wav (S06R 0-18 s, S08R 18-31 s) and timelapse_tail.wav (S15). They are
retimed with the picture, knot interval by knot interval (tools/warp.py), with ffmpeg's atempo,
so pitch is kept. Run make_sfx.py, make_recut_sfx.py and make_tail_sfx.py first.
"""
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from warp import SEGS, N, ROOT  # noqa: E402

A = os.path.join(ROOT, "public", "audio")
GAIN_DB = float(os.environ.get("SFX_GAIN_DB", "0"))
# the beds were mixed for different jobs (sfx_bed sat under the original mix, the others alone):
# bring each to about 10 dB under the voiceover (VO mean about -23 dB)
LEVEL = {"sfx_bed.wav": 9.0, "recut_sfx.wav": -7.5, "timelapse_tail.wav": -7.0}


def source(seg):
    n = seg["name"]
    if n.startswith("S06R"):
        return "recut_sfx.wav", 0.0
    if n.startswith("S08R"):
        return "recut_sfx.wav", 18.0
    if seg.get("timelapse"):
        return "timelapse_tail.wav", 0.0
    return "sfx_bed.wav", seg["from"] / 30.0


def atempo(r):
    """chain of atempo filters (each 0.5-2.0) giving speed factor r"""
    parts = []
    while r > 2.0:
        parts.append("atempo=2.0")
        r /= 2.0
    while r < 0.5:
        parts.append("atempo=0.5")
        r /= 0.5
    parts.append(f"atempo={r:.6f}")
    return ",".join(parts)


tmp = tempfile.mkdtemp(prefix="sfxedit_")
pieces = []
for seg in SEGS:
    fn, off = source(seg)
    w = seg["warp"]
    for i in range(1, len(w)):
        s0, e0 = w[i - 1]
        s1, e1 = w[i]
        dur_out = e1 - e0
        r = (s1 - s0) / dur_out
        p = os.path.join(tmp, f"p{len(pieces):03d}.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{off + s0:.4f}", "-t", f"{s1 - s0:.4f}",
                        "-i", os.path.join(A, fn), "-af", f"{atempo(r)},volume={LEVEL[fn]}dB,apad,atrim=0:{dur_out:.4f}",
                        "-ar", "48000", "-ac", "2", p], check=True)
        pieces.append(p)
lst = os.path.join(tmp, "list.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in pieces))
out = os.path.join(A, "sfx_edit.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                "-af", f"volume={GAIN_DB}dB,apad,atrim=0:{N / 30:.4f}", "-ar", "48000", "-ac", "2", out], check=True)
print(out, f"{N / 30:.2f} s, {len(pieces)} pieces")
