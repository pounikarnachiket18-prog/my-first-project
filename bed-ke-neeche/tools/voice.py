"""voice.py : cuts the recorded takes, lays them on the film (edl.py), writes the mouth track and the mix.
-> assets/build/lips.json (source time, 24 fps), assets/build/mix.wav"""
import json, os, sys, wave, numpy as np
from numpy.fft import rfft, irfft, rfftfreq
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, R+"/blender"); from edl import out, TOTAL
SR = 48000; B = R+"/assets/build/"
# who, cut from, cut to, source time in the film, treatment (''=in the room, p=down the phone, t=thought), words
L = [("R", 0, 2.92, .05, "", "एक सेकंड मम्मी फ़ोन बेड के नीचे गिर गया"), ("R", 3.90, 5.26, 3.70, "", "हाँ मिल गया"), ("R", 5.50, 6.19, 5.55, "t", "पर फ़ोन"), ("R", 6.60, 8.17, 6.85, "t", "ख़ुद मेरे हाथ में कैसे आया"),
     ("M", 0, .66, 9.60, "", "रिया"), ("M", 1.20, 2.02, 10.35, "", "चुप क्यों हो गई"), ("M", 2.88, 3.90, 13.15, "", "बेटा"), ("M", 4.04, 5.08, 14.25, "", "घर में कोई है क्या"), ("M", 5.54, 7.26, 15.42, "p", "अगर कोई है तो बस इतना बोल"), ("M", 7.54, 9.48, 17.15, "p", "मम्मी मैंने दवाई ले ली"),
     ("R", 8.56, 9.36, 19.25, "", "हाँ मम्मी"), ("R", 9.56, 10.86, 20.55, "", "मैंने दवाई ले ली"), ("M", 9.86, 11.20, 400.10, "", "बेटा तू घबरा मत"), ("M", 11.40, 12.46, 401.80, "", "मैं पुलिस को फ़ोन करती हूँ"), ("M", 12.60, 14.26, 440.10, "", "मेरी बेटी घर पे अकेली है"), ("M", 14.44, 15.83, 441.95, "", "अंदर कोई आदमी घुस आया है"),
     ("R", 10.90, 12.56, 25.30, "t", "दरवाज़ा पाँच क़दम पर है"), ("R", 12.66, 13.50, 27.05, "t", "भागूँ"), ("R", 13.52, 14.96, 27.80, "t", "या बैठी रहूँ"), ("M", 15.86, 16.72, 29.32, "", "भागना मत"), ("M", 16.84, 18.66, 30.15, "", "बोल पानी पीने जा रही हूँ"), ("R", 15.30, 16.76, 32.05, "", "मम्मी मैं"), ("R", 16.88, 18.13, 33.42, "", "पानी पी कर आती हूँ"),
     ("R", 18.28, 18.74, 36.35, "t", "एक"), ("R", 18.90, 19.42, 37.35, "t", "दो"), ("R", 19.68, 20.34, 38.40, "t", "तीन"), ("R", 20.64, 21.24, 39.28, "t", "चार"), ("R", 21.46, 22.00, 40.22, "t", "पाँच"), ("R", 22.26, 22.92, 42.95, "", "मम्मी"), ("R", 23.16, 24.90, 44.00, "", "मैंने उसे अंदर बंद कर दिया"), ("M", 18.66, 19.80, 46.05, "", "शाबाश मेरी बच्ची"), ("M", 19.92, 20.92, 47.45, "", "पुलिस पहुँच रही है"),
     ("M", 21.04, 21.76, 50.95, "", "रिया"), ("M", 22.14, 24.55, 51.98, "", "गार्ड ने दो लोगों को अंदर जाते देखा था"), ("M", 24.74, 25.42, 56.50, "p", "रिया"), ("R", 25.38, 25.96, 58.00, "", "मम्मी"), ("R", 26.18, 27.17, 59.25, "", "दूसरी दवाई भी"), ("R", 27.27, 28.36, 60.35, "", "यहीं रखी है"), ("M", 25.64, 26.16, 300.10, "", "रिया"), ("M", 26.52, 27.32, 300.66, "", "रिया"), ("M", 27.48, 28.62, 301.34, "", "कुछ तो बोल बेटा"),
     ("R", 28.38, 29.70, 62.12, "t", "एक दरवाज़े के पीछे"), ("R", 29.96, 31.00, 63.95, "t", "एक मेरे पीछे"), ("R", 31.16, 31.94, 65.45, "t", "अब मैं"), ("R", 31.94, 32.92, 66.28, "t", "जाऊँ कहाँ"), ("R", 33.36, 34.40, 67.45, "", "पार्ट टू देखना है"), ("R", 34.58, 35.62, 68.62, "", "तो फ़ॉलो कर लो")]
