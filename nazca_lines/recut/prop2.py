"""prop.py (the turning propeller) for the recut's scenes. usage: prop2.py <outdir> <shots> <w> <h> <spp> <threads> [every]"""
import os, sys, film2
p = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/blender/prop.py"; s = open(p).read(); s = s.replace("s[\"f\"](s[\"L\"])", "s[\"f\"](s[\"L\"])"); exec(compile(s, p, "exec"))
