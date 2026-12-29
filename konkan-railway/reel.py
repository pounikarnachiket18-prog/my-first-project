"""Instagram reel, 50 s: speed50.py with a train opening, no wind turbines, hook text, Hinglish subtitles and the follow line.
reel.py plan | reel.py frames framesdir out.mp4 i/n (or a:b) | reel.py still framesdir outdir 0,3,15 | reel.py cover trainframe.png out.jpg"""
import sys, os, subprocess, numpy as np, speed50 as S
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S.N['V'] = 77; S.ORDER = list('VCDBEFGHIJPKLQWRUMNO'); S.LINES = [(0, 'VCDB', (2.75, 1., 1.45, 2.27))] + S.LINES[1:]; S.TRIM = dict(S.TRIM, C=.62, D=.74)
FP = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; YEL, WHT = (255, 214, 10), (255, 255, 255)      # same lettering as the living-root-bridge reel
# subtitles follow the recording: (start in the recording, words); *...* is yellow
SUB = [(0, 'Saamne pahad,'), (2.38, 'neeche gehri khai,'), (3.77, 'beech mein nadi,'), (4.87, 'aur chaaron taraf ghana jungle...'), (7.01, 'aur aapko yahan se'), (8.05, 'train nikalni hai.'), (9.58, 'Namumkin lagta hai na?'),
 (11.59, 'Lekin Bharat ke engineers ne'), (13.2, 'yahin railway line bichha di.'), (14.82, 'Naam hai... *Konkan Railway!*'), (16.66, 'Maharashtra se shuru,'), (17.92, 'Goa ke raaste,'), (18.9, 'seedha Karnataka tak.'), (20.6, 'Poore *741 kilometre!*'),
 (23.13, 'Par pahad ne raasta nahi diya.'), (25.28, 'Toh engineers ne'), (26.12, 'pahad ko hi kaat daala,'), (27.67, 'aur andar surangein khod di.'), (29.55, 'Ek-do nahi...'), (30.58, 'poori *91 surangein!*'), (32.47, 'Kul lambai, kareeb 84 kilometre.'),
 (34.96, 'Aur jahan zameen khatam,'), (36.28, 'wahan pul shuru.'), (37.49, 'Aise *hazaaron pul!*'), (39.2, 'Yeh hai Panval Viaduct.'), (40.99, '*64 metre* ooncha...'), (42.4, 'yaani kareeb 20 manzila'), (43.9, 'imaarat jitna!'),
 (45.09, 'Par khatra sirf'), (45.95, 'oonchai ka nahi tha.'), (47.3, 'Kabhi saamne tendua...'), (48.71, 'toh kabhi jungli jaanwaron ka'), (50.21, 'poora jhund.'), (51.19, 'Baarish aayi,'), (52.07, 'toh nadiyan sab kuchh'), (53.05, 'bahaane lagi.'),
 (54.03, 'Mitti itni naram,'), (55.44, 'ki khudi hui surang hi'), (56.6, 'baith jaati.'), (57.44, 'Aur kabhi aadha pahad'), (58.8, 'patri par aa girta.'), (60.2, 'Lekin kaam nahi ruka.'), (61.64, 'Phir aaya *26 January 1998...*'), (64.44, 'aur isi raaste par daudi'), (66.08, 'pehli train!'),
 (67.07, 'Agli baar is train mein baitho,'), (68.6, 'toh khidki se bahar'), (69.55, 'zaroor dekhna...'), (70.67, 'Yeh hai Bharat ki engineering!')]
V_, SEG = S.voice()
def new(t):
    for a, b, o, _ in SEG:
        if t < b: return o + max(t - a, 0) / V_
    return S.T
