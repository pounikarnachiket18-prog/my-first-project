"""s07 animated. anim_slide.py <outdir> <start> <end> <step> [pct] [spp]"""
import sys,os,time;sys.path.insert(0,os.path.dirname(__file__))
from shots import *
from scipy.ndimage import maximum_filter
out,f0,f1,fs=sys.argv[1],*map(int,sys.argv[2:5]);pct=int(sys.argv[5]) if len(sys.argv)>5 else 50;spp=int(sys.argv[6]) if len(sys.argv)>6 else 16
SHOT=os.environ.get("SHOT","A");NF,T0,T1={"A":(81,3.,15.5),"B":(105,14.,36.)}[SHOT]
import common;common.HAZE[:]=[.66,.68,.74,.8]
J0,J1,I0,I1=280,700,270,600
s=reset(pct=pct,spp=spp);c=s.cycles;c.max_bounces=5;c.volume_bounces=2
if hasattr(c,'volume_biased'):c.volume_biased=True
c.volume_step_rate=2.5;c.volume_max_steps=96
W=np.load(SIM+"/slide_hi.npz");H,V,TP,TR=(W[k] for k in('h','v','p','roll'));zs=L("zscar.npy");H=np.array([gaussian_filter(np.minimum(q.astype(np.float32),45),1.5) for q in H]);CM=np.maximum.accumulate(H,0)
def lerp(A,t):
    x=min(max(t/.1,0),len(A)-1.001);i=int(x);return A[i].astype(np.float32)*(1-(x-i))+A[i+1].astype(np.float32)*(x-i)
