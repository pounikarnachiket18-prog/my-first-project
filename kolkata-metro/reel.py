"""reel.py framesdir sound.wav out.mp4 [--w 1080 --step 1]: dissolves, hook, labels and Devanagari subtitles over the rendered frames"""
import sys, subprocess, argparse, os, numpy as np; sys.path.insert(0, 'blender')
from PIL import Image; from timeline import *
ap = argparse.ArgumentParser(); [ap.add_argument(x) for x in ('frames', 'sound', 'out')]; ap.add_argument('--w', type=int, default=1080); ap.add_argument('--step', type=int, default=1); a = ap.parse_args(); W, H = a.w, a.w * 16 // 9
# subtitles: shot -> lines; *word* is yellow. Lines share the shot's time by length, unless the voice gives other times.
SUB = dict(split=['अगर ये *नदी* बीच से *फट जाए*…', 'तो नीचे दौड़ती मिलेगी *मेट्रो!*'],
 island=['ये है *कोलकाता*।', 'यहाँ *इंडिया की पहली* मेट्रो है', 'जो *नदी के नीचे* से जाती है'],
 drop=['पानी से *30 मीटर नीचे*', 'मतलब *10 मंज़िला* बिल्डिंग', 'पूरी *डूब जाए*, इतनी गहराई!'],
 burst=['दो बड़ी मशीनों ने', 'नदी के नीचे *ज़मीन चीर दी*', '*प्रेरणा* और *रचना*', 'सिर्फ *66 दिन* में!'],
 build=['मशीन आगे खोदती गई', 'पीछे *कंक्रीट के टुकड़े* जुड़ते गए', 'बन गई *520 मीटर* की टनल'],
 rush=['और ट्रेन?', 'सिर्फ *45 सेकंड* में', '*पूरी नदी पार!*'],
 glass=['सोचो, अगर ये टनल', '*काँच की* होती…', 'तो खिड़की के बाहर *मछलियाँ* दिखतीं!'],
 lift=['ऊपर *पूरी की पूरी नदी*', '*हज़ारों टन* पानी', 'और अंदर *पता भी नहीं* चलता!'],
 close=['ये उस *दोस्त* को भेजो', 'जो *कोलकाता* जाना चाहता है', 'रोज़ एक *impossible* चीज़, *3D* में!'])
LAB = [('drop', 2.6, 7.6, '30 METRE', 'NEECHE', 330), ('burst', 3.4, 7.6, '66 DIN', '', 250), ('build', 3.6, 7.6, '520 METRE', '', 270), ('rush', 1.4, 5.8, '45 SECOND', '', 270)]
ts = lambda t: f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'; Y, WH = r'{\c&H00D7FF&}', r'{\c&HFFFFFF&}'
def col(s): p = s.split('*'); return ''.join((Y if i % 2 else WH) + x for i, x in enumerate(p) if x)
ev = []; E = lambda t0, t1, st, x: ev.append(f'Dialogue: 0,{ts(max(t0, 0))},{ts(t1)},{st},,0,0,0,,{x}'); pop = r'\fad(90,70)\t(0,140,\fscx100\fscy100)'
for k, d in SEQ:
    n = np.array([len(x.replace('*', '')) + 7 for x in SUB[k]], float); t = T0[k] + .15 + np.concatenate([[0], np.cumsum(n) / n.sum()]) * (d - .45)
    for i, x in enumerate(SUB[k]): E(t[i], t[i + 1] - .05, 'Sub', r'{\pos(540,1420)\fscx88\fscy88' + pop + '}' + col(x))
E(0, 3.3, 'Hook', r'{\pos(540,400)\fad(0,300)}' + 'NADI KE NEECHE' + r'\N' + Y + 'METRO!')
for k, t0, t1, x, y, py in LAB: E(T0[k] + t0, T0[k] + t1, 'Lab', r'{\pos(540,%d)\fad(450,400)}' % py + Y + x + (r'\N' + WH + y if y else ''))
E(DUR - 3.6, DUR + 1, 'Fol', r'{\pos(540,330)\fad(400,0)}' + WH + 'Follow ' + Y + '@justknowit.co')
st = lambda n, s, o, sh: f'Style: {n},Mukta ExtraBold,{s},&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,{o},{sh},5,40,40,0,1'
open(a.out + '.ass', 'w').write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n' + '\n'.join([st('Sub', 122, 9, 5), st('Hook', 205, 13, 7), st('Lab', 225, 13, 7), st('Fol', 138, 10, 6)]) + '\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n' + '\n'.join(ev) + '\n')
def im(k, t):
    f = int(round((t - T0[k] + X / 2) * FPS)) // a.step * a.step; f = min(max(f, 0), (nframes(k) - 1) // a.step * a.step)
    return np.asarray(Image.open(f'{a.frames}/{k}/{f:04d}.png').convert('RGB'), float)
n = round(DUR * FPS / a.step); w0, h0 = Image.open(f'{a.frames}/{SEQ[0][0]}/0000.png').size
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w0}x{h0}', '-r', str(FPS / a.step), '-i', '-', '-i', a.sound, '-vf', f'scale={W}:{H}:flags=lanczos,unsharp=5:5:.35,ass={a.out}.ass:fontsdir=assets/fonts', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
for i in range(n):
    t = i * a.step / FPS; A = [(k, min(1, (t - T0[k] + X / 2) / X) if T0[k] else 1, 1) for k, d in SEQ if T0[k] - X / 2 <= t < T0[k] + d + X / 2]; o = im(A[0][0], t)
    if len(A) > 1: u = A[1][1]; u = u * u * (3 - 2 * u); o = o * (1 - u) + im(A[1][0], t) * u
    p.stdin.write(o.clip(0, 255).astype('u1').tobytes())
p.stdin.close(); sys.exit(p.wait())
