"""The football field in late-afternoon sun (S08-S10), with the karst range behind."""
import math
from lib import core, world as W, materials as M
from sets import landscape as LS

def build(sun_elev=11, sun_from=90, trees=700, haze=True):
    h, ter, tr = LS.build(trees=trees, res=180, tree_region=(-260, 260, -200, 420), sway=True)
    s = LS.sun(elev=sun_elev, azim=sun_from, energy=8.0, sky_strength=0.2)
    W.cloud_layer(900, color=(0.98, 0.86, 0.72), cover=0.3, dur=12, speed=(10, 2))
    return h, s

def finish(haze=True):
    if haze: M.apply_haze(color=(0.85, 0.68, 0.5), start=80, end=2600, max_amt=0.65, strength=0.26)
