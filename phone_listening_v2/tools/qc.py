"""Quality control: per-scene contact sheet of the final MP4, and before/after comparisons with v1.

  python3 tools/qc.py final/<video>.mp4
Writes qc/contact_sheet.jpg, qc/before_after.jpg and final/before_after_side_by_side.mp4.
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = json.load(open(os.path.join(ROOT, "assets", "timeline.json")))
V1 = os.path.join(os.path.dirname(ROOT), "phone_listening", "final", "scenes_01_10_progress.mp4")
FONT = os.path.join(ROOT, "assets", "fonts", "Inter.ttf")


def font(size, w="SemiBold"):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(w)
    return f


def grab(video, t, path, w=360):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-vf",
                    f"scale={w}:-2", path], check=True)
    return Image.open(path).convert("RGB")


def contact(video):
    tmp = os.path.join(ROOT, "qc", "tmp")
    os.makedirs(tmp, exist_ok=True)
    cells = []
    for s in TL["shots"]:
        for k, u in enumerate((0.3, 0.8)):
            t = s["start"] + (s["end"] - s["start"]) * u
            cells.append((s["name"], grab(video, t, os.path.join(tmp, f"{s['name']}_{k}.png"), 240)))
    cols = 9
    w, h = cells[0][1].size
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 10) + 10, rows * (h + 44) + 80), (16, 16, 18))
    d = ImageDraw.Draw(sheet)
    d.text((14, 24), "v2 contact sheet: two frames per shot, from the final MP4", font=font(30, "Bold"), fill=(235, 235, 235))
    for i, (nm, im) in enumerate(cells):
        x = 10 + (i % cols) * (w + 10)
        y = 80 + (i // cols) * (h + 44)
        sheet.paste(im, (x, y))
        d.text((x, y + h + 8), nm.split("_", 1)[0] + " " + nm.split("_", 1)[1][:16], font=font(18), fill=(190, 190, 190))
    out = os.path.join(ROOT, "qc", "contact_sheet.jpg")
    sheet.save(out, quality=90)
    return out


def before_after(video):
    tmp = os.path.join(ROOT, "qc", "tmp")
    pairs = [("Opening: the conversation", 1.5, 1.5), ("The phone on the table", 17.0, 5.0),
             ("The ad arrives", 11.5, 9.2), ("Is it listening?", 25.0, 21.0),
             ("Explaining how", 38.0, 33.0), ("The evidence", 40.0, 75.0)]
    w = 300
    rows = []
    for i, (title, t1, t2) in enumerate(pairs):
        a = grab(V1, t1, os.path.join(tmp, f"ba_v1_{i}.png"), w) if os.path.exists(V1) else Image.new("RGB", (w, 533))
        b = grab(video, t2, os.path.join(tmp, f"ba_v2_{i}.png"), w)
        rows.append((title, a, b))
    h = rows[0][2].size[1]
    sheet = Image.new("RGB", (len(rows) * (w + 14) + 14, 2 * (h + 14) + 150), (16, 16, 18))
    d = ImageDraw.Draw(sheet)
    d.text((14, 20), "Before (v1) vs after (v2)", font=font(34, "Bold"), fill=(240, 240, 240))
    d.text((14, 70), "BEFORE: isometric clay, one camera, neon", font=font(22), fill=(200, 150, 150))
    d.text((14, 110 + h + 14), "AFTER: real lenses, real materials, real light", font=font(22), fill=(150, 210, 170))
    for i, (title, a, b) in enumerate(rows):
        x = 14 + i * (w + 14)
        sheet.paste(a.resize((w, h)), (x, 100))
        sheet.paste(b, (x, 140 + h + 14))
    out = os.path.join(ROOT, "qc", "before_after.jpg")
    sheet.save(out, quality=90)
    # side-by-side video for the first 46 s (all of v1 that exists)
    sbs = os.path.join(ROOT, "final", "before_after_side_by_side.mp4")
    if os.path.exists(V1):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V1, "-i", video, "-filter_complex",
                        "[0:v]scale=540:960,fps=24,drawtext=fontfile=" + FONT + ":text='BEFORE (v1)':x=24:y=24:fontsize=34:fontcolor=white[a];"
                        "[1:v]scale=540:960,drawtext=fontfile=" + FONT + ":text='AFTER (v2)':x=24:y=24:fontsize=34:fontcolor=white[b];"
                        "[a][b]hstack=inputs=2[v]", "-map", "[v]", "-map", "1:a", "-t", "46", "-c:v", "libx264", "-crf", "20",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", sbs], check=True)
    return out, sbs


if __name__ == "__main__":
    v = sys.argv[1]
    print(contact(v))
    print(before_after(v))
