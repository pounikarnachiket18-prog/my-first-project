"""Final balance and pace: 30 fps picture (every rendered frame used) plus a rest on the last image = 100.0 s.
The voice is laid afresh from the recording: only 1.16x quicker, pitch kept, long pauses tightened where a scene needs it.
Music, air and foley (stems of build_film_audio.py, 24 fps timeline) follow the picture and sit well below the voice.
usage: python finish_mix.py STEMS_DIR OUT_DIR"""
import sys, os, json, subprocess, numpy as np
from scipy.io import wavfile
src, out = sys.argv[1:3]; SR = 48000; root = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); F = json.load(open(os.path.join(root, "remotion", "src", os.environ.get("FILM_JSON", "film.json"))))["film"]; SPEED = F["playFps"]/24; VS = 1.16; TAIL = F["tailFrames"]/F["playFps"]
GAIN = dict(music=-9, ambience=-7, foley=-5); UNDER = dict(music=-6, ambience=-4, foley=-3)     # dB always / dB more while the voice speaks
LIFT = dict(music=8, ambience=4, foley=4)      # wordless chapters of the two-minute cut (3.5, 4.5 ...): the bed may carry them
def stretch(x, k, ch=2):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", "-", "-af", f"rubberband=tempo={k}:formant=preserved:pitchq=quality", "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(p, np.float32).astype(float); y = y.reshape(-1, ch) if ch > 1 else y; n = round(len(x)/k); return np.concatenate([y, np.zeros((max(0, n-len(y)),)+y.shape[1:])])[:n]
AT, LEN, t = {}, {}, 0
for s in F["scenes"]: AT[s["n"]], LEN[s["n"]] = t/SPEED, s["seconds"]/SPEED; t += s["seconds"]
last = max(AT); LEN[last] += TAIL; N = round((t/SPEED+TAIL)*SR); T0 = AT[last]*SPEED
# --- voice
raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{root}/{F['narration']['file']}", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float); h = SR//100
def cue(c, cap):       # trim the ends, shorten every pause above cap seconds, keep the breath at both sides of the cut
    x = raw[int(c["src"][0]*SR):int(c["src"][1]*SR)]; x = x[:len(x)//h*h]; on = np.sqrt((x.reshape(-1, h)**2).mean(1)) > .012; k = np.flatnonzero(on); a, b = max(0, k[0]-3), min(len(on), k[-1]+9); keep = np.ones(len(on), bool); keep[:a] = keep[b:] = False
    seg, st_ = [], a; i = a
    while i < b:
        if not on[i]:
            j = i
            while j < b and not on[j]: j += 1
            if j < b and (j-i)/100 > cap: m = int(cap*50); seg.append((st_, i+m)); st_ = j-m
            i = j
        else: i += 1
    seg.append((st_, b)); y = np.zeros(0); f = int(.012*SR)
    for p, q in seg:
        z = x[p*h:q*h].copy(); z[:f] *= np.linspace(0, 1, f); z[-f:] *= np.linspace(1, 0, f); y = np.concatenate([y[:-f], y[-f:]+z[:f], z[f:]]) if len(y) else z
    lv = np.sqrt((y[np.abs(y) > .02]**2).mean()); return y*(.17/lv)**.65
VO = np.zeros(N)
for n in AT:
    ROOM = LEN[n]+(1.0 if n+.5 in AT else 0)      # a line may finish over the wordless shot that follows it
    cs = [c for c in F["narration"]["cues"] if c["scene"] == n]
    for cap in (9, .45, .38, .32, .27, .22):
        ys = [cue(c, cap) for c in cs]; d = [len(y)/SR/VS for y in ys]
        if sum(d)+.10+.22*(len(d)-1) <= ROOM+.02: break
    at = [c["delay"]/SPEED for c in cs]; end = ROOM-.04
    for i in range(len(at)-1, -1, -1): at[i] = max(.06, min(at[i], end-d[i])); end = at[i]-.22
    for i, y in enumerate(ys): z = stretch(y, VS, 1); p = int((AT[n]+at[i])*SR); VO[p:p+len(z)] += z[:N-p]
    print("scene", n, "at", round(AT[n], 2), "len", round(LEN[n], 2), "pause cap", cap, "voice", [(round(a, 2), round(a+q, 2)) for a, q in zip(at, d)])
VO *= 10**(-14/20)/np.sqrt((VO[np.abs(VO) > .02]**2).mean()); o = np.abs(VO) > .65; VO[o] = np.sign(VO[o])*(.65+.22*np.tanh((np.abs(VO[o])-.65)/.22))
e = np.sqrt(np.add.reduceat(VO**2, np.arange(0, N, h))/h); on = np.convolve((e > .008).astype(float), np.ones(61), "same") > 0; d = np.zeros(len(on)); q = 0.
for i, v in enumerate(on): q += (v-q)*(1/12 if v else 1/50); d[i] = q
d = np.interp(np.arange(N)/h, np.arange(len(d)), d); st = {"narration": np.stack([VO, VO], 1)}
# --- bed: follows the picture; under the last scene music and air breathe out over the longer ending
for n in GAIN:
    x = wavfile.read(f"{src}/{n}.wav")[1].astype(float)/32767; y = np.zeros((N, 2))
    if n == "foley": z = stretch(x, SPEED)[:N]; y[:len(z)] = z
    else:
        f = int(.25*SR); i = int(T0*SR); A = stretch(x[:i+int(f*SPEED)], SPEED); j = int(AT[last]*SR); k = (len(x)-i)/(N-j); B = stretch(x[i:], k); A = A[:j+f]; A[-f:] *= np.cos(np.linspace(0, np.pi/2, f))[:, None]; B[:f] *= np.sin(np.linspace(0, np.pi/2, f))[:, None]; y[:len(A)] += A; B = B[:N-j]; y[j:j+len(B)] += B
    pts = [(-1, 0)]+[p for k in AT if k % 1 for p in ((AT[k]-.2, 0), (AT[k]+.7, 1), (AT[k]+LEN[k]-.5, 1), (AT[k]+LEN[k]+.25, 0))]+[(1e6, 0)]; lift = np.interp(np.arange(N)/SR, *zip(*pts))*(1-d)*LIFT[n]
    st[n] = y*10**((GAIN[n]+UNDER[n]*d+lift)/20)[:, None]
mix = sum(st.values()); g = min(1, .92/np.abs(mix).max()); st["mix"] = mix
for n, x in st.items(): wavfile.write(f"{out}/{n}.wav", SR, (np.clip(x*g, -1, 1)*32767).astype(np.int16))
db = lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9); bed = (mix-st["narration"]).mean(1); w = np.convolve(np.abs(VO[::6]) > .02, np.ones(1600), "same") > 0; r = {}
for n in AT: i, j = int(AT[n]*SR/6), int((AT[n]+LEN[n])*SR/6); m = w[i:j]; r[n] = round(float(db(VO[::6][i:j][m])-db(bed[::6][i:j][m])), 1)
print("seconds", N/SR, "gain", round(g, 2), "voice above the rest, dB per scene", r)
