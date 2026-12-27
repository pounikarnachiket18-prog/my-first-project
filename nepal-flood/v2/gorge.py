"""Village gorge kit for v2: helpers of the first film's flood shots, re-lit (storm light) and run through the v2 rig."""
from rig import *
import bmesh
from terrain import _perlin
from scipy.ndimage import binary_erosion,shift
from shots import *
_t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../blender/anim912.py")).read().split("# =====")[0]
_t=_t[_t.index("def flow("):];_i=_t.find('if SHOT==')
_t=(_t[:_i] if _i>0 else _t).replace("2.2)),.50,.86)","2.2)),.40,.74)").replace("(.60,.49,.38)","(.66,.56,.45)").replace("(.20,.125,.070)","(.235,.150,.088)").replace("m.math('ADD',.13,m.math('MULTIPLY',fo,.6))","m.math('ADD',.07,m.math('MULTIPLY',fo,.6))")
exec(_t)
_wm=common.water_mat
common.water_mat=lambda haze=None,**k:_wm(haze,clean=(.055,.135,.125))
_d=Mat.done
def _done(k,sh,haze=None):return _d(k,sh,None)      # haze is added in post here
Mat.done=_done
def _make(b,zg,h,v,fy,f,ramp=46.):
    """flood surge: a lobed, tumbling snout that climbs over tens of metres, with rolling breakers behind it; the banks cut its sides"""
    from scipy.ndimage import gaussian_filter1d as g1
    ys=fy-30+np.arange(b.ny)*b.c;xs=float(river_x(fy+60))+(np.arange(b.nx)-b.nx/2)*b.c;xx,yy=np.meshgrid(xs,ys);cx=(xx-X[0])/CELL;t=f/30
    mid=np.exp(-((xs-river_x(fy))/26)**2);ed=-9*mid+7*np.sin(xs/11.+t*1.3)*np.sin(xs/23.+.7)+3.6*np.sin(xs/4.7-t*2.3+1)+1.6*np.sin(xs/2.1+t*4.1);yf=yy-fy-ed[None]-8.;q=np.clip(yf,0,None)
    H=np.maximum(map_coordinates(gaussian_filter(h,.8),[(yy+np.where(yf>0,14*np.exp(-q/25),0))/CELL,cx],order=1,mode='nearest'),0);h_=H;G=map_coordinates(zg,[yy/CELL,cx],order=1,mode='nearest')
    H=H*.86*(.22*(1-np.exp(-q/7.))+.78*(1-np.exp(-q/ramp*1.6))**1.15);w=0
    for i_,(n,a,sp) in enumerate(zip(b.N,(3.0,2.3,1.2,.55),(9,14,20,25))):
        row=(np.arange(b.ny)+t*sp/b.c+i_*37)%(900-1);i=row.astype(int);u=(row-i)[:,None];m=n[i]*(1-u)+n[np.minimum(i+1,899)]*u;w=w+a*(1-2.2*np.abs(m))*1.1
    fr=np.exp(-q/60);ph=(yf+5*np.sin(xx/9.+t)+t*4)/17.;s_=ph-np.floor(ph);br=np.where(s_<.28,s_/.28,(1-(s_-.28)/.72)**1.6)-.42;am=np.clip(H/7,0,1)*(.35+.75*fr)*(1-np.exp(-q/9.));S=G+H+(w+br*4.2*fr)*am
    M=((H>.35)|(yf<6)&(h_>1.)).astype(np.float32);den=g1(M,7.,axis=1);ext=g1(np.where(M>0,S,0),7.,axis=1)/np.maximum(den,1e-3);Zw=np.where(M>0,S*.75+ext*.25,ext);Zw=np.where(yf<14,np.minimum(Zw,G+1.+np.clip(yf,0,None)*1.1),Zw)-3*np.exp(-np.clip(yf+3,0,None)/2.);keep=(den>.04)&(yf>-3)
    if b.o:me=b.o.data;bpy.data.objects.remove(b.o);bpy.data.meshes.remove(me)
    b.o=grid_mesh("bore",xs,ys,Zw,keep,{'crest':np.clip((w+br*3*fr-1.6)/3.8,0,1)*(.30+.60*fr)+np.exp(-q/2.5)*.30});b.o.data.materials.append(b.mat);flow(b.o,(0,t*17,0));Zq=np.where(keep,Zw,G);return lambda x,y:map_coordinates(Zq,[(y-ys[0])/b.c,(x-xs[0])/b.c],order=1,mode='nearest')
