"""Storyboard: finished frames with the Hindi line of each moment, plus overview sheets. usage: board.py <frames root> <out dir> <bold ttf>"""
import sys, os, glob, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = [('alone', 'Ben के पास... सिर्फ़ कुछ सेकंड थे।'), ('cargo', 'ये trains दुश्मन के सैनिक और हथियार...'), ('glassview', '...जापान के बाक़ी हिस्सों तक पहुँचाती थीं।'), ('how', 'इन्हें रोकना होगा! पर submarine से train... कैसे?'), ('nutdown', 'तभी Ben ने मेज़ पर रखा... एक अख़रोट।'), ('walnuts', 'बचपन में मैं इन्हें पटरी के नीचे रखता था... train ख़ुद तोड़ देती थी!'),
 ('idea', 'तो bomb भी... train ख़ुद फोड़ेगी!'), ('warned', 'पकड़े गए... तो मैं बचाने नहीं आ पाऊँगा।'), ('rowin', 'आधी रात। आठ sailors नावों में उतरे।'), ('clang', 'वो खोद ही रहे थे... कि तभी...'), ('hide', 'Train आ रही है! छुप जाओ!'), ('pastus', ''),
 ('driver', 'Driver ने बाहर झाँका... ठीक Ben के ऊपर।'), ('dig', 'Train निकल गई। पर bomb का आख़िरी तार... अभी बाक़ी था।'), ('wire', 'Ben! भागो!  —  बस... एक तार!'), ('dash', 'तार जुड़ा...'), ('second', '...और दूसरी train आ गई।'), ('row_', 'चप्पू चलाओ! तेज़! और तेज़!'),
 ('wheel', ''), ('bang', ''), ('sky_', ''), ('glow', ''), ('seven', 'पाँच... छह... सात...'), ('eight', 'आठ, कप्तान!'), ('patch_', 'और submarine के झंडे पर... एक train भी बन गई।')]
root, out, ttf = sys.argv[1:4]; os.makedirs(out, exist_ok=True); F = lambda s: ImageFont.truetype(ttf, s, layout_engine=ImageFont.Layout.RAQM); T = []
def wrap(d, s, f, w):
    L = ['']
    for q in s.split():
        n = (L[-1]+' '+q).strip()
        if d.textlength(n, font=f) > w and L[-1]: L.append(q)
        else: L[-1] = n
    return L
for i, (k, s) in enumerate(B, 1):
    im = Image.open(glob.glob(f'{root}/f_{k}/p/*.png')[0]).convert('RGB'); d = ImageDraw.Draw(im); f = F(74); L = wrap(d, s, f, 930); h = 96; y = (330 if k in ('second', 'bang') else 1520)-h*len(L)//2
    sh = Image.new('L', im.size, 0); e = ImageDraw.Draw(sh); [e.text((540, y+j*h), l, font=f, fill=255, anchor='ma', stroke_width=12, stroke_fill=255) for j, l in enumerate(L)]; im.paste('#000000', (0, 0), sh.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v*.75))); d = ImageDraw.Draw(im)
    [d.text((540, y+j*h), l, font=f, fill='#ffffff', anchor='ma', stroke_width=6, stroke_fill='#101014') for j, l in enumerate(L)]; im.save(f'{out}/{i:02d}.jpg', quality=93); T.append(im)
W, H, G = 450, 800, 24
for p, a in enumerate(range(0, len(T), 6), 1):
    S = Image.new('RGB', (3*W+4*G, 2*H+3*G), '#0d1118')
    for j, im in enumerate(T[a:a+6]):
        q = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(q); d.ellipse((14, 14, 74, 74), fill='#b3101c'); d.text((44, 44), str(a+j+1), font=F(36), fill='#fff', anchor='mm'); S.paste(q, (G+(j % 3)*(W+G), G+(j//3)*(H+G)))
    S.save(f'{out}/story_page_{p}.jpg', quality=93)
