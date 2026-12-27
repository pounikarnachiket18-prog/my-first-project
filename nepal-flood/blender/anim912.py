"""Shots 9-12 animated. SHOT=9|13|10|11|12  anim912.py <out> <f0> <f1> <step> <pct> <spp>
9 = with a drop through the rocks, 13 = the breach from outside, 10 = racing ahead of the flood, 11 = window of an empty house, 12 = prayer flag and quiet valley"""
import sys,os,time;sys.path.insert(0,os.path.dirname(__file__))
from shots import *
import common
from terrain import _perlin
from mathutils import Matrix
from scipy.ndimage import binary_erosion,shift
SHOT=os.environ["SHOT"];out,f0,f1,fs=sys.argv[1],*map(int,sys.argv[2:5]);pct,spp=int(sys.argv[5]),int(sys.argv[6])
s=reset(pct=pct,spp=spp);s.cycles.max_bounces=4;ss=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1));sh=lambda f,k,a:a*(.6*math.sin(f*1.7+k)+.4*math.sin(f*2.9+2*k)+.25*math.sin(f*4.3+3*k))
def look(cam,L_,A_,roll=0.):aim(cam,L_,A_);cam.rotation_euler=(cam.rotation_euler.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
def track(KF,KP,sg,n):
    t=np.arange(-40,n+41);KP=np.array(KP,float);return np.stack([gaussian_filter(np.interp(t,KF,KP[:,i]),sg,mode='nearest') for i in range(KP.shape[1])],1)[40:40+n]
def setco(o,co):o.data.vertices.foreach_set("co",co.astype(np.float32).ravel());o.data.update()
def setsc(o,sc):o.data.attributes['sc'].data.foreach_set("value",sc.astype(np.float32))
def flow(root,off):
    for m_ in root.data.materials:
        for n in m_.node_tree.nodes:
            if n.name.startswith('FLOW'):n.inputs[1].default_value=off
def sim(name,ks):
    p=f"{SIM}/{name}.npz"
    if not os.path.exists(p):W=np.load(SIM+"/water.npz");tmp=f"{SIM}/{name}.{os.getpid()}.npz";np.savez(tmp,h=W['h'][ks].astype(np.float32),v=W['v'][ks].astype(np.float32),d=W['dam'][ks].astype(np.float32));os.replace(tmp,p)
    W=np.load(p);return W['h'],W['v'],W['d']
def land(zs,D0,near_y,near_dx,ymin,trees=55000,clear=None):
    """valley: 2 m mesh near the camera, 6 m far"""
    common.HAZE[:]=[.66,.70,.78,.8];Xs,Ys,Z=fine_terrain(zs);D=up(gaussian_filter(D0,.9),2);rr=np.random.default_rng(8);Z2=Z+D+np.clip(D/6,0,1)*gaussian_filter(rr.standard_normal(Z.shape),1.3)*2.4;dd=np.abs(Xs[None]-river_x(Ys)[:,None]);tm=terrain_mat(9000)
    riv=gaussian_filter(np.clip((Z<bed(Ys)[:,None]+9)*np.clip((60-dd)/14,0,1),0,1).astype(np.float32),1.5);db=np.clip(D/3,0,1);near=(Ys[:,None]>near_y[0])&(Ys[:,None]<near_y[1])&(dd<near_dx);far=(~binary_erosion(near,iterations=4))&(Ys[:,None]>ymin)
    for k,mk,dz in((1,near,0),(3,far,.8)):o=grid_mesh("t",Xs[::k],Ys[::k],Z2[::k,::k]-dz,mk[::k,::k],{'river':riv[::k,::k],'debris':db[::k,::k]});o.data.materials.append(tm)
    backdrop();gy,gx=np.gradient(gaussian_filter(Z,2),2.);sl=np.hypot(gx,gy);den=gaussian_filter(rr.standard_normal(Z.shape),18);den/=den.std();ok=(sl<1.5)&(Z>bed(Ys)[:,None]+10)&(Z<780+den*110)&(D<.5)&(den>-.9)&(Ys[:,None]>ymin)
    if clear:ok&=np.hypot(Xs[None]-clear[0],Ys[:,None]-clear[1])>clear[2]
    j,i=np.nonzero(ok);q=rr.choice(len(j),min(trees,len(j)),False);j,i=j[q],i[q];scatter("trees",np.stack([Xs[i],Ys[j],Z2[j,i]-.8],1),rr.uniform(.55,1.25,len(q)),pine_collection(),.06)
    return lambda x,y:map_coordinates(Z2,[(np.atleast_1d(y)-Ys[0])/(Ys[1]-Ys[0]),(np.atleast_1d(x)-Xs[0])/(Xs[1]-Xs[0])],order=1,mode='nearest')
def blend(A,i,a,dy):
    """in-between of two flood states that also carries the front along (rows shift downstream)"""
    ax=(0,)*(A.ndim-3);return shift(A[i],(*ax,-a*dy/CELL,0),order=1,mode='nearest')*(1-a)+shift(A[i+1],(*ax,(1-a)*dy/CELL,0),order=1,mode='nearest')*a
class Bore:
    """fine churning surface around the flood front"""
    def __init__(b,cell=.9,ny=300,nx=190):
        b.c,b.ny,b.nx=cell,ny,nx;r=np.random.default_rng(4);b.N=[_perlin(900,nx,cell/q,r.uniform(0,6.28,(256,256))) for q in(17.,7.5,3.1,1.5)];b.o=None;b.mat=bore_mat()
    def make(b,zg,h,v,fy,f,ramp=16.):
        ys=fy-25+np.arange(b.ny)*b.c;xs=float(river_x(fy+60))+(np.arange(b.nx)-b.nx/2)*b.c;xx,yy=np.meshgrid(xs,ys);co=[yy/CELL,(xx-X[0])/CELL];g=lambda A,o=1:map_coordinates(A,co,order=o,mode='nearest');t=f/30
        ed=5*np.sin(xs/9.+t*2.1)+3.4*np.sin(xs/4.1-t*3.3+1)+2.*np.sin(xs/1.9+t*5.1);yf=yy-fy-ed[None]-3.;H=np.maximum(map_coordinates(gaussian_filter(h,.55),[(yy+np.where(yf>0,12*np.exp(-np.clip(yf,0,None)/25),0))/CELL,co[1]],order=1,mode='nearest'),0);G=g(zg);H=H*(1-np.exp(-np.clip(yf,0,None)/ramp))**.75;w=0
        for q,(n,a,sp) in enumerate(zip(b.N,(2.9,2.1,1.05,.48),(9,15,21,26))):
            row=(np.arange(b.ny)+t*sp/b.c+q*37)%(900-1);i=row.astype(int);u=(row-i)[:,None];m=n[i]*(1-u)+n[np.minimum(i+1,899)]*u;w=w+a*(1-2.2*np.abs(m))*1.1
        fr=np.exp(-np.clip(yf,0,None)/40);am=np.clip(H/6,0,1)*(.40+.85*fr);Zw=G+H+w*am;Zw=np.where(H<.3,G-1.2,Zw)
        if b.o:me=b.o.data;bpy.data.objects.remove(b.o);bpy.data.meshes.remove(me)
        b.o=grid_mesh("bore",xs,ys,Zw,H>.2,{'crest':np.clip((w-1.5)/3.6,0,1)*(.35+.65*fr)+np.exp(-np.clip(yf,0,None)/2.)*.35});b.o.data.materials.append(b.mat);flow(b.o,(0,t*17,0));return lambda x,y:map_coordinates(Zw,[(y-ys[0])/b.c,(x-xs[0])/b.c],order=1,mode='nearest')
def bore_mat():
    m=Mat("Mud");fv=m.N('ShaderNodeVectorMath',{0:m.pos()},operation='ADD');fv.name='FLOW';sv=m.N('ShaderNodeVectorMath',{0:fv.outputs[0],1:(1.,.45,.5)},operation='MULTIPLY').outputs[0];a=m.noise(.22,10,.70,sv,.9);b=m.noise(1.3,9,.72,sv,.8);cr=m.attr("crest");c=m.mix(m.smooth(a,.32,.68),(.060,.036,.020),(.20,.125,.070))
    fo=m.smooth(m.math('ADD',m.math('MULTIPLY',cr,.62),m.math('MULTIPLY',m.math('SUBTRACT',b,.5),2.2)),.50,.86);c=m.mix(fo,c,(.60,.49,.38));return m.done(m.bsdf(c,m.math('ADD',.13,m.math('MULTIPLY',fo,.6)),m.math('ADD',a,m.math('MULTIPLY',b,.45)),.9,1.3,spec=.5),9000)
class Mist:
    """soft camera-facing puffs of spray along the crest"""
    def __init__(k,n,seed=2):
        s.cycles.transparent_max_bounces=26;r=np.random.default_rng(seed);k.u=r.random((n,7));m=Mat("Mist");oi=m.N('ShaderNodeObjectInfo').outputs;tc=m.N('ShaderNodeTexCoord').outputs['Object'];of=m.N('ShaderNodeVectorMath',{0:tc,1:m.N('ShaderNodeCombineXYZ',{0:m.math('MULTIPLY',oi['Random'],37.),1:m.math('MULTIPLY',oi['Random'],91.),2:m.math('MULTIPLY',oi['Alpha'],.7)}).outputs[0]},operation='ADD').outputs[0];n_=m.noise(1.5,8,.62,of,.5);rd=m.N('ShaderNodeVectorMath',{0:tc},operation='LENGTH').outputs[1];al=m.math('MULTIPLY',m.smooth(m.math('SUBTRACT',m.math('ADD',n_,.30),m.math('MULTIPLY',rd,.80)),.12,.62),oi['Alpha']);col=m.mix(m.smooth(n_,.35,.7),(.62,.52,.42),(.95,.88,.78));em=m.N('ShaderNodeEmission',{0:col,1:.80}).outputs[0]
        lp=m.N('ShaderNodeLightPath').outputs['Is Camera Ray'];mt=m.done(m.N('ShaderNodeMixShader',{0:m.math('MULTIPLY',al,lp),1:m.N('ShaderNodeBsdfTransparent').outputs[0],2:em}).outputs[0],None);k.O=[]
        for i in range(n):me=bpy.data.meshes.new("mi");me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]);me.materials.append(mt);o=bpy.data.objects.new("mi",me);bpy.context.collection.objects.link(o);o.visible_shadow=False;k.O.append(o)
    def pose(k,cam,zb,fy,f,size,span=58,depth=60,life=1.5,amax=.62):
        for o,u in zip(k.O,k.u):
            a=(u[0]+f/30/life)%1;y=fy+5+u[1]**1.5*depth-10*a;x=float(river_x(y))+(u[2]-.5)*span;z=float(zb(np.array([x]),np.array([y]))[0]);r=size*(.55+.9*u[3])*(.5+1.1*a);o.location=(x,y,z+r*.18+a*size*(.5+.9*u[4]));o.scale=(r,r*(.8+.4*u[5]),r);o.rotation_euler=cam.rotation_euler;o.rotation_euler.rotate_axis('Z',u[6]*6.28+a*.5);d=(Vector(o.location)-cam.location).length;o.color=(1,1,1,amax*math.sin(math.pi*min(1,a*1.02))**.8*ss((d-18)/25))
