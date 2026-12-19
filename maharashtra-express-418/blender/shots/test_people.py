"""Lineup of the cast in their poses (neutral studio light) — model check only."""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, sky, people  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = args[0] if args else "/tmp/people.png"
view = args[1] if len(args) > 1 else "front"
who = args[2].split(",") if len(args) > 2 else ["vatsalabai", "ganpatrao", "aditya", "bapurao", "nilesh", "prakash", "sameer"]
core.reset(res=(1280, 720), samples=24)
t0 = time.time()
core.prim("plane", "floor", scale=(30, 30, 1), mat=core.simple("floor", (0.18, 0.18, 0.18), 0.8))
poses = {"vatsalabai": people.preset("reach_hand", side="L"), "ganpatrao": people.preset("cane_walk", phase=0.25),
         "aditya": people.preset("stand"), "bapurao": people.preset("hold_lantern"), "nilesh": people.preset("arm_round_shoulder"),
         "prakash": people.preset("stand"), "sameer": people.preset("stoop")}
for i, w in enumerate(who):
    x = (i - (len(who) - 1) / 2) * 0.9
    people.person(w, loc=(x, 0, 0), yaw={"front": 0, "back": 180, "side": 90}[view], pose_spec=poses.get(w),
                  with_cane=(w == "ganpatrao"))
print("build", round(time.time() - t0, 1))
sky._world((0.5, 0.5, 0.55), (0.6, 0.6, 0.62), 0.6)
sky.sun("key", 3.0, 200, 45)
core.camera(loc=(0, -7.5, 1.2), target=(0, 0, 0.95), lens=40)
core.render(out)
print("total", round(time.time() - t0, 1))
