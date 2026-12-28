"""Hindi captions, word by word, in time with the voice: captions.py voice.mp3 SECONDS out.ass
Times are seconds in the main recording (the opening "सोचना ज़रा" sits LEAD frames before it); they are carried into the shortened cut with the same pause and speed map as edit.py."""
import sys, re, subprocess, numpy as np
from timeline import LEAD
vo, END, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; TAIL = .45
C = '''सोचना=-1.5 ज़रा...=-.88
अगर=0.0 एक=.30 बहती=.46 हुई=.90 नदी=1.10 में=1.38
कुछ=1.74 पत्थर=1.92 डाल=2.42 दिए=2.62 जाएँ=2.84
तो=3.1 ये=3.64 नदी=3.82 पत्थरों=4.14 को=4.92
बहा_ले=5.0 जाती=5.48 है=5.80
और=5.92 अगर=6.48 सीधे=6.68 कंक्रीट=7.16 डालोगे?=7.56
जमने=8.0 से=8.82 पहले=8.98 ही=9.40
नदी=9.60 उसे=10.10 भी=10.44 बहा_ले=10.56 जाएगी=10.90
इसलिए=11.34 इंजीनियर=12.26 पहले=12.78
नदी=13.10 को=13.40 रोकते=13.56 नहीं=14.0
उसका=14.36 रास्ता=15.0 बदलते=15.50 हैं=15.92
पहाड़=16.22 के=16.80 अंदर=16.98 से=17.28
एक=17.60 सुरंग=17.98 बनाकर=18.42
फिर=18.86 दोनों=19.38 किनारों=19.80 से=20.28
ट्रक=20.42 पत्थर=20.76 डालते=21.20 हैं=21.56
और=22.02 पूरी=22.24 नदी=22.68
सुरंग=22.98 में=23.66 मुड़=23.84 जाती=24.10 है=24.40
बचा_हुआ=24.52 पानी=25.52 पंप=25.88 से=26.26 निकालो=26.42
जहाँ=26.78 नदी=27.46 बहती=27.74 थी=28.06
अब=28.32 वहाँ=28.84 ट्रक=29.12 चल=29.44 रहे=29.64 हैं=29.92
अब=30.10 मज़बूत=30.74 चट्टान=31.28 पर=31.86
ब्लॉक=32.28 के=32.80 ऊपर=32.98 ब्लॉक=33.30
उठता=33.76 है=34.42 एक=34.68 विशाल=34.94 बाँध=35.56
नीचे=36.14 सबसे=36.86 मोटा=37.44
क्योंकि=37.80 वहीं=38.55 पानी=38.86 का=39.28 दबाव=39.44
सबसे=39.80 ज़्यादा=40.30 है=40.62
फिर=40.78 सुरंग=41.36 का=41.86 गेट=42.0 बंद=42.30
नदी=42.88 के=43.54 पास=43.66 कोई=44.02 रास्ता=44.44 नहीं=44.78
और=45.1 धीरे-धीरे=45.56 बनती=46.40 है=46.84
एक=47.06 झील=47.64
यही=48.28 पानी=48.94 टर्बाइन=49.28 घुमाता=49.80 है=50.24
पाँचों=50.36 दरवाज़े=51.10 खुलते=51.58 हैं=52.02
और=52.20 पूरा=52.74 शहर=53.28
जगमगा=53.80 उठता=54.62 है=54.96
जस्ट=55.16 नो=56.10 इट=56.50'''
log = subprocess.run(['ffmpeg', '-i', vo, '-af', 'silencedetect=noise=-35dB:d=0.18', '-f', 'null', '-'], capture_output=True, text=True).stderr; a_ = [float(v) for v in re.findall(r'silence_start: ([\d.]+)', log)]; b_ = [float(v) for v in re.findall(r'silence_end: ([\d.]+)', log)]
X = [0.]; Y = [0.]
for i, (a, b) in enumerate(zip(a_, b_)): X += [a, b]; Y += [Y[-1] + a - X[-3], 0]; Y[-1] = Y[-2] + ((b - a) if i == len(a_) - 1 else max(.14, .42 * (b - a)))
R = Y[-2] / (END - TAIL); mp = lambda t: float(np.interp(t, X, Y)) / R
def on(t):      # a word given inside or just before a pause really starts when the pause ends
    for a, b in zip(a_, b_):
        if a - .16 < t < b: return b
    return t
def ts(t): t = max(t, 0); c = round(t * 100); return f'{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}'
L = [[(w.rsplit('=', 1)[0].replace('_', ' '), float(w.rsplit('=', 1)[1]) + LEAD / 24) for w in l.split()] for l in C.split('\n')]
L = [[(w, mp(t if i else on(t))) for i, (w, t) in enumerate(l)] for l in L]; ev = []
for i, l in enumerate(L):
    end = L[i + 1][0][1] if i + 1 < len(L) else END - .12
    for j, (w, t) in enumerate(l):
        e = l[j + 1][1] if j + 1 < len(l) else end
        if e - t < .02: print('check', w, t, e)
        half = len(l) if sum(len(x) for x, _ in l) <= 17 else min(range(1, len(l)), key=lambda h: abs(sum(len(x) for x, _ in l[:h]) - sum(len(x) for x, _ in l[h:])))
        s = ''.join(('' if k == 0 else r'\N' if k == half else ' ') + (r'{\c&H1ED2FF&}' + x + r'{\c&HFFFFFF&}' if k == j else x) for k, (x, _) in enumerate(l))
        ev.append(f"Dialogue: 0,{ts(t)},{ts(e)},C,,0,0,0,,{{\\an5\\pos(540,1400)" + (r'\fscx86\fscy86\t(0,90,\fscx100\fscy100)' if j == 0 else '') + '}' + s)
open(out, 'w').write('''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Mukta ExtraBold,128,&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,0,0,0,0,100,100,0,0,1,7,4,5,70,70,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
''' + '\n'.join(ev) + '\n'); print(len(L), 'captions,', len(ev), 'words, speed', round(R, 3))
