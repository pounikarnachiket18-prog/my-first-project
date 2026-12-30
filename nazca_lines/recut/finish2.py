"""finish.py of the first film, grading the recut's scenes. usage: RIFE=<model> [PROP=<dir>] finish2.py <framedir> <clipdir> <photo> [shots]"""
import os, sys
p = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/finish.py"; s = open(p).read(); a, b = s.index("WARM = dict("), s.index("PR = os.environ"); G = (1., 1.10); C_ = (1.015, 1.10); P_ = (1.035, 1.20)
s = s[:a] + "WARM = " + repr(dict(hb_town=G, hs_water=(1., 1.12), hk_pilot=C_, hq_look=C_, hl_people=P_, hm_above=P_, hn_clear=(1.055, 1.22), ho_rope=(1.05, 1.22), hr_gods=(1.085, 1.18))) + "\n" + s[b:]; assert s.count("WARM.get(n[0], (1.02, 1.12))") == 1; s = s.replace("WARM.get(n[0], (1.02, 1.12))", "WARM.get(n, (1.045, 1.22))")
exec(compile(s, p, "exec"))
