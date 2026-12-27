"""Shot 9: macro. Soaked hillside soil, rain hammering, a crack tears open and the camera drops into it. Units: 1 = 10 cm."""
from gorge import *
from terrain import _perlin
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);s.cycles.max_bounces=5;NF=90;r=np.random.default_rng(21);n,k=1000,760;c=.05;xs=(np.arange(k)-k/2)*c;ys=np.arange(n)*c;xx,yy=np.meshgrid(xs,ys);P=lambda q:_perlin(n,k,c/q,r.uniform(0,6.28,(256,256)))
Z=.30*yy+P(14)*1.6+P(5)*.65+np.abs(P(2.1))*.75+np.abs(P(.9))*.34+P(.4)*.12+P(.17)*.05
pa=22+np.interp(np.arange(k),np.arange(0,k,12),np.cumsum(r.normal(0,.55,len(range(0,k,12)))))+1.4*np.sin(xs/4.1);pa+=gaussian_filter(r.normal(0,1,k),3)*.9;pa=gaussian_filter(pa,9)+gaussian_filter(r.normal(0,1,k),2.5)*.22;wv=np.clip(.75+.35*np.sin(xs/3.7)+gaussian_filter(r.normal(0,1,k),5)*1.2,.25,2);wv=gaussian_filter(wv,14)
br=[]
for x0,dr,ln in((-5,.8,8),(4,-1.,9),(10,.7,6),(-12,-.7,7)):i0=int((x0-xs[0])/c);b=pa[i0]+dr*(xs-x0)*.9+gaussian_filter(r.normal(0,1,k),5)*2.;br.append((b,np.where(xs>x0,np.clip(1-(xs-x0)/ln,0,1),0)*.35))
edge=P(1.6)*.30+P(.5)*.08;clod=np.abs(P(1.1))*2.6+np.abs(P(.45))*1.1
def surf(o):
    cr=np.clip((wv[None]*o-np.abs(yy-pa[None]-edge))/.75,0,1)
    for b,w in br:cr=np.maximum(cr,np.clip((w[None]*o-np.abs(yy-b[None]-edge*.7))/.55,0,1))
    drop=np.where(yy<pa[None],1.5*o*np.clip(1-(pa[None]-yy)/26,0,1),0);return Z-(cr**1.25*(9+edge*5)-cr*(1-cr)*4*clod)-drop,cr
WN=np.abs(P(3.2))*2.4+np.abs(P(1.2))*1.5+P(.45)*.6+P(.2)*.25;WX=P(2.2)*1.2+P(.7)*.6
z0,_=surf(0);SO=grid_mesh("soil",xs,ys,z0,None,{'cr':z0*0});m=Mat("Soil");a=m.noise(.35,6,.65);b=m.noise(3.2,7,.72);cr=m.attr('cr');col=m.mix(m.smooth(m.math('ADD',m.math('MULTIPLY',a,.5),m.math('MULTIPLY',b,.5)),.36,.64),(.036,.021,.012),(.150,.090,.050));mo=m.smooth(m.noise(.16,6,.6,None,1.),.56,.64);col=m.mix(m.math('MULTIPLY',mo,m.math('SUBTRACT',1.,m.smooth(cr,.0,.06))),col,m.mix(b,(.020,.040,.010),(.085,.130,.030)));col=m.mix(m.math('MULTIPLY',cr,.55),col,(.045,.022,.012));ro=m.math('ADD',.22,m.math('MULTIPLY',m.smooth(a,.42,.6),.5));SO.data.materials.append(m.done(m.bsdf(col,ro,b,.7,.12,spec=.6),None))
zq=lambda x,y,Q:Q[np.clip((y/c).astype(int),0,n-1),np.clip(((x-xs[0])/c).astype(int),0,k-1)]
rc=rocks_collection("Peb",((.13,.115,.10),(.42,.37,.31)),None,6);N=2600;px,py=r.uniform(-18,18,N),r.uniform(1,48,N);ps=np.minimum(.07*(1-r.random(N))**-.6,.75);PB=scatter("peb",np.stack([px,py,zq(px,py,z0)+ps*.15],1),ps,rc,3.)
# grass blades
gm=Mat("Grass");gi=gm.N('ShaderNodeObjectInfo').outputs['Random'];gm.done(gm.bsdf(gm.mix(gi,(.045,.10,.015),(.20,.27,.05)),.45,spec=.5),None);gc=bpy.data.collections.new("G")
for q in range(4):
    v=[];fa=[];rr=np.random.default_rng(q)
    for _ in range(11):
        th=rr.uniform(0,6.28);L=rr.uniform(1.4,3.4);lean=rr.uniform(.2,1.1);w=.045;d=np.array([math.cos(th),math.sin(th)]);b0=len(v);o=rr.normal(0,.16,2)
        for t in np.linspace(0,1,7):p=o+d*lean*L*t**2*.6;h=L*(t-.28*lean*t**2.5);e=np.array([-d[1],d[0]])*w*(1-t**1.6);v+= [(*(p+e),h),(*(p-e),h)]
        fa+=[(b0+2*i,b0+2*i+1,b0+2*i+3,b0+2*i+2) for i in range(6)]
    me=bpy.data.meshes.new("g%d"%q);me.from_pydata(v,[],fa);me.materials.append(bpy.data.materials["Grass"]);o=bpy.data.objects.new("g%d"%q,me);gc.objects.link(o)
