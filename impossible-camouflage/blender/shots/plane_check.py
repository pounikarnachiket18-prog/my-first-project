"""Turnaround of the recon plane: top, underside, side."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.core import *; from lib import nature as N; from lib.stage import *
reset(); day(); g=N.plane((0,0,20)); g2=N.plane((0,0,20),(0,0,90)); V=[((4,-9,29),0),((3,-10,13),0),((2,-13,21.5),1)]; c=camera(V[0][0],(0,0,20),30)
def f(t): i=int(round(t*30)); aim(c,V3(V[i][0]),V3((0,0,20))); [setattr(o,'hide_render',V[i][1]==1) for o in g.children_recursive]; [setattr(o,'hide_render',V[i][1]==0) for o in g2.children_recursive]
V3=Vector
run(f,sys.argv[1],range(3),324,576,6,2)
