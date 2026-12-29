"""Word-by-word Hinglish captions burned into the voiced film. usage: captions.py <words.json> <silences.txt> <concat list> <film with sound> <out.mp4> | captions.py ... still <t,t,..> <out.jpg>"""
import sys, json, subprocess, numpy as np
from fast_open import new
from PIL import Image, ImageDraw, ImageFont
W_ = json.load(open(sys.argv[1])); W_[89][0], W_[90][0] = 35.94, 36.22; SIL = [tuple(map(float, l.split())) for l in open(sys.argv[2])]
# one token per recognised word ("_" joins words said as one token, "@" gives a word its own time); "|" ends a caption
TXT = """Is pul mein | na cement hai, | na lohe ki | ek keel. | Yeh pul | zinda hai! | Kaise? | Megha@7.40 laya@7.62 | duniya ki | sabse@9.04 zyada@9.56 | baarish wali@10.35 | jagahon mein se ek. | Yahan baadh | har saal | baans ke pul | baha_le jaati thi. | Toh Khasi logon_ne | pul banaya nahi, | ugaya! | Unhone rubber | ke ped ki | zinda jadon ko | khokhle tano | ke andar daala, | aur nadi_ke | paar le gaye. | Phir kiya | sirf ek kaam... | intezaar. | Ek saal. | Paanch saal. | Pandrah se | bees saal! | Jadein aapas mein | jud_gayin, | aur ban gaya | ek aisa pul | jispe@35.36 ek saath | pachaas log | chal sakte hain! | Hamare pul | purane hoke | kamzor hote hain. | Yeh pul | umar ke saath | aur mazboot | hota hai... | kai sau | saal tak! | Yeh us dost ko | bhejo | jo kehta hai, | purane log | engineering | nahi jaante the!"""
IDX = {}; i = 2; CH = []
for part in TXT.split("|"):
    c = []
    for w in part.split():
        if w.startswith("Megha@"): c.append(["Meghalaya,", 7.40]); i = 20; continue
        if w.startswith("laya@"): continue
        if "@" in w: w, t = w.split("@"); t = float(t); i = {"sabse": 24, "zyada": 25, "wali": 26}.get(w, i)
        elif w == "baarish": t = W_[25][0]
        else: t = W_[i][0]; i += 1
        for a, b in SIL:
            if a - .25 <= t < b - .01: t = b
        c.append([w.replace("_", " "), t])
    CH.append(c)
assert i == len(W_), (i, len(W_)); CH = [[[w, new(t)] for w, t in c] for c in CH]; T0 = [max(c[0][1] - .05, 0) for c in CH]; T1 = []
for k, c in enumerate(CH): e = T0[k + 1] if k + 1 < len(CH) else new(50.6); T1.append(e if e - c[-1][1] < 1.1 else c[-1][1] + .9)
bad = [(c, a, b) for c, a, b in zip(CH, T0, T1) if b - a < .22 or any(q[1] < p[1] for p, q in zip(c, c[1:]))]; print("captions", len(CH), "too short or out of order:", bad)
FP = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; YEL, WHT = (255, 214, 10), (255, 255, 255); BIG = ("ugaya!", "zinda hai!", "Kaise?", "intezaar."); cache = {}
def card(k, n):
    if (k, n) in cache: return cache[k, n]
    ws = [w for w, _ in CH[k]]; sz = 122 if " ".join(ws) in BIG else 96
    while True:
        f = ImageFont.truetype(FP, sz); sp = f.getlength(" "); L = [f.getlength(w) for w in ws]; tot = sum(L) + sp * (len(ws) - 1)
        if tot <= 880: break
        sz -= 3
    im = Image.new("RGBA", (1080, 240)); d = ImageDraw.Draw(im); sh = Image.new("RGBA", im.size); ds = ImageDraw.Draw(sh); x = 540 - tot / 2
    for j, w in enumerate(ws): ds.text((x + 3, 126), w, font=f, fill=(0, 0, 0, 170), stroke_width=12, stroke_fill=(0, 0, 0, 170), anchor="lm"); d.text((x, 120), w, font=f, fill=YEL if j == n else WHT, stroke_width=7, stroke_fill=(10, 10, 12), anchor="lm"); x += L[j] + sp
    from PIL import ImageFilter; cache[k, n] = np.asarray(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), im)).astype(np.float32); return cache[k, n]
def draw(im, t):
    k = next((k for k in range(len(CH)) if T0[k] <= t < T1[k]), None)
    if k is None: return im
    n = max(j for j, (_, q) in enumerate(CH[k]) if j == 0 or q <= t + .03); c = card(k, n); u = min((t - T0[k]) / .12, 1.); s = .86 + .14 * (1 - (1 - u) ** 3) if u < 1 else 1.
    if s < 1: h, w = c.shape[:2]; a = np.asarray(Image.fromarray(c.astype(np.uint8)).resize((int(w * s), int(h * s)), Image.BICUBIC)).astype(np.float32); c = np.zeros_like(c); y0, x0 = (h - a.shape[0]) // 2, (w - a.shape[1]) // 2; c[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
    y = 330 if new(26.2) <= t < new(32.0) else 1210; a = c[..., 3:] / 255; im[y:y + 240] = (im[y:y + 240] * (1 - a) + c[..., :3] * a + .5).astype(np.uint8); return im
if "still" in sys.argv:
    ts = [float(v) for v in sys.argv[sys.argv.index("still") + 1].split(",")]; R = []
    for t in ts: b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", sys.argv[4], "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; R.append(Image.fromarray(draw(np.frombuffer(b, np.uint8).reshape(1920, 1080, 3).copy(), t)).resize((360, 640)))
    o = Image.new("RGB", (360 * 6, 640 * ((len(R) + 5) // 6))); [o.paste(q, (360 * (j % 6), 640 * (j // 6))) for j, q in enumerate(R)]; o.save(sys.argv[-1]); sys.exit()
r = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", sys.argv[3], "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-i", sys.argv[4], "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "13M", "-bufsize", "26M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", "-movflags", "+faststart", sys.argv[5]], stdin=subprocess.PIPE); k = 0
while len(b := r.stdout.read(1080 * 1920 * 3)) == 1080 * 1920 * 3: p.stdin.write(draw(np.frombuffer(b, np.uint8).reshape(1920, 1080, 3).copy(), k / 30).tobytes()); k += 1
p.stdin.close(); p.wait(); print("frames", k)
