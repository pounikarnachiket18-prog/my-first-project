"""Joins the rendered frames and the sound into a 1080x1920 reel: edit.py FRAMES out.mp4 [voice.mp3 [SECONDS [captions.ass]]]
SECONDS makes a faster cut: pauses in the voice are shortened first, the words sped up only as much as still needed (pitch kept), and every shot follows its line; 60 fps so no rendered frame is lost.
The film opens 8 frames into shot 1's lead-in; the last 8 frames dissolve from the city into those first 8, so the reel loops."""
import sys, os, subprocess, tempfile
from timeline import SEQ, LEAD
F, out = sys.argv[1:3]; vo = sys.argv[3] if len(sys.argv) > 3 else None; here = os.path.dirname(os.path.abspath(__file__)); L = 8 - LEAD; X8 = 8; tmp = tempfile.mkdtemp(); n = 0
def add(p):
    global n; os.symlink(os.path.abspath(p), f'{tmp}/{n:05d}.png'); n += 1
fr = lambda k, i: f'{F}/{k}/{k}_{i:04d}.png'
for k, d in SEQ:
    m = round(d * 24); o = L if k == SEQ[0][0] else 0; last = k == SEQ[-1][0]
    for i in range(m):
        if last and i >= m - X8:
            j = i - (m - X8); w = (j + 1) / (X8 + 1); w = w * w * (3 - 2 * w); p = f'{tmp}/x{j}.png'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', fr(k, i), '-i', fr(SEQ[0][0], j - LEAD), '-filter_complex', f'[0]format=gbrp[a];[1]format=gbrp[b];[a][b]blend=all_expr=A*{1 - w}+B*{w}', p], check=True); add(p)
        else: add(fr(k, i + o))
wav = f'{tmp}/s.wav'; subprocess.run([sys.executable, f'{here}/sound.py', wav], check=True)
fps = 24
if len(sys.argv) > 4:
    import re, numpy as np; from scipy.io import wavfile; from timeline import CUT
    END = float(sys.argv[4]); SR = 48000; TAIL = .45; fps = 60; run = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True); rd = lambda p: wavfile.read(p)[1].astype(np.float32) / 32768
    def wr(p, x): wavfile.write(p, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
    log = subprocess.run(['ffmpeg', '-i', vo, '-af', 'silencedetect=noise=-35dB:d=0.18', '-f', 'null', '-'], capture_output=True, text=True).stderr; a_ = [float(v) for v in re.findall(r'silence_start: ([\d.]+)', log)]; b_ = [float(v) for v in re.findall(r'silence_end: ([\d.]+)', log)]
    run('-i', vo, '-ac', '1', '-ar', str(SR), f'{tmp}/v.wav'); v = rd(f'{tmp}/v.wav'); parts = []; at = 0.; pos = 0.; X = [0.]; Y = [0.]; f = np.linspace(0, 1, 480)
    for a, b in zip(a_, b_):
        last = b > len(v) / SR - .05; keep = (b - a) if last else max(.14, .42 * (b - a)); h = keep / 2; p = v[int(pos * SR):int((a + h) * SR)].copy()
        if pos: p[:480] *= f
        p[-480:] *= f[::-1]; parts.append(p); X += [a, b]; Y += [at + a - pos]; at += a + h - pos; pos = b - h; Y += [at + h]
        if last: break
    wr(f'{tmp}/t.wav', np.concatenate(parts)); rate = Y[-2] / (END - TAIL); print('words sped up', round(rate, 3), 'x'); run('-i', f'{tmp}/t.wav', '-af', f'rubberband=tempo={rate}:formant=preserved:pitchq=quality', '-ar', str(SR), f'{tmp}/v2.wav'); vo = f'{tmp}/v2.wav'
    cut = [0] + list(CUT.values()); new = [float(np.interp(k / 24, X, Y)) / rate for k in cut]; new[-1] = END; s = rd(wav); seg = []; os.makedirs(f'{tmp}/q')
    for k, (a, b, A, B) in enumerate(zip(cut, cut[1:], new, new[1:])):      # the effects are stretched shot by shot, pitch kept
        q = b / 24 - a / 24; print(f'{list(CUT)[k]:14s} {A:5.2f}-{B:5.2f}  {q / (B - A):.2f}x'); wr(f'{tmp}/a.wav', s[a * 2000:b * 2000]); run('-i', f'{tmp}/a.wav', '-af', f'atempo={q / (B - A)},apad=pad_dur=1', '-ar', str(SR), f'{tmp}/b.wav'); y = rd(f'{tmp}/b.wav')[:round(B * SR) - round(A * SR)]; y[:480] *= f[:, None]; y[-480:] *= f[::-1, None]; seg.append(y)
    wr(wav, np.concatenate(seg)); m = n; n = round(END * fps)
    for i in range(n): k = min(np.searchsorted(new, i / fps, 'right') - 1, len(cut) - 2); j = cut[k] + (i / fps - new[k]) / (new[k + 1] - new[k]) * (cut[k + 1] - cut[k]); os.symlink(os.path.realpath(f'{tmp}/{min(int(j + 1e-6), m - 1):05d}.png'), f'{tmp}/q/{i:05d}.png')
    tmp += '/q'
c = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', f'{tmp}/%05d.png', '-i', wav] + (['-i', vo] if vo else [])
ass = (',ass=' + sys.argv[5] + ':fontsdir=' + here + '/../assets/fonts') if len(sys.argv) > 5 else ''
af = '[1]loudnorm=I=-16:TP=-1.5,aresample=48000[a]' if not vo else '[2]aresample=48000,highpass=f=70,loudnorm=I=-15:TP=-2,aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur=90,asplit[v][k];[1]loudnorm=I=-18:TP=-3,aresample=48000[x];[x][k]sidechaincompress=threshold=.04:ratio=4:attack=30:release=400[s];[s][v]amix=2:duration=first:normalize=0,alimiter=limit=.84:level=0[a]'
subprocess.run(c + ['-filter_complex', '[0]scale=1080:1920:flags=lanczos,unsharp=5:5:.45:3:3:0' + ass + ',format=yuv420p[v0];' + af, '-map', '[v0]', '-map', '[a]', '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', str(n / fps), '-movflags', '+faststart', out], check=True); print('film', n, 'frames', round(n / fps, 2), 's')
