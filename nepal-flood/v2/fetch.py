"""Real terrain for the Nepal film: Sentinel-2 true colour (ESA/Copernicus, AWS open data) over Copernicus GLO-30 heights.
fetch.py thumbs | khumbu | """
import sys,os,numpy as np,rasterio
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.transform import from_origin
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",GDAL_HTTP_MAX_RETRY="4",GDAL_HTTP_RETRY_DELAY="1",CURL_CA_BUNDLE="/root/.ccr/ca-bundle.crt")
S="/tmp/claude-0/s/242091218956/scratchpad/";B="/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/"
def url(sc,b="TCI"):t=sc.split("_")[1];d=sc.split("_")[2];return f"{B}{int(t[:2])}/{t[2]}/{t[3:]}/{d[:4]}/{int(d[4:6])}/{sc}/{b}.tif"
def dem_url(la,lo):n=f"Copernicus_DSM_COG_10_N{la:02d}_00_E{lo:03d}_00_DEM";return f"/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif"
def warp(srcs,crs,x0,y1,res,w,h,bands=1,rs=Resampling.cubic,nod=0):
    out=np.zeros((bands,h,w),np.float32);T=from_origin(x0,y1,res,res)
    def one(u):
        o=np.full((bands,h,w),np.nan,np.float32)
        with rasterio.open(u) as s:reproject(rasterio.band(s,list(range(1,bands+1))),o,dst_transform=T,dst_crs=crs,src_nodata=nod,dst_nodata=np.nan,resampling=rs)
        return o
    got=np.zeros((h,w),bool)
    with ThreadPoolExecutor(8) as ex:
        for o in ex.map(one,srcs):ok=np.isfinite(o).all(0)&~got;out[:,ok]=o[:,ok];got|=ok
    return out,got
