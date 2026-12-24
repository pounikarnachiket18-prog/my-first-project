"""review/<who>_sheet.jpg from tmp/sheets tiles"""
import sys, os; from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); T = R+"/tmp/sheets/"
INFO = dict(ISHAAN=("ISHAAN", ["Ivory linen shirt, dark indigo trousers", "Brown shoes, leather-strap watch", "Wavy dark side-swept hair, short stubble"], ["#efe6d6", "#232c4d", "#5a3a26", "#1a1412", "#a9714d"]), MEHER=("MEHER", ["Crimson anarkali, gold butis and border", "Crimson dupatta on the left shoulder", "Long open wavy hair, red bindi, gold jhumkas", "Garnet pendant, red and gold bangles"], ["#9a1029", "#ad1a33", "#e0b45a", "#140d0c", "#c58a62"]))
for w in sys.argv[1:]:
    n, L, P = INFO[w]; W, H = 2400, 1980; S = Image.new("RGB", (W, H), "#efe8dc"); d = ImageDraw.Draw(S); F = lambda s, b=0: ImageFont.truetype(R+"/assets/Hind"+("-SB" if b else "")+".ttf", s)
    def put(t, x, y, w_, h_):
        im = Image.open(f"{T}{w}_{t}.png").convert("RGB"); k = max(w_/im.width, h_/im.height); im = im.resize((round(im.width*k), round(im.height*k)), 3); a, b = (im.width-w_)//2, (im.height-h_)//2; S.paste(im.crop((a, b, a+w_, b+h_)), (x, y))
    d.text((60, 40), n, font=F(86, 1), fill="#3a1a1c"); [d.text((560, 48+i*32), q, font=F(28), fill="#5a4a44") for i, q in enumerate(L[:2])]; [d.text((1180, 48+i*32), q, font=F(28), fill="#5a4a44") for i, q in enumerate(L[2:])]; [d.ellipse((1900+i*88, 52, 1970+i*88, 122), fill=c) for i, c in enumerate(P)]
    for i, (t, l) in enumerate((("front", "Front"), ("tq", "Three-quarter"), ("side", "Profile"), ("back", "Back"))): put(t, 60+i*385, 170, 370, 880); d.text((72+i*385, 1004), l, font=F(26, 1), fill="#fff")
    put("hero", 1610, 170, 730, 880)
    for i, (t, l) in enumerate((("e_longing", "Longing"), ("e_wonder", "Wonder"), ("e_soft", "Soft"), ("e_tender", "Tender"), ("e_smile", "Smile"), ("e_joy", "Joy"))): put(t, 60+i*258, 1070, 246, 420); d.text((72+i*258, 1446), l, font=F(26, 1), fill="#fff")
    put("eyes", 1610, 1070, 730, 420); put("cloth", 60, 1510, 760, 420); put("wind", 840, 1510, 760, 420); put("hero", 1610, 1510, 730, 420)
    os.makedirs(R+"/review", exist_ok=True); S.save(f"{R}/review/{w.lower()}_sheet.jpg", quality=92)
