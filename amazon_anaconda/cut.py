"""The edit: shot, start and end in seconds, read from the film script so picture and sound cannot drift apart."""
import re, os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender", "film.py")).read()
EDL = [(n, float(a), float(b)) for n, a, b in re.findall(r'^(?:@shot|ride)\("(\w+)", ([\d.]+), ([\d.]+)', _s, re.M)]; EDL.sort(key=lambda e: e[1]); END = EDL[-1][2]; AT = {n: a for n, a, b in EDL}
