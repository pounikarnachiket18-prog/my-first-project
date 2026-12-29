"""The cut: (shot, seconds, grade, someone speaks on screen). Seconds follow the timed script and move when the real voices arrive."""
CUT = [('alone', 3.3, 'dusk', 0), ('hunt45', 3.2, 'gold', 0), ('cargo', 3.3, 'gold', 0), ('glassview', 2.8, 'gold', 0), ('how', 5.0, 'dusk', 1), ('nutdown', 5.4, 'dusk', 1), ('walnuts', 4.2, 'gold', 0), ('idea', 3.4, 'dusk', 1), ('warned', 3.7, 'dusk', 1), ('rowin', 3.4, 'dusk', 0),
 ('dig', 2.0, 'dusk', 0), ('clang', 2.2, 'dusk', 0), ('hide', 2.9, 'dusk', 1), ('pastus', 1.8, 'dusk', 0), ('driver', 4.0, 'dusk', 0), ('setit', 2.6, 'dusk', 0), ('wire', 4.7, 'dusk', 1), ('dash', 1.6, 'dusk', 0), ('second', 3.0, 'dusk', 0), ('row_', 2.9, 'dusk', 1),
 ('wheel', 2.3, 'dusk', 0), ('bang', 2.6, 'dusk', 0), ('sky_', 2.0, 'dusk', 0), ('glow', 2.0, 'dusk', 0), ('seven', 3.4, 'gold', 1), ('eight', 2.6, 'gold', 1), ('patch_', 4.3, 'gold', 0), ('home', 4.0, 'gold', 0)]
if __name__ == '__main__': [print(*c) for c in CUT]
