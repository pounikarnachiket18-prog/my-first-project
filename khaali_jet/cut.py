"""The film's edit: (shot, in, out) in seconds of each rendered shot.
usage: cut.py <newest_dir> <older_dir> <audio.wav|-> <out.mp4>   later folders are only used where a shot is not finished in the first"""
import sys, os, re, tempfile, subprocess, shutil
LONG = [
 ("form", 0, 3.8), ("cwing", 0, 1.5), ("show", 0, 3.), ("cross", 0, 3.4), ("cprop", 0, 1.5), ("spin", 0, 2.4), ("happy", 0, 2.6), ("cwhirl", 0, 1.4), ("fight", 0, 2.6), ("pov", 0, 1.6), ("jump", 0, 2.4),
 ("hush", 0, 2.6), ("chute", 0, 2.6), ("level", 0, 2.8), ("cempty", 0, 1.6), ("radio", 0, 3.4), ("roof", 0, 2.6), ("wash", 0, 2.8), ("cwheel", 0, 1.3), ("bazaar", 0, 2.8), ("hide", 0, 2.6), ("clens", 0, 1.4), ("spire", 0, 1.8), ("temple", 0, 2.5),
 ("wedA", 0, 1.6), ("wedB", 0, 2.2), ("vows", 0, 2.), ("wedC", 0, 1.7), ("teach", 0, 2.2), ("school", 0, 2.3), ("safe", 0, 2.6), ("field", 0, 3.), ("ctouch", 0, 1.2), ("land", 0, 4.2), ("near", 0, 3.2), ("nobody", 0, 3.4), ("rise", 0, 7.)]
REEL = [                                                 # the 50-second reel: the strongest moments only
 ("form", 1.4, 3.6), ("show", .4, 2.2), ("cross", .3, 2.1), ("cprop", .3, 1.3), ("spin", .4, 2.2), ("fight", .2, 1.8), ("jump", 0, 1.8), ("hush", .2, 1.5), ("chute", .2, 2.), ("level", .9, 2.7), ("cempty", 0, 1.2), ("radio", .4, 1.8),
 ("roof", .6, 2.2), ("wash", .6, 1.9), ("bazaar", .8, 2.6), ("hide", 1., 1.9), ("clens", .5, 1.4), ("temple", .6, 2.1), ("wedA", 0, 1.2), ("wedB", .2, 1.7), ("wedC", .1, 1.4), ("teach", .5, 1.6), ("school", .2, 1.6), ("safe", .3, 1.7),
 ("field", .8, 2.4), ("ctouch", 0, 1.2), ("land", .4, 3.2), ("near", .4, 2.2), ("nobody", .6, 2.8), ("rise", 1.8, 6.8)]
EDL = LONG if os.environ.get("CUT") == "long" else REEL
LIFT = {1.26: ("wash", "bazaar", "hide", "fight"), 1.08: ("show", "cross", "happy", "hush", "wedA", "wedB", "vows", "wedC", "radio", "jump", "nobody")}   # extra light for the darker shots
SUN = "vignette=angle=PI/9:mode=backward,curves=master='0/0.01 0.12/0.145 0.35/0.44 0.6/0.72 0.78/0.875 0.9/0.94 1/0.985':red='0/0 0.5/0.515 1/1':blue='0/0 0.5/0.49 1/0.985',eq=saturation=1.34"   # clear sunny day: white snow, open shadows, a little warmth
def starts():
    t = 0.; o = []
    for s, a, b in EDL: o.append((s, a, b, t)); t = round(t + b - a, 4)
    return o, t
def grade(miss, dur):
    """colour and finishing filters; the last shot drains to an archive black-and-white"""
    T = dur; bw = 1e6 if miss else round(T - .74 * (EDL[-1][2] - EDL[-1][1]), 3)
    tm, on = 0., {g: [] for g in LIFT}
    for s, a, b in EDL:
        if s in miss: continue
        for g, names in LIFT.items():
            if s in names: on[g].append(f"between(t,{tm:.3f},{tm + b - a - .02:.3f})")
        tm += b - a
    lift = "".join(f"eq=gamma={g}:enable='{'+'.join(q)}'," for g, q in on.items() if q)
    return f"{lift}{SUN},unsharp=5:5:.6,hue=s='if(lt(t,{bw}),1,max(0,1-(t-{bw})/1.4))',fade=out:st={T - .6:.3f}:d=0.6"
if __name__ == "__main__":
    dirs, wav, out = sys.argv[1:3], sys.argv[3], sys.argv[4]; W = tempfile.mkdtemp(); n = 0; miss = {}; have = {}
    for d in dirs[::-1]:
        for f in (os.listdir(d) if os.path.isdir(d) else []):
            m = re.match(r"([a-zA-Z]+)_(\d{4})\.png$", f)
            if m: have.setdefault((m[1], d), set()).add(int(m[2]))
    for s, a, b in EDL:                                  # 30 fps timeline; a missing odd frame holds the one before it
        need = [round(a * 30) + i for i in range(round((b - a) * 30))]; d = next((q for q in dirs if (s, q) in have and all(f in have[s, q] or f - 1 in have[s, q] for f in need)), None)
        if d is None: miss[s] = 1; continue
        for f in need: g = f if f in have[s, d] else f - 1; os.symlink(os.path.abspath(f"{d}/{s}_{g:04d}.png"), f"{W}/{n:05d}.png"); n += 1
    print(n, "frames of", round(starts()[1] * 30), "missing:", " ".join(miss) or "none")
    if miss and "--partial" not in sys.argv: shutil.rmtree(W); sys.exit(1)
    vf = "scale=1080:1920:flags=lanczos," + grade(miss, n / 30)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", W + "/%05d.png", *([] if wav == "-" else ["-i", wav]), "-vf", vf, "-c:v", "libx264", "-preset", os.environ.get("PRESET", "veryfast"), "-crf", os.environ.get("CRF", "19"), "-pix_fmt", "yuv420p", *([] if wav == "-" else ["-c:a", "aac", "-b:a", "192k", "-shortest"]), "-movflags", "+faststart", out], check=True); shutil.rmtree(W)
