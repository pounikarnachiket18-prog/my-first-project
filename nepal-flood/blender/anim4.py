"""Shots 1-4 animated. SHOT=1|2|3|4  anim4.py <out> <f0> <f1> <step> <pct> <spp>
3 = under the giant dam, 4 = dam shatters into light"""
import sys,os,time;sys.path.insert(0,os.path.dirname(__file__));sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","sim"))
from shots import *
import common,shots
from mathutils import Matrix,Euler
SHOT=os.environ["SHOT"];out,f0,f1,fs=sys.argv[1],*map(int,sys.argv[2:5]);pct,spp=int(sys.argv[5]),int(sys.argv[6])
s=reset(pct=pct,spp=spp);s.cycles.max_bounces=4;ss=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1));sh=lambda f,k,a:a*(.6*math.sin(f*1.7+k)+.4*math.sin(f*2.9+2*k)+.25*math.sin(f*4.3+3*k))
Y0=1500.;X0=float(river_x(Y0));CY=Y0-330*.75;ZB=float(bed(Y0))-8;HT=158.
def look(cam,L_,A_,roll=0.):aim(cam,L_,A_);cam.rotation_euler=(cam.rotation_euler.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
def static_valley(near_y,near_dx,ymin,trees=60000,peak=False):
    common.HAZE[:]=[.66,.70,.78,.8];z=L("terrain.npy");Xs,Ys,Z=fine_terrain(z);tm=terrain_mat(9000);d=np.abs(Xs[None]-river_x(Ys)[:,None])
    riv=gaussian_filter(np.clip((Z<bed(Ys)[:,None]+9)*np.clip((60-d)/14,0,1),0,1).astype(np.float32),1.5);near=(Ys[:,None]>near_y[0])&(Ys[:,None]<near_y[1])&(d<near_dx)
    from scipy.ndimage import binary_erosion
    if peak:near|=(np.hypot((Xs[None]-760),(Ys[:,None]-1850))<420)
    far=(~binary_erosion(near,iterations=4))&(Ys[:,None]>ymin)
    for n,k,m,dz in(("near",1,near,0),("far",3,far,.8)):
        o=grid_mesh(n,Xs[::k],Ys[::k],Z[::k,::k]-dz,m[::k,::k],{'river':riv[::k,::k],'debris':riv[::k,::k]*0});o.data.materials.append(tm)
    backdrop();rr=np.random.default_rng(8);gy,gx=np.gradient(gaussian_filter(Z,2),2.);sl=np.hypot(gx,gy);den=gaussian_filter(rr.standard_normal(Z.shape),18);den/=den.std()
    ok=(sl<1.5)&(Z>bed(Ys)[:,None]+10)&(Z<780+den*110)&(den>-.9)&(Ys[:,None]>ymin);j,i=np.nonzero(ok);q=rr.choice(len(j),min(trees,len(j)),False);j,i=j[q],i[q]
    scatter("trees",np.stack([Xs[i],Ys[j],Z[j,i]-.8],1),rr.uniform(.55,1.25,len(q)),pine_collection(),.06);return z
def flow_nodes():return [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.name.startswith('FLOW')]
def warm(e=52,r=300):sky(e,r,.34,6.0,(1.,.86,.68))
def fill(z,h,v):
    """one continuous river instead of puddles between gravel bars"""
    b=bed(Y)[:,None];d=np.abs(X[None]-river_x(Y)[:,None]);t=np.where(d<34,np.clip(b+2.4-z,0,None),0);return np.maximum(h,t),np.where(t>h,np.maximum(v,7.),v)
def river():
    w,v=riverflow();z=L("terrain.npy");h,q=fill(z,w,np.hypot(*v.astype(np.float32)));return water(z,h,np.stack([q*0,q]),0.)
# ---------------------------------------------------------------- the dam as ~1300 concrete blocks
class Dam:
    NA,NZ=66,18;TH=1.05;R=330.
    def __init__(d):
        r=np.random.default_rng(5);ha=np.linspace(-d.TH,d.TH,d.NA+1);hz=np.linspace(0,1,d.NZ+1);A,Zz=np.meshgrid(ha,hz);A=A+0;J=r.uniform(-.28,.28,A.shape);J[:,0]=J[:,-1]=0;A=A+J*(ha[1]-ha[0]);K=r.uniform(-.28,.28,A.shape);K[0]=K[-1]=0;Zz=Zz+K/d.NZ
        th=lambda h:np.interp(h,[0,.4,.7,.96,1],[32,26,18,10,10])
        def P(a,h,t):q=d.R-t;return np.stack([X0+q*np.sin(a),CY+q*np.cos(a),ZB+HT*h],-1)
        F=P(A,Zz,th(Zz));B=P(A,Zz,0*Zz);c=lambda G,j,i:G[j,i];V=[]
        for j in range(d.NZ):
            for i in range(d.NA):V.append([F[j,i],F[j,i+1],F[j+1,i+1],F[j+1,i],B[j,i],B[j,i+1],B[j+1,i+1],B[j+1,i]])
        d.V=np.array(V);d.C=d.V.mean(1);d.a=np.arctan2(d.C[:,0]-X0,d.C[:,1]-CY);d.h=(d.C[:,2]-ZB)/HT;d.n=len(V);q=np.array([[0,1,2,3],[5,4,7,6],[4,0,3,7],[1,5,6,2],[3,2,6,7],[4,5,1,0]]);faces=(q[None]+8*np.arange(d.n)[:,None,None]).reshape(-1,4)
        me=bpy.data.meshes.new("blocks");me.vertices.add(d.n*8);me.loops.add(faces.size);me.loops.foreach_set("vertex_index",faces.ravel().astype(np.int32));me.polygons.add(len(faces));me.polygons.foreach_set("loop_start",np.arange(0,faces.size,4,dtype=np.int32));me.polygons.foreach_set('use_smooth',np.zeros(len(faces),bool));me.update(calc_edges=True)
        for nm in("glow","rx","ry","rz"):me.attributes.new(nm,'FLOAT','POINT')
        for k,nm in enumerate(("rx","ry","rz")):me.attributes[nm].data.foreach_set("value",d.V[:,:,k].ravel().astype(np.float32))
        m=Mat("Blk");p=m.N('ShaderNodeCombineXYZ',{0:m.attr("rx"),1:m.attr("ry"),2:m.attr("rz")}).outputs[0];sx=m.N('ShaderNodeSeparateXYZ',{0:p}).outputs;n=m.noise(.05,8,.65,p);f=m.noise(.6,6,.7,p);c=m.mix(n,(.33,.325,.31),(.60,.585,.55))
        st=m.N('ShaderNodeCombineXYZ',{0:m.math('MULTIPLY',sx[0],.12),1:0.,2:m.math('MULTIPLY',sx[2],.008)}).outputs[0];c=m.mix(m.math('MULTIPLY',m.smooth(m.noise(1.,6,.6,st),.48,.7),.65),c,(.13,.125,.115))
        li=m.math('LESS_THAN',m.math('FRACT',m.math('DIVIDE',sx[2],4.5)),.035);lx=m.math('LESS_THAN',m.math('FRACT',m.math('DIVIDE',sx[0],9.)),.02);c=m.mix(m.math('MULTIPLY',m.math('MAXIMUM',li,lx),.5),c,(.10,.10,.10))
        g=m.attr("glow");b=m.N('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.85,'Normal':m.N('ShaderNodeBump',{'Height':f,'Strength':.35,'Distance':.4}).outputs[0]}).outputs[0]
        em=m.N('ShaderNodeEmission',{0:(1.,.16,.012,1),1:3.6}).outputs[0];me.materials.append(m.done(m.N('ShaderNodeMixShader',{0:m.math('MULTIPLY',g,m.math('MAXIMUM',m.math('SUBTRACT',1.,m.smooth(m.math('ABSOLUTE',m.math('SUBTRACT',m.noise(.22,5,.6,p),.5)),.002,.020)),m.smooth(g,.97,1.9))),1:b,2:em}).outputs[0],9000))
        d.o=bpy.data.objects.new("blocks",me);bpy.context.collection.objects.link(d.o);d.me=me;d.ax=r.normal(size=(d.n,3));d.ax/=np.linalg.norm(d.ax,axis=1)[:,None];d.r=r.random((d.n,4));d.pose(d.C*0,np.zeros(d.n),np.ones(d.n),np.zeros(d.n))
    def pose(d,off,ang,sc,glow):
        L_=(d.V-d.C[:,None])*sc[:,None,None];k=d.ax[:,None];c=np.cos(ang)[:,None,None];s_=np.sin(ang)[:,None,None];Rv=L_*c+np.cross(np.broadcast_to(k,L_.shape),L_)*s_+k*(L_*k).sum(-1,keepdims=True)*(1-c)
        d.me.vertices.foreach_set("co",(Rv+d.C[:,None]+off[:,None]).astype(np.float32).ravel());d.me.attributes["glow"].data.foreach_set("value",np.repeat(glow,8).astype(np.float32));d.me.update()
    def burst(d,t):
        """breach at time t (s): middle blocks are pushed out and fall"""
        dist=np.hypot(d.a*d.R/46,(d.h-.62)/.36)+d.r[:,0]*.22;t0=np.clip(dist-.12,0,None)*1.5;on=dist<1.0;u=np.where(on,np.clip(t-t0,0,None),0);out=np.stack([-np.sin(d.a),-np.cos(d.a)],1);sp=(34+32*d.r[:,1])
        off=np.zeros((d.n,3));off[:,:2]=out*(sp*u)[:,None];off[:,0]+=(d.r[:,2]-.5)*26*u;off[:,2]=(7*d.r[:,3]+2)*u-9.8*1.25*u*u*.5;fl=float(bed(Y0))+3-d.C[:,2];off[:,2]=np.maximum(off[:,2],fl);return off,u*(1.2+2*d.r[:,3]),on
def setpts(o,p,sc):o.data.vertices.foreach_set("co",p.astype(np.float32).ravel());o.data.attributes['sc'].data.foreach_set("value",sc.astype(np.float32));o.data.update()
# ---------------------------------------------------------------- shots
if SHOT=="1":
    NF=128;import pebble_sim as ps;W=np.load(SIM+"/pebble.npz");H,V=W['h'],W['v'];c=ps.c;zs=ps.soil();xs,ys=ps.xs,ps.ys;o=grid_mesh("soil",xs,ys,zs)
    m=Mat("Soil");f=m.noise(90,9,.7);g=m.noise(9,6,.6);o.data.materials.append(m.done(m.bsdf(m.mix(m.smooth(f,.35,.65),(.09,.065,.045),(.27,.21,.15)),.7,f,.7,.006,spec=.4),None))
    r=np.random.default_rng(9);zz=lambda x,y:map_coordinates(zs,[np.atleast_1d(y)/c,(np.atleast_1d(x)-xs[0])/c],order=1,mode='nearest')
    q=20000;px=r.uniform(-.48,.48,q);py=r.uniform(0,1.38,q);sz=np.minimum(.0028*(1-r.random(q))**-.55,.017);scatter("gravel",np.stack([px,py,zz(px,py)+sz*.1],1),sz,rocks_collection("Grav",((.10,.09,.08),(.42,.37,.31)),None,8),3)
    big=rocks_collection("Peb",((.19,.17,.15),(.46,.41,.35)),None,3);ST=[]
    for i in range(3):
        b=big.objects[i];bpy.context.collection.objects.link(b);sm=b.modifiers.new("sm",'SMOOTH');sm.iterations=16;sm.factor=.6;ST.append(b)
    shots_gr=None
    m=Mat("W");fv=m.N('ShaderNodeVectorMath',{0:m.pos()},operation='ADD');fv.name='FLOW';f=m.noise(60,6,.6,fv.outputs[0],1.);fo=m.noise(70,9,.76,fv.outputs[0],1.2);sp=m.attr('speed');fz=m.math('MULTIPLY',m.smooth(sp,.55,1.5),m.smooth(m.math('ADD',fo,m.math('MULTIPLY',sp,.06)),.47,.68))
    gl=m.N('ShaderNodeBsdfGlass',{'Color':(.80,.94,.93,1),'Roughness':.02,'IOR':1.33,'Normal':m.N('ShaderNodeBump',{'Height':f,'Strength':.4,'Distance':.004}).outputs[0]}).outputs[0]
    tr=m.N('ShaderNodeBsdfTransparent',{0:(.78,.93,.93,1)}).outputs[0];sh_=m.N('ShaderNodeMixShader',{0:m.N('ShaderNodeLightPath').outputs['Is Shadow Ray'],1:gl,2:tr}).outputs[0]
    wm=m.done(m.N('ShaderNodeMixShader',{0:fz,1:sh_,2:m.bsdf((.9,.95,.96),.5)}).outputs[0],None)
    gc=bpy.data.collections.new("gr");gm=Mat("Gr");i_=gm.N('ShaderNodeObjectInfo').outputs['Random'];gmt=gm.done(gm.bsdf(gm.mix(i_,(.05,.13,.02),(.24,.32,.06)),.6),None)
    for a in range(5):
        v=[];F=[]
        for b in range(9):
            th=r.uniform(0,6.28);L_=r.uniform(.5,1);bx,by=r.normal(0,.08,2);lean=r.uniform(.15,.6);q0=len(v)
            for t_ in np.linspace(0,1,6):
                w=.03*(1-t_**1.5);X_,Y_=bx+math.cos(th)*lean*t_*t_*L_,by+math.sin(th)*lean*t_*t_*L_;v+=[(X_-math.sin(th)*w,Y_+math.cos(th)*w,L_*t_),(X_+math.sin(th)*w,Y_-math.cos(th)*w,L_*t_)]
            F+=[(q0+2*e,q0+2*e+1,q0+2*e+3,q0+2*e+2) for e in range(5)]
        me=bpy.data.meshes.new("gr");me.from_pydata(v,[],F);me.materials.append(gmt);gc.objects.link(bpy.data.objects.new("gr%d"%a,me))
    q=6000;px=r.uniform(-.49,.49,q);py=r.uniform(.3,1.39,q);ok=np.abs(px-.03*np.sin(py*4))>.255+.03*np.sin(py*23);px,py=px[ok],py[ok];scatter("grass",np.stack([px,py,zz(px,py)-.002],1),r.uniform(.04,.10,len(px)),gc,.2)
    # soft valley behind the stream
    from terrain import _perlin
    hh=np.random.default_rng(1);xf=np.linspace(-9,9,200);yf=np.linspace(1.38,13,160);xf2,yf2=np.meshgrid(xf,yf);n_=_perlin(160,200,.09,hh.uniform(0,6.28,(256,256)));zf=.07+np.clip((yf2-1.4)*.10,0,2)+np.clip(np.abs(xf2)-.4,0,9)*.28+n_*.16*np.clip(yf2-1.4,0,1);bd=grid_mesh("far",xf,yf,zf);mm=Mat("Far");bd.data.materials.append(mm.done(mm.bsdf(mm.mix(mm.noise(2.5,6,.6),(.05,.12,.02),(.20,.26,.06)),.9),None))
    xm=np.linspace(-45,45,900);ym=np.linspace(24,46,220);R_0=0;R_=np.zeros((220,900));a_=1.;w_=1.
    for q_ in range(7):
        n_=np.clip(1-np.abs(_perlin(220,900,.1/(17/2**q_),hh.uniform(0,6.28,(256,256))))*1.7,-.3,1);R_+=a_*n_*w_;w_=np.clip(n_*1.4,.2,1);a_*=.52
    R_=(R_-R_.min())/np.ptp(R_);ym2=ym[:,None];hm_=grid_mesh("himal",xm,ym,-1+gaussian_filter(R_,1.5)**1.15*11.5*np.clip((ym2-24)/12,0,1));mm=Mat("Himal");g_=mm.N('ShaderNodeNewGeometry');nz_=mm.N('ShaderNodeSeparateXYZ',{0:g_.outputs['Normal']}).outputs[2];hz_=mm.N('ShaderNodeSeparateXYZ',{0:g_.outputs['Position']}).outputs[2]
    sn_=mm.math('MULTIPLY',mm.smooth(mm.math('ADD',nz_,mm.math('MULTIPLY',mm.noise(1.5,8,.7),.35)),.55,.75),mm.smooth(hz_,2.,3.6));hm_.data.materials.append(mm.done(mm.bsdf(mm.mix(sn_,(.20,.20,.22),(.88,.92,.97)),.9),48))
    # drops thrown by the splashes and by the burst
    dm=Mat("Drop");dg=dm.done(dm.N('ShaderNodeBsdfGlass',{'Color':(.95,1,1,1),'IOR':1.33,'Roughness':0.}).outputs[0],None);dc=bpy.data.collections.new("dr");me=bpy.data.meshes.new("dr");b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=2,radius=1);b.to_mesh(me);me.materials.append(dg)
    for p in me.polygons:p.use_smooth=True
    dc.objects.link(bpy.data.objects.new("dr",me));nd=1500;drops=scatter("drops",np.zeros((nd,3)),np.ones(nd),dc,0.);dt0=np.concatenate([np.full(200,ps.STONES[i][2]) for i in range(3)]+[np.full(900,0)]).astype(float);dt0[600:]=ps.TB+r.uniform(0,22,900)
    dx0=np.concatenate([r.normal(ps.STONES[i][0],.035,200) for i in range(3)]+[r.uniform(-.17,.17,900)]);dy0=np.concatenate([np.full(600,ps.YD),ps.YD-.02-(dt0[600:]-ps.TB)/30*.9]);vx=r.normal(0,.28,nd);vy=np.concatenate([r.normal(-.05,.25,600),r.uniform(-1.9,-.6,900)]);vz=np.concatenate([r.uniform(.3,1.25,600),r.uniform(.2,1.05,900)]);ds=np.minimum(.0011*(1-r.random(nd))**-.5,.0055)
    cam=camera((.02,.42,.1),(.02,.86,.1),24);cam.data.clip_start=.004;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=7;warm(38,315);s.cycles.transmission_bounces=4;s.cycles.max_bounces=6;wo=None
    def frame(f):
        global wo
        for i,b in enumerate(ST):
            x,y,h_,ro,R=ps.stone(i,f);b.location=(x,y,.05*y+h_);b.scale=(R*1.02,R*.96,R*.88);b.rotation_euler=(ro+.3*i,.2,1.1*i)
        if wo:bpy.data.objects.remove(wo)
        h=gaussian_filter(H[f],.9);vv=gaussian_filter(np.minimum(V[f].astype(np.float32),2.5),1.2);z=zs.copy();bl=ps.xx*0
        for i in range(3):
            x,y,h_,_,R=ps.stone(i,f)
            if h_<R*.75:d2=((ps.xx-x)**2+(ps.yy-y)**2)/(R*1.02)**2;z=np.where(d2<1,np.maximum(z,.05*y+h_+R*.62*np.sqrt(np.clip(1-d2,0,None))),z)
        S=gaussian_filter(z+h,1.1);wo=grid_mesh("wat",xs,ys,S,h>.0022,{'speed':vv});wo.data.materials.append(wm)
        for n in flow_nodes():n.inputs[1].default_value=(0,f/30*.75,-f/30*.1)
        t=(f-dt0)/30;on=(t>0);p=np.stack([dx0+vx*t,dy0+vy*t,.05*dy0+.05+vz*t-4.9*t*t],1);on&=p[:,2]>.05*p[:,1]+.012;setpts(drops,p,np.where(on,ds,0))
        e=ss(f/92);b_=ss((f-ps.TB)/30);cam.data.dof.focus_distance=.44-.05*e;look(cam,(.035-.03*e+sh(f,0,.002*b_),.385+.045*e,.108+.012*e-.012*b_+sh(f,1,.002*b_)),(.028,.86,.080+.012*e),-.03*(1-e)+sh(f,5,.01*b_))
elif SHOT=="2":
    NF=120;static_valley((380,1300),260,330,peak=True);river();village(cy=842,houses=False,sign=False);w=riverflow()[0];r=np.random.default_rng(4);z=L("terrain.npy")
    yb=r.uniform(420,1500,420);xb=river_x(yb)+r.uniform(-34,34,420);keep=np.abs(xb-river_x(yb)-6*np.sin(yb/60))>7;xb,yb=xb[keep],yb[keep];zb=map_coordinates(z,[yb/CELL,(xb-X[0])/CELL],order=1);scatter("rb",np.stack([xb,yb,zb+.4],1),np.minimum(.8*(1-r.random(len(xb)))**-.55,4.2),rocks_collection(),3.)
    nq=30000;yb=r.uniform(436,790,nq);xb=river_x(yb)+r.uniform(-40,40,nq);zb=map_coordinates(z,[yb/CELL,(xb-X[0])/CELL],order=1);s_=np.minimum(.13*(1-r.random(nq))**-.55,1.5);scatter("cob",np.stack([xb,yb,zb+s_*.1],1),s_,rocks_collection("Cob",((.12,.115,.105),(.50,.47,.42))),3.)
    cam=camera((0,0,0),(0,1,0),17);warm()
    KF=np.array([0,18,40,60,82,120.]);KP=np.array([[0,440,2.6],[0,520,4.5],[2,650,6.5],[6,745,10],[20,860,70],[130,1090,560]],float);KA=np.array([[2,700,60],[2,760,40],[4,880,40],[20,1050,110],[230,1600,520],[640,1810,1330]],float);t_=np.arange(-20,141);PP=np.stack([gaussian_filter(np.interp(t_,KF,KP[:,i]),7,mode='nearest') for i in range(3)],1);AA=np.stack([gaussian_filter(np.interp(t_,KF,KA[:,i]),9,mode='nearest') for i in range(3)],1)
    def frame(f):
        p,a=PP[f+20],AA[f+20];k=1-ss((f-60)/30)
        look(cam,(float(river_x(p[1]))+p[0]+sh(f,0,.12*k),p[1],float(bed(p[1]))+p[2]+sh(f,1,.10*k)),(float(river_x(a[1] if a[1]<1100 else 1100))+a[0],a[1],float(bed(a[1]))+a[2]),.10*math.sin(f/38)+sh(f,5,.004*k))
        for n in flow_nodes():n.inputs[1].default_value=(0,f/30*9,0)
elif SHOT in "34":
    static_valley((1180,1640) if SHOT!="4" else (1250,2100),230,900);D=Dam();cam=camera((0,0,0),(0,1,0),17);warm()
    mt=D.me.materials[0];deck=[]
    for r_,h_,w_ in((D.R-10,HT+1.2,1.1),(D.R+1,HT+1.2,1.1)):deck.append(tube("rail",[(X0+r_*math.sin(a),CY+r_*math.cos(a),ZB+h_) for a in np.linspace(-1.05,1.05,90)],.35,mt))
    tk=bpy.data.objects.new("truck",None);bpy.context.collection.objects.link(tk);cb=simple("Cab",(.75,.25,.03),.4);bx=simple("Box",(.05,.20,.42),.5);tk.location=(X0+(D.R-5)*math.sin(.12),CY+(D.R-5)*math.cos(.12),ZB+HT);tk.rotation_euler[2]=-.12;box("b",(-1,0,2.3),(6.5,2.6,3),bx,par=tk);box("c",(3.6,0,1.7),(2.1,2.5,2.6),cb,par=tk)
    for x in(-3,-1,3.4):box("w",(x,0,.5),(1.,2.7,1.),simple("Ty",(.02,.02,.02)),par=tk)
    zig=lambda h:.035*np.sin(h*9)+.018*np.sin(h*23+1)
    crack=lambda q:np.where((np.abs(D.a-zig(D.h))<.030)&(D.h>1-q*1.05),1.,0.)*np.clip((D.h-(1-q*1.05))/.12,0,1)
    river()
    if SHOT=="3":
        NF=110
        def frame(f):
            e=ss(f/(NF-1));e=.25*f/(NF-1)+.75*e;y=1215+177*e;p=np.array([X0+14-31*e+sh(f,0,.10),y,float(bed(y))+6.5+8.5*e+sh(f,1,.08)]);q=ss((f-14)/80);a=np.array([X0+2,1528.,float(bed(1500))+34+103*q]);cam.data.lens=17;look(cam,p,a,.10*math.sin(e*3.1))
            al=-.30+.42*f/NF;tk.location=(X0+(D.R-5)*math.sin(al),CY+(D.R-5)*math.cos(al),ZB+HT);tk.rotation_euler[2]=-al;D.pose(D.C*0,np.zeros(D.n),np.ones(D.n),crack(np.clip((f-72)/34,0,1)) if f>72 else np.zeros(D.n))
            for n in flow_nodes():n.inputs[1].default_value=(0,f/30*7,0)
    else:
        NF=135;s0=18.;village(cy=1880,houses=False,sign=False);base,ba=D.C*0,np.zeros(D.n);r=np.random.default_rng(6);P0=D.C+base;ctr=np.array([X0,1500.,float(bed(1500))+80]);dl=np.linalg.norm((P0-ctr)/[1.4,1.,1.],axis=1);t0=dl/dl.max()*1.0+D.r[:,0]*.25;dr=P0-ctr;dr/=np.linalg.norm(dr,axis=1)[:,None]
        cur=np.stack([np.zeros(D.n),np.zeros(D.n),np.ones(D.n)],1)
        # embers: every block leaves a trail of sparks
        em=simple("Ember",(1,.34,.07),emit=11,haze=None);col=bpy.data.collections.new("emb");me=bpy.data.meshes.new("em");b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=1,radius=1);b.to_mesh(me);me.materials.append(em);col.objects.link(bpy.data.objects.new("em",me));ne=16000;ei=r.integers(0,D.n,ne);ev=r.normal(0,1,(ne,3));eo=r.uniform(-7,7,(ne,3));el=r.uniform(.5,1.9,ne);es=.10+.38*r.random(ne)**3;EM=scatter("embers",np.zeros((ne,3)),np.zeros(ne),col,0.)
        def frame(f):
            t=max(f-s0,0)/30;g=(1. if f in(5,6,11,12,13) else 0.);u=np.clip(t-t0,0,None);gl=np.clip(np.maximum(g*(D.r[:,1]>.45),(t-t0+.22)/.22),0,1);gl=np.maximum(gl,crack(1.));sc=np.clip(1-u/1.15,0,1)**.8
            jit=(D.r[:,1:4]-.5)*(7. if g else 0);off=base+jit+dr*(u*16+u*u*7)[:,None]+cur*(5*u*u)[:,None];D.pose(off,ba+u*2.6,sc,gl)
            tk.location[2]=ZB+HT-(4.9*max(t-.5,0)**2*3)
            for o in tk.children+tuple(deck) if isinstance(tk.children,tuple) else list(tk.children)+deck:o.hide_render=t>.5
            eu=np.clip(t-t0[ei],0,None);pos=P0[ei]+eo+dr[ei]*(eu*13+eu*eu*4)[:,None]+ev*(4.5*eu)[:,None]+np.array([0,0,1.])*(4.5*eu*eu)[:,None];setpts(EM,pos,np.where((eu>0)&(eu<el),es*(1-(eu/el)**2),0))
            e=ss((f-s0-4)/86);e=.12*f/NF+.88*e;p=np.array([X0-17,1392.,float(bed(1392))+15])*(1-e)+np.array([float(river_x(1730))-4,1730.,float(bed(1730))+74])*e;q=ss((f-8)/62);a=np.array([X0+2,1528.,float(bed(1500))+137])*(1-q)+np.array([float(river_x(2350)),2350.,float(bed(2350))+190])*q;look(cam,p,a,.0+.12*math.sin(q*3.1)+sh(f,5,.012*(1 if g else 0)))
            for n in flow_nodes():n.inputs[1].default_value=(0,f/30*5,0)
os.makedirs(out,exist_ok=True)
for f in range(f0,min(f1,NF),fs):
    p=f"{out}/f{f:04d}.png"
    if os.path.exists(p):continue
    _a=time.time();frame(f);_b=time.time();render(p);print("FRAME",f,"prep %.1f render %.1f"%(_b-_a,time.time()-_b),flush=True)
