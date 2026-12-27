"""Real relief for shot 5: AWS Terrain Tiles (terrarium z8) -> regular lon/lat grid, river courses traced on it. geo.py <tile dir> <bluemarble.jpg> <out.npz>"""
import sys,math,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter,minimum_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
t,bm,out=sys.argv[1:4];z=8;n=2**z;fx=lambda lo:(lo+180)/360*n*256;fy=lambda la:(1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*n*256
x0,x1,y0,y1=int(fx(78)//256),int(fx(99)//256),int(fy(36)//256),int(fy(21.5)//256)
M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
for x in range(x0,x1+1):
    for y in range(y0,y1+1):
        a=np.asarray(Image.open(f"{t}/{x}_{y}.png").convert("RGB"),np.float32);M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
st=.0078;LO=np.arange(78.2,98.8,st);LA=np.arange(21.8,35.8,st*.9);lo,la=np.meshgrid(LO,LA);H=map_coordinates(gaussian_filter(M,.5),[fy(la)-y0*256,fx(lo)-x0*256],order=1,mode='nearest')
B=np.asarray(Image.open(bm).convert("RGB"),np.float32)/255;C=np.stack([map_coordinates(B[...,c],[(90-la)/180*B.shape[0],(lo+180)/360*B.shape[1]],order=1) for c in range(3)],-1)
def trace(way):
    """follow the valley floor between known points of the river"""
    P=[]
    for (a,b),(c,d) in zip(way[:-1],way[1:]):
        m=.35;i0,i1=np.searchsorted(LO,[min(a,c)-m,max(a,c)+m]);j0,j1=np.searchsorted(LA,[min(b,d)-m,max(b,d)+m]);h=H[j0:j1,i0:i1];rel=h-minimum_filter(h,25);w=1+(rel/45)**1.3;ny,nx=h.shape;I=np.arange(ny*nx).reshape(ny,nx);r=[];q=[];v=[]
        for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
            s0=I[:ny-dy,max(0,-dx):nx-max(dx,0)];s1=I[dy:,max(0,dx):nx+min(dx,0)];ww=(w.ravel()[s0]+w.ravel()[s1])*.5*math.hypot(dx,dy);r.append(s0.ravel());q.append(s1.ravel());v.append(ww.ravel())
        G=coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(q))),(ny*nx,ny*nx)).tocsr();s=I[np.searchsorted(LA,b)-j0,np.searchsorted(LO,a)-i0];e=I[np.searchsorted(LA,d)-j0,np.searchsorted(LO,c)-i0]
        _,pr=dijkstra(G,directed=False,indices=s,return_predecessors=True);k=e;L=[]
        while k!=s and k>=0:L.append(k);k=pr[k]
        L=np.array(L[::-1]);P.append(np.stack([LO[i0+L%nx],LA[j0+L//nx]],1))
    p=np.concatenate(P);return np.stack([gaussian_filter(p[:,0],2.2),gaussian_filter(p[:,1],2.2)],1)
# Kyirong Tsangpo -> Trishuli -> Narayani/Gandak ; Yarlung Tsangpo -> Great Bend -> Siang -> Brahmaputra
A=trace([(85.20,28.95),(85.30,28.40),(85.38,28.27),(85.15,27.93),(84.55,27.83),(84.42,27.70),(83.95,27.45),(84.4,26.75),(85.18,25.72)])
Bv=trace([(83.0,30.2),(84.2,29.6),(87.0,29.15),(88.9,29.33),(90.7,29.32),(92.0,29.25),(93.6,29.18),(94.4,29.42),(95.08,29.80),(95.30,29.33),(94.95,28.65),(95.2,28.08),(95.35,27.8),(94.2,27.0),(92.8,26.6),(91.7,26.2),(90.2,26.15),(89.75,25.3)])
np.savez(out,H=H.astype(np.float32),LO=LO,LA=LA,C=C.astype(np.float32),kyi=A,yar=Bv)
el=lambda p:map_coordinates(H,[(p[:,1]-LA[0])/(LA[1]-LA[0]),(p[:,0]-LO[0])/(LO[1]-LO[0])],order=1)
print(H.shape,"max",H.max(),"kyi",el(A)[::max(1,len(A)//12)].round(),"yar",el(Bv)[::len(Bv)//18].round())