def spray(n,seed,smax=.30):
    r=np.random.default_rng(seed);fm=simple("Spray",(.40,.29,.20),.6,9000);fc=bpy.data.collections.new("sp");me=bpy.data.meshes.new("sp");b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=1,radius=1);b.to_mesh(me);me.materials.append(fm);fc.objects.link(bpy.data.objects.new("sp",me));return scatter("spray",np.zeros((n,3)),np.zeros(n),fc),r.random((n,8)),np.minimum(.035*(1-r.random(n))**-.55,smax)
def oldwater():
    global wo
    if 'wo' in globals() and wo:bpy.data.objects.remove(wo)
# ================================================================ 9 : with one drop through the dam
if SHOT=="9":
    NF=104;r=np.random.default_rng(17);PX=lambda y:np.stack([.75*np.sin(y*.42)+.25*np.sin(y*1.1),y,.50*np.sin(y*.31+1)-.02*y],-1);LEN=37.
    n=5200;y=r.uniform(-5,LEN+1,n);sz=np.clip(.30*(1-r.random(n))**-.45,.2,1.5);gap=.80+.32*np.sin(y*.9)+.2*np.sin(y*2.1+1);rad=gap+sz*.93+np.abs(r.normal(0,1,n))*1.05;th=r.uniform(0,2*np.pi,n);c=PX(y);P0=c+np.stack([np.cos(th)*rad,0*rad,np.sin(th)*rad],1);RK=scatter("wall",P0,sz,rocks_collection("WetC",((.060,.052,.046),(.27,.235,.20)),None,10),3.)
    for m in bpy.data.materials:
        for q in m.node_tree.nodes if m.use_nodes else []:
            if q.type=='BSDF_PRINCIPLED':
                for l_ in list(q.inputs['Roughness'].links):m.node_tree.links.remove(l_)
                q.inputs['Roughness'].default_value=.32;q.inputs['Specular IOR Level'].default_value=.7
    n2=9000;y2=r.uniform(-4,LEN,n2);t2=r.normal(-np.pi/2,.62,n2);r2=.80+.32*np.sin(y2*.9)+.2*np.sin(y2*2.1+1)+.12;PE=PX(y2)+np.stack([np.cos(t2)*r2,0*r2,np.sin(t2)*r2],1);PB=scatter("peb",PE,np.minimum(.025*(1-r.random(n2))**-.6,.13),rocks_collection("PebC",((.10,.09,.08),(.34,.30,.26)),None,6),3.)
    # trickle
    ys=np.arange(-4,LEN,.045);xs=np.linspace(-.62,.62,60);c=PX(ys);nz=_perlin(len(ys),60,.045/.35,r.uniform(0,6.28,(256,256)))*.045+_perlin(len(ys),60,.045/.12,r.uniform(0,6.28,(256,256)))*.016;ST=grid_mesh("stream",xs,ys,nz);cc=np.array([v.co[:] for v in ST.data.vertices]);cc[:,0]+=np.repeat(c[:,0],60);cc[:,2]+=np.repeat(c[:,2]-.62-.2*np.sin(ys*.9),60);setco(ST,cc)
    m=Mat("Tr");fv=m.N('ShaderNodeVectorMath',{0:m.pos()},operation='ADD');fv.name='FLOW';f_=m.noise(5.,7,.6,fv.outputs[0],1.);fo=m.noise(8.,9,.75,fv.outputs[0],1.6);gl=m.N('ShaderNodeBsdfPrincipled',{'Base Color':(.03,.20,.24,1),'Roughness':.05,'Specular IOR Level':.9,'Normal':m.N('ShaderNodeBump',{'Height':f_,'Strength':.8,'Distance':.09}).outputs[0]}).outputs[0];ST.data.materials.append(m.done(m.N('ShaderNodeMixShader',{0:m.math('MULTIPLY',m.smooth(fo,.55,.68),.75),1:gl,2:m.bsdf((.8,.93,.95),.5)}).outputs[0],None))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=1);DR=bpy.context.object;bpy.ops.object.shade_smooth();m=Mat("Drop");g_=m.N('ShaderNodeBsdfGlass',{'Color':(.86,.97,1,1),'Roughness':0.,'IOR':1.33}).outputs[0];DR.data.materials.append(m.done(m.N('ShaderNodeMixShader',{0:m.math('MULTIPLY',m.N('ShaderNodeLayerWeight',{0:.35}).outputs['Facing'],.35),1:g_,2:m.N('ShaderNodeEmission',{0:(.45,.85,1,1),1:1.3}).outputs[0]}).outputs[0],None));DR0=np.array([v.co[:] for v in DR.data.vertices])
    bk=Mat("Dark");bpy.ops.mesh.primitive_cylinder_add(radius=9.,depth=70,location=(0,14,0),rotation=(math.pi/2,0,0));CY_=bpy.context.object;CY_.data.materials.append(bk.done(bk.bsdf((.002,.002,.002),1.),None));bpy.ops.object.shade_smooth()
    def light(ty,loc,e,col,size=1.):l=bpy.data.lights.new("l",ty);l.energy=e;l.color=col;l.shadow_soft_size=size;o=bpy.data.objects.new("l",l);bpy.context.collection.objects.link(o);o.location=loc;return o
    HL=light('POINT',(0,0,0),95,(.62,.86,1.),.35);BL=light('POINT',(0,0,0),150,(.10,.45,1.),.8);WL=light('POINT',(0,0,0),0,(1.,.76,.50),.5);SH=[light('SPOT',tuple(PX(np.array(q))+np.array([.2,0,3.2])),900,(1.,.80,.55),.05) for q in(9.,17.,24.)]
    for l in SH:l.data.spot_size=.5;l.data.spot_blend=.8
    cam=camera((0,0,0),(0,1,0),17);cam.data.clip_start=.03;s.cycles.transmission_bounces=6;s.cycles.max_bounces=7;SK=sky(38,350,.30,5.,(1,.85,.65));VJ=r.normal(0,1,(n,3));AR=r.uniform(0,.35,n)
    yy_=np.cumsum(np.interp(np.arange(NF),[0,30,75,104],[.24,.29,.33,.42]))-.24;PP=gaussian_filter(np.stack([PX(yy_)[:,k] for k in range(3)],1),(4,0),mode='nearest')
    def frame(f):
        p=PP[f];ah=PX(yy_[f]+1.25);dr=PX(np.array(yy_[f]+3.))-p;dr/=np.linalg.norm(dr);dp=p+dr*.80+np.array([.10*math.sin(f*.11),0,-.11+.05*math.sin(f*.23)]);sq=1+.16*math.sin(f*.55);R_=.075;d=DR0.copy();d*=np.array([1/math.sqrt(sq),sq*1.12,1/math.sqrt(sq)])*(1+.05*np.sin(DR0[:,1:2]*4+f*.8));setco(DR,d*R_+dp);DR.location=(0,0,0)
        br=max(0,f-76)/30;dy=np.abs(P0[:,1]-yy_[f]);u=np.clip(br-AR*.6-.012*np.clip(P0[:,1]-yy_[f],-3,20)*0,0,None);ou=P0-PX(P0[:,1]);ou/=np.linalg.norm(ou,axis=1)[:,None]+1e-6;sk=.028*min(1,max(0,f-60)/16);j=sk*np.sin(f*np.array([2.1,2.7,3.3])+VJ*9)
        mv=ou*(u**1.7*11)[:,None]*(1+.5*VJ[:,:1])+np.array([0,1,.25])*(u**1.6*13)[:,None];Q=P0+j+mv
        if f>84: # flying rocks slide round the camera and the drop instead of through them
            sg=dp-p;w=np.clip(((Q-p)@sg)/(sg@sg),0,1);e=Q-(p+w[:,None]*sg);dd=np.linalg.norm(e,axis=1)+1e-6;Q=Q+e/dd[:,None]*(np.clip(sz*1.25+.22-dd,0,None)*ss((f-84)/4))[:,None]
        setco(RK,Q);setco(PB,PE+np.array([0,1,-.3])*(br**1.6*9)+j[:len(PE)].mean()*0)
        CY_.scale=(1+br*40,1+br*40,1);CY_.hide_render=br>.12;SK.data.energy=5.*ss(br*3);W_=[q for q in s.world.node_tree.nodes if q.type=='BACKGROUND'][0];W_.inputs[1].default_value=.30*ss((br-.1)*2.2)
        HL.location=p+[.25,.35,.42];BL.location=p+[0,-3.0,.2];BL.data.energy=900*(1-.7*ss(f/80));e_=PX(np.array(min(yy_[f]+6.2,LEN)));WL.location=e_;WL.data.energy=230+1900*ss((f-46)/40);flow(ST,(0,-f/30*3.4,0));k=.014+.05*ss((f-62)/20);look(cam,p+[sh(f,0,k),0,sh(f,1,k)],PX(np.array(yy_[f]+3.))+[0,0,.12],.20*math.sin(f*.052))
