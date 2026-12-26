"""comp.py picture(.exr/.json stem) plume.npz out.png [scale] [flash]  - lays ash, clouds and lightning over a Cycles picture"""
import sys, json, os, numpy as np, OpenEXR, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender"))
from smoke import *
from chain import CHAIN
from scipy.ndimage import gaussian_filter
def clouds(n=640, ext=22000., seed=7, z0=620., th=1150., hole=2700.):
    g = np.random.default_rng(seed); f = 0
    for s, a in ((60, .8), (26, .8), (12, .62), (5.5, .34), (2.4, .14)): q = gaussian_filter(g.normal(size=(n, n)), s, mode='wrap'); f = f + a * q / q.std()
    f /= f.std(); return dict(map=np.clip(.46 + .26 * f, .03, 1.), z0=z0, th=th, ext=ext, hole=hole)
def read(p):
    f = OpenEXR.File(p, separate_channels=True); k = {n.split('.', 1)[1]: v.pixels for i in range(len(f.parts)) for n, v in f.channels(i).items()}; return np.stack([k['Combined.' + c] for c in 'RGB'], -1).astype(np.float32), k['Depth.Z'].astype(np.float32)
STRIKE = (11, (-150., -520., 6100.), (330., -700., 3350.))
if __name__ == "__main__":
    a = sys.argv; t = time.time(); b, z = read(a[1] + ".exr"); J = json.load(open(a[1] + ".json")); im = render(b, z, J['cam'][0], J['cam'][1], J['cam'][2], a[2].split(','), os.path.join(os.path.dirname(a[2].split(',')[0]), "..", "n3.npy"), J['lights'], clouds=clouds(), scale=float(a[4]) if len(a) > 4 else .5, flash=float(a[5]) if len(a) > 5 else 0., strike=STRIKE, chain=CHAIN)
    from PIL import Image; Image.fromarray(im).save(a[3]); print(a[3], im.shape, round(time.time() - t, 1))
