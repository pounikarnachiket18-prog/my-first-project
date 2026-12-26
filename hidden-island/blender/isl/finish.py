"""Finishing: scene-linear frames to graded 1080x1920. usage: finish.py <exr dir> <png dir> [look] [size]
Light shafts from the real sun position, bloom, warm halation, a film shoulder so bright mist rolls off instead of clipping, split tone, vignette and fine grain."""
import os, sys, json, glob, cv2, OpenEXR, numpy as np
from concurrent.futures import ThreadPoolExecutor
LOOK = dict(dusk=dict(ray=.004, bloom=.08, sat=1.08, lo=(1.0, .985, 1.04), hi=(1.03, 1.0, .96), con=1.10, exp=1.06), fog=dict(ray=.0, bloom=.16, sat=1.22, lo=(.94, .99, 1.05), hi=(1.05, 1.0, .93), con=1.24, exp=1.22), gold=dict(ray=.34, bloom=.10, sat=1.12, lo=(.985, 1.0, 1.03), hi=(1.03, 1.0, .955), con=1.10, exp=1.0), mist=dict(ray=.0, bloom=.12, sat=1.06, lo=(.97, 1.0, 1.05), hi=(1.02, 1.0, .97), con=1.10, exp=1.0))
lum = lambda a: a@np.array([.0722, .7152, .2126], np.float32)      # BGR
def shafts(b, x, y, n=36, ln=.55):
    h, w = b.shape[:2]; acc = np.zeros_like(b); s = 0.
    for i in range(n): k = 1-ln*i/n; g = .955**i; M = np.float32([[k, 0, x*w*(1-k)], [0, k, y*h*(1-k)]]); acc += g*cv2.warpAffine(b, np.linalg.inv(np.vstack([M, [0, 0, 1]]))[:2].astype(np.float32), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); s += g
    return acc/s
def grade(p, o, L, size):
    a = np.maximum(OpenEXR.File(p).channels()['RGB'].pixels[..., 2::-1].astype(np.float32), 0)*L['exp']; h, w = a.shape[:2]; f = int(p[-8:-4]); hot = a*np.clip((lum(a)-.62)/.5, 0, 1)[..., None]; hot = np.minimum(hot, 4)
    small = cv2.resize(hot, (w//4, h//4), interpolation=cv2.INTER_AREA); bl = sum(cv2.GaussianBlur(small, (0, 0), s)*k for s, k in ((2.5, .45), (8, .33), (24, .22))); a = a+L['bloom']*cv2.resize(bl, (w, h), interpolation=cv2.INTER_CUBIC)*np.array([.86, .97, 1.10], np.float32)
    if L['ray']:
        x, y, z = json.load(open(p[:-3]+'json')); k = max(0., min(1., 1.9-1.1*max(abs(x-.5), abs(y-.5)))) if z > 0 else 0
        if k > 0: r = shafts(cv2.GaussianBlur(small, (0, 0), 1.2), x, y); a = a+L['ray']*k*cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)*np.array([.62, .86, 1.12], np.float32)
    m = a.max(2, keepdims=True); t = .62; c = np.where(m > t, t+(1-t)*(1-np.exp(-(m-t)/(1-t)/1.25)), m); a = a*(c/np.maximum(m, 1e-5)); a = a+np.clip((m-1.2)/3, 0, 1)*(c-a)*.7      # shoulder keeps hue, the hottest part drifts to white
    v = np.where(a <= .0031308, a*12.92, 1.055*np.maximum(a, 1e-6)**(1/2.4)-.055); l = lum(v)[..., None]; v = l+(v-l)*L['sat']; k = np.clip(l, 0, 1); v = v*((1-k)*np.array(L['lo'][::-1], np.float32)+k*np.array(L['hi'][::-1], np.float32)); v = np.clip(v, 0, 1); s = v*v*(3-2*v); v = v+(s-v)*(L['con']-1)*3
    W, H = size; v = cv2.resize(v, (W, H), interpolation=cv2.INTER_LANCZOS4); v = v+.45*(v-cv2.GaussianBlur(v, (0, 0), 1.3)); yy, xx = np.mgrid[0:H, 0:W]; d = ((xx/W-.5)/.72)**2+((yy/H-.5)/.70)**2; v = v*(1-.26*np.clip(d-.12, 0, 1))[..., None].astype(np.float32)
    n = np.random.default_rng(f).normal(0, 1, (H, W)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), .7)*.010; v = v+n[..., None]*(1-.6*v); cv2.imwrite(o, (np.clip(v, 0, 1)*255+.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
if __name__ == '__main__':
    src, out = sys.argv[1:3]; L = LOOK[sys.argv[3] if len(sys.argv) > 3 else 'gold']; size = tuple(int(v) for v in (sys.argv[4] if len(sys.argv) > 4 else '1080x1920').split('x')); os.makedirs(out, exist_ok=True); cv2.setNumThreads(1)
    J = [(p, f'{out}/{p[-8:-4]}.png') for p in sorted(glob.glob(src+'/????.exr')) if not os.path.exists(f'{out}/{p[-8:-4]}.png')]
    with ThreadPoolExecutor(4) as x: list(x.map(lambda q: grade(*q, L, size), J))
    print('graded', len(J))
