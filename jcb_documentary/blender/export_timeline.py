"""Per-frame timeline data (operator inputs, machine velocities, engine/display state, slow-mo)
for the Remotion overlay HUD and the procedural sound design. No rendering needed."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: F401  (provides mathutils)
import anim2
from anim import track
OUT = sys.argv[1] if len(sys.argv) > 1 else 'timeline_v2.json'
rows = []
for f in range(anim2.FRAMES):
    t = f / anim2.FPS
    ms = anim2.machine_state(t)
    live = track(anim2.LOCK, t) > 0.95 and anim2.ENGINE_ON <= t < anim2.ENGINE_OFF
    r = lambda v: round(v, 3)
    rows.append([r(track(anim2.L_STICK_X, t)), r(track(anim2.L_STICK_Y, t)), r(track(anim2.R_STICK_X, t)),
                 r(track(anim2.R_STICK_Y, t)), r(track(anim2.TRAVEL_L, t)), r(track(anim2.TRAVEL_R, t)),
                 r(track(anim2.LOCK, t)), r(track(anim2.THROTTLE, t)), r(anim2.engine_level(t)), int(live),
                 r(ms['sw_v']), r(ms['arm_v']), r(ms['boom_v']), r(ms['bkt_v']), r(ms['vL']), r(ms['vR']),
                 r(anim2.tscale(t)), anim2.display_state(t), anim2.shot_at(t)[1]['name']])
cols = ['lx', 'ly', 'rx', 'ry', 'tl', 'tr', 'lock', 'thr', 'eng', 'live', 'sw_v', 'arm_v', 'boom_v', 'bkt_v', 'vL', 'vR',
        'ts', 'disp', 'shot']
json.dump(dict(cols=cols, fps=anim2.FPS, rows=rows, dump_release=anim2.dump_release()), open(OUT, 'w'))
print('wrote', OUT, len(rows))
