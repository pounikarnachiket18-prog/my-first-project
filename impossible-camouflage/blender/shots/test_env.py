import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.core import *; from lib import nature as N, ship as S
what,out=sys.argv[1:3]; reset(); sky(); sun(46,-150); set_haze(520)
if what=='ship':
    S.build(); N.ocean(wake=S.wake_fn()); camera((36,-44,15),(0,0,9.5),42)
if what=='camo':
    K=S.build(sails=False); S.camouflage(K); N.ocean(wake=S.wake_fn(speed=.7)); camera((30,-50,26),(0,0,6),38)
if what=='island':
    i=N.Island(); N.ocean(shallow=[i.shelf()],near=(0,-40)); camera((14,-165,52),(0,0,16),40)
render(out,360,640,8)
