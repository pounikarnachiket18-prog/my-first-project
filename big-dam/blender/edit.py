"""Joins the rendered frames and the sound into a 1080x1920 reel: edit.py FRAMES out.mp4 [voice.mp3]
The film opens 8 frames into shot 1; the last 8 frames dissolve from the city into those first 8, so the reel loops."""
import sys, os, subprocess, tempfile
from timeline import SEQ
F, out = sys.argv[1:3]; vo = sys.argv[3] if len(sys.argv) > 3 else None; here = os.path.dirname(os.path.abspath(__file__)); L = 8; tmp = tempfile.mkdtemp(); n = 0
def add(p):
    global n; os.symlink(os.path.abspath(p), f'{tmp}/{n:05d}.png'); n += 1
fr = lambda k, i: f'{F}/{k}/{k}_{i:04d}.png'
for k, d in SEQ:
    m = round(d * 24); o = L if k == SEQ[0][0] else 0; last = k == SEQ[-1][0]
    for i in range(m):
        if last and i >= m - L:
            j = i - (m - L); w = (j + 1) / (L + 1); w = w * w * (3 - 2 * w); p = f'{tmp}/x{j}.png'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', fr(k, i), '-i', fr(SEQ[0][0], j), '-filter_complex', f'[0]format=gbrp[a];[1]format=gbrp[b];[a][b]blend=all_expr=A*{1 - w}+B*{w}', p], check=True); add(p)
        else: add(fr(k, i + o))
wav = f'{tmp}/s.wav'; subprocess.run([sys.executable, f'{here}/sound.py', wav], check=True)
c = ['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{tmp}/%05d.png', '-i', wav] + (['-i', vo] if vo else [])
af = '[1]loudnorm=I=-16:TP=-1.5,aresample=48000[a]' if not vo else '[2]aresample=48000,highpass=f=70,loudnorm=I=-15:TP=-2,aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur=90,asplit[v][k];[1]loudnorm=I=-18:TP=-3,aresample=48000[x];[x][k]sidechaincompress=threshold=.04:ratio=4:attack=30:release=400[s];[s][v]amix=2:duration=first:normalize=0,alimiter=limit=.84:level=0[a]'
subprocess.run(c + ['-filter_complex', '[0]scale=1080:1920:flags=lanczos,unsharp=5:5:.45:3:3:0,format=yuv420p[v0];' + af, '-map', '[v0]', '-map', '[a]', '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', str(n / 24), '-movflags', '+faststart', out], check=True); print('film', n, 'frames', round(n / 24, 2), 's')