# ================================================================ 13 : the breach, from outside
elif SHOT=="13":
    NF=78;ks=list(range(330,466,4));H,V,DM=sim("breach13",ks);zs=L("zscar.npy");zat=land(zs,DM[0],(1330,2350),330,1250);boulders(zs,DM[0],15000,1.4,9,yr=(1400,2250));cam=camera((0,0,0),(0,1,0),24);sky(46,205,.30,6.0,(1.,.86,.66));bo=bpy.data.objects["boulders"];B0=np.empty(len(bo.data.vertices)*3,np.float32);bo.data.vertices.foreach_get("co",B0);B0=B0.reshape(-1,3);Bz=np.empty(len(B0),np.float32);bo.data.attributes['sc'].data.foreach_get("value",Bz)
    front=np.array([Y[np.nonzero((h>6).sum(1)>4)[0][0]] for h in H]);front=gaussian_filter(np.minimum.accumulate(front),1.5);DX_=np.abs(X[None]-river_x(Y)[:,None]);LO_,HI_=int(1240/CELL),int(1960/CELL);ss_a=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1));wm=water_mat(9000,mud=(.17,.105,.06));wo=None;r=np.random.default_rng(3);BR=Bore(1.0,330,190);SP,ra,ss_=spray(5000,6,.14);MI=Mist(70);tn=[o for o in bpy.data.objects if o.name.startswith('t') and o.data and o.name in('t','t.001')][0];T0=np.empty(len(tn.data.vertices)*3,np.float32);tn.data.vertices.foreach_get('co',T0);T0=T0.reshape(-1,3);print('erosion max',float((DM[0]-DM[-1]).max()),'window');sw=np.full(len(B0),-1.);X_=lambda y:float(river_x(y))
    KF=[0,40,78];PC=track(KF,[(X_(1560)-40,1560,322),(X_(1480)-30,1480,318),(X_(1380)-10,1380,286)],12,NF);AC=track(KF,[(X_(1930),1930,150),(X_(1880),1880,140),(X_(1730),1730,105)],12,NF)
    ij=(np.clip((B0[:,1]/CELL).astype(int),0,NY-1),np.clip(((B0[:,0]-X[0])/CELL).astype(int),0,NX-1))
    def frame(f):
        global wo
        q=f/(NF-1)*(len(ks)-1.001);i=int(q);a=q-i;dy=front[i]-front[i+1];h=blend(H,i,a,dy);v=blend(V,i,a,dy);fy=front[i]*(1-a)+front[i+1]*a
        zd=zs+DM[i]*(1-a)+DM[i+1]*a;ct=np.where(DX_<26,zd,np.nan);lv=gaussian_filter(np.nanpercentile(ct[LO_:HI_],78,axis=1),4)+5.5;fl=np.zeros_like(h);on=ss_a((Y[LO_:HI_]-fy)/40)*ss_a((1905-Y[LO_:HI_])/50);fl[LO_:HI_]=np.clip(lv[:,None]-zd[LO_:HI_]-np.clip((DX_[LO_:HI_]-24)/9,0,None)**2*2,0,14)*on[:,None]*(DX_[LO_:HI_]<46);add=fl>h;h=np.maximum(h,fl);v=v.copy();v[1]=np.where(add,-15,v[1])
        if wo:bpy.data.objects.remove(wo)
        hh=np.where((Y[:,None]>fy+285),h,0);wo=water(zs+DM[i]*(1-a)+DM[i+1]*a,hh,v,np.where(Y[:,None]<1905,np.clip(.35+(1905-Y[:,None])/45,0,.97),np.clip(.05+gaussian_filter(np.hypot(*v),2)/14,0,.8)));flow(wo,(0,f/30*14,0));dl=np.clip(DM[0]-(DM[i]*(1-a)+DM[i+1]*a),0,None);T1=T0.copy();T1[:,2]-=map_coordinates(dl,[T0[:,1]/CELL,(T0[:,0]-X[0])/CELL],order=1,mode='nearest');setco(tn,T1);zb=BR.make(zs+DM[0]-dl,h,v,fy,f,22.)
        dep=h[ij];cor=(np.abs(B0[:,0]-river_x(B0[:,1]))<36+5*np.sin(B0[:,1]/17))&(B0[:,1]>fy+2)&(B0[:,1]<1925);dep=np.where(cor,np.maximum(dep,5),dep);mov=(dep>1.2)&(B0[:,1]>fy-4);t=f/30;pos=B0.copy();ph=(B0[:,0]*7.3+B0[:,1]*3.1)%6.28;ad=np.where(mov,np.clip(dep/8,0,1),0);pos[:,1]-=ad*(((ph/6.28)*30+t*34)%46);pos[:,2]=np.where(mov,zat(pos[:,0],pos[:,1])+np.interp(dep,[0,8,60],[0,6,50])+np.sin(t*5+ph)*.8,pos[:,2]);sc=np.where(mov,np.where(ph>5.9,Bz,Bz*.02),Bz);setco(bo,pos);setsc(bo,sc)
        ag=(ra[:,0]*1.4+t)%1.4;vy=-(16+24*ra[:,1]);vz=4+17*ra[:,2]**1.6;yy=fy+3+ra[:,3]**1.7*110;xx=river_x(yy)+(ra[:,4]-.5)*66;zz=zb(xx,yy)+vz*ag-4.9*ag**2;setco(SP,np.stack([xx+(ra[:,5]-.5)*8*ag,yy+vy*ag*.8,zz],1));setsc(SP,ss_*np.clip(ag*6,0,1)*np.clip((1.4-ag)*3,0,1))
        k=.15+.5*ss((f-20)/50);look(cam,PC[f]+[sh(f,0,k),0,sh(f,1,k)],AC[f],.03*math.sin(f/20));MI.pose(cam,zb,fy,f,9,60,60,1.1,.34)
