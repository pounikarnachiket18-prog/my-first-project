"""The film cut to the voiceover: shot, seconds of the shot used, and where it starts under the voice."""
CUT = [("p_dive", 0., 5.2, 0.), ("b_zinda", 0., 2.6, 5.05), ("c_rain", 0., 3.2, 7.4), ("a_smash", 0., 2.1, 11.7), ("d_swept", .2, 2.2, 13.6), ("e_tree", 0., 2.8, 15.25), ("v_tip", 0., 1.6, 17.45), ("f_teach", 0., 3.4, 18.9), ("g_over", .4, 2.4, 22.85),
 ("t_wait", 0., 2.1, 24.4), ("s_cal", 0., 5.75, 26.25), ("i_knit", .3, 2.4, 32.0), ("j_walk", 0., 2.4, 33.6), ("k_fifty", 0., 3., 35.5), ("u_old", 0., 2.7, 38.4), ("l_under", 0., 3.2, 41.0), ("m_age", 0., 2.4, 43.9), ("n_pull", 0., 5.2, 45.7)]
from fast_open import new
CUT = [("p_dive", 0., 4.5, 0.), ("b_zinda", 0., 2.0, 3.2)] + [(n, a, b, new(t)) for n, a, b, t in CUT[2:]]                    # the quicker opening
END = new(51.2); TO = [c[3] for c in CUT[1:]] + [END]; AT = {n: t for n, _, _, t in CUT}; EDL = [(c[0], c[3], e) for c, e in zip(CUT, TO)]
