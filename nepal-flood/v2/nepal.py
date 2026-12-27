"""All-Nepal mosaic at 150 m: clearest dry-season Sentinel-2 scenes per tile + Copernicus heights -> sim/nepal.npz (UTM45-like local projection)"""
from fetch import *
import urllib.request,re,ssl,time
from scipy.ndimage import gaussian_filter
t0=time.time();crs="+proj=laea +lat_0=27.8 +lon_0=84.3 +datum=WGS84 +units=m";res=150.;W,H=6400,4000;x0,y1=-W*res/2,H*res/2+30000
T=[f"44/R/{a}{b}" for a in "LMNPQ" for b in "PQRSTUV"]+[f"45/R/{a}{b}" for a in "TUVWXY" for b in "JKLMNPQR"]
root="https://sentinel-cogs.s3.us-west-2.amazonaws.com/?list-type=2&delimiter=/&prefix=sentinel-s2-l2a-cogs/"
def ls(a):
    t,ym=a
    try:return [(t,s) for s in sorted(set(re.findall(r"S2[AB]_\d+[A-Z]+_\d{8}_0_L2A",urllib.request.urlopen(root+f"{t}/{ym}/",timeout=20).read().decode())))]
    except Exception:return []
with ThreadPoolExecutor(32) as ex:C=sum(ex.map(ls,[(t,ym) for t in T for ym in("2023/11","2022/11","2022/12")]),[])
print("scenes",len(C),time.time()-t0,flush=True)
def cloud(ts):
    t,s=ts
    try:
        with rasterio.open(url(s,"SCL")) as f:a=f.read(1,out_shape=(110,110))
        n=(a>0).mean();return (t,s,n,(np.isin(a,(3,8,9,10)).sum()/max((a>0).sum(),1)))
    except Exception:return (t,s,0,1)
with ThreadPoolExecutor(48) as ex:Q=list(ex.map(cloud,C))
pick={}
for t,s,n,c in sorted(Q,key=lambda q:q[3]-(q[2])*1.2):pick.setdefault(t,[]).append(s)
use=[v[i] for i in range(3) for v in pick.values() if len(v)>i];print("tiles",len(pick),"use",len(use),time.time()-t0,flush=True)
import json;json.dump(use,open(S+"nepal_scenes.json","w"))
def small(a):
    s,k=a
    for _ in range(3):
        try:
            with rasterio.open(url(s,k)) as f:
                v=f.read(1,out_shape=(732,732),resampling=Resampling.average);return v,f.transform*f.transform.scale(f.width/732,f.height/732),f.crs
        except Exception as e:pass
    return None
J=[(s,k) for k in("B04","B03","B02") for s in use]
with ThreadPoolExecutor(40) as ex:SM=list(ex.map(small,J))
print("read",sum(x is not None for x in SM),len(J),time.time()-t0,flush=True)
nS=len(use);T3=from_origin(x0,y1,res,res)
def scene(i):
    o=[]
    for c in range(3):
        q=SM[c*nS+i]
        if q is None:return None
        v=q[0].astype(np.float32);v[v==0]=np.nan;z=np.full((H,W),np.nan,np.float32);reproject(v,z,src_transform=q[1],src_crs=q[2],dst_transform=T3,dst_crs=crs,src_nodata=np.nan,dst_nodata=np.nan,resampling=Resampling.bilinear);o.append(z)
    k=np.isfinite(o[0])&np.isfinite(o[1])&np.isfinite(o[2]);j,ii=np.nonzero(k)
    if len(j)<100:return None
    s=(slice(j.min(),j.max()+1),slice(ii.min(),ii.max()+1));return s,np.stack([x[s] for x in o],-1),k[s]
from scipy.ndimage import distance_transform_edt
out=np.zeros((H,W,3),np.float32);wt=np.zeros((H,W),np.float32);got=np.zeros((H,W),bool);nt=len(pick)
with ThreadPoolExecutor(4) as ex:SC=list(ex.map(scene,range(nS)))
order=[i for i in range(nt) if SC[i]];cen=lambda i:((SC[i][0][0].start+SC[i][0][0].stop)/2-H*.6,(SC[i][0][1].start+SC[i][0][1].stop)/2-W/2)
order.sort(key=lambda i:np.hypot(*cen(i)));order+=[i for i in range(nt,nS) if SC[i]]
for n,i in enumerate(order):
    s,v,k=SC[i];g=got[s]&k;G=np.ones(3)
    if i>=nt and (k&~got[s]).sum()<50:continue
    if g.sum()>300:
        a_,b_=out[s][g],v[g];d=(a_.mean(1)<2600)&(b_.mean(1)<2600)
        if d.sum()>200:G=np.clip(np.median(a_[d],0)/np.maximum(np.median(b_[d],0),1),.55,1.8)
    v=v*(1+(G-1)*np.clip((5000-v.mean(-1,keepdims=True))/3000,0,1));w=np.where(k,np.clip(distance_transform_edt(np.pad(k,1))[1:-1,1:-1]/40,.01,1),0)
    if i>=nt:w=np.where(got[s],0,w)
    v=np.nan_to_num(v);W0=wt[s];ws=W0+w;out[s]=np.where(ws[...,None]>0,(out[s]*W0[...,None]+v*w[...,None])/np.maximum(ws,1e-6)[...,None],0);wt[s]=ws;got[s]|=k
print("cover",got.mean(),time.time()-t0,flush=True)
def dsm(a):
    try:
        with rasterio.open(dem_url(*a)) as f:v=f.read(1,out_shape=(720,720),resampling=Resampling.average);return v,f.transform*f.transform.scale(f.width/720,f.height/720),f.crs
    except Exception:return None
with ThreadPoolExecutor(40) as ex:DS=[q for q in ex.map(dsm,[(la,lo) for la in range(25,32) for lo in range(79,90)]) if q]
D=np.zeros((1,H,W),np.float32)
for v,tr,cr in DS:
    o=np.full((H,W),np.nan,np.float32);reproject(np.pad(v,1,mode='edge'),o,src_transform=tr*tr.translation(-1,-1),src_crs=cr,dst_transform=from_origin(x0,y1,res,res),dst_crs=crs,dst_nodata=np.nan,resampling=Resampling.bilinear);k=np.isfinite(o);D[0][k]=o[k]
print("dem",len(DS),D.max(),time.time()-t0)
ix=distance_transform_edt(~got,return_distances=False,return_indices=True);C=out[ix[0],ix[1]];np.savez(S+"sim/nepal.npz",C=np.clip(C,0,20000).astype(np.uint16),Z=D[0].astype(np.float32),x0=x0,y1=y1,res=res,got=got)
from PIL import Image
Image.fromarray((np.clip((C[::4,::4]-200)/5000,0,1)**.6*255).astype(np.uint8)).save(S+"np.png")