N2=1500;pc_=float(np.interp(1.,xs,pa));gx,gy=r.uniform(-18,18,N2*4),r.uniform(1,49,N2*4);keep=zq(gx,gy,gaussian_filter(P(6),3))>.05;gx,gy=gx[keep][:N2],gy[keep][:N2];ok=(np.abs(gy-np.interp(gx,xs,pa))>1.6)&~((gy<np.interp(gx,xs,pa))&(np.abs(gx-(.3-(pc_-gy)*.45))<5.5+r.random(len(gx))*2.5));gx,gy=gx[ok],gy[ok];GR=scatter("gr",np.stack([gx,gy,zq(gx,gy,z0)-.05],1),r.uniform(.5,1.15,len(gx)),gc,.25)
# splashes + clods falling in
wd=Mat("Dr");wd.done(wd.bsdf((.75,.82,.88),.05,spec=1.),None);me=bpy.data.meshes.new("sp");bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1);bm.to_mesh(me);bm.free();me.materials.append(bpy.data.materials["Dr"]);dc=bpy.data.collections.new("D");do=bpy.data.objects.new("sp",me);dc.objects.link(do);ns=2400;us=r.random((ns,8));SP=scatter("spl",np.zeros((ns,3)),np.zeros(ns),dc)
nc=260;uc=r.random((nc,5));cx_=r.uniform(-12,12,nc);CL=scatter("clod",np.zeros((nc,3)),np.zeros(nc),rc,3.)
storm_sky(.75,3.6);cam=camera((0,0,0),(0,1,0),24,2000);cam.data.clip_start=.02;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=.9
pc=float(np.interp(1.0,xs,pa));zc=float(zq(np.array([1.]),np.array([pc-1.5]),z0)[0])
LP=track([0,30,58,78,90],[(-6.5,8,zc+1.8),(-2.6,13.5,zc+1.9),(.4,pc-5.2,zc+3.2),(1.,pc-.9,zc+1.6),(1.05,pc+.02,zc-3.2)],5,NF);LA=track([0,30,58,78,90],[(2,24,zc+.4),(2.,pc+2,zc-.3),(1.2,pc+.4,zc-1.5),(1.05,pc+.25,zc-6),(1.05,pc+.45,zc-12)],5,NF)
def frame(f):
    o=ss((f-2)/50)**1.1*1.55+.06*ss((f-2)/8);Q,cr=surf(o);D=np.clip(Z-Q,0,None);ci=[(D/c+300)%(n-1),np.clip((xx-xs[0])/c,0,k-1)];wd_=np.clip(D/1.2,0,1)*(cr>0);sg=np.where(yy>pa[None],-1.,1.);co=np.stack([xx+map_coordinates(WX,ci,order=1)*wd_,yy+sg*(map_coordinates(WN,ci,order=1)-.9)*wd_,Q],-1).reshape(-1,3);setco(SO,co);SO.data.attributes['cr'].data.foreach_set("value",cr.astype(np.float32).ravel());z=zq(px,py,Q);setsc(PB,ps*(zq(px,py,gaussian_filter(cr,2))<.03));setco(PB,np.stack([px,py,z+ps*.15],1));setco(GR,np.stack([gx,gy,zq(gx,gy,Q)-.05],1))
    t=f/30;ph=(t*(2.2+us[:,0])+us[:,1])%1;cyc=np.floor(t*(2.2+us[:,0])+us[:,1]);h1=np.modf(np.sin(np.floor(us[:,2]*300)*12.9+cyc*78.2)*43758.5)[0]%1;h2=np.modf(np.sin(np.floor(us[:,2]*300)*39.3+cyc*11.1)*24634.6)[0]%1;ax=-14+28*h1+(us[:,3]-.5)*2.2*ph;ay=5+26*h2+(us[:,4]-.5)*2.2*ph;az=zq(ax,ay,Q)+(1.6+2.6*us[:,5])*ph-4.2*ph*ph;setco(SP,np.stack([ax,ay,az],1));setsc(SP,.007+.020*us[:,6]*(1-ph))
    tb=.4+uc[:,0]*2.;a_=t-tb;yy0=np.interp(cx_,xs,pa)-.8*(uc[:,1]);setco(CL,np.stack([cx_,yy0+np.clip(a_,0,1)*1.1,zq(cx_,yy0-1.,z0)-.2-20*np.clip(a_,0,3)**2],1));setsc(CL,np.where((a_>0)&(a_<.9),.07+.22*uc[:,2]**2,0))
    k_=.02+.05*ss((f-12)/20);look(cam,LP[f]+[sh(f,0,k_),0,sh(f,1,k_)],LA[f],.22*math.sin(f/40));cam.data.dof.focus_distance=max(1.2,float(np.linalg.norm(np.array([LP[f,0]*.3+1,pc,zc])-LP[f])))
def post(rgb,z,c_,Rm,fl,f):rgb=rainfx(rgb,f,.7*(1-ss((f-70)/14)),.06,.35);return rgb*(1-.85*ss((f-82)/8)),dict(expo=.35,sat=1.08,con=1.12)
loop(frame,post,NF,cam)
