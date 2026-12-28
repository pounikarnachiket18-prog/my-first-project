"""The edit: running order and lengths. Lengths of the rendered shots come from the film script; 'photo' is the real aerial photograph."""
import re, os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender", "film.py")).read()
LEN = {n: float(L) for n, L in re.findall(r'shot\("(\w+)", ([\d.]+)', _s)}; LEN["photo"] = 3.6
ORDER = "a_town b_side c_andes d_oasis e_pilot f_low g_monkey h_shock i_spider j_dog k_bird l_condor m_past n_past o_shoot photo q_mark".split(); EDL = []; _t = 0.
for n in ORDER: EDL.append((n, round(_t, 3), round(_t + LEN[n], 3))); _t += LEN[n]
END = EDL[-1][2]; AT = {n: a for n, a, b in EDL}
if __name__ == "__main__": [print(f"{a:6.2f} {b:6.2f}  {n}") for n, a, b in EDL]
