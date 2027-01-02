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
def tile():
    """Athangudi-style cement tile, one repeat"""
    S = 600; im = Image.new("RGB", (S, S), "#d9c9a3"); d = ImageDraw.Draw(im); G, R_, Y, K = "#2f5d50", "#9c3a2b", "#d99a3c", "#3a2a22"; c = S/2
    def petal(cx, cy, a, L, w, col): d.polygon([(cx+math.cos(a)*L*u+math.cos(a+1.571)*w*v, cy+math.sin(a)*L*u+math.sin(a+1.571)*w*v) for u, v in [(k/16, math.sin(math.pi*k/16)) for k in range(17)]+[(k/16, -math.sin(math.pi*k/16)) for k in range(16, -1, -1)]], fill=col)
    for x, y in ((0, 0), (S, 0), (0, S), (S, S)): d.ellipse((x-205, y-205, x+205, y+205), fill=G); d.ellipse((x-170, y-170, x+170, y+170), fill="#d9c9a3"); [petal(x, y, k*math.pi/4, 150, 30, R_) for k in range(8)]; d.ellipse((x-34, y-34, x+34, y+34), fill=Y)
    [petal(c, c, k*math.pi/4+math.pi/8*0, 190 if k % 2 == 0 else 140, 36, G if k % 2 == 0 else Y) for k in range(8)]; d.ellipse((c-42, c-42, c+42, c+42), fill=R_); d.ellipse((c-18, c-18, c+18, c+18), fill="#d9c9a3"); d.rectangle((0, 0, S-1, S-1), outline=K, width=4); im.save(base.IMG("tile"))
def sheet():
    """block-printed cotton"""
    S = 400; im = Image.new("RGB", (S, S), "#f0e6d2"); d = ImageDraw.Draw(im)
    for cx, cy, k in ((100, 100, 0), (300, 300, 0), (300, 100, 1), (100, 300, 1)):
        for i in range(8): a = i*math.pi/4; x, y = cx+34*math.cos(a), cy+34*math.sin(a); d.ellipse((x-15, y-15, x+15, y+15), fill="#a5322d" if k == 0 else "#27476e")
        d.ellipse((cx-15, cy-15, cx+15, cy+15), fill="#d99a3c")
    for i in range(0, 400, 40): d.ellipse((i+14, 194, i+26, 206), fill="#3c6b4f"); d.ellipse((194, i+14, 206, i+26), fill="#3c6b4f")
    im.save(base.IMG("sheet"))
def warli():
    im = Image.new("RGB", (600, 800), "#eeeae0"); d = ImageDraw.Draw(im); d.rectangle((34, 34, 566, 766), fill="#8a3b22"); W = "#f5ead8"
    def man(x, y, a, s=1.):
        def q(u, v): return (x+(u*math.cos(a)-v*math.sin(a))*s, y+(u*math.sin(a)+v*math.cos(a))*s)
        d.polygon([q(-13, -26), q(13, -26), q(0, 0)], fill=W); d.polygon([q(-11, 22), q(11, 22), q(0, 0)], fill=W); hx, hy = q(0, -37); d.ellipse((hx-7*s, hy-7*s, hx+7*s, hy+7*s), fill=W); [d.line([q(*m), q(*n), q(*o)], fill=W, width=3) for m, n, o in (((-9, 22), (-13, 34), (-8, 46)), ((9, 22), (13, 34), (8, 46)), ((-13, -26), (-24, -14), (-30, -22)), ((13, -26), (24, -14), (30, -22)))]
    for k in range(18): a = k*2*math.pi/18; man(300+175*math.cos(a), 420+175*math.sin(a), a+math.pi/2)
    for k in range(9): a = k*2*math.pi/9+.2; man(300+85*math.cos(a), 420+85*math.sin(a), a+math.pi/2, .8)
    d.ellipse((275, 395, 325, 445), outline=W, width=5); d.ellipse((430, 80, 510, 160), outline=W, width=5); [d.line((470+44*math.cos(k*.52), 120+44*math.sin(k*.52), 470+60*math.cos(k*.52), 120+60*math.sin(k*.52)), fill=W, width=4) for k in range(12)]; [d.polygon([(60+i*40, 740), (80+i*40, 690), (100+i*40, 740)], outline=W) for i in range(12)]; im.save(base.IMG("p1"))
    im = Image.new("RGB", (600, 800), "#eeeae0"); d = ImageDraw.Draw(im); d.rectangle((34, 34, 566, 766), fill="#1d3557"); col = ["#e0a33a", "#c84b3a", "#3f8f83", "#f3e3c3"]
    for r, n, k in ((215, 24, 0), (165, 18, 1), (118, 14, 2), (72, 10, 3)):
        for i in range(n): a = i*2*math.pi/n; x, y = 300+r*math.cos(a), 400+r*math.sin(a); w = r*math.pi/n*.92; d.ellipse((x-w, y-w, x+w, y+w), fill=col[k], outline="#1d3557", width=3); d.ellipse((x-w*.35, y-w*.35, x+w*.35, y+w*.35), fill="#1d3557")
    d.ellipse((265, 365, 335, 435), fill="#e0a33a"); im.save(base.IMG("p2"))
def rangoli():
    im = Image.new("RGBA", (900, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(im); col = ["#f2ede2", "#d8452f", "#f0a92c", "#2f8f78", "#c23a78"]
    for r, n, k in ((390, 24, 0), (320, 20, 4), (250, 16, 2), (175, 12, 3), (100, 8, 1)):
        for i in range(n): a = i*2*math.pi/n; x, y = 450+r*math.cos(a), 450+r*math.sin(a); w = r*math.pi/n*.8; d.ellipse((x-w, y-w, x+w, y+w), fill=col[k]); d.ellipse((x-w*.5, y-w*.5, x+w*.5, y+w*.5), fill=col[(k+2) % 5])
    d.ellipse((400, 400, 500, 500), fill="#f0a92c"); im.save(base.IMG("rangoli"))
def calendar():
    im = Image.new("RGB", (600, 860), "#f7f0df"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 600, 400), fill="#c9412e"); [d.ellipse((300-r, 200-r, 300+r, 200+r), outline="#f4c04a", width=10) for r in (60, 110, 160)]; [d.ellipse((300+135*math.cos(k*.524)-16, 200+135*math.sin(k*.524)-16, 300+135*math.cos(k*.524)+16, 200+135*math.sin(k*.524)+16), fill="#f4c04a") for k in range(12)]; d.text((300, 450), "जनवरी", font=f("d", 76), fill="#c9412e", anchor="mm")
    for i in range(31): d.text((60+(i+5) % 7*80, 540+(i+5)//7*54), str(i+1), font=f("Inter-Bold", 34), fill="#c9412e" if (i+5) % 7 == 0 else "#2a2a2a", anchor="mm")
    im.save(base.IMG("calendar"))
def door_art():
    for k in ("shubh", "labh", "ganpati"):
        im = Image.open(base.ROOT+f"/../indian-courtroom/assets/build/scr_{k}.png").convert("RGBA"); a = im.getchannel("A")
        if k != "ganpati": g = Image.new("RGBA", im.size, "#ffc83a"); g.putalpha(a); im = g
        im.save(base.IMG(k))
[g() for g in (prints, call, signs, tile, sheet, warli, rangoli, calendar, door_art)]
