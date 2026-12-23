"""Hinglish voiceover -> phrases placed on the picture, sound effects (sfx.py) and score (music.py) underneath, captions.
usage: voiceover.py <vo.mp3> <sfx.wav> <music.wav>   (writes remotion/public/narration.m4a, remotion/src/captions.json)"""
import json, os, re, subprocess, sys
import numpy as np
SR = 48000; DUR = 1243 / 30; HERE = os.path.dirname(os.path.abspath(__file__))
def load(p, ch):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, '<f4').reshape(-1, ch).T.astype(float)
# (phrase start, end in the recording, start in the film, [(caption, time in the recording)])
PH = [
 (0.00, 2.29, 0.00, [("Iska plane", 0), ("pilot ke bina", .82), ("hi udd gaya!", 1.74)]),
 (2.88, 4.77, 2.50, [("Haath se\npropeller", 2.88), ("ghumaya…", 4.30)]),
 (5.38, 7.30, 4.60, [("aur brakes ne", 5.38), ("dhoka de diya.", 6.54)]),
 (8.28, 10.77, 6.72, [("Plane seedha", 8.28), ("control tower", 9.64), ("ki taraf…", 10.36)]),
 (11.40, 12.36, 9.45, [("bas baal-baal\nbacha,", 11.40)]),
 (12.64, 13.53, 10.62, [("aur upar\nchadhne laga.", 12.64)]),
 (14.13, 16.55, 12.25, [("Air Force ne ise", 14.13), ("girane ke liye", 14.88), ("ek plane bheja.", 15.62)]),
 (17.02, 18.18, 15.45, [("Par gunner ko\nrukna pada…", 17.02)]),
 (18.48, 20.02, 17.15, [("jab tak neeche", 18.48), ("sirf paani na ho.", 19.12)]),
 (20.69, 21.59, 20.88, [("Phir usne\nfire kiya!", 20.69)]),
 (22.04, 24.62, 22.12, [("Par itni\noonchai par", 22.04), ("thand zero se", 23.24), ("neeche thi.", 24.16)]),
 (25.36, 27.94, 25.05, [("Reload karne gaya…", 25.36), ("toh haath hi", 26.95), ("jam gaye.", 27.50)]),
 (28.44, 30.24, 27.95, [("Phir jet aaya,", 28.44), ("right wing\npar hit…", 29.28)]),
 (30.62, 31.38, 30.45, [("aur guns jam!", 30.62)]),
 (32.01, 33.23, 32.01, [("Ab do\nNavy fighters.", 32.01)]),
 (33.66, 34.61, 33.72, [("Pehle ek ka fire…", 33.66)]),
 (35.00, 36.30, 35.00, [("phir doosre ka.", 35.00)]),
 (36.90, 38.32, 36.80, [("Itna sab\nhone ke baad…", 36.90)]),
 (38.92, 39.99, 38.75, [("plane samundar\nmein gira.", 38.92)]),
 (40.42, 41.20, 40.35, [("Ek hi piece mein!", 40.42)]),
]
vo = load(sys.argv[1], 1)[0]; bed = load(sys.argv[2], 2); n = int(DUR * SR)
v = np.zeros(n); pa = .10; pz = .14
for i, (a, b, t, _) in enumerate(PH):
    # keep breath/tail around each phrase, never reaching into its neighbours
    a0 = max(a - pa, 0); b0 = b + pz
    s = vo[int(a0 * SR):int(b0 * SR)].copy(); f = int(.03 * SR)
    if a0 > 0: s[:f] *= np.linspace(0, 1, f)
    s[-f:] *= np.linspace(1, 0, f); k = int((t - (a - a0)) * SR); s = s[:n - k]; v[k:k + len(s)] += s
    if i: assert t > PH[i - 1][2] + PH[i - 1][1] - PH[i - 1][0] + .1, i
bed = np.pad(bed, ((0, 0), (0, max(0, n - bed.shape[1]))))[:, :n]
tmp = os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])), 'mix')
def put(p, a): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(len(a)), '-i', '-', p], input=a.T.astype('<f4').tobytes(), check=True)
put(tmp + '_v.wav', v[None]); put(tmp + '_b.wav', bed)
r = subprocess.run(['ffmpeg', '-i', tmp + '_v.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
g = -14.8 - float(re.findall(r'I:\s+(-[\d.]+) LUFS', r)[-1])
fc = (f"[0]highpass=f=70,volume={g:.2f}dB,acompressor=threshold=-16dB:ratio=2.5:attack=8:release=120:makeup=1.3,volume=4.2dB,aformat=channel_layouts=stereo,asplit=3[v][k][k2];"
      "[1][k]sidechaincompress=threshold=0.03:ratio=1.8:attack=30:release=350[b];"
      "[2]volume=-4dB[m0];[m0][k2]sidechaincompress=threshold=0.03:ratio=2.6:attack=25:release=280[m];"
      "[v][b][m]amix=inputs=3:normalize=0,alimiter=limit=0.84:level=0,afade=t=out:st=41.25:d=0.18")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp + '_v.wav', '-i', tmp + '_b.wav', '-i', sys.argv[3], '-filter_complex', fc, '-ar', str(SR), '-c:a', 'aac', '-b:a', '256k', HERE + '/remotion/public/narration.m4a'], check=True)
C = [[t + c - a, None, x, i] for i, (a, b, t, cs) in enumerate(PH) for x, c in cs]
for i, c in enumerate(C):
    end = PH[c[3]][2] + PH[c[3]][1] - PH[c[3]][0]; nx = C[i + 1][0] if i + 1 < len(C) else DUR
    c[1] = nx if nx - end < .5 else end + .35
json.dump([dict(**{'from': round(a, 2), 'to': round(b, 2), 'text': x}) for a, b, x, _ in C], open(HERE + '/remotion/src/captions.json', 'w'), ensure_ascii=False, indent=1)
