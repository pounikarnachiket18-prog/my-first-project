"""extra CC0 Poly Haven models for this film (into ../indian-courtroom/assets, git-ignored)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "indian-courtroom", "tools"))
from fetch_polyhaven import one
from concurrent.futures import ThreadPoolExecutor as T
with T(9) as x: print("\n".join(x.map(one, [("m", n) for n in "brass_pot_01 brass_pot_02 brass_pan_01 metal_stool_01 vintage_suitcase security_camera_01 plastic_broom power_box_01 wooden_stool_01".split()])))
