"""The edit: shot, start and end in seconds. Every shot is used from its own second 0."""
import re, os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender", "film.py")).read()
EDL = [(n, float(a), float(b)) for n, a, b in re.findall(r'^@shot\("(\w+)", ([\d.]+), ([\d.]+)', _s, re.M)]; END = EDL[-1][2]; AT = {n: a for n, a, b in EDL}
