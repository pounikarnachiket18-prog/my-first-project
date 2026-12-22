"""Place the user's Hindi recording on the film's timeline (phrases moved, never stretched) and write matching captions.
in: reference/hindi_voiceover_user.mp3   out: reference/hindi_fitted.m4a, remotion/src/captions.hi.json"""
import subprocess, json, numpy as np, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); SR = 44100; DUR = 71.2
# start, end in the recording; start in the film; caption cards ("|" splits cards)
P = [(0.00, 3.70, 0.00, "न्यूयॉर्क ने ढाई हज़ार से|ज़्यादा सबवे डिब्बे|समुद्र में क्यों फेंके?"), (4.12, 5.06, 4.95, "वो भी जानबूझकर?"),
 (5.77, 8.14, 6.24, "ये दुनिया का सबसे|बड़ा कचरा लगता है।"), (8.64, 10.62, 9.20, "पर असल में,|ये हाउसिंग प्रोजेक्ट था।"),
 (11.14, 13.82, 11.58, "डेलावेयर के पास समुद्र का|तल ज़्यादातर रेत है।"), (14.30, 16.09, 15.45, "मछलियों के छिपने की|कोई जगह नहीं।"),
 (16.71, 20.77, 18.10, "दो हज़ार एक में,|न्यूयॉर्क को सैकड़ों|पुरानी लाल ट्रेनें हटानी थीं।"),
 (21.24, 24.89, 23.00, "मज़दूरों ने सीटें,|दरवाज़े, खिड़कियाँ|और पहिए निकाले,"), (25.15, 26.18, 27.20, "और ग्रीस धो डाली।"),
 (26.71, 28.33, 28.60, "फिर नावें इन्हें|समुद्र में ले गईं,"), (28.61, 30.72, 31.00, "और एक-एक करके|पानी में धकेल दिया।"),
 (31.22, 33.15, 34.42, "हर डिब्बा करीब|अस्सी फ़ीट डूबा,"), (33.58, 35.39, 36.75, "आठ मंज़िला इमारत|जितना गहरा।"),
 (35.90, 37.55, 39.90, "फिर वहाँ ज़िंदगी|बसने लगी।"), (37.91, 40.07, 41.94, "सीपियों और स्पंज ने|दीवारें ढक लीं,"), (40.38, 43.20, 44.60, "और रेत से चार सौ गुना तक|ज़्यादा खाना बनाया।"),
 (43.59, 46.85, 48.40, "सी बास अंदर बस गईं,|और टूना शिकार|करने आने लगीं।"),
 (47.32, 51.15, 52.00, "ये इतना सफल रहा|कि नई स्टील ट्रेनें|भी डाली गईं।"), (51.65, 53.39, 56.40, "पर वो कुछ ही महीनों में|टूटने लगीं।"),
 (53.89, 56.25, 59.50, "पर पुरानी लाल ट्रेनें|सालों तक टिकी रहीं।"), (56.73, 60.21, 62.25, "करीब चालीस साल,|इनमें न्यूयॉर्क के लोग|ठसाठस भरे थे।"), (60.67, 62.55, 66.45, "अब इनमें|मछलियाँ भरी हैं।"),
 (63.02, 64.60, 68.70, "इसे शेयर और|लाइक करो।")]
raw = np.frombuffer(subprocess.run(f"ffmpeg -v error -i reference/hindi_voiceover_user.mp3 -ac 1 -ar {SR} -f f32le -", shell=True, capture_output=True).stdout, np.float32)
out = np.zeros(int(DUR*SR), np.float32); caps = []; prev = 0
for k, (a, b, d, txt) in enumerate(P):
    a0 = max(a-.07, 0 if k == 0 else P[k-1][1]+.02); b1 = min(b+.16, len(raw)/SR if k == len(P)-1 else P[k+1][0]-.08); s = raw[int(a0*SR):int(b1*SR)].copy(); n = int(.012*SR); s[:n] *= np.linspace(0, 1, n); s[-n*3:] *= np.linspace(1, 0, n*3)
    t0 = max(d-(a-a0), 0); assert t0 >= prev-.02, (k, t0, prev); i = int(t0*SR); s = s[:len(out)-i]; out[i:i+len(s)] += s; prev = t0+len(s)/SR
    cards = [c.split() for c in txt.split("|")]; L = lambda w: len(w)+(2.5 if w[-1] in ",।?" else 1); tot = sum(L(w) for c in cards for w in c); t = d; off = []
    for c in cards:
        W = []
        for w in c: e = t+(b-a)*L(w)/tot; W.append({"w": w, "s": round(t, 3), "e": round(e, 3)}); t = e
        off.append({"start": W[0]["s"], "end": W[-1]["e"], "words": W})
    nx = P[k+1][2] if k+1 < len(P) else 70.9; off[-1]["end"] = round(min(off[-1]["end"]+.35, nx-.05), 3); caps += off
out.tofile("/tmp/hi.f32"); json.dump(caps, open("remotion/src/captions.hi.json", "w"), ensure_ascii=False, indent=0)
subprocess.run(f"ffmpeg -v error -y -f f32le -ar {SR} -ac 1 -i /tmp/hi.f32 -af loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000,apad=whole_dur=71.2 -t 71.2 -ac 2 -c:a aac -b:a 256k reference/hindi_fitted.m4a", shell=True, check=True); os.remove("/tmp/hi.f32"); print("cards", len(caps), "last sound", round(prev, 2))