# ================================================================ 10 : backwards just ahead of the wave
elif SHOT=="10":
    NF=112;ks=list(range(505,546));H,V,DM=sim("race10",ks);zs=L("zscar.npy");zat=land(zs,DM[0],(420,1080),260,400);r=np.random.default_rng(3);cam=camera((0,0,0),(0,1,0),20);sky(44,196,.30,6.2,(1.,.86,.66));wo=None
    front=np.array([Y[np.nonzero((h>6).sum(1)>4)[0][0]] for h in H]);front=np.polyval(np.polyfit(np.arange(len(ks)),front,3),np.arange(len(ks)));BR=Bore(.8,340,200);SP,ra,ss_=spray(16000,5,.16);MI=Mist(95)
    # riverbed boulders that the wave swallows
    n=2600;by=r.uniform(410,1050,n);bx=river_x(by)+r.normal(0,17,n);bz=np.minimum(.35*(1-r.random(n))**-.6,3.2);rc=rocks_collection("Bed",((.17,.155,.14),(.46,.42,.37)),9000,8);scatter("bedrocks",np.stack([bx,by,zat(bx,by)+bz*.2],1),bz,rc,3.)
    TB=[];rk=list(rc.objects);pc=list(pine_collection().objects)
    for i in range(70):
        tr=i%4==0;src=pc[i%len(pc)] if tr else rk[i%len(rk)];o=bpy.data.objects.new("tb",src.data);bpy.context.collection.objects.link(o);TB.append((o,tr,r.random(8)))
    q0=lambda f:f/(NF-1)*27.+.5
    def frame(f):
        global wo
        q=q0(f);i=int(q);a=q-i;dy=front[i]-front[i+1];h=blend(H,i,a,dy);v=blend(V,i,a,dy);fy=float(np.interp(q,np.arange(len(front)),front));t=f/30
        if wo:bpy.data.objects.remove(wo)
        wo=water(zs+DM[0],np.where(Y[:,None]>fy+245,h,0),v,.97);flow(wo,(0,t*17,0));zb=BR.make(zs+DM[0],h,v,fy,f)
        for o,tr,u in TB:
            yy=fy+(5+u[0]*9 if u[3]<.6 else 14+u[0]*45)+5*math.sin(t*2+u[1]*6);xx=float(river_x(yy))+(u[2]-.5)*56+3*math.sin(t*1.7+u[3]*6);z=float(zb(np.array([xx]),np.array([yy]))[0]);sc=(.75+.5*u[4]) if tr else 1.0+3.*u[4]**2;w=t*(1.6+2.2*u[5]);o.location=(xx,yy,z+(.3 if tr else -.25*sc)+1.2*math.sin(t*4+u[6]*6));o.rotation_euler=(1.2+w if not tr else 1.35+.35*math.sin(w*1.7),w*.6+u[7]*6 if not tr else .5*math.sin(w),u[7]*6+w*.4);o.scale=(sc,)*3
        ag=(ra[:,0]*1.3+t)%1.3;vy=-(20+34*ra[:,1]);vz=3+17*ra[:,2]**1.7;yy=fy+ra[:,3]**2*70;xx=river_x(yy)+(ra[:,4]-.5)*62;zz=zb(xx,yy)+vz*ag-4.9*ag**2-.3;setco(SP,np.stack([xx+(ra[:,5]-.5)*9*ag,yy+vy*ag*.75,zz],1));setsc(SP,ss_*np.clip(ag*6,0,1)*np.clip((1.3-ag)*3,0,1))
        gp=np.interp(f,[0,40,85,111],[82,66,54,30]);cy=fy-gp;cx=float(river_x(cy))+7*math.sin(f/26);cz=float(zat(cx,cy)[0])+np.interp(f,[0,50,111],[9,7,10])
        cz=max(cz,float(bed(cy))+7);k=.18+.35*ss(f/100);look(cam,np.array([cx+sh(f,0,k),cy,cz+sh(f,1,k)]),(float(river_x(fy+30)),fy+30,float(bed(fy))+np.interp(f,[0,111],[24,21])),.07*math.sin(f/17));MI.pose(cam,zb,fy,f,5.,62,40,.9,.30)
