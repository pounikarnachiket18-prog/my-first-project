"""Pages of the wall calendar: twelve months, then years 1..20. The header board carries the channel badge, as shop calendars do."""
import os; from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(H) + "/konkan_aviation/assets/"; O = H + "/assets/gen/cal/"; os.makedirs(O, exist_ok=True); F = lambda s, w=800: ImageFont.truetype("/usr/share/fonts/opentype/inter/" + ("InterDisplay-Bold.otf" if w == 800 else "Inter-SemiBold.otf"), s)
W, Hh = 620, 640; RED, INK = (190, 16, 22), (28, 28, 34)
def page():
    im = Image.new("RGB", (W, Hh), (247, 243, 231)); d = ImageDraw.Draw(im); d.rectangle((10, 10, W - 11, Hh - 11), outline=(205, 190, 160), width=3); return im, d
def mid(d, y, t, f, c): d.text((W / 2, y), t, font=f, fill=c, anchor="mm")
for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()):
    im, d = page(); d.rectangle((13, 13, W - 14, 128), fill=RED); mid(d, 76, m, F(86), (255, 250, 240)); n = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[i]
    for j, q in enumerate("SMTWTFS"): d.text((62 + 83 * j, 172), q, font=F(34), fill=RED if j == 0 else INK, anchor="mm")
    for k in range(n): c = k + (i * 3 + 2) % 7; d.text((62 + 83 * (c % 7), 238 + 70 * (c // 7)), str(k + 1), font=F(38, 600), fill=RED if c % 7 == 0 else INK, anchor="mm")
    im.save(O + f"m{i:02d}.png")
for y in range(1, 21): im, d = page(); mid(d, 275, str(y), F(400), RED); d.rectangle((13, 478, W - 14, Hh - 14), fill=RED); mid(d, 562, "SAAL", F(124), (255, 250, 240)); im.save(O + f"y{y:02d}.png")
im = Image.new("RGB", (W, 210), (150, 8, 14)); lg = Image.open(K + "brand/jki_logo_white_horizontal.png").convert("RGBA"); lg = lg.crop(lg.getbbox()); w = 500; lg = lg.resize((w, round(lg.height * w / lg.width))); im.paste(lg, ((W - w) // 2, (210 - lg.height) // 2), lg); im.save(O + "head.png")
