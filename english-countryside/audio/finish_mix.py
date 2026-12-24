"""Final balance and pace. Takes the stems of build_film_audio.py (24 fps timeline), sets the voice clearly in front,
and plays everything 28/24 faster (pitch kept) so that every rendered frame is used and the film runs 1:44.
usage: python finish_mix.py STEMS_DIR OUT_DIR"""
import sys, subprocess, numpy as np
from scipy.io import wavfile
src, out = sys.argv[1:3]; SPEED = 28/24; SR = 48000
GAIN = dict(music=-9, ambience=-7, foley=-5)      # dB, everywhere
UNDER = dict(music=-6, ambience=-4, foley=-3)     # dB, additionally while the voice speaks
st = {n: wavfile.read(f"{src}/{n}.wav")[1].astype(float)/32767 for n in ("narration", "music", "ambience", "foley")}
v = st["narration"].mean(1); h = SR//100; e = np.sqrt(np.add.reduceat(v**2, np.arange(0, len(v), h))/h); on = np.convolve((e > .008).astype(float), np.ones(61), "same") > 0; d = np.zeros(len(on)); q = 0.
for i, o in enumerate(on): q += (o-q)*(1/12 if o else 1/50); d[i] = q
d = np.interp(np.arange(len(v))/h, np.arange(len(d)), d)
for n in GAIN: st[n] = st[n]*10**((GAIN[n]+UNDER[n]*d)/20)[:, None]
st["narration"] = st["narration"]*10**(3/20)
g = 1.
for n in st:
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"rubberband=tempo={SPEED}:formant=preserved:pitchq=quality", "-f", "f32le", "-"], input=st[n].astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    x = np.frombuffer(p, np.float32).reshape(-1, 2).astype(float); N = round(len(v)/SPEED); st[n] = np.pad(x, ((0, max(0, N-len(x))), (0, 0)))[:N]
V = st["narration"]; over = np.abs(V) > .7; V[over] = np.sign(V[over])*(.7+.2*np.tanh((np.abs(V[over])-.7)/.2))
mix = sum(st.values()); g = min(1, .92/np.abs(mix).max()); st["mix"] = mix
for n, x in st.items(): wavfile.write(f"{out}/{n}.wav", SR, (np.clip(x*g, -1, 1)*32767).astype(np.int16))
db = lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9); vm = V.mean(1); bed = (mix-V).mean(1); w = SR//2
sp = [i for i in range(0, len(vm)-w, w) if db(vm[i:i+w]) > -32]; r = [db(vm[i:i+w])-db(bed[i:i+w]) for i in sp]
print("seconds", round(len(vm)/SR, 2), "voice above everything else: median", round(np.median(r), 1), "dB, lowest", round(min(r), 1), "dB at", round(sp[int(np.argmin(r))]/SR, 1), "s; 5th pct", round(np.percentile(r, 5), 1))
