"""captions.py frames_dir out_dir step W : burns the captions in the style and timing of the reference (* = yellow, / = italic thought)."""
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
C = """600.05 601.7|*Khana kha liya* beta?
610.05 611.18|Haan Mummy,
611.18 612.66|bas so rahi hoon...
612.66 613.25|*Arre!*
630.1 630.68|*Hello?*
630.68 631.32|*Hello?!*
631.32 632|*Riya?*
0 1.45|*Ek second* Mummy,
1.5 2.35|phone *bed ke neeche*
2.35 3.1|gir gaya.
3.7 5.2|Haan, *mil gaya.*
5.5 5.75|/Par
5.75 6.8|/phone...
6.85 7.72|/*khud* mere haath mein
7.72 8.9|/kaise aaya?
9.6 10.3|Riya?
10.35 11.2|Chup kyun ho gayi?
13.1 14.2|Beta...
14.2 14.65|ghar mein
14.65 15.38|*koi hai* kya?
15.4 16.25|Agar koi hai,
16.25 17.1|toh bas itna bol.
17.15 17.75|"Mummy,
17.75 19.15|*maine dawai le li."*
19.25 20.4|Haan Mummy.
20.55 20.95|Maine...
20.95 22.4|*dawai le li.*
400 401.45|*Beta,* tu ghabra mat!
401.75 403.25|Main *police* ko phone karti hoon.
410.55 411.2|*1...*
411.2 411.85|*1... 0...*
411.85 412.75|*1... 0... 0*
430.95 432.95|Police station, *bola...*
433 434|Haan, *boliye.*
440 441.7|Meri beti ghar pe *akeli* hai!
441.9 443.5|Andar koi *aadmi ghus aaya* hai!
450 450.8|Ghabraiye mat,
450.8 451.6|*hum aa rahe hain.*
451.6 452.3|*Ae Pandey!*
452.3 453.75|*Gaadi kaadh, lavkar!*
25.3 25.8|/Darwaza
25.8 26.9|/*paanch kadam* par hai.
27 27.9|/*Bhaagun?*
27.9 29.2|/Ya *baithi rahun?*
29.3 30.3|*Bhaagna mat!*
30.15 30.65|Bol,
30.65 31.3|*paani peene*
31.3 32.02|ja rahi hoon.
32.05 33.4|Mummy, main...
33.4 34|*paani pee kar*
34 34.9|aati hoon.
36.3 37.3|/*Ek.*
37.3 38.3|/*Do.*
38.4 39.3|/*Teen.*
39.3 40|/*Chaar.*
40.2 41.3|*Paanch!*
43 43.9|*Mummy!*
43.9 44.9|Maine use andar
44.9 45.9|*band kar diya!*
46 47.4|*Shabash* meri bachchi!
47.4 47.95|*Police* pahunch
47.95 48.8|rahi hai.
50.9 51.9|Riya...
52 52.75|*guard* ne
52.75 53.35|*do logon* ko
53.35 54.7|andar jaate dekha tha.
56.5 57.1|Riya?
57.9 58.9|Mummy...
59.2 60.3|*doosri dawai* bhi...
60.3 61.7|*yahin rakhi hai.*
62 63.8|/Ek *darwaze ke peeche,*
64 65.2|/ek *mere peeche.*
65.5 66.4|/Ab main...
66.25 67.3|/*jaaun kahan?*
67.42 68.55|*Part 2* dekhna hai?
68.6 70.2|Toh *follow* kar lo.
300.1 300.7|*Riya!*
300.7 301.35|*Riya!*
301.35 302.5|Kuch toh *bol beta!*"""
L = [(float(a.split()[0]), float(a.split()[1]), b) for a, b in (q.split("|") for q in C.split("\n"))]
P = "/usr/share/fonts/opentype/inter/"; fn = {}
def font(it, s): return fn.setdefault((it, s), ImageFont.truetype(P+("Inter-ExtraBoldItalic.otf" if it else "Inter-ExtraBold.otf"), s))
def burn(im, T):
    for a, b, x in L:
        if a <= T < b:
            W, H = im.size; it = x[0] == "/"; x = x.lstrip("/"); k = min(1, (T-a)/.10); S = 3; f = font(it, round(W*.054*S)); seg = x.split("*"); w = sum(f.getlength(q) for q in seg); ov = Image.new("RGBA", (W*S, round(H*.07)*S), 0); d = ImageDraw.Draw(ov); px = (W*S-w)/2; st = round(W*.0065*S)
            for n in (0, 1):
                qx = px
                for i, q in enumerate(seg): d.text((qx, ov.height/2), q, font=f, anchor="lm", fill=((255, 214, 51) if i % 2 else (255, 255, 255)) if n else (0, 0, 0), stroke_width=0 if n else st, stroke_fill=(0, 0, 0)); qx += f.getlength(q)
            ov = ov.resize((W, ov.height//S), Image.LANCZOS); ov.putalpha(ov.getchannel("A").point(lambda v: int(v*(.5+.5*k)))); im.paste(ov, (0, round(H*.73-ov.height/2)), ov)
    return im
from edl import SEG, SPLIT
def split(a, b, t):
    """mummy above, riya below; the halves slam in from either side"""
    W, H = a.size; h = H//2; u = 1-(1-min(1, (t+.04)/.20))**3; im = Image.new("RGB", (W, H)); y = round(H*.16); x = round(W*(1-u)); im.paste(a.crop((0, y, W, y+h)), (-x, 0)); y = round(H*.135); im.paste(b.crop((0, y, W, y+h)), (x, h)); g = max(2, round(H*.0035)); ImageDraw.Draw(im).rectangle((0, h-g, W, h+g), fill=(255, 214, 51)); return im
if __name__ == "__main__":
    src, dst, step, W = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(dst, exist_ok=True)
    H = round(W*16/9/2)*2; P_ = {int(os.path.basename(p)[:5]): p for p in glob.glob(src+"/*.jpg")}; rd = lambda k: Image.open(P_[k]).convert("RGB").resize((W, H), Image.LANCZOS)
    order = [k for a, b in SEG for k in sorted(P_) if a <= k < b]
    for i, k in enumerate(order): (split(rd(k), rd(k+2400), (k-2400)/24) if SPLIT[0] <= k < SPLIT[1] else burn(rd(k), k/24)).save(f"{dst}/{i:05d}.jpg", quality=95)
