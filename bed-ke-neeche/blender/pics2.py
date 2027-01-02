"""art for the landline and the police station -> assets/build/img_*.png"""
import base, math, random
from PIL import Image, ImageDraw
from pics import f
def new(w, h, c): im = Image.new("RGB", (w, h), c); return im, ImageDraw.Draw(im)
for k in "0123456789*#": im, d = new(120, 90, "#f1ece0"); d.text((60, 46 if k != "*" else 60), k, font=f("Inter-Black", 74), fill="#1d2330", anchor="mm"); im.save(base.IMG("key"+{"*": "s", "#": "h"}.get(k, k)))
for k, s in enumerate(("", "1", "1 0", "1 0 0")): im, d = new(510, 190, "#9fb58c"); d.text((484, 102), s, font=f("Inter-Black", 140), fill="#172012", anchor="rm"); im.save(base.IMG(f"lcd{k}"))
im, d = new(1800, 480, "#16356f"); d.rectangle((16, 16, 1784, 464), outline="#f4f4ee", width=10); d.text((900, 190), "पुलिस स्टेशन", font=f("d", 230), fill="#ffffff", anchor="mm"); d.text((900, 385), "POLICE STATION   ·   DIAL 100", font=f("Inter-Black", 84), fill="#ffd23a", anchor="mm"); im.save(base.IMG("thana"))
im, d = new(1000, 700, "#f0b81e"); [d.polygon([(x, 700), (x+90, 700), (x+230, 560), (x+140, 560)], fill="#b8231c") for x in range(-200, 1000, 180)]; d.rectangle((0, 548, 1000, 562), fill="#222"); d.text((500, 170), "पुलिस", font=f("d", 250), fill="#14306b", anchor="mm"); d.text((500, 420), "POLICE", font=f("Inter-Black", 190), fill="#b8231c", anchor="mm"); im.save(base.IMG("barri"))
im, d = new(900, 300, "#f4f4f0"); d.text((450, 160), "पुलिस", font=f("d", 250), fill="#14306b", anchor="mm"); im.save(base.IMG("jeep"))
im, d = new(1000, 130, "#14306b"); d.rectangle((0, 0, 1000, 62), fill="#b8231c"); im.save(base.IMG("stripe"))
q = random.Random(5); im, d = new(900, 1000, "#e9e4cf")
for i in range(7): x = 60+i*125; d.line([(x+q.randint(-30, 30), y) for y in range(0, 1001, 100)], fill="#c9a24a" if i % 3 else "#b5502f", width=14 if i % 3 == 0 else 7)
for i in range(8): y = 60+i*125; d.line([(x, y+q.randint(-28, 28)) for x in range(0, 901, 90)], fill="#b9b39a" if i % 2 else "#c9a24a", width=7)
d.line([(0, 700), (200, 640), (420, 720), (660, 600), (900, 650)], fill="#5f93b5", width=46); [d.ellipse((x-13, y-13, x+13, y+13), fill="#b8231c") for x, y in ((240, 300), (520, 430), (700, 250), (380, 820), (640, 800))]; d.rectangle((0, 0, 899, 999), outline="#4a3a22", width=16); d.rectangle((190, 20, 710, 105), fill="#f6f1de"); d.text((450, 64), "थाना क्षेत्र नक्शा", font=f("d", 70), fill="#222", anchor="mm"); im.save(base.IMG("map"))
im, d = new(1100, 760, "#123a2c"); d.rectangle((0, 0, 1099, 759), outline="#8a5a30", width=26); d.text((550, 80), "ड्यूटी चार्ट", font=f("d", 84), fill="#f3f0e2", anchor="mm"); [d.line((40, y, 1060, y), fill="#d9dccf", width=4) for y in range(140, 720, 82)]; [d.line((x, 140, x, 714), fill="#d9dccf", width=4) for x in (40, 420, 740, 1060)]
for r, row in enumerate((("गश्त", "रात", "4"), ("गेट", "रात", "2"), ("वायरलेस", "रात", "1"), ("जीप", "रात", "3"), ("लॉकअप", "रात", "2"), ("कंट्रोल", "दिन", "3"), ("रिज़र्व", "दिन", "6"))): [d.text((x, 182+r*82), s, font=f("d" if not s.isdigit() else "Inter-Bold", 54), fill="#f3f0e2", anchor="mm") for x, s in zip((230, 580, 900), row)]
im.save(base.IMG("duty"))
im, d = new(600, 800, "#efe6cc"); d.rectangle((0, 0, 600, 150), fill="#b8231c"); d.text((300, 80), "तलाश है", font=f("d", 110), fill="#fff", anchor="mm"); d.ellipse((205, 220, 395, 450), fill="#3c3a36"); d.pieslice((110, 430, 490, 860), 180, 360, fill="#3c3a36"); d.rectangle((0, 645, 600, 800), fill="#efe6cc"); [d.line((70, y, 530, y), fill="#777", width=8) for y in (680, 715, 750)]; im.save(base.IMG("wanted"))
im, d = new(1000, 200, "#15151a"); d.text((500, 108), "थाना प्रभारी", font=f("d", 130), fill="#f0c85a", anchor="mm"); im.save(base.IMG("plate"))
im, d = new(900, 420, "#b8231c"); d.text((450, 110), "पुलिस सहायता", font=f("d", 120), fill="#fff", anchor="mm"); d.text((450, 290), "100", font=f("Inter-Black", 240), fill="#ffd23a", anchor="mm"); im.save(base.IMG("p100"))
