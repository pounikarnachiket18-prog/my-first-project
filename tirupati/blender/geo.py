"""Local metric frame: x=east m, y=north m, origin = Ananda Nilayam (temple). z = metres ASL."""
import numpy as np, json, math, os
from scipy.ndimage import map_coordinates
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../data/')
LON0,LAT0=79.34726,13.68323
KX=111320*math.cos(math.radians(LAT0)); KY=110650
def ll(lon,lat): return (np.asarray(lon)-LON0)*KX,(np.asarray(lat)-LAT0)*KY
def inv(x,y): return np.asarray(x)/KX+LON0,np.asarray(y)/KY+LAT0
_z=np.load(D+'dem.npz'); H=_z['h']; X0,Y0,Z=[int(v) for v in _z['meta']]
def height(x,y,order=1):
    x,y=np.broadcast_arrays(np.asarray(x,'f8'),np.asarray(y,'f8')); shp=x.shape; x=np.atleast_1d(x);y=np.atleast_1d(y)
    lo,la=inv(x,y); n=2**Z
    px=((lo+180)/360*n-X0)*256-.5
    py=((1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*n-Y0)*256-.5
    return map_coordinates(H,[py,px],order=order,mode='nearest').reshape(shp)
def seg(): return json.load(open(D+'segment.json'))
def lines(pred):
    out=[]
    for s in seg():
        if pred(s) and s['g']['type']=='LineString':
            c=np.array(s['g']['coordinates'])[:,:2]; out.append((s,np.stack(ll(c[:,0],c[:,1]),1)))
    return out
def buildings():
    out=[]
    for b in json.load(open(D+'building.json')):
        g=b['g']; ps=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
        for p in ps:
            c=np.array(p[0])[:,:2]; out.append((b,np.stack(ll(c[:,0],c[:,1]),1)))
    return out
