"""Piecewise speed: each original film section is retimed to its anchor span (timeline.json)."""
import json, subprocess, sys

tl = json.load(open(sys.argv[3] if len(sys.argv) > 3 else "src/sms60/timeline.json"))
A = tl["anchors"]
parts, labels = [], []
for i, ((o0, n0), (o1, n1)) in enumerate(zip(A, A[1:])):
    sp = (o1 - o0) / (n1 - n0)
    parts.append(f"[0:v]trim=start={o0:.4f}:end={o1:.4f},setpts=(PTS-STARTPTS)/{sp:.5f}[v{i}]")
    labels.append(f"[v{i}]")
fc = ";".join(parts) + f";{''.join(labels)}concat=n={len(labels)}:v=1:a=0,fps=30,trim=duration={tl['length']:.4f}[out]"
cmd = ["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-filter_complex", fc, "-map", "[out]", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", sys.argv[2]]
subprocess.run(cmd, check=True)
print("ok", sys.argv[2])
