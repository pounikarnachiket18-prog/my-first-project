"""Netflix-style dark end card: red glow, logo reveal, FOLLOW pill. 1080x1920 @30fps."""
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
S = sys.argv[1]
W, H, FPS, DUR = 1080, 1920, 30, 5.8
RED = np.array([200, 8, 24], float)
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FONT_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"

def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back_out(x):
    x = min(max(x, 0), 1); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def ramp(t, a, b): return min(max((t - a) / (b - a), 0), 1)

logo = Image.open(f"{S}/src/logo_white.png")
LW = 820
logo = logo.resize((LW, int(logo.height * LW / logo.width)), Image.LANCZOS)
LCX, LCY = W // 2, 860
logo_glow = logo.filter(ImageFilter.GaussianBlur(28))

# radial red glow field
yy, xx = np.mgrid[0:H, 0:W].astype(float)
r = np.sqrt(((xx - LCX) / 1.0) ** 2 + ((yy - LCY) / 1.25) ** 2)
glow_field = np.exp(-(r / 520) ** 2)[..., None]
floor_field = np.exp(-(((yy - 1700) / 260) ** 2))[..., None] * np.exp(-(((xx - W / 2) / 700) ** 2))[..., None]

# FOLLOW pill
pf = ImageFont.truetype(FONT, 64)
txt = "FOLLOW"
sp = 10
tw = sum(pf.getlength(c) for c in txt) + sp * (len(txt) - 1)
PW, PH = int(tw + 150), 128
pill = Image.new("RGBA", (PW + 40, PH + 40), (0, 0, 0, 0))
d = ImageDraw.Draw(pill)
d.rounded_rectangle([20, 20, 20 + PW, 20 + PH], PH // 2, fill=(200, 8, 24, 255))
x = 20 + (PW - tw) / 2
for c in txt:
    d.text((x, 20 + PH / 2), c, font=pf, fill=(255, 255, 255, 255), anchor="lm"); x += pf.getlength(c) + sp
pill_glow = pill.filter(ImageFilter.GaussianBlur(18))
sf = ImageFont.truetype(FONT_M, 38)
sub = Image.new("RGBA", (W, 80), (0, 0, 0, 0))
ImageDraw.Draw(sub).text((W / 2, 40), "for more mind-blowing facts", font=sf, fill=(200, 200, 200, 255), anchor="mm")

rng = np.random.default_rng(7)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                        "-pix_fmt", "yuv420p", f"{S}/src/endcard.mp4"], stdin=subprocess.PIPE)
N = int(DUR * FPS)
for i in range(N):
    t = i / FPS
    pulse = 1 + 0.35 * np.exp(-((t - 2.9) / 0.35) ** 2)
    g = (0.55 * ease_out(ramp(t, 0.0, 1.4)) + 0.08 * np.sin(t * 2.2)) * pulse
    base = RED * (glow_field * g * 0.55 + floor_field * 0.25 * ease_out(ramp(t, 0.3, 1.8)))
    frame = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")

    # logo reveal
    a = ease_out(ramp(t, 0.3, 1.4))
    if a > 0:
        sc = 1.12 - 0.12 * ease_out(ramp(t, 0.3, 1.8))
        lg = logo.resize((int(logo.width * sc), int(logo.height * sc)), Image.LANCZOS)
        blur = 10 * (1 - a)
        if blur > 0.5: lg = lg.filter(ImageFilter.GaussianBlur(blur))
        la = np.asarray(lg).copy(); la[..., 3] = (la[..., 3] * a).astype(np.uint8)
        gl = logo_glow.resize(lg.size)
        ga = np.asarray(gl).copy(); ga[..., :3] = [255, 60, 70]; ga[..., 3] = (ga[..., 3] * a * 0.9 * pulse).clip(0, 255).astype(np.uint8)
        pos = (LCX - lg.width // 2, LCY - lg.height // 2)
        frame.alpha_composite(Image.fromarray(ga), pos)
        frame.alpha_composite(Image.fromarray(la), pos)
        # light sweep across logo on "Just Know It"
        st = ramp(t, 2.75, 3.55)
        if 0 < st < 1:
            sw = np.zeros((lg.height, lg.width), float)
            cx = -200 + st * (lg.width + 400)
            X = np.arange(lg.width)[None, :] + np.arange(lg.height)[:, None] * 0.35
            sw = np.exp(-((X - cx) / 60) ** 2) * (la[..., 3] / 255.0)
            shine = np.zeros((lg.height, lg.width, 4), np.uint8)
            shine[..., :3] = 255; shine[..., 3] = (sw * 230).astype(np.uint8)
            frame.alpha_composite(Image.fromarray(shine), pos)

    # FOLLOW pill pop
    pa = ramp(t, 2.0, 2.35)
    if pa > 0:
        sc = max(back_out(ramp(t, 2.0, 2.45)), 0.01)
        p = pill.resize((max(int(pill.width * sc), 1), max(int(pill.height * sc), 1)), Image.LANCZOS)
        pg = pill_glow.resize(p.size)
        pos = (W // 2 - p.width // 2, 1250 - p.height // 2)
        ga = np.asarray(pg).copy(); ga[..., 3] = (ga[..., 3] * 0.8 * pa).astype(np.uint8)
        pa_img = np.asarray(p).copy(); pa_img[..., 3] = (pa_img[..., 3] * pa).astype(np.uint8)
        frame.alpha_composite(Image.fromarray(ga), pos)
        frame.alpha_composite(Image.fromarray(pa_img), pos)
    sa = ramp(t, 2.4, 2.9)
    if sa > 0:
        s2 = np.asarray(sub).copy(); s2[..., 3] = (s2[..., 3] * sa).astype(np.uint8)
        frame.alpha_composite(Image.fromarray(s2), (0, 1360))

    arr = np.asarray(frame.convert("RGB")).astype(float)
    arr += rng.normal(0, 5, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)  # film grain
    fade = ramp(t, 0, 0.35) * (1 - ramp(t, DUR - 0.6, DUR))
    enc.stdin.write(np.clip(arr * fade, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
print("endcard frames", N)
