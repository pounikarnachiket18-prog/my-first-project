"""Real Peru: elevation (Terrain Tiles on AWS) and colour (Copernicus Sentinel-2 L2A, open data on AWS) for the three places of the film.
usage: fetch_geo.py <place>  -> assets/geo/<place>_{near,far}.npz (heights, metres, row 0 = south) and .png (colour)"""
import sys, re, json, math, io, os, urllib.request as U, numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
from PIL import Image
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR"); os.environ.setdefault("GDAL_HTTP_TIMEOUT", "40")
import rasterio, mgrs
from rasterio.windows import from_bounds
from rasterio.warp import transform
from scipy.ndimage import map_coordinates, gaussian_filter
H = os.path.dirname(os.path.abspath(__file__)); G = H + "/assets/geo/"; os.makedirs(G, exist_ok=True); B = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/"; E = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/"
P = dict(mapi=(-13.1610, -72.5455), huaca=(-14.0875, -75.7633), nazca=(-14.6970, -75.1300), andes=(-13.3340, -72.5450)); NEAR, FAR = 12., 56.          # km across
def get(u):
    for k in range(4):
        try: return U.urlopen(u, timeout=30).read()
        except Exception as e:
            if k == 3 or getattr(e, "code", 0) == 404: raise
def local(la, lo, km, n): q = (np.arange(n) + .5) / n - .5; X, Y = np.meshgrid(q * km * 1000, q * km * 1000); return X, Y, la + Y / 110574., lo + X / (111320 * math.cos(math.radians(la)))
def dem(la, lo, km, n, z):
    X, Y, LA, LO = local(la, lo, km, n); px = (LO + 180) / 360 * 2 ** z * 256 - .5; py = (1 - np.arcsinh(np.tan(np.radians(LA))) / math.pi) / 2 * 2 ** z * 256 - .5; x0, x1, y0, y1 = [int(v) // 256 for v in (px.min(), px.max() + 1, py.min(), py.max() + 1)]; T = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    with TP(12) as ex: I = list(ex.map(lambda t: np.asarray(Image.open(io.BytesIO(get(f"{E}{z}/{t[0]}/{t[1]}.png"))).convert("RGB"), float), T))
    M = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256))
    for (x, y), a in zip(T, I): M[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return map_coordinates(M, [py - y0 * 256, px - x0 * 256], order=3, mode="nearest").astype(np.float32)
def colour(la, lo, km, n, scenes):
    X, Y, LA, LO = local(la, lo, km, n); acc = np.zeros((n, n, 3)); have = np.zeros((n, n), bool)
    for p in scenes:
        try: d = rasterio.open(B + p + "TCI.tif")
        except rasterio.errors.RasterioIOError: continue
        q = np.linspace(0, n - 1, 33).astype(int); ex_, ny_ = transform("EPSG:4326", d.crs, LO[np.ix_(q, q)].ravel().tolist(), LA[np.ix_(q, q)].ravel().tolist()); gx, gy = [np.array(v).reshape(33, 33) for v in (ex_, ny_)]; ii, jj = np.meshgrid(np.arange(n) * 32 / (n - 1), np.arange(n) * 32 / (n - 1), indexing="ij"); EX, NY = [map_coordinates(v, [ii, jj], order=1) for v in (gx, gy)]
        w = from_bounds(EX.min() - 50, NY.min() - 50, EX.max() + 50, NY.max() + 50, d.transform); f = max(1, int(km * 1000 / n / 10)); a = d.read(window=w, boundless=True, fill_value=0, out_shape=(3, int(w.height / f), int(w.width / f))).astype(float); c = (EX - (EX.min() - 50)) / (w.width * 10) * a.shape[2] - .5; r = ((NY.max() + 50) - NY) / (w.height * 10) * a.shape[1] - .5; s = np.stack([map_coordinates(b, [r, c], order=1) for b in a], -1); ok = (s.min(-1) > 1) & ~have; acc[ok] = s[ok]; have |= ok; print(p, round(have.mean(), 3), flush=True)
        if have.mean() > .997: break
    if have.mean() < 1:
        w = gaussian_filter(have.astype(float), 25) + 1e-6; fill = np.stack([gaussian_filter(acc[..., k], 25) / w for k in range(3)], -1); acc[~have] = fill[~have]
    return acc
def inside(g, x, y):
    c = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"][0][0]; r = False
    for (a, b, *_), (c_, d, *_) in zip(c, c[1:] + c[:1]):
        if (b > y) != (d > y) and x < (c_ - a) * (y - b) / (d - b) + a: r = not r
    return r
def scenes(la, lo, km):
    t = {mgrs.MGRS().toMGRS(la + a * km / 221.2, lo + b * km / 214., MGRSPrecision=0) for a in (-1, 0, 1) for b in (-1, 0, 1)}; J = [(q, y, m) for q in t for y in (2021, 2022, 2023) for m in (5, 6, 7, 8, 9)]
    with TP(16) as ex:
        L = sum(ex.map(lambda j: re.findall(r"<CommonPrefixes><Prefix>([^<]+)</Prefix>", get(f"{B}?list-type=2&prefix=sentinel-s2-l2a-cogs/{j[0][:2]}/{j[0][2]}/{j[0][3:5]}/{j[1]}/{j[2]}/&delimiter=/").decode()), J), [])
        def cc(p):
            try: j = json.loads(get(B + p + p.split("/")[-2] + ".json")); return j["properties"].get("eo:cloud_cover", 100) + (0 if inside(j["geometry"], lo, la) else 4), p
            except Exception: return 101, p
        r = sorted(q for q in ex.map(cc, L) if q[0] < 6)
    by = {}; [by.setdefault(p.split("/")[3], []).append(p) for _, p in r]; return [q for k in range(14) for v in by.values() for q in v[k:k + 1]]
if __name__ == "__main__":
    n = sys.argv[1]; la, lo = P[n]; only = sys.argv[2:]; h = dem(la, lo, NEAR, 1200, 14); hf = dem(la, lo, FAR, 1000, 12); np.savez(G + n + "_near.npz", h=h, km=NEAR); np.savez(G + n + "_far.npz", h=hf, km=FAR); print("dem", h.min(), h.max(), hf.min(), hf.max(), flush=True)
    for nm, km, px in (("near", NEAR, 1600), ("far", FAR, 1800)):
        if only and nm not in only: continue
        c = colour(la, lo, km, px, scenes(la, lo, km)); Image.fromarray(c[::-1].clip(0, 255).astype(np.uint8)).save(G + f"{n}_{nm}.png")
    print("done")
