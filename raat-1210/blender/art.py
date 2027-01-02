"""Flat artwork for the shop: sign, menu boards, pizza box, order screen, parcel slip. All drawn here; PIZZA 24 is an invented shop."""
import base, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I = "/usr/share/fonts/opentype/inter/"; D = base.ROOT+"/../indian-courtroom/assets/fonts/Hind-Bold.ttf"; f = lambda n, s: ImageFont.truetype(D if n == "d" else I+n+".otf", s); RED, NAVY, CREAM, YEL = "#c4202c", "#143a78", "#f7f0e2", "#f4b52a"
def pizza(d, cx, cy, r, seed=1):
    q = random.Random(seed); d.ellipse((cx-r, cy-r, cx+r, cy+r), fill="#c98a3c"); d.ellipse((cx-r*.9, cy-r*.9, cx+r*.9, cy+r*.9), fill="#f0b23a")
    for i in range(16): a, k = q.uniform(0, 6.28), q.uniform(.1, .75)*r; w = r*q.uniform(.10, .15); x, y = cx+k*math.cos(a), cy+k*math.sin(a); d.ellipse((x-w, y-w, x+w, y+w), fill=q.choice(["#b3261e", "#b3261e", "#3f7a35", "#f7e3a0", "#7a2a55"]))
def logo(d, x, y, s, a="white", b=YEL): t = f("Inter-Black", s); d.text((x, y), "PIZZA", font=t, fill=a, anchor="ls"); d.text((x+d.textlength("PIZZA ", font=t), y), "24", font=t, fill=b, anchor="ls")
def sign():
    im = Image.new("RGB", (1600, 360), RED); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1600, 26), fill=NAVY); d.rectangle((0, 334, 1600, 360), fill=NAVY); pizza(d, 210, 180, 118); logo(d, 390, 255, 215); im.save(base.IMG("sign"))
def menu():
    P = [("वेज", [("मार्गरीटा", 149), ("कॉर्न चीज़", 179), ("फ़ार्म फ़्रेश", 229), ("पनीर टिक्का", 259)]), ("स्पेशल", [("तंदूरी पनीर", 289), ("मशरूम", 249), ("डबल चीज़", 299), ("शाही पिज़्ज़ा", 329)]), ("साथ में", [("गार्लिक ब्रेड", 99), ("फ़्राइज़", 89), ("कोल्ड ड्रिंक", 60), ("चोको लावा", 109)])]
    for k, (h, L) in enumerate(P):
        im = Image.new("RGB", (900, 640), "#101a2c"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 900, 120), fill=RED if k != 1 else NAVY); d.text((40, 62), h, font=f("d", 84), fill="white", anchor="lm"); pizza(d, 735, 400, 130, k+3)
        for i, (n, p) in enumerate(L): y = 190+i*112; d.text((40, y), n, font=f("d", 62), fill=CREAM, anchor="lm"); d.text((545, y), f"₹{p}", font=f("d", 58), fill=YEL, anchor="rm")
        im.save(base.IMG(f"menu{k}"))
def box():
    im = Image.new("RGB", (900, 900), "#efe6d3"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 900, 150), fill=RED); d.rectangle((0, 750, 900, 900), fill=NAVY); pizza(d, 450, 405, 190, 9); logo(d, 215, 712, 110, NAVY, RED); im.save(base.IMG("box"))
    im = Image.new("RGB", (900, 120), RED); d = ImageDraw.Draw(im); logo(d, 280, 90, 84); im.save(base.IMG("boxside"))
def screen():
    im = Image.new("RGB", (960, 640), "#eef2f8"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 960, 96), fill=NAVY); logo(d, 32, 70, 58); d.text((925, 50), "12:10 AM", font=f("Inter-Bold", 44), fill="white", anchor="rm")
    d.text((40, 150), "इनकमिंग कॉल", font=f("d", 50), fill=RED, anchor="lm"); d.text((40, 222), "पुराना ग्राहक", font=f("d", 64), fill="#1b2433", anchor="lm"); d.rounded_rectangle((32, 280, 928, 600), 24, fill="white", outline="#c9d3e2", width=4)
    d.text((64, 330), "पिछला ऑर्डर का पता", font=f("d", 42), fill="#67748a", anchor="lm"); d.text((64, 412), "शांति अपार्टमेंट", font=f("d", 84), fill="#1b2433", anchor="lm"); d.text((64, 520), "फ़्लैट नंबर:  — —", font=f("d", 62), fill=RED, anchor="lm"); im.save(base.IMG("screen"))
def slip(): im = Image.new("RGB", (400, 560), "#f6f1df"); d = ImageDraw.Draw(im); [d.line((30, y, 370, y), fill="#b9c6d8", width=3) for y in range(90, 540, 60)]; im.save(base.IMG("slip"))
def dial():
    im = Image.new("RGB", (1400, 1400), "#f3eee2"); d = ImageDraw.Draw(im); c = 700
    for i in range(60): a = i*math.pi/30; r0 = 560 if i % 5 == 0 else 592; w = 16 if i % 5 == 0 else 6; d.line((c+r0*math.sin(a), c-r0*math.cos(a), c+622*math.sin(a), c-622*math.cos(a)), fill="#1a1a1c", width=w)
    for h in range(1, 13): a = h*math.pi/6; d.text((c+462*math.sin(a), c-462*math.cos(a)), str(h), font=f("Inter-Bold", 132), fill="#1a1a1c", anchor="mm")
    im.save(base.IMG("dial"))
def badge(): im = Image.new("RGB", (620, 300), "#f2efe8"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 620, 84), fill=RED); logo(d, 165, 66, 56); d.text((310, 190), "रोहन", font=f("d", 150), fill="#12203c", anchor="mm"); im.save(base.IMG("badge"))
def plate(): im = Image.new("RGB", (400, 200), "#c9a04e"); d = ImageDraw.Draw(im); d.rectangle((10, 10, 390, 190), outline="#3a2a10", width=5); d.text((200, 104), "302", font=f("Inter-Black", 120), fill="#2a1d0a", anchor="mm"); im.save(base.IMG("plate"))
def tag(): im = Image.new("RGB", (400, 140), "#f2efe8"); d = ImageDraw.Draw(im); d.text((200, 74), "रोहन", font=f("d", 92), fill="#12203c", anchor="mm"); im.save(base.IMG("tag"))
[g() for g in (badge, plate, tag, sign, menu, box, screen, slip, dial)]
