"""Real geography: AWS terrain tiles (DEM), Overture roads+buildings, Sentinel-2."""
import numpy as np, io, math, urllib.request, sys, json, os
from concurrent.futures import ThreadPoolExecutor
D=os.path.join(os.path.dirname(__file__),'../data')
W,S,E,N=79.28,13.60,79.46,13.76
def dem():
    from PIL import Image
    z=13;n=2**z
    X=lambda lo:(lo+180)/360*n
    Y=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
    x0,x1,y0,y1=int(X(W)),int(X(E)),int(Y(N)),int(Y(S))
    def g(t):
        u=f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png'
        a=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(u).read())).convert('RGB')).astype('f4')
        return t,a[...,0]*256+a[...,1]+a[...,2]/256-32768
    ts=[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
    M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),'f4')
    for (x,y),a in ThreadPoolExecutor(12).map(g,ts): M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a
    np.savez_compressed(D+'/dem.npz',h=M,meta=np.array([x0,y0,z]))
    print('dem',M.shape,M.min(),M.max())
def ov():
    import pyarrow.fs as fs, pyarrow.dataset as ds, pyarrow.compute as pc, shapely
    px=os.environ.get('HTTPS_PROXY','')
    from urllib.parse import urlparse
    p=urlparse(px)
    f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=px or None,tls_ca_file_path='/root/.ccr/ca-bundle.crt') 
    rel='overturemaps-us-west-2/release/2026-12-16.0/'
    for th,ty,cols in [('transportation','segment',['class','subtype','names','geometry']),('buildings','building',['height','names','class','geometry']),('base','water',['class','names','geometry']),('places','place',['names','geometry'])]:
        d=ds.dataset(f'{rel}theme={th}/type={ty}/',filesystem=f,format='parquet')
        b=pc.field('bbox')
        flt=(pc.field('bbox','xmin')<E)&(pc.field('bbox','xmax')>W)&(pc.field('bbox','ymin')<N)&(pc.field('bbox','ymax')>S)
        try: t=d.to_table(columns=cols,filter=flt)
        except Exception as e: print(ty,'ERR',str(e)[:300]); continue
        out=[]
        for r in t.to_pylist():
            g=shapely.from_wkb(r.pop('geometry')); nm=r.pop('names',None)
            out.append({**r,'name':(nm or {}).get('primary'),'g':json.loads(shapely.to_geojson(g))})
        json.dump(out,open(f'{D}/{ty}.json','w')); print(ty,len(out),flush=True)
def s2():
    import rasterio, re
    from rasterio.warp import transform_bounds
    from rasterio.windows import from_bounds
    B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'
    c=[]
    for tile in ['44/P/LV','44/P/KV','44/P/LA']:
      for ym in ['2026/1','2026/2','2025/12','2026/12','2025/1','2025/2','2024/12','2024/1','2024/11','2025/11','2026/11']:
        x=urllib.request.urlopen(f'{B}?list-type=2&prefix=sentinel-s2-l2a-cogs/{tile}/{ym}/&delimiter=/').read().decode()
        for p in re.findall(r'<Prefix>([^<]*_L2A/)</Prefix>',x):
            nm=p.split('/')[-2]
            try: j=json.load(urllib.request.urlopen(B+p+nm+'.json'))
            except Exception: continue
            bb=j['bbox']
            if bb[0]<=W and bb[2]>=E and bb[1]<=S and bb[3]>=N: c.append((j['properties']['eo:cloud_cover'],p))
    c.sort(); print(c[:5])
    os.environ.update(CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')
    with rasterio.open(B+c[0][1]+'TCI.tif') as r:
        bb=transform_bounds('EPSG:4326',r.crs,W,S,E,N)
        w=from_bounds(*bb,r.transform); a=r.read(window=w)
        from PIL import Image
        Image.fromarray(a.transpose(1,2,0)).save(D+'/s2.png')
        json.dump({'bounds':bb,'crs':str(r.crs),'src':c[0][1]},open(D+'/s2.json','w')); print('s2',a.shape,c[0])
{'dem':dem,'ov':ov,'s2':s2}[sys.argv[1]]()
