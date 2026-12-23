"""Phase 3 approval frames. usage: style.py <shot> <out.png> [w h samples threads]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.core import *; from lib import nature as N, ship as S, props as P; from lib.people import cast
what,out=sys.argv[1:3]; w,h,spp,th=[int(x) for x in (sys.argv[3:7] or (1080,1920,48,2))]
reset()
def day(az=38, el=44, hz=620): sky(); sun(el, az); set_haze(hz)
def crew(spec):
    for n,loc,yaw,e,kw in spec: p=cast(n,e); p.pose(**kw); p.place(loc,yaw)
def dress(K, seed=2):
    """Working hands across the decks (world = ship space)."""
    rng=random.Random(seed); D=S.deckz
    pts=[('sailor_mack',-6.6,-2.9,-30),('sailor_joe',-2.5,-3.1,-80),('sailor_eli',1.2,-3.0,20),('sailor_sam',4.8,-3.2,-40),('sailor_gus',8.6,-2.9,60),('sailor_ben',11.6,-2.2,-10),('sailor_eli',15.4,-1.3,-20),('navigator',-12.2,-1.7,-60),('senior',-15,-2.4,-20),('sailor_mack',-17.6,-2.2,30),('sailor_joe',3,2.3,120),('sailor_ben',-3.4,1.9,200)]
    for n,x,y,yaw in pts: p=cast(n,rng.choice(['calm','happy','talk','stern'])); p.pose(hr=(.36,-.12,rng.uniform(.6,1.35)),hl=(-.34,-.15,rng.uniform(.55,.9))); p.place((x,y,D(x)),yaw)
if what=='captain':
    day(-28,46); set_haze(900); K=S.build(); N.ocean(); D=S.deckz; x=-5.9
    c=cast('captain','stern'); c.pose(hl=(-.36,-.02,.66),hr=(.30,-.26,.92),head=(0,0,5)); c.place((x,-.1,D(x)),84); P.spyglass(c,'r',(.35,-.6,.8))
    crew([('sailor_ben',(x-1.5,-1.55,D(-7)),72,'calm',{}),('navigator',(x-1.45,1.15,D(-7)),100,'talk',dict(hr=(.3,-.25,.85)))])
    camera((x+3.75,-.5,D(x)+1.28),(x,-.06,D(x)+1.16),39,3.6,2.4)
if what=='sailors':
    day(-24,44); K=S.build(); N.headland((-14,95),46,28,3,.9); N.ocean(shallow=[(-14,95,56)]); x=.75; z=S.deckz(x)
    a=cast('sailor_mack','smirk'); a.pose(hr=(.34,-.16,1.0),hl=(-.40,-.02,.72)); a.place((x-.92,.75,z),10)
    b=cast('sailor_ben','cheer'); b.pose(hr=(.56,-.10,1.40),hl=(-.32,-.2,.80)); b.place((x,.30,z),0); P.branch_in_hands(b,'l',.5)
    c=cast('sailor_joe','happy'); c.pose(hl=(-.34,-.18,.9),hr=(.36,-.10,.62),head=(0,0,-10)); c.place((x+.95,.8,z),-10)
    camera((x+.05,-3.95,z+1.32),(x+.02,.6,z+1.12),33,4.35,2.8)
if what=='ship':
    day(12,40,1100); K=S.build(); dress(K); N.headland((-75,150),60,36,5); N.headland((40,260),50,30,8,.6); N.ocean(wake=S.wake_fn(),shallow=[(-75,150,74),(40,260,60)]); camera((69,-66,21),(5.4,0,7.6),39)
if what=='camo':
    day(8,46,900); K=S.build(sails=False,struck=True,on=False); S.camouflage(K); N.headland((-78,92),46,28,5); N.headland((20,230),46,26,8,.7); N.ocean(shallow=[(-78,92,58),(20,230,56),(0,0,36)]); camera((60,-80,40),(-3,4,5.5),42)
if what=='island':
    from lib import realisland as RI
    sky('#3f7fc0','#cfe2ea',.50,1.,seed=3); sun(42,-42,5.2,'#fff0d4',.6); set_haze(9000,'#bcd8ea'); K=S.build(); K['root'].location=(8,-250,0); K['root'].rotation_euler=(0,0,R(112))
    RI.build(wake=S.wake_fn(8,-250,112,.6)); camera((95,-800,205),(2,0,40),42)
if what=='falls':
    from lib import realisland as RI
    sky('#3f7fc0','#cfe2ea',.50,1.,seed=3); sun(46,-38,5.2,'#fff0d4',.6); set_haze(5000,'#bcd8ea'); K=S.build(); K['root'].location=(-6,-95,0); K['root'].rotation_euler=(0,0,R(108))
    RI.build(wake=S.wake_fn(-6,-95,108,.5)); camera((34,-262,30),(0,0,44),36)
if what=='japan':
    sky('#28344f','#8a6a6a',.6,.10); set_haze(1e6); P.command_room()
    c=cast('jp_commander','stern'); c.expr('stern',(0,-.6)); c.pose(hr=(.20,-.50,.97),hl=(-.40,-.05,.66),lean=(6,0,0),head=(4,0,4)); c.place((-.12,.95,0),0)
    o=cast('jp_officer','talk'); o.expr('talk',(-.8,-.3)); o.pose(hl=(-.30,-.30,.98),hr=(.32,-.05,.62),head=(0,0,-8)); o.place((1.02,.98,0),-22)
    s=cast('jp_scout','calm'); s.expr('calm',(.8,-.4)); s.pose(hr=(.28,-.32,.95),head=(0,0,8)); s.place((-1.10,1.0,0),20)
    area((-1.6,-3.2,3.0),(0,.6,1.1),2.2,130,'#7fa6d8'); area((0,-2.8,1.6),(0,.9,1.35),1.6,48,'#ffd9b0')
    camera((.14,-3.45,1.98),(.0,.6,1.34),31)
render(out,w,h,spp,th)