T0 = [max(new(t) - .04, 0) for t, _ in SUB]; END = [min(b, new(S_ + 9) if 0 else b) for S_, b in zip([t for t, _ in SUB], T0[1:] + [S.T - .15])]; assert min(b - a for a, b in zip(T0, END)) > .3, sorted((b - a, s) for a, b, (_, s) in zip(T0, END, SUB))[:4]; assert all(len(s.split()) <= 6 for _, s in SUB)
_c = {}
def line(txt, size, width=900, h=240, sw=7, base=WHT):
    """one line of outlined type with a soft shadow, centred on a 1080-wide strip"""
    if (txt, size, base) in _c: return _c[txt, size, base]
    runs = []; y = False
    for part in txt.split('*'):
        if part: runs.append((part, YEL if y else base))
        y = not y
    full = ''.join(r for r, _ in runs)
    while True:
        f = ImageFont.truetype(FP, size); L = f.getlength(full)
        if L <= width: break
        size -= 2
    im = Image.new('RGBA', (1080, h)); sh = Image.new('RGBA', im.size); d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh); x = 540 - L / 2; ds.text((x + 3, h / 2 + 6), full, font=f, fill=(0, 0, 0, 170), stroke_width=sw + 5, stroke_fill=(0, 0, 0, 170), anchor='lm')
    xs = [x + f.getlength(''.join(r for r, _ in runs[:i])) for i in range(len(runs))]; [d.text((q, h / 2), r, font=f, fill=(10, 10, 12), stroke_width=sw, stroke_fill=(10, 10, 12), anchor='lm') for q, (r, _) in zip(xs, runs)]; [d.text((q, h / 2), r, font=f, fill=c, anchor='lm') for q, (r, c) in zip(xs, runs)]
    _c[txt, size, base] = _c[txt, 0, base] = np.asarray(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), im)).astype(np.float32); return _c[txt, 0, base]
def put(I, c, y, k=1., s=1.):       # I is BGR
    h, w = c.shape[:2]
    if s < 1: a = np.asarray(Image.fromarray(c.astype(np.uint8)).resize((int(w * s), int(h * s)), Image.BICUBIC)).astype(np.float32); c = np.zeros_like(c); y0, x0 = (h - a.shape[0]) // 2, (w - a.shape[1]) // 2; c[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
    a = c[..., 3:] / 255 * k; I[y:y + h] = (I[y:y + h] * (1 - a) + c[..., 2::-1] * a + .5).astype(np.uint8)
def wrap(txt, size=92, width=820):      # a line that would have to shrink a lot goes on two lines instead; yellow phrases are never split
    f = ImageFont.truetype(FP, size); W = lambda q: f.getlength(q.replace('*', '')); w = txt.split()
    if W(txt) <= width * 1.15: return [txt]
    return min(([' '.join(w[:i]), ' '.join(w[i:])] for i in range(1, len(w)) if ' '.join(w[:i]).count('*') % 2 == 0), key=lambda p: max(map(W, p)))
HOOK, HOOK_T = [('741 KM.', 250), ('91 TUNNEL.', 420), ('2,000 PUL!', 590)], 3.4
def hook(I, k=1.): [put(I, line('*' + t + '*', 168, 940, 240, 10), y, k) for t, y in HOOK]
def over(I, t):
    if t < HOOK_T: hook(I, min(1., (HOOK_T - t) / .2))
    k = next((k for k in range(len(SUB)) if T0[k] <= t < END[k]), None)
    if k is not None: u = 1. if k == 0 else min((t - T0[k]) / .12, 1.); R = wrap(SUB[k][1]); [put(I, line(r, 92, 820), (1350 if MAP[0] <= t < MAP[1] else 1210) - 104 * (len(R) - 1 - j), 1., .86 + .14 * (1 - (1 - u)**3)) for j, r in enumerate(R)]
    if t >= S.T - 2: put(I, line('Follow @justknowit.co', 50, 900, 120, 5), 1425, min((t - S.T + 2) / .2 + .2, 1.))
    return I
S.OVER = over; MAP = [f / 30 for f in S.plan()['F']]        # on the map the words sit lower, clear of the 741 km sign and the Thokur board
if __name__ == '__main__':
    A = sys.argv[1:]; m = A[0]
    if m == 'plan':
        for k, (a, b) in S.plan().items(): print(k, '%6.2f %6.2f' % (a / 30, b / 30), 'x%.2f' % (S.N[k] * S.TRIM.get(k, 1) / 24 / ((b - a) / 30)))
        for a, b, (_, s) in zip(T0, END, SUB): print('%6.2f %6.2f %s' % (a, b, s))
    elif m == 'frames': S.frames(*A[1:4])
    elif m == 'still':
        os.makedirs(A[2], exist_ok=True)
        for t in A[3].split(','): f = min(round(float(t) * 30), 1499); p = f'{A[2]}/preview_{float(t):04.1f}s'; S.frames(A[1], p + '.mp4', f'{f}:{f + 1}'); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p + '.mp4', '-frames:v', '1', p + '.png'], check=True); os.remove(p + '.mp4')
    elif m == 'cover':          # cover trainframe.png out.jpg
        import cv2; I = cv2.resize(cv2.imread(A[1]), (1080, 1920), interpolation=cv2.INTER_AREA); hook(I); cv2.imwrite(A[2], I, [cv2.IMWRITE_JPEG_QUALITY, 95])
