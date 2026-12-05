"""50-second (and legacy 40-second) ffmpeg cuts, re-ordered from the 1:20 master.

The 40 s version is now built natively as the RailBuffer40 composition
(src/railbuffer/RailBuffer40.tsx); use this script for the 50 s cut.

Order: train moving → buffer shown → what if there is no buffer →
explanation (cutaway) → with vs without → channel name.

Needs out/railbuffer_story_1m20.mp4 (render it first):
    npx remotion render src/railbuffer/index.ts RailBuffer out/railbuffer_story_1m20.mp4 --gl=angle --concurrency=2
Then:
    python3 tools/railbuffer_short.py          # 50 s cut
    python3 tools/railbuffer_short.py 40       # legacy 40 s re-edit
Output: out/railbuffer_50s.mp4 (out/railbuffer_40s_legacy.mp4)
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "out" / "railbuffer_story_1m20.mp4"
GEN = ROOT / "public" / "railbuffer" / "gen"
FPS = 30

# (name, first master frame, end master frame, speed, fade-in-from-white)
CUT_40 = [
    ("1 train moving (hook)", 0, 150, 1.0, False),
    ("2 buffer shown + X-ray + Side Buffer", 150, 450, 1.667, False),
    ("3a buffers removed", 1175, 1275, 1.3, False),
    ("3b crash at speed", 1275, 1385, 1.0, False),
    ("3c slow-motion replay", 1400, 1520, 2.0, False),
    ("3d overriding + freeze", 1565, 1685, 1.4, False),
    ("4a rewind", 1685, 1745, 1.5, False),
    ("4b explanation: cutaway", 836, 1155, 1.45, False),
    ("5 with vs without", 1765, 1995, 1.3, True),
    ("6 channel name (departure)", 2120, 2280, 1.6, False),
]

# 50 s: same order, gentler speed-ups
CUT_50 = [
    ("1 train moving (hook)", 0, 150, 1.0, False),
    ("2 buffer shown + X-ray + Side Buffer", 150, 450, 1.25, False),
    ("3a buffers removed", 1160, 1275, 1.15, False),
    ("3b crash at speed", 1275, 1385, 1.0, False),
    ("3c slow-motion replay", 1390, 1550, 1.6, False),
    ("3d overriding + freeze", 1565, 1685, 1.15, False),
    ("4a rewind", 1685, 1745, 1.2, False),
    ("4b explanation: cutaway", 836, 1155, 1.1, False),
    ("5 with vs without", 1755, 2030, 1.1, True),
    ("6 channel name (departure)", 2120, 2280, 1.6, False),
]
CUTS = {"40": CUT_40, "50": CUT_50}


def run(cmd):
    print("$", " ".join(str(c) for c in cmd)[:200])
    subprocess.run(cmd, check=True)


def main(length="40"):
    SEGMENTS = CUTS[length]
    OUT = ROOT / "out" / (f"railbuffer_{length}s.mp4" if length != "40" else "railbuffer_40s_legacy.mp4")
    GEN.mkdir(parents=True, exist_ok=True)
    # background for the channel outro: the departure shot, sped up, no audio
    _, a, b, sp, _ = SEGMENTS[-1]
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a / FPS:.4f}", "-t", f"{(b - a) / FPS:.4f}", "-i", MASTER,
         "-vf", f"setpts=PTS/{sp},fps={FPS}", "-an", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", GEN / "outro_bg.mp4"])
    outro = GEN / "channel_outro.mp4"
    if not getattr(main, "_outro_done", False):
        main._outro_done = True
        run(["npx", "remotion", "render", "src/railbuffer/index.ts", "ChannelOutro", outro, "--gl=angle", "--crf=14", "--muted"])

    # build one filter graph: trim + speed every segment, concat
    parts, inputs = [], ["-i", MASTER, "-i", outro]
    for i, (_, a, b, sp, white) in enumerate(SEGMENTS):
        t0, t1 = a / FPS, b / FPS
        dur = (t1 - t0) / sp
        last = i == len(SEGMENTS) - 1
        vsrc = "[1:v]" if last else "[0:v]"
        vtrim = f"trim=start=0:end={dur:.4f}" if last else f"trim=start={t0:.4f}:end={t1:.4f},setpts=(PTS-STARTPTS)/{sp}"
        v = f"{vsrc}{vtrim},setpts=PTS-STARTPTS,fps={FPS},format=yuv420p"
        if white:
            v += ",fade=t=in:st=0:d=0.25:color=white"
        parts.append(v + f"[v{i}]")
        # audio: same range, tempo-changed without pitch shift, tiny fades against clicks
        at = f"[0:a]atrim=start={t0:.4f}:end={t1:.4f},asetpts=PTS-STARTPTS"
        if abs(sp - 1) > 1e-3:
            at += f",atempo={sp:.4f}"
        at += f",afade=t=in:d=0.04,afade=t=out:st={max(0, dur - 0.06):.4f}:d=0.06"
        if last:
            at += f",afade=t=out:st={max(0, dur - 1.0):.4f}:d=1.0"
        parts.append(at + f"[a{i}]")
    n = len(SEGMENTS)
    parts.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(parts), "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
    total = sum((b - a) / sp for _, a, b, sp, _ in SEGMENTS) / FPS
    print(f"wrote {OUT}  (~{total:.2f} s)")


if __name__ == "__main__":
    import sys

    for length in sys.argv[1:] or ["50"]:
        main(length)
