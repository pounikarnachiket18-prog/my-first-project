"""Bilingual boards as PNG (Blender text objects cannot shape Devanagari)."""
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, '..', 'assets', 'signs'); F = os.path.join(H, '..', 'assets', 'fonts')
def font(n, s): return ImageFont.truetype(f'{F}/Mukta-{n}.ttf', s, layout_engine=ImageFont.Layout.RAQM)
def board(name, lines, size, bg, fg, border=None):
    """lines: (text, height fraction, y centre fraction)"""
    os.makedirs(D, exist_ok=True); W, Hh = size; im = Image.new('RGBA', size, bg); d = ImageDraw.Draw(im)
    if border: d.rectangle([Hh * .04] * 2 + [W - Hh * .04, Hh * .96], outline=border, width=int(Hh * .025))
    for t, h, y in lines:
        s = int(Hh * h); f = font('ExtraBold', s)
        while d.textlength(t, font=f) > W * .90: s -= 2; f = font('ExtraBold', s)
        d.text((W / 2, Hh * y), t, font=f, fill=fg, anchor='mm')
    im.save(f'{D}/{name}.png')
Y, K, WH, RE, T = (245, 190, 10, 255), (15, 15, 15, 255), (250, 248, 240, 255), (176, 14, 20, 255), (0, 0, 0, 0)
board('station', [('कोंकण रेलवे', .52, .32), ('KONKAN RAILWAY', .30, .76)], (1500, 600), Y, K, K)
board('coach', [('कोंकण रेलवे  •  KONKAN RAILWAY', .80, .50)], (1800, 150), T, (250, 226, 120, 255))
board('banner', [('26 जनवरी 1998', .55, .32), ('कोंकण रेलवे', .40, .76)], (1500, 560), RE, WH, (250, 200, 40, 255))
board('nose', [('कोंकण रेलवे', .7, .5)], (700, 180), T, WH)
board('viaduct', [('पनवल नदी वायाडक्ट', .40, .30), ('ऊंचाई 64 मीटर', .40, .72)], (1300, 560), (12, 92, 60, 255), WH, WH)
for n, t in dict(roha='रोहा', ratnagiri='रत्नागिरी', madgaon='मडगांव', karwar='कारवार', thokur='ठोकुर').items(): board('m_' + n, [(t, .66, .5)], (620, 220), WH, K, RE)
for n, t in dict(mh='महाराष्ट्र', goa='गोवा', ka='कर्नाटक', sea='अरब सागर').items(): board('g_' + n, [(t, .8, .5)], (1000, 260), T, WH)
board('m_741', [('741 km', .74, .5)], (760, 260), RE, WH, WH)
