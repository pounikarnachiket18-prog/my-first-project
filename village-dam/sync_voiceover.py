"""usage: sync_voiceover.py silent_film.mp4 out.mp4   Places each phrase of audio/voiceover_original.mp3 on its scene (natural speed, only pauses change) and muxes it; the picture is copied untouched."""
import sys, os, json, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); SR, DUR = 48000, 65
#      start in recording, end, start in film
CUTS = [(0, 4.40, 0),                                                # hook
 (5.08, 7.35, 5.2), (7.82, 9.72, 7.9),                               # three boulders
 (10.32, 11.74, 12.1), (12.20, 13.95, 13.9),                         # gaps
 (14.45, 16.92, 16.2), (17.48, 18.45, 19.5),                         # stones and clay, water rises
 (19.02, 19.71, 21.0), (20.03, 20.85, 21.9),                         # washed away
 (21.40, 24.88, 23.1),                                               # block wall
 (25.42, 28.08, 26.95), (28.53, 29.79, 29.88),                       # pressure, crack
 (30.35, 33.03, 31.35),                                              # wide concrete dam
 (33.59, 34.90, 34.4), (35.25, 38.88, 36.1),                         # reservoir, spillway
 (39.37, 40.75, 40.6), (40.98, 41.54, 42.5), (41.77, 42.85, 44.4),   # pipe, valve, turbine
 (43.34, 43.92, 45.65), (44.28, 44.96, 46.45),                       # valve opens
 (45.41, 45.95, 47.35), (46.34, 47.25, 48.15),                       # one drop
 (47.72, 48.96, 49.4), (49.25, 50.28, 51.3),                         # wheel, generator
 # 50.70-52.76 left out: the recorded sentence stops before its last word, "bijli"
 (53.30, 54.34, 56.0), (54.88, 57.38, 57.5),                         # evening, homes light up
 (57.91, 59.49, 60.3), (60.02, 62.02, 62.1)]                         # same river
ff = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error']
x = np.frombuffer(subprocess.run(ff + ['-i', f'{D}/audio/voiceover_original.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
o = np.zeros(DUR * SR, np.float32); last = 0
for a, b, t in CUTS:
    p = min(.06, a, t); i, j = int((a - p) * SR), min(int((b + .11) * SR), len(x)); s = x[i:j].copy(); k = int((t - p) * SR)
    assert k >= last and k + len(s) <= len(o), (a, b, t); n = int(.02 * SR); m = int(.06 * SR)
    if a > 0: s[:n] *= np.linspace(0, 1, n)
    s[-m:] *= np.linspace(1, 0, m); o[k:k + len(s)] += s; last = k + len(s)
raw = ['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-']; L = 'loudnorm=I=-14:TP=-1.5:LRA=11'
r = subprocess.run(['ffmpeg', '-hide_banner'] + raw + ['-af', L + ':print_format=json', '-f', 'null', '-'], input=o.tobytes(), capture_output=True).stderr.decode(); q = json.loads(r[r.rindex('{'):])
L += f":measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true"
m4a = f'{D}/audio/voiceover_synced.m4a'
subprocess.run(ff + raw + ['-af', L + ',aresample=48000', '-ac', '2', '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), m4a], input=o.tobytes(), check=True)
subprocess.run(ff + ['-i', sys.argv[1], '-i', m4a, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', sys.argv[2]], check=True)
