"""Project base: reuses the modelling kit of the first plane film and the terrain noise of the second."""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TOP = os.path.dirname(HERE)
sys.path.insert(1, TOP + "/konkan_aviation/blender")
from kit import *
A = HERE + "/assets/"; OUT = A + "gen/"; BRAND = TOP + "/konkan_aviation/assets/brand/"; KTEX = TOP + "/khaali_jet/assets/tex/"
os.makedirs(OUT, exist_ok=True)
def mapr(k, v, a, b, c=0., d=1.): return k.node("MapRange", {"Value": v, "From Min": a, "From Max": b, "To Min": c, "To Max": d}).outputs[0]
