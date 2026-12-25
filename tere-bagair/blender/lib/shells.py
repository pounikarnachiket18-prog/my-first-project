"""Fireworks cue sheet for lib/fireworks.py. Picture only: the film carries the song and no sound effects.
(film time of the burst, shot, x, y, size, kind, colours, loudness). x, y: place in the frame, -1..1. size: radius as a part of half the frame height.
Kinds: peony (round), willow (long golden trails), ring, crackle (stars that burst again as crackling sparks)."""
G, R, T, V_, E, W, O = "#ffb648", "#ff4f86", "#36d6e0", "#9a6bff", "#4fe08a", "#fff0d2", "#ff7a2e"
CUE = [
 # the opening: the sky is already bursting on the first frame, the biggest one takes her away
 (-.42, "S00", -.62, .64, .40, "willow", (G, G), 0), (-.12, "S00", .64, .74, .38, "peony", (R, W), 0), (.03, "S00", .10, .90, .30, "peony", (T, W), 1.), (.42, "S00", -.70, .82, .28, "ring", (V_, W), .7), (.72, "S00", .55, .62, .36, "crackle", (O, G), .9), (1.02, "S00", -.55, .66, .32, "peony", (E, G), .85), (1.42, "S00", .06, .78, .60, "willow", (G, W), 1.),
 # the dance: a burst on every beat of her turn, a volley as it ends
 (91.02, "S39", -.62, .62, .34, "willow", (G, G), .9), (91.62, "S39", .60, .74, .36, "peony", (R, W), 1.), (91.92, "S39", -.30, .86, .22, "ring", (T, W), .7), (92.23, "S39", -.70, .60, .36, "crackle", (G, W), 1.),
 (92.53, "S39", .72, .42, .24, "peony", (V_, T), .75), (92.83, "S39", .18, .88, .34, "peony", (E, G), .9), (93.13, "S39", -.74, .80, .26, "ring", (R, W), .7), (93.43, "S39", .66, .72, .40, "crackle", (O, G), 1.), (93.74, "S39", -.52, .66, .34, "peony", (T, V_), .9),
 (94.04, "S39", .05, .84, .46, "willow", (G, W), 1.), (94.12, "S39", -.80, .44, .26, "peony", (R, O), .8), (94.20, "S39", .82, .50, .26, "peony", (V_, R), .8),
 (94.00, "S40", -.60, .62, .30, "willow", (G, W), 0), (94.72, "S40", .62, .70, .30, "crackle", (R, G), .8), (95.33, "S40", -.62, .48, .32, "peony", (T, W), .8), (95.93, "S40", .50, .30, .30, "peony", (G, O), .8), (96.24, "S40", -.55, .10, .24, "ring", (V_, W), .55), (96.54, "S40", .10, .55, .34, "crackle", (G, W), .8), (97.05, "S40", -.60, .62, .30, "peony", (E, W), .7),
 (97.20, "S41", -.62, .52, .30, "willow", (G, G), .3), (98.35, "S41", .66, .66, .28, "peony", (R, W), .45), (99.40, "S41", -.68, .30, .28, "peony", (T, W), .4),
 (99.85, "S42", -.62, .72, .22, "willow", (G, W), .4), (100.70, "S42", .66, .80, .24, "peony", (R, W), .6), (101.30, "S42", -.66, .46, .24, "crackle", (G, W), .7), (101.90, "S42", .70, .40, .22, "peony", (T, V_), .6), (102.50, "S42", -.30, .82, .26, "peony", (V_, R), .6), (102.95, "S42", .62, .62, .26, "willow", (G, G), .6),
 (103.14, "S43", -.62, .60, .22, "peony", (R, W), .7), (103.74, "S43", .70, .72, .22, "crackle", (G, W), .6), (104.35, "S43", -.70, .84, .16, "ring", (T, W), .4), (104.95, "S43", .60, .52, .22, "willow", (G, G), .5),
 (105.40, "S44", -.66, .62, .26, "peony", (G, W), .3), (106.30, "S44", .70, .50, .26, "peony", (R, W), .35), (107.30, "S44", -.05, .74, .26, "willow", (G, W), .35),
 (109.90, "S45", -.62, .80, .15, "peony", (G, W), .5), (110.50, "S45", .60, .84, .15, "crackle", (R, G), .6), (111.10, "S45", -.34, .72, .13, "peony", (T, W), .55), (111.55, "S45", .30, .74, .14, "peony", (V_, R), .6), (111.90, "S45", -.74, .74, .14, "crackle", (O, G), .7), (112.20, "S45", .76, .72, .15, "willow", (G, W), .75), (112.45, "S45", .02, .86, .18, "willow", (G, W), .9), (112.62, "S45", -.46, .84, .15, "peony", (R, W), .8), (112.70, "S45", .48, .86, .15, "peony", (E, G), .8)]
RISE = .85
