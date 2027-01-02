"""sofar.py out.mp4 : the finished frames so far, in film order, each run with its own stretch of the sound mix"""
import os, sys, time, glob, shutil, subprocess, wave, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); os.chdir(R); sys.path.insert(0, "blender"); from edl import SEG, SPLIT
ok = lambda k: os.path.exists(p := f"frames/final/{k:05d}.jpg") and time.time()-os.path.getmtime(p) > 5
film = [k for a, b in SEG for k in range(a, b)]; runs = []
for i, k in enumerate(film):
    if ok(k) and (not SPLIT[0] <= k < SPLIT[1] or ok(k+2400)):
        if runs and runs[-1][-1] == i-1: runs[-1].append(i)
        else: runs.append([i])
runs = [r for r in runs if len(r) >= 12]; w = wave.open("assets/build/mix.wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2); S = 2000; out = []
for d in ("tmp/sf", "tmp/sfc"): shutil.rmtree(d, ignore_errors=True)
os.makedirs("tmp/sf")
for r in runs:
    x = a[r[0]*S:(r[-1]+1)*S].astype(float); n = 480; x[:n] *= np.linspace(0, 1, n)[:, None]; x[-n:] *= np.linspace(1, 0, n)[:, None]; out.append(x); print(f"{r[0]/24:.1f}-{(r[-1]+1)/24:.1f}s")
    for i in r:
        for k in [film[i]]+([film[i]+2400] if SPLIT[0] <= film[i] < SPLIT[1] else []): os.symlink(os.path.abspath(f"frames/final/{k:05d}.jpg"), f"tmp/sf/{k:05d}.jpg")
o = wave.open("tmp/sf.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(48000); o.writeframes(np.concatenate(out).astype(np.int16).tobytes()); o.close()
subprocess.run("python3 blender/captions.py tmp/sf tmp/sfc 1 720", shell=True, check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-i", "tmp/sfc/%05d.jpg", "-i", "tmp/sf.wav", "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", sys.argv[1]], check=True)
