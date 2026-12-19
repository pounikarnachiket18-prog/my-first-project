import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import core
import scene_ghat_tunnel as G
core.reset(res=(270, 480), samples=4)
path, tr, ground = G.build(time_of_day="gold", n_coaches=2, trees=False, grass=False, fog=False)
for s in (230, 262, 290):
    p, t, l = path.at(s)
    row = []
    for off in (-160, -120, -80, -40, -15, 15, 40, 80, 120, 160):
        q = p + l * off
        row.append(f"{off}:{core.ground_z(q[0], q[1]):.0f}")
    print("S", s, tuple(round(v) for v in p), " ".join(row))
