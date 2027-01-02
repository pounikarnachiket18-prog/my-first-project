import base, art, random
from art import *
def prints():
    for n, sky, sun, hill in (("p1", "#d98a5c", "#fbe3b4", "#5a2f3a"), ("p2", "#26406b", "#e8edf5", "#101a30")):
        im = Image.new("RGB", (600, 800), "#eeeae0"); d = ImageDraw.Draw(im); d.rectangle((40, 40, 560, 760), fill=sky); d.ellipse((230, 190, 400, 360), fill=sun); q = random.Random(5); pts = [(40, 760), (40, 560)]+[(40+i*40, 560+q.randint(-70, 50)) for i in range(1, 13)]+[(560, 560), (560, 760)]; d.polygon(pts, fill=hill); im.save(base.IMG(n))
def call():
    im = Image.new("RGB", (540, 1140), "#12324a"); d = ImageDraw.Draw(im); d.text((270, 170), "मम्मी", font=f("d", 120), fill="white", anchor="mm"); d.text((270, 270), "00:12", font=f("Inter-Medium", 50), fill="#a9c4d6", anchor="mm"); d.ellipse((150, 370, 390, 610), fill="#e2b24a"); d.text((270, 492), "म", font=f("d", 150), fill="white", anchor="mm"); d.ellipse((200, 880, 340, 1020), fill="#d9303a"); im.save(base.IMG("call"))
def signs():
    im = Image.new("RGB", (1400, 300), "#1c2b45"); d = ImageDraw.Draw(im); d.text((700, 160), "शांति हाइट्स", font=f("d", 190), fill="#f1d9a0", anchor="mm"); im.save(base.IMG("bldg"))
    im = Image.new("RGB", (620, 200), "#f2efe8"); d = ImageDraw.Draw(im); d.text((310, 104), "SECURITY", font=f("Inter-Black", 104), fill="#14233f", anchor="mm"); im.save(base.IMG("sec"))
    im = Image.new("RGB", (700, 500), "#f3ecd8"); d = ImageDraw.Draw(im); [d.line((20, y, 680, y), fill="#b6c4d4", width=3) for y in range(110, 490, 50)]; [d.line((x, 60, x, 490), fill="#d99", width=3) for x in (150, 420)]; d.text((350, 36), "विज़िटर रजिस्टर", font=f("d", 46), fill="#233", anchor="mm"); im.save(base.IMG("reg"))
[g() for g in (prints, call, signs)]
