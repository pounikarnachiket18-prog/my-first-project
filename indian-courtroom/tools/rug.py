"""Woven-border mask for the living-room carpet (2.2 x 3.4 m): scr_rug_plain.png without branding (stories cut), scr_rug.png with the logo (first version)."""
import os, math
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); W, H = 1100, 1700; m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
for a, w in ((34, 12), (112, 7)): d.rectangle((a, a, W-a, H-a), outline=255, width=w)
def dia(x, y, r=17): d.polygon([(x, y-r), (x+r, y), (x, y+r), (x-r, y)], outline=255, width=5); d.ellipse((x-4, y-4, x+4, y+4), fill=255)
for i in range(25): x = 79+(W-158)*i/24; dia(x, 79); dia(x, H-79)
for i in range(1, 40): y = 79+(H-158)*i/40; dia(79, y); dia(W-79, y)
def save(n): o = Image.new("RGBA", (W, H), (236, 222, 190, 0)); o.putalpha(m); o.save(R+"/assets/build/"+n)
save("scr_rug_plain.png")
L = Image.open(R+"/brand/justknowit-white.png").convert("RGBA").getchannel("A"); L = L.crop(L.getbbox()); w = 800; L = L.resize((w, int(L.height*w/L.width)), Image.LANCZOS); m.paste(L, ((W-w)//2, 850-L.height//2+80), L)
save("scr_rug.png")
