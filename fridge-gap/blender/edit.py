"""Joins the rendered clips, captions and sound: edit.py FRAMES out.mp4 [voice.mp3]. Clip lengths come from timeline.py; missing frames are filled with the nearest one."""
import sys, os, re, glob, subprocess, tempfile
from timeline import SEQ
F, out = sys.argv[1:3]; vo = sys.argv[3] if len(sys.argv) > 3 else None; here = os.path.dirname(os.path.abspath(__file__)); tmp = tempfile.mkdtemp(); n = 0; at = 0.; ev = []; miss = 0
ts = lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}'
for k, d, s in SEQ:
    m = round(d * 24); have = {int(p[-8:-4]): p for p in glob.glob(f'{F}/{k}/{k}_[0-9][0-9][0-9][0-9].png')}
    if not have: print('no frames for', k); sys.exit(1)
    for i in range(m): j = min(have, key=lambda x: abs(x - i)); miss += j != i; os.symlink(os.path.abspath(have[j]), f'{tmp}/{n:05d}.png'); n += 1
    parts = [p.strip() for p in re.findall(r'.*?(?:[?!।]|\.\.\.|$)', s) if p.strip()]; W = []
    for p in parts:      # short caption lines of up to five words
        w = p.split(); c = max(1, -(-len(w) // 5)); z = -(-len(w) // c); W += [' '.join(w[a:a + z]) for a in range(0, len(w), z)]
    tot = sum(map(len, W)) or 1; t = at
    for p in W: e = t + d * len(p) / tot; ev.append(f"Dialogue: 0,{ts(t)},{ts(e)},C,,0,0,0,,{{\\an5\\pos(540,1430)\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}}{p}"); t = e
    at += d
open(f'{tmp}/c.ass', 'w').write('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\nStyle: C,Mukta ExtraBold,88,&H00FFFFFF,&H00101010,&H90000000,0,1,6,3,5,80,80,0\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n' + '\n'.join(ev) + '\n')
wav = f'{tmp}/s.wav'; subprocess.run([sys.executable, f'{here}/sound.py', wav], check=True)
af = '[1]loudnorm=I=-16:TP=-1.5,aresample=48000[a]' if not vo else '[2]aresample=48000,highpass=f=70,loudnorm=I=-15:TP=-2,aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur=120,asplit[v][k];[1]loudnorm=I=-18:TP=-3,aresample=48000[x];[x][k]sidechaincompress=threshold=.04:ratio=4:attack=30:release=400[s];[s][v]amix=2:duration=first:normalize=0,alimiter=limit=.84:level=0[a]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{tmp}/%05d.png', '-i', wav] + (['-i', vo] if vo else []) + ['-filter_complex', f'[0]scale=1080:1920:flags=lanczos,unsharp=5:5:.5:3:3:0,ass={tmp}/c.ass:fontsdir={here}/../assets/fonts,format=yuv420p[v0];' + af, '-map', '[v0]', '-map', '[a]', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', str(n / 24), '-movflags', '+faststart', out], check=True); print('film', n, 'frames', round(n / 24, 2), 's; filled', miss)
