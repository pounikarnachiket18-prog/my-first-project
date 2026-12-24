"""Silent, graded 1080x1920 cut from renders/shots. usage: build_picture.py tmpdir out.mp4   (missing shots become grey so the edit can be checked early)"""
import sys, os, subprocess, re; from concurrent.futures import ThreadPoolExecutor; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from timeline import *
T, out = sys.argv[1:3]; os.makedirs(T, exist_ok=True); L = [c[0] for c in CUT]+[END]; F = [round(x*FPS) for x in L]; G = 'scale=1080:1920:flags=lanczos,eq=saturation=1.18:contrast=1.07,unsharp=5:5:0.5,format=yuv420p,setsar=1'
def cut(i):
    _, s, a, sp = CUT[i]; n = F[i+1]-F[i]; src = f'{H}/../renders/shots/{s}.mp4'; o = f'{T}/{i:02d}_{s}.mp4'; enc = ['-frames:v', str(n), '-r', '30', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-threads', '1', o]
    if os.path.exists(o) and os.path.exists(src) and os.path.getmtime(o) > max(os.path.getmtime(src), os.path.getmtime(f'{H}/timeline.py')): return f'{s} kept'
    if not os.path.exists(src): subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=0x445566:s=1080x1920:r=30']+enc, check=True); return f'{s} MISSING'
    have = int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',src])); a0 = round(a*FPS); left = have-a0; k = 1
    if sp is None: k = (n-1)/(left-1)
    elif left < n: raise SystemExit(f'{s}: needs {n} frames, has {left}')
    vf = f'trim=start_frame={a0},setpts=(PTS-STARTPTS)*{k:.6f},'
    if k > 1.001: vf += 'minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=none,tpad=stop=4:stop_mode=clone,'
    elif k < .999: vf += 'minterpolate=fps=30:mi_mode=blend:scd=none,tpad=stop=4:stop_mode=clone,'
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vf',vf+G]+enc, check=True); got = int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',o])); assert got == n, (s, got, n)
    return f'{s} {n}f x{k:.2f}'
with ThreadPoolExecutor(3) as ex: print(', '.join(ex.map(cut, range(len(CUT)))))
open(f'{T}/list.txt','w').write(''.join(f"file '{T}/{i:02d}_{c[1]}.mp4'\n" for i, c in enumerate(CUT)))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{T}/list.txt','-c','copy','-movflags','+faststart',out], check=True)