NAME = {"O": "open2", "N": "open3f", "R": "riya", "M": "mummy", "P": "inspector"}
if os.path.exists(R+"/voiceover/inspector_cuts.json"): L += [tuple(q) for q in json.load(open(R+"/voiceover/inspector_cuts.json"))]
if os.path.exists(R+"/voiceover/opening_cuts.json"): L += [tuple(q) for q in json.load(open(R+"/voiceover/opening_cuts.json"))]      # N = Riya, separate take
MOUTH = {"N": "R", "O": "M"}
def load(n): w = wave.open(B+n); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768; return a.reshape(-1, w.getnchannels())
def band(x, lo, hi): X = rfft(x); f = rfftfreq(len(x), 1/SR); return irfft(X/(1+(f/hi)**8)*(1-1/(1+(f/max(lo, 1))**6)), len(x))
VOW = {"ा": "A", "आ": "A", "ि": "I", "ी": "I", "इ": "I", "ई": "I", "े": "E", "ै": "E", "ए": "E", "ो": "O", "ौ": "O", "ु": "O", "ू": "O", "ऊ": "O", "ॉ": "O", "अ": "a"}
def syll(t):
    """[(closed lips first?, vowel)]"""
    S = []
    for w in t.split():
        for c in w:
            if "क" <= c <= "ह" or c in "क़ख़ग़ज़फ़": S.append([c in "पबभम", "a"])
            elif c in VOW:
                if c in "आइईएऊअ": S.append([False, VOW[c]])
                elif S: S[-1][1] = VOW[c]
            elif c == "्" and S: S[-1][1] = "-"
        if len(w) > 2 and S and S[-1][1] == "a": S[-1][1] = "-"      # final schwa is silent
    return [s for s in S if s[1] != "-" or s[0]]
takes = {k: load(f"vo/{NAME[k]}.wav")[:, 0] for k in {q[0] for q in L}}; takes = {k: v*(.09/np.sqrt(np.mean(v[np.abs(v) > .02]**2))) for k, v in takes.items()}
N = int(TOTAL/24*SR); vo = np.zeros(N+SR*2); rev = np.zeros(N+SR*2); lips = {}
for who, a, b, at, kind, txt in L:
    x = takes[who][int(a*SR):int(b*SR)].copy(); k = int(.012*SR); x[:k] *= np.linspace(0, 1, k); x[-k*2:] *= np.linspace(1, 0, k*2); i = int(out(at)*SR)
    n = SR//24; e = np.array([np.sqrt(np.mean(x[j:j+n]**2)) for j in range(0, max(1, len(x)-n//2), n)]); g = np.clip(e/(np.percentile(e, 92)+1e-9), 0, 1)**.7; v = e > .12*e.max(); c = np.cumsum(v)/max(1, v.sum()); S = syll(txt); T = []
    for f in range(len(e)): p = min(len(S)-1e-4, max(0., (c[f]-.5/max(1, v.sum()))*len(S))); s = S[int(p)]; q = p-int(p); T.append([s[1] if s[1] != "-" else "a", 0. if not v[f] else round(float(g[f]*(.25 if s[0] and q < .35 else 1)*(.35+.65*np.sin(np.pi*min(1, .15+q*.85)))), 3)])
    lips.setdefault(MOUTH.get(who, who), []).append([at, at+(b-a), T])
    if kind == "p": x = band(x, 320, 3300)*1.5; x = np.tanh(x*2.2)/2.0
    if kind == "t": x = x*.95
    vo[i:i+len(x)] += x
    if kind == "t": rev[i:i+len(x)] += x
json.dump(lips, open(B+"lips.json", "w"))
ir = np.random.default_rng(3).normal(size=(int(.9*SR), 2))*np.exp(-np.arange(int(.9*SR))/SR*6)[:, None]; M = len(rev)+len(ir); wet = np.stack([irfft(rfft(rev, M)*rfft(ir[:, c], M), M)[:N] for c in (0, 1)], 1); wet *= .16*np.sqrt(np.mean(rev**2)+1e-12)/np.sqrt(np.mean(wet**2)+1e-12)*1.6
m = load("music.wav")[:N]; m = np.pad(m, ((0, N-len(m)), (0, 0))); h = SR//100; en = np.array([np.sqrt(np.mean(vo[j:j+h]**2)) for j in range(0, N, h)]); on = np.convolve((en > .008).astype(float), np.ones(30)/30, "same"); duck = np.interp(np.arange(N), np.arange(len(on))*h, 1-.62*np.clip(on*1.6, 0, 1))
mix = vo[:N, None]*2.1+wet*2.1+m*.62*duck[:, None]; mix = np.tanh(mix*1.05)/1.05; mix *= .89/np.abs(mix).max()
w = wave.open(B+"mix.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close(); print("ok", N/SR, len(L))
