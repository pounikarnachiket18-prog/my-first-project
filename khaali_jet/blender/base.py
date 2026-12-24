"""Project base: reuses the modelling kit from the plane film, adds this film's paths and snow materials."""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KON = os.path.join(os.path.dirname(HERE), "konkan_aviation")
sys.path.insert(1, KON + "/blender")
from kit import *
import kit
A = HERE + "/assets/"; TX = A + "tex/"; OUT = A + "gen/"; BRAND = KON + "/assets/brand/"
os.makedirs(OUT, exist_ok=True)

def pbr(k, name, scale, vec=None, proj='BOX', nor=.6, rough=True):
    """Box-projected Poly Haven set in object (or given) coordinates; scale = repeats per metre."""
    v = k.scale(vec or k.coord("Object"), scale)
    d = k.tex(TX + name + "_diff.jpg", vec=v, proj=proj).outputs[0]
    if rough and os.path.exists(TX + name + "_rough.jpg"): k.rough(k.tex(TX + name + "_rough.jpg", True, v, proj).outputs[0])
    if nor and os.path.exists(TX + name + "_nor.jpg"): k.bump(k.tex(TX + name + "_diff.jpg", True, v, proj).outputs[0], nor, .02)
    return d
def snowcap(k, col, lo=.45, hi=.75, scale=1.2, amount=1.):
    """Snow settled on upward faces, broken up by noise."""
    z = k.node("SeparateXYZ", {0: k.node("NewGeometry").outputs["Normal"]}).outputs[2]
    n = k.math('MULTIPLY', k.math('SUBTRACT', k.noise(scale, 4, k.pos()), .5), .5)
    f = k.node("MapRange", {"Value": k.math('ADD', z, n), "From Min": lo, "From Max": hi}).outputs[0]
    return k.mix(k.math('MULTIPLY', f, amount), col, (.86, .90, .96, 1))
def mapr(k, v, a, b, c=0., d=1.):
    return k.node("MapRange", {"Value": v, "From Min": a, "From Max": b, "To Min": c, "To Max": d}).outputs[0]
