"""Shot 5: a flat satellite picture rises into real relief; contour lines sweep; every rivulet joins one river (Dudh Koshi)."""
from rig import *
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);R=Real();NF=135;pr=[];Z0=3000.
def extra(m,hs,sp,uv,bh,R,_):
    r=river_nodes(m,R);v=[m.N('ShaderNodeValue') for _ in range(5)];pr.extend(v);h=m.attr("h0");on=m.smooth(m.math('SUBTRACT',r[1],v[0].outputs[0]),0.,.10);wv=m.math('POWER',m.math('FRACT',m.math('ADD',m.math('MULTIPLY',r[1],9.),v[1].outputs[0])),4.)
    e=m.math('MULTIPLY',m.math('MULTIPLY',r[0],on),m.math('ADD',1.0,m.math('MULTIPLY',wv,4.)))
    q=m.math('ABSOLUTE',m.math('SUBTRACT',m.math('FRACT',m.math('DIVIDE',h,200.)),.5));w=m.math('MULTIPLY',m.smooth(q,.455,.485),1.);bnd=m.math('SUBTRACT',1.,m.smooth(m.math('ABSOLUTE',m.math('SUBTRACT',h,v[2].outputs[0])),350.,900.));k=m.math('MULTIPLY',m.math('MULTIPLY',w,bnd),v[3].outputs[0])
    b=m.bsdf(m.mix(m.math('MULTIPLY',v[4].outputs[0],.55),hs,m.mix(.82,hs,(.02,.05,.07))),.95,bh,.7,1.,spec=.1);c=m.mix(m.math('MINIMUM',k,1.),(.10,.62,1.),(1.,.78,.42));m.L(c,b.node.inputs['Emission Color']);m.L(m.math('ADD',m.math('MULTIPLY',e,1.25),m.math('MULTIPLY',k,2.2)),b.node.inputs['Emission Strength']);return m.done(b,None)
m=real_mat(R,None,(-25000,-3500,-21000,3500),1,1.35,1.,1.2,1.,extra);x0,x1,y0,y1=-26000,14500,-20500,22000
def pat(n,a,b,c,d,st_,hole=None):
    o=R.patch(n,a,b,c,d,st_,m,hole);v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get("co",v);v=v.reshape(-1,3);q=o.data.attributes.new("h0",'FLOAT','POINT');q.data.foreach_set("value",v[:,2]);o.location[2]=0;o.data.vertices.foreach_set("co",(v-[0,0,Z0]).astype(np.float32).ravel());return o
O=[pat("n",-24500,-4000,-20400,3000,1)];R.C=None
SUN=(30,300);sky(SUN[0],SUN[1],.09,5.2,(1,.88,.72));sd=sundir(*SUN);cam=camera((0,0,0),(0,1,0),24,600000);cam.data.clip_start=10
KF=[0,30,70,135];P=track(KF,[(-14500,-9000,21000),(-14500,-13000,19000),(-15000,-20500,9500),(-16400,-17500,3300)],12,NF);A=track(KF,[(-14300,-8000,0),(-14300,-8500,0),(-14300,-8500,900),(-15200,-6500,1100)],12,NF)
def frame(f):
    e=max(.004,ss((f-14)/40)*1.15)
    for o in O:o.scale=(1,1,e)
    look(cam,P[f],A[f],.12*math.sin(f/135*math.pi));pr[0].outputs[0].default_value=2.6*(1-ss((f-44)/62))-.12;pr[1].outputs[0].default_value=f/30*1.3;pr[2].outputs[0].default_value=2300+5200*ss((f-22)/60);pr[3].outputs[0].default_value=ss((f-20)/8)*(1-ss((f-84)/16));pr[4].outputs[0].default_value=ss((f-40)/30)
def post(rgb,z,c,Rm,fl,f):
    k=ss((f-26)/40);rgb=np.where((z>5e5)[...,None],np.array([.018,.03,.055]),rgb);return shade_haze(rgb,z,c,Rm,fl,0,scale=60000/(k+.02),hs=2500,sun=sd,col=(.26,.38,.58)),dict(expo=.25,sat=1.12,con=1.08,bloom=.16)
loop(frame,post,NF,cam)
