"""Hinglish voiceover on the 50-second reel: pauses tightened, 3 % quicker, bed (film_audio.py) ducked under it, captions timed to the words.
usage: voiceover.py <vo.mp3> <bed.wav> <mix.wav> <captions.json>"""
import json, re, subprocess, sys
import numpy as np
SR = 48000; Q = 1.03; DUR = 50.; n = int(DUR * SR)
# (phrase start, end in the recording, start in the film before the speed-up, [(caption, time in the recording)])
PH = [
 (0.00, 2.93, 0.00, [("Pilot kood gaya…", 0), ("aur plane ne khud", 1.02), ("landing kar li!", 2.16)]),
 (3.39, 7.76, 3.30, [("Air show mein", 3.39), ("teen planes,\nteen rang…", 4.17), ("kesariya,", 6.09), ("safed,", 6.82), ("hara!", 7.46)]),
 (8.38, 10.38, 8.15, [("Tabhi ek plane", 8.38), ("lattu ki tarah", 9.02), ("ghoomne laga!", 9.82)]),
 (10.93, 12.62, 10.60, [("Pilot ke paas", 10.93), ("ek hi raasta tha…", 11.66)]),
 (12.99, 13.51, 12.66, [("JUMP!", 12.99)]),
 (14.10, 15.57, 13.75, [("Poora crowd", 14.10), ("khamosh.", 14.86)]),
 (15.92, 17.04, 15.52, [("Aur tabhi…", 16.51)]),
 (17.42, 19.38, 17.02, [("khaali plane", 17.42), ("apne aap", 18.08), ("seedha ho gaya!", 18.72)]),
 (19.76, 21.59, 19.33, [("Aur chala seedha", 19.76), ("gaon ki taraf!", 20.68)]),
 (21.93, 23.62, 21.47, [("Chhaton ke\nbilkul upar", 21.93), ("se nikla…", 23.16)]),
 (23.86, 25.31, 23.40, [("bazaar mein", 23.86), ("bhagdad mach gayi!", 24.46)]),
 (25.61, 28.56, 25.12, [("Saamne mandir…", 25.61), ("aur aakhri\npal mein", 26.63), ("plane mud gaya!", 27.72)]),
 (28.99, 29.94, 28.44, [("Aage shaadi thi…", 28.99)]),
 (30.18, 32.41, 29.63, [("dulha-dulhan,", 30.18), ("Pandit ji,", 30.96), ("sab hairaan!", 31.62)]),
 (32.74, 35.86, 32.15, [("School mein\nteacher chillayi…", 32.74), ("Neeche jhuko!", 34.14), ("Sab bach gaye!", 35.04)]),
 (36.29, 36.78, 35.65, []),
 (37.16, 41.11, 36.47, [("Phir plane\nneeche aaya…", 37.16), ("aur barf ko\ncheerta hua,", 38.59), ("khet mein", 40.06), ("utar gaya!", 40.60)]),
 (41.60, 43.81, 40.85, [("Engine chalu tha…", 41.60), ("par cockpit\nkhaali!", 42.85)]),
 (44.23, 45.37, 43.40, [("Filmy lagta hai?", 44.66)]),
 (45.77, 50.88, 44.85, [("1970 mein,", 45.77), ("America mein,", 47.0), ("ek khaali jet ne", 47.92), ("sach mein", 48.9), ("aise hi landing\nki thi!", 49.6)]),
]
def load(p, ch, af="anull"):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, '<f4').reshape(-1, ch).T.astype(float)
def put(p, a): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(len(a)), '-i', '-', '-c:a', 'pcm_f32le', p], input=a.T.astype('<f4').tobytes(), check=True)
vo = load(sys.argv[1], 1, f"atempo={Q}")[0]; bed = load(sys.argv[2], 2)[:, :n]; v = np.zeros(n); C = []
for i, (a, b, t, cs) in enumerate(PH):
    if i: assert t > PH[i - 1][2] + PH[i - 1][1] - PH[i - 1][0] + .1, i
    a0, b0 = max(a / Q - .06, 0), b / Q + .10; s = vo[int(a0 * SR):int(b0 * SR)].copy(); f = int(.025 * SR); s[-f:] *= np.linspace(1, 0, f)
    if a0: s[:f] *= np.linspace(0, 1, f)
    k = int((t / Q - (a / Q - a0)) * SR); s = s[:n - k]; v[k:k + len(s)] += s
    C += [[(t + c - a) / Q, (t + b - a) / Q, x] for x, c in cs]
for i, c in enumerate(C):
    nx = C[i + 1][0] if i + 1 < len(C) else DUR; c[1] = nx if nx - c[1] < .45 else c[1] + .35
json.dump([dict(**{'from': round(a, 2), 'to': round(b, 2), 'text': x}) for a, b, x in C], open(sys.argv[4], 'w'), ensure_ascii=False, indent=1)
tmp = sys.argv[3][:-4]; put(tmp + '_v.wav', v[None]); put(tmp + '_b.wav', bed)
r = subprocess.run(['ffmpeg', '-i', tmp + '_v.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; g = -14.8 - float(re.findall(r'I:\s+(-[\d.]+) LUFS', r)[-1])
fc = (f"[0]highpass=f=70,volume={g:.2f}dB,acompressor=threshold=-16dB:ratio=2.5:attack=8:release=120:makeup=1.3,volume=3.5dB,aformat=channel_layouts=stereo,asplit=2[v][k];"
      "[1]volume=-3.5dB[m];[m][k]sidechaincompress=threshold=0.025:ratio=4:attack=25:release=300[b];[v][b]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0[o]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp + '_v.wav', '-i', tmp + '_b.wav', '-filter_complex', fc, '-map', '[o]', '-ar', str(SR), '-c:a', 'pcm_s16le', sys.argv[3]], check=True)
