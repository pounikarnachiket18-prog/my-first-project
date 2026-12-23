"""Phase 4: 10-second moving test. usage: anim_test.py <deck|aerial> <outdir> <f0> <f1> <step> [w h spp threads]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.core import *; from lib import refisland as RF, ship as S, props as P; from lib.stage import *
what,out=sys.argv[1:3]; f0,f1,st=[int(x) for x in sys.argv[3:6]]; w,h,spp,th=[int(x) for x in (sys.argv[6:10] or (540,960,6,2))]
reset(); day(); RF.v_island(); RF.far_islets(); RF.sea(); cam=camera((0,0,0),(0,1,0),35)
if what=='deck':        # 0.0-4.2 s: captain points out the island; crew at work around him
    ship=Ship((2,-105),84); cap=crew(ship,'captain',7.3,-.75,-90,'stern'); ben=crew(ship,'sailor_ben',5.6,1.35,0); joe=crew(ship,'sailor_joe',9.3,1.15,-60); mack=crew(ship,'sailor_mack',9.2,-2.6,0); eli=crew(ship,'sailor_eli',3.4,-1.6,0)
    P.spyglass(cap,'l',(-.2,-.5,.8)); br=P.branch_in_hands(mack,'r',.5)
    cam.parent=ship.root; cam.data.lens=25; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=5.6
    def shot(t):
        ship.at((2+.25*t,-105+2.4*t),t)
        k=ease(t,.9,1.5)-ease(t,3.3,3.9); idle(cap,t,1,hl=(-.30,-.24,.86),hr=mixv((.36,-.06,.64),(.92,.10,1.34),k),head=(0,0,24*k)); face(cap,'talk' if .9<t<3.2 and (t*7)%2<1.15 else 'stern',(.7,.2) if .8<t<2.2 else (0,0),blinks(t,2))
        cap.place((7.3,-.75,S.deckz(7.3)),-90)
        idle(ben,t,4,hr=(.30,-.12,mixv((0,0,.66),(0,0,1.5),0)[2]+.9*(ease(t,2.3,2.7))),head=(0,0,-30)); ben.place((6.75,.62,S.deckz(6.75)),-50-75*ease(t,1.3,1.9)); face(ben,'cheer' if t>2.2 else 'calm',(0,0),blinks(t,5))
        pull=.5+.5*math.sin(t*3.3); idle(joe,t,7,hl=(-.10,-.34+.12*pull,.92+.05*pull),hr=(.10,-.42+.16*pull,1.06-.04*pull)); face(joe,'stern',(0,0),blinks(t,1))
        walk(mack,t,(9.0,-3.3),180,.92,.44,carry=((-.20,-.27,.93),(.22,-.27,.90))); face(mack,'happy',(0,0),blinks(t,3)); br.location=(.0,-.34,.80)
        walk(eli,t,(8.15,3.0),0,.9,.44,phase=.3); face(eli,'talk',(0,0),blinks(t,6))
        bpy.context.view_layer.update(); a=joe.root.matrix_world@joe.hands['r']; rope(a,ship.root.matrix_world@Vector((10.3,.45,S.deckz(10.3)+3.4)))
        q=t/4.2; aim(cam,Vector((3.75+.4*q,-.15-.2*q,S.deckz(3.6)+1.5)),Vector((7.3,-.28,S.deckz(7)+1.30+.08*q))); cam.data.dof.focus_distance=3.4-.4*q
else:                   # 4.2-10 s: the ship slips into the V
    ship=Ship((2,-120),84); 
    for i,(n,x,y,yaw) in enumerate((('captain',-10.2,-1.2,60),('sailor_mack',-5.5,2.6,150),('sailor_joe',1.5,-3,40),('sailor_eli',6,2.7,120),('sailor_sam',12,-1.5,60),('sailor_gus',15.5,.8,90))): crew(ship,n,x,y,yaw)
    def shot(t):
        u=t-4.2; q=u/5.8; e=ease(q,0,1); ship.at((1+.6*u,-118+8.5*u),t,.8)
        aim(cam,Vector((-34+52*e,-196+6*e,30+88*e)),Vector((15-14*e,-84+82*e,8-4*e))); cam.data.lens=37
if os.environ.get('NOSWAY'):
    for g in bpy.data.node_groups:
        for n in g.nodes:
            if n.bl_idname=='GeometryNodeInputSceneTime': g.nodes.remove(n); break
if os.environ.get('CLAY'): bpy.context.view_layer.material_override=mat('clay','#888888',.1)
if os.environ.get('CAPN'):    # fewer noise octaves: invisible at this distance, much cheaper
    for t in [m.node_tree for m in bpy.data.materials if m.node_tree]+[bpy.context.scene.world.node_tree]:
        for n in t.nodes:
            if n.bl_idname=='ShaderNodeTexNoise': n.inputs['Detail'].default_value=min(n.inputs['Detail'].default_value,3)
if os.environ.get('FASTDN'): bpy.context.scene.cycles.denoising_quality='FAST'; bpy.context.scene.cycles.denoising_prefilter='FAST'
if os.environ.get('NOSHIP'):
    for o in ship.root.children_recursive: o.hide_render=True
if os.environ.get('NOTREES'):
    for o in bpy.data.objects:
        if any(m.type=='NODES' for m in o.modifiers): o.hide_render=True
run(shot,out,range(f0,f1,st),w,h,spp,th)
