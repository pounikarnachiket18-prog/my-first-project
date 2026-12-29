"""Paints the electricity bill, the notes and the blood-pressure screen: bill_art.py OUTDIR (needs Pillow with raqm)"""
import sys, os; from PIL import Image, ImageDraw, ImageFont
O = sys.argv[1]; F = os.path.dirname(os.path.abspath(__file__)) + '/../../big-dam/assets/fonts/Mukta-ExtraBold.ttf'; os.makedirs(O, exist_ok=True)
f = lambda s: ImageFont.truetype(F, s, layout_engine=ImageFont.Layout.RAQM)
im = Image.new('RGB', (900, 2700), (246, 243, 232)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 900, 210), fill=(192, 1, 15)); d.text((450, 105), 'बिजली का बिल', font=f(120), fill='white', anchor='mm'); y = 240
d.line((50, y, 850, y), fill=(60, 60, 60), width=5); y += 40; d.rectangle((40, y, 860, y + 330), outline=(192, 1, 15), width=12); d.text((450, y + 85), 'कुल राशि', font=f(100), fill=(30, 30, 30), anchor='mm'); d.text((450, y + 220), '₹ 9,840', font=f(190), fill=(192, 1, 15), anchor='mm'); y += 400
for i in range(3): d.rectangle((60, y, 60 + (420, 330, 380)[i], y + 20), fill=(120, 120, 125)); d.rectangle((620, y, 840, y + 20), fill=(150, 150, 155)); y += 48
d.line((50, y, 850, y), fill=(60, 60, 60), width=5); y += 40; hs = (60, 72, 66, 90, 130, 175, 235, 310); [d.rectangle((90 + i * 92, y + 330 - h, 150 + i * 92, y + 330), fill=(200, 25, 25) if i > 4 else (70, 110, 160)) for i, h in enumerate(hs)]; d.line((60, y + 332, 840, y + 332), fill=(60, 60, 60), width=5); y += 390
for i in range(13): d.rectangle((60, y, 60 + (360, 300, 420, 280)[i % 4], y + 22), fill=(110, 110, 115)); d.rectangle((700, y, 840, y + 22), fill=(110, 110, 115)); y += 62
for i in range(12): d.rectangle((60, y, 60 + (560, 480, 620, 400)[i % 4], y + 20), fill=(150, 150, 155)); y += 50
im.save(O + '/bill.png')
im = Image.new('RGB', (900, 400), (150, 142, 120)); d = ImageDraw.Draw(im); d.rectangle((18, 18, 882, 382), outline=(105, 98, 80), width=8); [d.ellipse((330 - r, 200 - r, 330 + r, 200 + r), outline=(118, 110, 92), width=4) for r in range(30, 170, 20)]; d.text((690, 200), '₹500', font=f(150), fill=(70, 66, 54), anchor='mm'); im.save(O + '/note.png')
im = Image.new('RGB', (600, 480), (10, 4, 4)); d = ImageDraw.Draw(im); d.text((300, 130), '190', font=f(270), fill=(255, 40, 20), anchor='mm'); d.text((300, 350), '120', font=f(220), fill=(255, 40, 20), anchor='mm'); im.save(O + '/bp.png')
# wall calendar, a printed om for the puja shelf, block-print cloth
import math
im = Image.new('RGB', (600, 900), (247, 244, 236)); d = ImageDraw.Draw(im)
for y in range(400): t = y / 400; d.line((0, y, 600, y), fill=(int(255 - 20 * t), int(120 + 100 * t), int(60 + 60 * t)))
d.ellipse((230, 130, 370, 270), fill=(255, 236, 170)); d.polygon([(0, 400), (0, 300), (150, 190), (290, 330), (420, 210), (600, 340), (600, 400)], fill=(60, 80, 110)); d.rectangle((0, 400, 600, 480), fill=(192, 1, 15)); d.text((300, 438), 'जनवरी', font=f(70), fill='white', anchor='mm')
for i in range(31): c, r = (i + 4) % 7, (i + 4) // 7; d.text((55 + c * 82, 535 + r * 78), '०१२३४५६७८९'[(i + 1) // 10] * (i > 8) + '०१२३४५६७८९'[(i + 1) % 10], font=f(46), fill=(192, 1, 15) if c == 0 else (50, 50, 55), anchor='mm')
im.save(O + '/calendar.png')
im = Image.new('RGB', (400, 480), (120, 10, 14)); d = ImageDraw.Draw(im); d.rectangle((14, 14, 386, 466), outline=(230, 170, 50), width=10); [d.polygon([(200 + 60 * math.cos(a - .12), 240 + 60 * math.sin(a - .12)), (200 + 175 * math.cos(a), 240 + 175 * math.sin(a)), (200 + 60 * math.cos(a + .12), 240 + 60 * math.sin(a + .12))], fill=(200, 110, 20)) for a in [k * math.tau / 18 for k in range(18)]]; d.ellipse((80, 120, 320, 360), fill=(245, 180, 50)); d.text((200, 245), 'ॐ', font=f(200), fill=(150, 10, 14), anchor='mm'); im.save(O + '/om.png')
im = Image.new('RGB', (900, 900), (238, 226, 200)); d = ImageDraw.Draw(im); [d.rectangle((k, k, 899 - k, 899 - k), outline=c, width=w) for k, c, w in ((10, (180, 30, 30), 26), (52, (20, 70, 90), 10), (80, (210, 130, 20), 16))]
for i in range(6):
    for j in range(6):
        x, y = 175 + i * 110, 175 + j * 110; [d.ellipse((x + 26 * math.cos(a) - 13, y + 26 * math.sin(a) - 13, x + 26 * math.cos(a) + 13, y + 26 * math.sin(a) + 13), fill=(180, 30, 30) if (i + j) % 2 else (20, 70, 90)) for a in [k * math.tau / 6 for k in range(6)]]; d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(210, 130, 20))
im.save(O + '/cloth.png')
# lungi: blue Madras checks with a border
im = Image.new('RGB', (2400, 1200), (22, 52, 120)); ov = np = __import__('numpy'); a = np.array(im).astype(float)
def band(ax, period, off, w, col, al):
    n = a.shape[ax]; k = ((np.arange(n) - off) % period) < w; ix = (slice(None), k) if ax else (k,); a[ix] = a[ix] * (1 - al) + np.array(col) * al
for ax in (0, 1): band(ax, 150, 0, 62, (14, 26, 62), .55); band(ax, 150, 28, 7, (240, 236, 220), .75); band(ax, 150, 92, 5, (226, 170, 60), .8); band(ax, 150, 118, 14, (120, 24, 36), .6)
a[1060:1110] = (236, 226, 200); a[1072:1098] = (150, 24, 34); a[1125:1140] = (226, 170, 60); a *= 1 + np.random.RandomState(1).normal(0, .03, a.shape[:2])[..., None]; Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(O + '/lungi.png')
