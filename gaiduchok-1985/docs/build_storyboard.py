"""Contact sheet of all shots: real renders where a set exists, dark cards where it does not."""
import json, os, textwrap
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); R = D + '/../renders/'; S = json.load(open(D + '/shots.json'))
P = {'2A': R + 'lookdev/01_street_1985.png', '2C': R + 'lookdev/02_museum.png', **{k: f'{R}lookdev/angle_{k}.png' for k in ('1A', '1B', '1C', '5B', '5C')}}
F = lambda s, b=0: ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if b else ""}.ttf', s)
W, H, G, T, N = 300, 533, 24, 74, 6; rows = -(-len(S) // N); im = Image.new('RGB', (N * (W + G) + G, rows * (H + T + G) + G), (238, 234, 225)); d = ImageDraw.Draw(im)
for i, s in enumerate(S):
    x, y = G + i % N * (W + G), G + i // N * (H + T + G)
    if s['id'] in P: im.paste(Image.open(P[s['id']]).convert('RGB').resize((W, H), 3), (x, y))
    elif s['id'] == 'END':
        d.rectangle((x, y, x + W, y + H), fill=(192, 1, 15)); l = Image.open(D + '/../branding/justknowit-white.png').convert('RGBA'); l = l.resize((220, int(220 * l.height / l.width)), 3); im.paste(l, (x + 40, y + H // 2 - l.height // 2), l)
    else:
        d.rectangle((x, y, x + W, y + H), fill=(32, 37, 39)); d.multiline_text((x + 18, y + 24), '\n'.join(textwrap.wrap(s['action'], 27)), font=F(17), fill=(214, 207, 190), spacing=7); d.multiline_text((x + 18, y + H - 78), '\n'.join(textwrap.wrap(f"{s['lens']} mm, {s['move'].lower()}", 30)), font=F(15), fill=(150, 160, 158), spacing=5)
    d.text((x, y + H + 9), f"{s['id']}  {s['t0']:g}-{s['t1']:g} s", font=F(20, 1), fill=(30, 30, 28)); d.text((x, y + H + 37), s['title'][:29], font=F(16), fill=(70, 68, 62))
im.save(D + '/storyboard.png', optimize=True); print(im.size)
