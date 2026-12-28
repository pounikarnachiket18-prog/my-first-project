"""DUR = length each shot was animated for (its motion is tied to this; frames past the end simply carry on).
SEQ = how long each shot runs in the film, cut to the recorded Hindi voice (58.5 s): CUT holds the last frame number of each shot at 24 fps.
LEAD = frames of river before shot 1's own frame 0 (rendered as frames -36 to -1), for the spoken "सोचना ज़रा"."""
LEAD = 36
DUR = {'1_stones': 5.2, '2_washaway': 4.8, '3a_portal': 2.8, '3_tunnel': 4.2, '4a_closing': 3.2, '4_river_turns': 4.3, '5_dry_bed': 5.2, '6_rising': 4.8, '7_pressure': 4.0, '8a_gate': 2.2, '8_lake': 4.3, '9a_turbine': 2.0, '9_city': 5.5}
CUT = dict(zip(DUR, (LEAD + c for c in (143, 278, 350, 458, 527, 602, 728, 871, 984, 1033, 1162, 1214, 1380))))
SEQ = [(k, (b - a) / 24) for k, a, b in zip(DUR, [0, *CUT.values()], CUT.values())]