# ================================================================ 11 : from inside an empty house
elif SHOT=="11":
    NF=135;zt=L("terrain.npy");CY0=318.;zw=float(bed(CY0))+12.6;xo=np.arange(30,120,1.);g=map_coordinates(zt,[np.full(len(xo),CY0/CELL),(river_x(CY0)+xo-X[0])/CELL],order=1);k=int(np.argmax(g>zw-4.));CX0=float(river_x(CY0))+xo[k]-4;print("window offset",xo[k],"ground",g[k]-zw)
    zat=land(zt,zt*0,(250,1000),300,200,60000,(CX0-14,CY0+30,46));village();r=np.random.default_rng(6);nA=_perlin(NY,NX,4/26.,r.uniform(0,6.28,(256,256)))*1.1+_perlin(NY,NX,4/11.,r.uniform(0,6.28,(256,256)))*.55;wo=None;dc=np.abs(X[None]-river_x(Y)[:,None]);WM=None
    A_=np.array([float(river_x(520))-2,520.,float(bed(520))+17]);d=A_-np.array([CX0,CY0,zw+1.1]);yaw=math.atan2(-d[0],d[1]);RM=bpy.data.objects.new("room",None);bpy.context.collection.objects.link(RM);RM.location=(CX0,CY0,zw);RM.rotation_euler[2]=yaw
    wood=Mat("DW");tc=wood.N('ShaderNodeTexCoord').outputs['Object'];gm=wood.N('ShaderNodeMapping',{0:tc});gm.inputs['Scale'].default_value=(14,14,1.6);gn=wood.noise(2.,8,.65,gm.outputs[0],1.2);wd=wood.done(wood.bsdf(wood.mix(gn,(.030,.013,.006),(.15,.070,.030)),.42,gn,.35,.01,spec=.5),None);pl=Mat("Plas");pn=pl.noise(3.,8,.65);pw=pl.done(pl.bsdf(pl.mix(pn,(.22,.15,.09),(.42,.31,.20)),.95,pn,.3,.02),None);W2,HH=1.02,2.55
    b=lambda l,z_,m:box("rm",l,z_,m,par=RM)
    b((-W2-1.5,.12,1.2),(3.,.34,5),pw);b((W2+1.5,.12,1.2),(3.,.34,5),pw);b((0,.12,-1.0),(2*W2,.34,2.),pw);b((0,.12,HH+.9),(2*W2,.34,1.8),pw);b((-3,-2.5,1.2),(.2,5.4,5),pw);b((3,-2.5,1.2),(.2,5.4,5),pw);b((0,-5.2,1.2),(6.2,.2,5),pw);b((0,-2.5,3.2),(6.2,5.4,.2),wd);b((0,-2.5,-1.),(6.2,5.4,.1),wd)
    for q in(-1,1):b((q*(W2-.05),.0,HH/2),(.15,.46,HH),wd);b((q*(W2+.12),-.10,HH/2),(.16,.16,HH+.5),wd)
    b((0,-.02,HH-.06),(2*W2+.5,.46,.16),wd);b((0,-.14,HH+.12),(2*W2+.8,.2,.13),wd);b((0,-.10,-.03),(2*W2+.5,.66,.10),wd)
    for q in(-1,1):                                    # carved lattice shutters folded inwards
        S_=bpy.data.objects.new("sh",None);bpy.context.collection.objects.link(S_);S_.parent=RM;S_.location=(q*(W2-.02),-.22,0);S_.rotation_euler[2]=-q*1.22;ww=.62;bb=lambda l,z_:box("sl",l,z_,wd,par=S_)
        for e in(0,1):bb((-q*(e*ww),0,HH/2),(.07,.055,HH-.1));bb((-q*ww/2,0,.06+e*(HH-.2)),(ww,.055,.08))
        for e in np.linspace(.08,ww-.08,6):bb((-q*e,0,HH/2),(.017,.03,HH-.2))
        for e in np.linspace(.15,HH-.2,19):bb((-q*ww/2,0,e),(ww,.03,.017))
    brass=simple("Brass",(.72,.46,.16),.25,None,**{'Metallic':1.});bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=.035,radius2=.075,depth=.10);C_=bpy.context.object;C_.data.materials.append(brass);C_.parent=RM;C_.location=(.52,-.16,.075);bpy.ops.mesh.primitive_uv_sphere_add(radius=1);FL=bpy.context.object;FL.data.materials.append(simple("Fl",(1.,.42,.08),emit=16,haze=None));FL.parent=RM;FL.location=(.52,-.16,.165)
    steel=simple("StC",(.75,.76,.78),.22,None,**{'Metallic':1.});bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.045,depth=.10);T_=bpy.context.object;T_.data.materials.append(steel);T_.parent=RM;T_.location=(-.46,-.14,.075)
    l=bpy.data.lights.new("fl",'POINT');l.energy=5.;l.color=(1.,.55,.22);l.shadow_soft_size=.03;LF=bpy.data.objects.new("fl",l);bpy.context.collection.objects.link(LF);LF.parent=RM;LF.location=(.52,-.19,.24);l=bpy.data.lights.new("rm",'AREA');l.energy=80;l.size=2.;l.color=(.80,.88,1.);LR=bpy.data.objects.new("rm",l);bpy.context.collection.objects.link(LR);LR.parent=RM;LR.location=(0,-4.4,2.3);LR.rotation_euler=(math.radians(75),0,0)
    m=Mat("Cur");cl=m.N('ShaderNodeBsdfTranslucent',{0:(.62,.10,.06,1)}).outputs[0];cw=m.done(m.N('ShaderNodeMixShader',{0:.5,1:m.bsdf((.45,.05,.035),.9),2:cl}).outputs[0],None);cu=np.linspace(0,1,40);cv=np.linspace(0,1,50);U_,V_=np.meshgrid(cu,cv);CU=grid_mesh("cur",cu,cv,U_*0);CU.data.materials.append(cw);CU.parent=RM
    bk=simple("Bark",(.16,.10,.06),.9);LG=[]
    for i in range(34):bpy.ops.mesh.primitive_cylinder_add(vertices=9,radius=.22+.25*r.random(),depth=4+9*r.random(),rotation=(math.pi/2,0,0));o=bpy.context.object;o.data.materials.append(bk);LG.append((o,r.random(5)))
    sun=sky(40,205,.30,5.4,(1.,.86,.68));cam=camera((0,0,0),(0,1,0),22);cam.data.clip_start=.03;Rz=np.array(Matrix.Rotation(yaw,3,'Z'));PC=track([0,60,135],[(-.10,-3.25,1.28),(.02,-2.2,1.30),(.04,-1.80,1.33)],14,NF)
    def frame(f):
        global wo
        t=f/30;a=ss(f/118);rise=1.8+9.0*a;mud=.25+.72*ss(f/50);n=shift(nA,(-t*(5+9*a)/CELL,0),order=1,mode='wrap');sf=bed(Y)[:,None]+rise+n*min(rise/6,1.25);h=np.where((dc<95)&(Y[:,None]<1150)&(Y[:,None]>180),np.clip(sf-zt,0,None),0)
        if wo:bpy.data.objects.remove(wo)
        wo=water(zt,h,np.stack([h*0,np.where(h>0,6+7*a+n*5,0)]),mud);flow(wo,(0,t*13,0))
        for o,u in LG:yy=760-((u[0]*600+t*(9+13*a))%600);xx=float(river_x(yy))+(u[1]-.5)*46;o.location=(xx,yy,float(bed(yy))+rise+.25*math.sin(t*3+u[2]*6)-.05+(-6 if a<.12+u[4]*.5 else 0));o.rotation_euler=(math.pi/2+.06*math.sin(t*2.3+u[3]*6),0,(u[2]-.5)*2+.3*math.sin(t+u[3]*6))
        w=.5+.5*math.sin(t*1.3);x=-W2+.02+U_*(.50+.10*math.sin(t*1.1))+.05*V_*0+(1-V_)*.16*w*U_;y_=-.30-.045*np.sin(U_*22+.5)-(1-V_)*(.10+.12*w)*U_*np.sin(t*2.1+V_*4);setco(CU,np.stack([x,y_,.0+V_*(HH-.05)],-1).reshape(-1,3));k=1+.16*math.sin(f*1.3)+.1*math.sin(f*2.9);FL.scale=(.011,.011,.030*k);LF.data.energy=5*k
        sk=.002+.010*ss((f-50)/60);p=PC[f]+[sh(f,0,sk),0,sh(f,1,sk)];T_.location=(-.46+.004*sh(f,3,1)*a,-.14,.075);look(cam,Rz@p+np.array(RM.location),Rz@np.array([.03,60,1.1+np.interp(f,[0,135],[1.0,-7.5])])+np.array(RM.location))