Bore.make=_make
def gorge(NF_unused=None,trees=60000,ymin=150,near=(230,760),dx=170,clear=None):
    zs=np.load(SIM+"/zscar.npy");z0=np.zeros_like(zs);return zs,land(zs,z0,near,dx,ymin,trees,clear)
class Flood:
    def __init__(k,zs,cell=.8,ny=340,nx=210,nsp=16000,nmist=0,ntb=80,seed=3):
        W=np.load(SIM+"/race13.npz");k.H,k.V=W['h'],W['v'];pad=1000-k.H.shape[1];k.zs=zs;fr=[]
        for h in k.H:q=np.nonzero((h>4).sum(1)>4)[0];fr.append(q[0]*4. if len(q) else 0.)
        n=np.arange(len(fr));g=np.array(fr)>12;k.front=np.polyval(np.polyfit(n[g],np.array(fr)[g],3),n);k.pad=pad;k.B=Bore(cell,ny,nx);k.SP,k.ra,k.ss=spray(nsp,5,.16);k.wo=None;k.MI=Mist(nmist) if nmist else None;r=np.random.default_rng(seed);k.TB=[]
        rc=rocks_collection("BedF",((.17,.155,.14),(.46,.42,.37)),9000,8);k.rc=rc;rk=list(rc.objects);pc=list(pine_collection().objects)
        for i in range(ntb):
            tr=i%3==0;src=pc[i%len(pc)] if tr else rk[i%len(rk)];o=bpy.data.objects.new("tb",src.data);bpy.context.collection.objects.link(o);k.TB.append((o,tr,r.random(8)))
        # clear river before the flood: one smooth sheet, the ground itself cuts the shoreline
        dx=np.abs(X[None]-river_x(Y)[:,None]);q=np.array([np.percentile(zs[j][dx[j]<20],38) for j in range(len(Y))]);wl=np.minimum.accumulate(gaussian_filter(q,7)[::-1])[::-1] if q[-1]>q[0] else gaussian_filter(q,7)
        xf,yf=np.linspace(X[0],X[-1],len(X)*2),np.linspace(Y[0],Y[-1],len(Y)*2);XX,YY=np.meshgrid(xf,yf);d2=np.abs(XX-river_x(YY));W2=np.interp(yf,Y,wl)[:,None]+.55+np.zeros_like(XX);k.riv=grid_mesh("river",xf,yf,W2,d2<38,{'speed':8.5+4*np.sin(YY*.05)*np.sin(YY*.021),'mud':XX*0});k.riv.data.materials.append(common.water_mat(None))
    def q_at(k,y):return float(np.interp(-y,-k.front,np.arange(len(k.front))))
    def bed(k,zat,n=5200,y=(150,1000),sd=17):
        r=np.random.default_rng(3);by=r.uniform(*y,n);bx=river_x(by)+r.normal(0,sd,n);bz=np.minimum(.35*(1-r.random(n))**-.6,3.2);scatter("bedrocks",np.stack([bx,by,zat(bx,by)+bz*.2],1),bz,k.rc,3.)
    def pose(k,q,f,cam=None,mist=.34,clean=True):
        i=int(q);a=q-i;dy=k.front[i]-k.front[i+1];P=lambda A:np.concatenate([A,np.repeat(A[...,-1:,:],k.pad,-2)],-2);h=P(blend(k.H,i,a,dy));v=P(blend(k.V,i,a,dy));fy=float(np.interp(q,np.arange(len(k.front)),k.front));t=f/30;k.fy=fy
        if k.wo:bpy.data.objects.remove(k.wo)
        up_=Y[:,None]>fy+k.B.ny*k.B.c-30;h2=np.where(up_,h,0);mud=np.where(up_,.97,0.)
        flow(k.riv,(0,t*9,0));k.riv.hide_render=not clean
        k.wo=water(k.zs,h2,v+np.where(up_,0,6.)[None],np.broadcast_to(mud,h2.shape));flow(k.wo,(0,t*9,0));zb=k.B.make(k.zs,h,v,fy,f);k.zb=zb
        for o,tr,u in k.TB:
            yy=fy+(5+u[0]*9 if u[3]<.5 else 14+u[0]*120)+5*math.sin(t*2+u[1]*6);xx=float(river_x(yy))+(u[2]-.5)*56+3*math.sin(t*1.7+u[3]*6);z=float(zb(np.array([xx]),np.array([yy]))[0]);sc=(.75+.5*u[4]) if tr else 1.+3.*u[4]**2;w=t*(1.6+2.2*u[5]);o.location=(xx,yy,z+(.3 if tr else -.25*sc)+1.2*math.sin(t*4+u[6]*6));o.rotation_euler=(1.2+w if not tr else 1.35+.35*math.sin(w*1.7),w*.6+u[7]*6 if not tr else .5*math.sin(w),u[7]*6+w*.4);o.scale=(sc,)*3
        ra=k.ra;ag=(ra[:,0]*1.3+t)%1.3;vy=-(20+34*ra[:,1]);vz=3+17*ra[:,2]**1.7;yy=fy+ra[:,3]**2*70;xx=river_x(yy)+(ra[:,4]-.5)*62;zz=zb(xx,yy)+vz*ag-4.9*ag**2-.3;setco(k.SP,np.stack([xx+(ra[:,5]-.5)*9*ag,yy+vy*ag*.75,zz],1));setsc(k.SP,k.ss*np.clip(ag*6,0,1)*np.clip((1.3-ag)*3,0,1));return fy
