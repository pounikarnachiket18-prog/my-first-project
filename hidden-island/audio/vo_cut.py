"""cut.py <voice>   finds each scripted line in the recording: pauses are the only allowed cuts; the lengths of the words decide which
VO=<folder with voice.wav, 48 kHz mono> python3 vo_cut.py captain   -> voices/captain.cut.json"""
import sys, os, re, json, wave, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__))
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import vo_narrator_hi as N, vo_captain_hi as C, vo_crew_hi as K
v = sys.argv[1]; T = [x[-1] for x in dict(narrator=N.L, captain=C.L, officer=K.F, sailor=K.Y)[v]]
w = wave.open(f'{os.environ['VO']}/{v}.wav'); sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16)/32768.; h = sr//100; e = np.sqrt((a[:len(a)//h*h].reshape(-1, h)**2).mean(1)+1e-12); e = 20*np.log10(e/np.percentile(e, 95))
q = e < -30; P = []; i = 0      # pauses
while i < len(q):
    if q[i]:
        j = i
        while j < len(q) and q[j]: j += 1
        if j-i >= 7: P.append((i/100, j/100))
        i = j
    else: i += 1
if P[0][0] > .05: P.insert(0, (0, 0))
if P[-1][1] < len(e)/100-.05: P.append((len(e)/100, len(e)/100))
wt = lambda s: len(re.sub(r'[^\u0900-\u097f]', '', re.sub('[\u093e-\u094d\u0901-\u0903\u093c]', '', s)))+.45*len(re.findall('[\u093e-\u094c]', s))      # letters, vowels signs half
S_ = [[x for x in re.split(r'(?<=[।!?])\s+|(?<=\.\.\.)\s+', t) if wt(x)] for t in T]; U = [(i, x) for i, l in enumerate(S_) for x in l]; G = sum(b-a for a, b in P); n = len(U); m = len(P)
rate = (len(e)/100-G)/sum(wt(x) for _, x in U); quiet = np.cumsum([0]+[b-a for a, b in P]); INF = 1e9; D = np.full((n+1, m), INF); B = np.zeros((n+1, m), int); D[0, 0] = 0; med = np.median([b-a for a, b in P])
for i in range(1, n+1):
    want = wt(U[i-1][1])*rate; nl = i == n or U[i][0] != U[i-1][0]
    for j in range(1, m):
        for k in range(max(0, j-8), j):
            if D[i-1, k] >= INF: continue
            s = P[j][0]-P[k][1]-(quiet[j]-quiet[k+1]); c = np.log((s+.12)/(want+.12))**2*2.2*min(1.5, want)+.5*max(0, 1-(P[j][1]-P[j][0])/med)*(1.5 if nl else 1)+.35*sum((P[x][1]-P[x][0])/med for x in range(k+1, j)); c += D[i-1, k]
            if c < D[i, j]: D[i, j] = c; B[i, j] = k
j = m-1; cut = []
for i in range(n, 0, -1): k = B[i, j]; cut.append((U[i-1][0], P[k][1], P[j][0], U[i-1][1])); j = k
cut = cut[::-1]; out = []
for i in range(len(T)): c = [x for x in cut if x[0] == i]; out.append((c[0][1], c[-1][2])); print(f'{i:2d} {c[0][1]:6.2f}-{c[-1][2]:6.2f} ({c[-1][2]-c[0][1]:4.1f}s) '+' | '.join(f'{(z-a)/(wt(x)*rate):.2f} {x}' for _, a, z, x in c))
FIX = {('sailor', 6): (13.81, 16.21), ('sailor', 7): (16.51, 19.2)}      # heard by ear of the recogniser: the breath inside 'gira hua | ped hai' is not the end of the line
out = [FIX.get((v, i), x) for i, x in enumerate(out)]; json.dump(out, open(f'{HERE}/voices/{v}.cut.json', 'w')); print('cost', round(D[n, m-1], 2), 'pauses', m, 'sentences', n)
