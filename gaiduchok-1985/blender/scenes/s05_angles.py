"""Storyboard previews: other camera positions in the same street. s05_angles.py pct spp"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s05_street as S
A = {'1A': ((0, -12, 12.5), (0, 60, 3), 24, 60, 0), '1B': ((-4.2, 14.6, .42), (-2.6, 20, 1.35), 28, 3.4, 4), '1C': ((-3.0, 36.4, 1.6), (10.4, 36.4, 2.7), 28, 13, 4), '5B': ((-4.6, 18.9, 1.55), (-8.8, 21.7, 1.75), 28, 5, 4), '5C': ((5.4, 30, 1.6), (8.5, 62, 4.5), 28, 20, 5.6)}
sc, M = S.build(); S.light(sc)
for k, v in A.items(): S.camera(sc, *v); S.render(sc, f'renders/tmp/ang_{k}.exr', int(sys.argv[1]), int(sys.argv[2]))