def full(a):b=np.zeros((NY,NX),np.float32);b[J0:J1,I0:I1]=a;return b
Xs,Ys,Z=fine_terrain(zs);ny,nx=Z.shape;k=2
reach=up(full(CM[-1]),k)>.05;reach=maximum_filter(reach,9);jj=np.nonzero(reach.any(1))[0];ii=np.nonzero(reach.any(0))[0];a0,a1,b0,b1=jj[0],jj[-1]+1,ii[0],ii[-1]+1
d=np.abs(Xs[None,:]-river_x(Ys)[:,None]);riv=gaussian_filter(np.clip((Z<bed(Ys)[:,None]+9)*np.clip((60-d)/14,0,1),0,1).astype(np.float32),1.5)
hole=np.ones((ny,nx),bool);hole[a0+1:a1-1,b0+1:b1-1]=False;tm=terrain_mat(9000)
near=(Ys[:,None]>1180)&(Ys[:,None]<2500)&(np.abs(Xs[None]-river_x(Ys)[:,None]-120)<520)
o=grid_mesh("terrain",Xs,Ys,Z,hole&near,{'river':riv,'debris':Z*0});o.data.materials.append(tm)
from scipy.ndimage import binary_erosion
far=(~binary_erosion(near,iterations=4))&hole&(Ys[:,None]>1100);o=grid_mesh("terrain_far",Xs[::3],Ys[::3],Z[::3,::3]-.8,far[::3,::3],{'river':riv[::3,::3],'debris':Z[::3,::3]*0});o.data.materials.append(tm)
Zc=Z[a0:a1,b0:b1];dyn=grid_mesh("dyn",Xs[b0:b1],Ys[a0:a1],Zc,attrs={'river':riv[a0:a1,b0:b1],'debris':Zc*0});dyn.data.materials.append(tm);backdrop()
rr=np.random.default_rng(8);rough=(gaussian_filter(rr.standard_normal(Z.shape),1.3)*2.4+gaussian_filter(rr.standard_normal(Z.shape),4)*12)[a0:a1,b0:b1]
co=np.empty(Zc.size*3,np.float32);dyn.data.vertices.foreach_get("co",co);co=co.reshape(-1,3)
# trees; the ones in the path go down when the front arrives
gy,gx=np.gradient(gaussian_filter(Z,2),2.);sl=np.hypot(gx,gy);den=gaussian_filter(rr.standard_normal(Z.shape),18);den/=den.std()
ok=(sl<1.5)&(Z>bed(Ys)[:,None]+10)&(Z<780+den*110)&(den>-.9);j,i=np.nonzero(ok);q=rr.choice(len(j),60000,False);j,i=j[q],i[q];ts=rr.uniform(.55,1.25,len(q)).astype(np.float32)
tr=scatter("trees",np.stack([Xs[i],Ys[j],Z[j,i]-.8],1),ts,pine_collection(),.06);tj,ti=np.clip(j//2,0,NY-1),np.clip(i//2,0,NX-1)
w,v=riverflow();water(zs,w,v,0.)
n=TP.shape[1];r=np.random.default_rng(3);sz=np.minimum(1.*(1-r.random(n))**-.6,5.5).astype(np.float32);ax=r.normal(size=(n,3));ax/=np.linalg.norm(ax,axis=1)[:,None];ph=r.uniform(0,6.28,(n,3))
bo=scatter("boulders",np.zeros((n,3)),sz,rocks_collection(),3.)
# dust grid, fixed box
cell=9.;hz=9.;gxs=np.arange(X[I0],X[I1-1],cell);gys=np.arange(Y[J0],Y[J1-1],cell);nz=100;R=np.arange(nz)*hz+60;gJ=(gys-Y[J0])/CELL;gI=(gxs-X[I0])/CELL;mg=np.meshgrid(gJ,gI,indexing='ij')
smp=lambda a:map_coordinates(a,mg,order=1);zg=smp(gaussian_filter(zs,2)[J0:J1,I0:I1]);G=[np.random.default_rng(40+q).standard_normal((40,64,64)).astype(np.float32) for q in range(5)]
from numba import njit,prange
@njit(parallel=True,fastmath=True)
def layers(E,top,zg,NN,R,D):
    for z in prange(D.shape[0]):
        for q in range(E.shape[0]):
            for y in range(D.shape[1]):
                for x in range(D.shape[2]):
                    e=E[q,y,x]
                    if e<.002:continue
                    u=(R[z]-zg[y,x])/(top[q]*NN[z,y,x])
                    if u<1. and u>-.6:D[z,y,x]+=e*(1-max(u,0.))**.7
def density(t):
    N=np.zeros((nz,len(gys),len(gxs)),np.float32);am=1.
    for q,sc in enumerate((210,115,62,34,20)):
        c=np.meshgrid((R-t*11.)/sc,gys/sc,(gxs+t*16.)/sc,indexing='ij');N+=am*np.abs(map_coordinates(G[q],c,order=1 if sc<60 else 3,mode='grid-wrap'));am*=.74
    NN=np.clip((N/.0+0) if False else N/N.mean(),.12,2.6);ages=np.arange(0,min(t,34),.75);E=[];top=[]
    for a in ages:
        h=lerp(H,t-a);v=lerp(V,t-a);e=np.minimum(h,4)/4*np.clip(v-3,0,45)/45*1.9;E.append(smp(gaussian_filter(e,2.2+a*.34))*math.exp(-a/20)*.55);top.append(34+a*10.5)
    D=np.zeros_like(N);layers(np.array(E,np.float32),np.array(top,np.float32),zg.astype(np.float32),NN,R.astype(np.float32),D)
    return np.clip(D*2.2-.12-.75*np.clip(1.25-NN,0,1.2),0,1.)
import shots;shots.DUSTGLOW=.035;shots.DUSTCOL=(.94,.90,.85,1)
def dust_setup(D):
    """volume cube reading per-vertex density from a point mesh (rewritten every frame)"""
    lo=(float(gxs[0]),float(gys[0]),float(R[0]));dims=(len(gxs),len(gys),nz);hi=tuple(l+(m-1)*c for l,m,c in zip(lo,dims,(cell,cell,hz)))
    me=bpy.data.meshes.new("dg");me.vertices.add(D.size);me.attributes.new("d",'FLOAT','POINT');src=bpy.data.objects.new("dg",me);bpy.context.collection.objects.link(src);src.hide_render=True
    shots.volume_from_mesh(src,lo,hi,dims,(cell,cell,hz));return me
OFF=os.environ.get('OFF','')
D=density(T0);dg=dust_setup(D)
cam=camera((0,0,0),(0,1,0),20 if SHOT=='A' else 17);sky(52,300,.34,6.0,(1.,.84,.64));s.view_settings.look='AgX - High Contrast'
if SHOT=='B':village(1475,houses=False,sign=False)
KT=[2,4,6,8,10,12,14,16,18,20];KS=[600,575,512,416,331,256,181,96,12,-40];KZ=[1100,1000,818,590,477,396,330,224,120,110]
_t=np.arange(0,22,.05);_s=gaussian_filter(np.interp(_t,KT,KS),22);_z=gaussian_filter(np.interp(_t,KT,KZ),22)
def pose(f):
    u=f/(NF-1);t=T0+(T1-T0)*u;shake=lambda k,a:a*(.6*math.sin(f*1.7+k)+.4*math.sin(f*2.9+2*k)+.25*math.sin(f*4.3+3*k))
    if SHOT=='A':
        fs_,fz=float(np.interp(t,_t,_s)),float(np.interp(t,_t,_z));fx=river_x(1840)+fs_;y=1840-215+45*u
        cx=fx-150+40*u;g=max(float(map_coordinates(zs,[[(y+dy)/CELL],[(cx+dx-X[0])/CELL]],order=1)[0]) for dx in(-20,0,20,45) for dy in(-15,0,25,50))
        cz=max(fz+25,g+30);L_=(cx+shake(0,.8),y,cz+shake(1,.9));A_=(fx+75,1850,fz+25);roll=.20*math.sin(u*3.1)+shake(5,.004)
    else:
        e=u*u*(3-2*u);a=max(0,min(1,(u-.18)/.3));L_=(river_x(1345)-4+shake(0,.5*a),1345-20*e,bed(1345)+30+6*e+shake(1,.5*a));A_=(river_x(1800)+110*(1-e)+15,1810,bed(1800)+235-150*e);roll=shake(5,.010*a)-.05
    aim(cam,L_,A_);cam.rotation_euler=(cam.rotation_euler.to_matrix()@__import__('mathutils').Matrix.Rotation(roll,3,'Z')).to_euler()
if 'd' in OFF:bpy.data.objects['dust'].hide_render=True
if 't' in OFF:tr.hide_render=True
if 'b' in OFF:bo.hide_render=True
if 'g' in OFF:bpy.data.objects['terrain'].hide_render=True
os.makedirs(out,exist_ok=True)
for f in range(f0,f1,fs):
    p=f"{out}/f{f:04d}.png"
    if os.path.exists(p):continue
    t0=time.time();t=T0+(T1-T0)*f/(NF-1);h=full(lerp(H,t));Dn=up(gaussian_filter(h,.9),2)[a0:a1,b0:b1]
    co[:,2]=(Zc+Dn+np.clip(Dn/6,0,1)*rough).ravel();dyn.data.vertices.foreach_set("co",co.ravel());cm=up(full(lerp(CM,t)),2)[a0:a1,b0:b1]
    dyn.data.attributes['debris'].data.foreach_set("value",np.clip(cm/2.,0,1).ravel().astype(np.float32));dyn.data.update()
    tr.data.attributes['sc'].data.foreach_set("value",ts*(1-np.clip(full(lerp(CM,t))[tj,ti]-.4,0,1)));tr.data.update()
    P=lerp(TP,t);ro=lerp(TR,t);g=map_coordinates(zs+h,[P[:,1]/CELL,(P[:,0]-X[0])/CELL],order=1);bounce=np.abs(np.sin(ro/14+ph[:,0]))*np.clip(np.gradient([lerp(TR,t-.1),ro],axis=0)[0]*10/40,0,1)*sz*1.5
    bo.data.vertices.foreach_set("co",np.stack([P[:,0],P[:,1],g+sz*.2+bounce],1).astype(np.float32).ravel());bo.data.attributes['ro'].data.foreach_set("vector",(ph+ax*(ro/(sz*3+4))[:,None]).astype(np.float32).ravel())
    bo.data.attributes['sc'].data.foreach_set("value",sz*np.clip((map_coordinates(h,[P[:,1]/CELL,(P[:,0]-X[0])/CELL],order=1)+ro/40),0,1).astype(np.float32));bo.data.update()
    dg.attributes['d'].data.foreach_set("value",density(t).ravel().astype(np.float32));dg.update();pose(f);t1=time.time();render(p);print("FRAME",f,"prep %.1f render %.1f"%(t1-t0,time.time()-t1),flush=True)
