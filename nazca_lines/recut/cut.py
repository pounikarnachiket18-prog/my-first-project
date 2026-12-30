"""The recut's running order. Times are those of the recording as it was sent; voice.py says where they are in the 40 second version (voice.json)."""
import json, os
from voice import new as _new
_J = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/voice.json")); new = lambda t: _new(t, _J)
SCENES = [("ha_monkey", 0), ("hb_town", 4.344), ("hd_low", 5.90), ("he_wide", 7.719), ("hf_monkey", 12.72), ("hg_spider", 13.45), ("hh_bird", 14.15), ("hi_lines", 15.10), ("hj_condor", 17.334), ("hk_pilot", 19.814), ("hl_people", 21.152), ("hm_above", 24.341),
          ("hn_clear", 27.942), ("ho_rope", 32.742), ("hp_sun", 37.758), ("photo", 42.584), ("hq_look", 45.062), ("hr_gods", 46.656), ("hs_water", 47.851), ("ht_dog", 48.896), ("hu_end", 51.538)]
END = 40.0; _T = [0.] + [round((new(t) - .04) * 30) / 30 for _, t in SCENES[1:]] + [END]
EDL = [(n, a, b) for (n, _), a, b in zip(SCENES, _T, _T[1:])]; AT = {n: a for n, a, b in EDL}; LEN = {n: b - a for n, a, b in EDL}
if __name__ == "__main__": [print(f"{a:6.2f} {b:6.2f} {b - a:5.2f}  {n}") for n, a, b in EDL]