STORM=(26,232)
def storm_sky(st=.95,sun=2.6,col=(1,.90,.76)):
    """overcast: soft grey dome, brighter overhead, one weak warm sun through a gap"""
    sky(STORM[0],STORM[1],.1,sun,col);w=bpy.context.scene.world.node_tree;b=[q for q in w.nodes if q.type=='BACKGROUND'][0]
    for l in list(b.inputs[0].links):w.links.remove(l)
    tc=w.nodes.new('ShaderNodeTexCoord');sp=w.nodes.new('ShaderNodeSeparateXYZ');rp=w.nodes.new('ShaderNodeValToRGB');w.links.new(tc.outputs['Generated'],sp.inputs[0]);w.links.new(sp.outputs[2],rp.inputs[0]);e=rp.color_ramp.elements;e[0].position=0;e[0].color=(.34,.38,.42,1);e[1].position=1;e[1].color=(.80,.86,.92,1);w.links.new(rp.outputs[0],b.inputs[0]);b.inputs[1].default_value=st
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN':o.data.angle=.12
    return sundir(*STORM)
def storm_post(rgb,z,c,Rm,fl,f,sd,fy=None,rain=.6,wind=9.,over=True,mist=1.,zw=60,hz=3000.,hc=(.36,.44,.53)):
    """low cloud caught on the slopes, wet haze, spray plume over the flood front, rain"""
    if over:sk=z>2.9e4;rgb=np.where(sk[...,None],np.array([.52,.56,.60]),rgb)
    rgb=shade_haze(rgb,z,c,Rm,fl,0,scale=hz,hs=900,sun=sd,col=hc,g=.12)
    L=[layer(330,900,.50,.0085,620,130,.65,0.,(f*wind*.35,f*wind*.2),f*.05)]
    o=clouds(z,c,Rm,fl,L,sd,(.80,.76,.70),(.20,.235,.28),(.03,.03,.03),tmax=26000,ns=110);H,W=z.shape;ii,jj=np.meshgrid((np.arange(W)+.5-W/2)/fl,(H/2-np.arange(H)-.5)/fl);v=np.stack([ii,jj,-np.ones_like(ii)],-1)@Rm.T;w=np.where(z>2.9e4,np.clip(v[...,2]/np.linalg.norm(v,axis=-1)/.22-.15,0,1),1)[...,None];o=np.concatenate([o[...,:3]*w,1-(1-o[...,3:])*w],-1);r=rgb*o[...,3:]+o[...,:3]
    if fy is not None and mist:
        x=float(river_x(fy+24));o=clouds(z,c,Rm,fl,[layer(zw-12,zw+26,.62,.017*mist,34,9,.85,0.,(0,f*1.1),f*.35,(x,fy+16),58.)],sd,(.20,.165,.125),(.12,.102,.082),(.05,.035,.02),tmax=1500,ns=150);r=r*o[...,3:]+o[...,:3]
    if rain:r=rainfx(r,f,rain,.10,.30)
    return r