# ================================================================ 12 : the flag blows aside, the valley is quiet
else:
    NF=165;p_=SIM+"/after12.npy"
    if not os.path.exists(p_):W=np.load(SIM+"/water.npz");np.save(p_+f".{os.getpid()}.npy",W['dam'][729].astype(np.float32));os.replace(p_+f".{os.getpid()}.npy",p_)
    zs=L("zscar.npy");d=np.load(p_);Y1=338.;C0=np.array([float(river_x(Y1))-12,Y1,float(bed(Y1))+24]);zat=land(zs,d,(300,950),300,280,60000);village();boulders(zs,d,5000,1.5,9,yr=(1400,2200));r=np.random.default_rng(5);n=900;by=r.uniform(380,900,n);bx=river_x(by)+r.choice([-1,1],n)*r.uniform(24,42,n);bz=np.minimum(.5*(1-r.random(n))**-.6,4.);scatter("left",np.stack([bx,by,zat(bx,by)+bz*.2],1),bz,rocks_collection("Lft",((.17,.155,.14),(.46,.42,.37)),9000,8),3.)
    z0=zs+d;nA=_perlin(NY,NX,4/26.,r.uniform(0,6.28,(256,256)))*1.1+_perlin(NY,NX,4/11.,r.uniform(0,6.28,(256,256)))*.5;dc=np.abs(X[None]-river_x(Y)[:,None]);h=np.where((dc<75)&(Y[:,None]<1500),np.clip(bed(Y)[:,None]+2.6+nA*.4-z0,0,None),0);wo=water(z0,h,np.stack([h*0,np.where(h>0,5+nA*4,0)]),.10)
    m=Mat("Flag");u=m.attr("fu");v=m.attr("fv");ce=lambda a,c,w:m.math('LESS_THAN',m.math('ABSOLUTE',m.math('SUBTRACT',a,c)),w);bd=m.math('MAXIMUM',m.math('GREATER_THAN',m.math('ABSOLUTE',m.math('SUBTRACT',u,.5)),.40),m.math('GREATER_THAN',m.math('ABSOLUTE',m.math('SUBTRACT',v,.5)),.41));b2=m.math('MAXIMUM',m.math('GREATER_THAN',m.math('ABSOLUTE',m.math('SUBTRACT',u,.5)),.425),m.math('GREATER_THAN',m.math('ABSOLUTE',m.math('SUBTRACT',v,.5)),.43));ln=m.math('SUBTRACT',bd,b2)
    rr_=m.math('SQRT',m.math('ADD',m.math('POWER',m.math('SUBTRACT',u,.5),2.),m.math('POWER',m.math('MULTIPLY',m.math('SUBTRACT',v,.5),1.35),2.)));an=m.math('ARCTAN2',m.math('MULTIPLY',m.math('SUBTRACT',v,.5),1.35),m.math('SUBTRACT',u,.5));pet=m.math('ADD',.21,m.math('MULTIPLY',.045,m.math('COSINE',m.math('MULTIPLY',an,8.))));rg=m.math('LESS_THAN',m.math('ABSOLUTE',m.math('SUBTRACT',rr_,pet)),.007);r3=m.math('LESS_THAN',m.math('ABSOLUTE',m.math('SUBTRACT',rr_,.10)),.007);ink=m.math('MAXIMUM',ln,m.math('MAXIMUM',rg,r3))
    cv=m.N('ShaderNodeCombineXYZ',{0:u,1:v,2:0.}).outputs[0];we=m.noise(60.,6,.7,cv);ink=m.math('MULTIPLY',ink,m.smooth(m.noise(14.,7,.7,cv),.36,.52));w1=m.math('ABSOLUTE',m.math('SINE',m.math('MULTIPLY',u,900.)));w2=m.math('ABSOLUTE',m.math('SINE',m.math('MULTIPLY',v,1250.)));wv=m.math('MULTIPLY',m.math('ADD',w1,w2),.5);c=m.mix(m.smooth(m.noise(3.,6,.6,cv),.3,.7),(.55,.035,.025),(.74,.10,.05));c=m.mix(m.math('MULTIPLY',wv,.30),c,(.25,.01,.01));c=m.mix(m.math('MULTIPLY',ink,.75),c,(.05,.01,.02))
    sh_=m.N('ShaderNodeMixShader',{0:.62,1:m.bsdf(c,.9,wv,.25,.002),2:m.N('ShaderNodeBsdfTranslucent',{0:c}).outputs[0]}).outputs[0];nu,nv=110,150;U_,V_=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv));FG=grid_mesh("flag",np.linspace(0,1,nu),np.linspace(0,1,nv),U_*0,None,{'fu':U_,'fv':V_});FG.data.materials.append(m.done(sh_,None));FGW,FGL=1.45,2.15
    rope=simple("Rp",(.55,.48,.38),.8,None);sky(36,158,.27,5.6,(1,.86,.66));cam=camera((0,0,0),(0,1,0),21);cam.data.clip_start=.03;TG=np.array([float(river_x(700))+36,700.,float(bed(700))+58]);fw=TG-C0;fw/=np.linalg.norm(fw);rt=np.cross(fw,[0,0,1]);rt/=np.linalg.norm(rt);upv=np.cross(rt,fw);TOP=C0+fw*1.15+upv*1.12;tube("rope",[tuple(TOP+rt*q+np.array([0,0,.035*q*q])) for q in np.linspace(-4,4,60)],.009,rope)
    PC=track([0,34,80,165],[(0,0,0),(0,.05,0),(0,1.6,-.15),(.8,13.,5.5)],13,NF)
    def frame(f):
        t=f/30;li=ss((f-20)/40)*1.0;V1=1-V_;th=li*(1.30+.32*np.sin(t*5.2-V1*3.2))*np.clip(.35+V1*1.1,0,1)+.05*np.sin(t*2.2);dl=FGL/(nv-1);dx=np.sin(th)*dl;dz=-np.cos(th)*dl;X2=np.cumsum(dx[::-1],0)[::-1];Z2=np.cumsum(dz[::-1],0)[::-1]
        wv=(.030+.085*li)*np.sin(V1*7.5-t*(5+3*li)+U_*2.2)*V1**.7+(.020+.03*li)*np.sin(U_*9+t*4+V1*3)*V1+li*.42*V1**1.3
        P=TOP+((U_-.5)*FGW*(1-.12*li*V1)+X2*.80)[...,None]*rt+(Z2+.0)[...,None]*upv+(wv+.33*X2)[...,None]*fw;p=PC[f];g_=ss((f-46)/26);P=P+fw*(p[1]*ss((f-46)/12))+(rt*1.5+upv*1.5)*g_**1.4 # the wind carries it up and out of frame
        setco(FG,P.reshape(-1,3));flow(wo,(0,t*5,0));o_=C0+rt*p[0]+fw*p[1]+np.array([0,0,p[2]]);look(cam,o_+rt*sh(f*.12,0,.02),TG+[0,0,6*ss((f-60)/100)],0)
os.makedirs(out,exist_ok=True)
for f in range(f0,min(f1,NF),fs):
    p=f"{out}/f{f:04d}.png"
    if os.path.exists(p):continue
    _a=time.time();frame(f);_b=time.time();render(p);print("FRAME",f,"prep %.1f render %.1f"%(_b-_a,time.time()-_b),flush=True)
