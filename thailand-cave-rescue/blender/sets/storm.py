"""Monsoon storm over the range: dark low cloud deck rolling in, rain curtains, flat grey light."""
import math
from lib import core, world as W, materials as M
from sets import landscape as LS

def build(dur, dark=0.0, trees=700):
    h, ter, tr = LS.build(trees=trees, res=420, tree_region=(-400, 300, -300, 500), sway=False)
    W.sway(tr, amp=4.0, rate=1.6)
    core.set_world_color((0.42 - 0.15 * dark, 0.45 - 0.15 * dark, 0.48 - 0.14 * dark), 0.55)
    s = core.light('SUN', (0, 0, 100), 0.9 - 0.4 * dark, color=(0.8, 0.85, 0.95), size=25, name="Sun")
    s.rotation_euler = (math.radians(35), 0, math.radians(160))
    W.cloud_layer(520, color=(0.32 - 0.1 * dark, 0.34 - 0.1 * dark, 0.37 - 0.1 * dark), cover=0.85, scale=0.0022, speed=(-60, -45), dur=dur, darkness=0.6, name="CloudsLow")
    W.cloud_layer(900, color=(0.5, 0.52, 0.55), cover=1.0, scale=0.001, speed=(-20, -10), dur=dur, name="CloudsHigh")
    for k, (x, y, r) in enumerate(((-500, 900, 0.2), (300, 800, -0.3), (-150, 520, 0.05), (650, 500, -0.6), (-800, 400, 0.6))):
        W.rain_sheet((x, y, -10), size=(700, 520), rot_z=r, dur=dur, density=0.45 + 0.15 * dark, name=f"RainSheet{k}")
    M.apply_haze(color=(0.4 - 0.12 * dark, 0.43 - 0.12 * dark, 0.46 - 0.12 * dark), start=120, end=3200, max_amt=0.5, strength=1.0,
                 skip=("Beam", "Clouds", "RainSheet"))
    return h
