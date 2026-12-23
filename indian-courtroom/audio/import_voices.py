"""Cuts the recorded voices into lines. import_voices.py TEMP_VO_DIR OUT_DIR. Characters without a recording keep the temporary voice."""
import sys, os, json, subprocess, shutil, numpy as np, soundfile as sf
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); tmp, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); V = R+"/voiceover/elevenlabs/"
CUT = {"narrator": dict(L01=(0, 6.40), L02=(6.96, 13.88), L03=(14.48, 20.33), L04=(20.91, 24.26), L12=(24.73, 30.35), L13=(30.89, 33.62), L15=(34.11, 39.07), L16=(39.56, 99)), "judge": dict(L05=(0, 2.55), L07=(3.44, 3.87), L09=(4.41, 10.90), L11=(11.34, 17.18), L18=(17.69, 99)), "woman": dict(L06=(0, 1.70), L10=(2.57, 99)), "husband": dict(L08=(0, 3.30), L14=(4.05, 7.29), L17=(7.76, 99))}
CUT.update(json.load(open(V+"cuts.json")) if os.path.exists(V+"cuts.json") else {}); D = json.load(open(tmp+"/dur.json")); own = []
for n in sorted(os.listdir(tmp)):
    if n.endswith(".wav"): shutil.copy(f"{tmp}/{n}", f"{out}/{n}")
for who, c in CUT.items():
    w = out+f"/_{who}.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V+who+".mp3", "-ac", "1", "-ar", "48000", w], check=True); a, sr = sf.read(w); os.remove(w)
    for i, (s, e) in c.items():
        x = a[int(max(0, s-.09)*sr):int(min(len(a)/sr, e+.16)*sr)].copy(); k = int(.015*sr); x[:k] *= np.linspace(0, 1, k); k = int(.06*sr); x[-k:] *= np.linspace(1, 0, k)
        nz = np.nonzero(np.abs(x) > .008)[0]; x = x[max(0, nz[0]-int(.03*sr)):nz[-1]+int(.06*sr)]; sf.write(f"{out}/{i}.wav", x, sr); D[i] = round(len(x)/sr, 3); own.append(i)
json.dump(D, open(out+"/dur.json", "w")); print({i: D[i] for i in own}, "total", round(sum(D.values()), 1))
