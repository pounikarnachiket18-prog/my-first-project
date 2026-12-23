"""One audio file and one script per character. split_voices.py VO_DIR -> voiceover/"""
import sys, json, os, subprocess, numpy as np, soundfile as sf
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); L = json.load(open(R+"/film_script.json"))["lines"]
for w, n in (("N", "1_narrator"), ("J", "2_judge"), ("W", "3_woman"), ("H", "4_husband")):
    o = []; tx = []
    for i, q, t in L:
        if q == w: a, sr = sf.read(f"{sys.argv[1]}/{i}.wav"); o += [a, np.zeros(int(sr*1.0))]; tx.append(t)
    x = np.concatenate(o[:-1]); x = x*.89/np.abs(x).max(); tmp = f"/tmp/{n}.wav"; sf.write(tmp, x, sr); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-ar", "44100", "-b:a", "192k", f"{R}/voiceover/{n}.mp3"], check=True); os.remove(tmp); open(f"{R}/voiceover/{n}.txt", "w").write("\n\n".join(tx)+"\n"); print(n, len(tx), "lines", round(len(x)/sr, 1), "s")
