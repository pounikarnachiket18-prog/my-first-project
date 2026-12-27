"""The hide of a green anaconda (Eunectes murinus), painted scale by scale: dark olive back, two staggered rows of big black blotches along the spine, small black rings with ochre hearts low on the flank, yellow belly plates marked with black; on the head the orange stripe from the eye to the jaw between two black ones. Writes textures/snake_*. usage: snaketex.py <textures dir>"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
rng = np.random.RandomState(11)
C = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)/255
def st(x, a, b): u = np.clip((x-a)/(b-a), 0, 1); return u*u*(3-2*u)
def ns(shape, s, seed, wrap=('nearest', 'wrap')): r = np.random.RandomState(seed).randn(*shape).astype(np.float32); r = gf(r, s, mode='wrap'); return r/r.std()
def mix(a, b, k): return a*(1-k[..., None])+b*k[..., None]
def lattice(p, q):      # diamond scales; returns cell ids, centre offsets, distance to the edge, position along the scale (0 front .. 1 tail tip)
    u, v = p+q, p-q; iu, iv = np.floor(u), np.floor(v); fu, fv = u-iu, v-iv; e = np.minimum(np.minimum(fu, 1-fu), np.minimum(fv, 1-fv)); return iu, iv, (iu+iv+1)/2, (iu-iv)/2, e, (fu+fv)/2
def hsh(a, b, s=0): x = np.sin(a*127.1+b*311.7+s*74.7)*43758.5453; return x-np.floor(x)
def body(d, L=15., W=8192, H=1024):
    l = (np.arange(W)+.5)/W*L; w = ((np.arange(H)+.5)/H*2-1)*1.32; l, w = np.meshgrid(l.astype(np.float32), w.astype(np.float32)); a, b = .056, .042; iu, iv, pc, qc, e, al = lattice(l/a, w/b); lc, wc = pc*a, qc*b; n1 = ns((H, W), (14, 16), 1)*.5+ns((H, W), (5, 6), 2)*.25; lj = l*.45+lc*.55; wj = w*.45+wc*.55; aw = np.abs(wj); sg = np.sign(wj)      # markings follow the scales, as they do in life
    back, fl_, low = C('#383d1f'), C('#5c5a2c'), C('#8c7e42'); col = mix(np.broadcast_to(back, (H, W, 3)).copy(), fl_, st(aw+.05*n1, .28, .68)); col = mix(col, low, st(aw+.04*n1, .72, .98)); col = mix(col, C('#b3a05c'), st(aw, .94, 1.06)); P_ = .66; m = np.zeros((H, W), np.float32)
    k0 = np.floor(lj/P_)
    for sd in (-1, 1):
        for dk in (-1, 0, 1): k = k0+dk; j1, j2, j3, j4 = [hsh(k, sd*3., s) for s in range(4)]; c = (k+.5+(.24 if sd > 0 else -.24)+.16*(j1-.5))*P_; ra = .200+.05*(j2-.5); rb = .168+.035*(j3-.5); y = wj-sd*(.205+.04*(j4-.5)); r = ((np.abs(lj-c)/ra)**2.3+(np.abs(y)/rb)**2.3)**(1/2.3); m = np.maximum(m, 1-st(r+.085*n1, .90, 1.02))
    halo = gf(m, (9, 11)); col = mix(col, C('#8a8038'), np.clip(halo*1.5, 0, 1)*(1-m)*.42); col = mix(col, C('#12120c'), m*.97)
    Q = .47; k0 = np.floor(lj/Q)
    for sd in (-1, 1):
        for dk in (-1, 0, 1): k = k0+dk; j1, j2, j3 = [hsh(k, sd*5., s+9) for s in range(3)]; c = (k+.5+.4*(j1-.5))*Q; y = wj-sd*(.665+.10*(j2-.5)); r = np.hypot((lj-c)/1.15, y)/(.088+.03*(j3-.5))+.10*n1; ring = 1-st(r, .92, 1.08); hrt = (1-st(r, .38, .58))*(j3 > .25); col = mix(col, C('#15140d'), ring*.95); col = mix(col, C('#b59a45'), hrt*.9)
    bm = st(ns((H, W), (18, 26), 5), 1.0, 1.35)*st(aw, .92, 1.02); col = mix(col, C('#1d1a12'), bm*.9)
    j = hsh(iu, iv); col *= (.84+.32*j)[..., None]; col *= (1-.10*np.clip(ns((H, W), (60, 90), 7), -1.5, 1.5))[..., None]; h = np.clip(e/.30, 0, 1)**.6*(.70+.30*al); pl = st(aw, 1.02, 1.05); f = (l/.10) % 1; hp = np.clip(np.minimum(f, 1-f)/.10, 0, 1)**.6; h = h*(1-pl)+hp*pl; col *= (.50+.50*st(h, .0, .55))[..., None]; col += ((al > .55)*(e > .16)*(1-pl)*.030)[..., None]
    save(d, 'body', col, h)
def head(d, W=4096, H=4096):      # u: neck .. snout (-.30 .. 1), v: angle 0 .. 180 over the skull, or under the jaw
    y = (np.arange(W)+.5)/W*1.30-.30; v = (np.arange(H)+.5)/H*np.pi; y, v = np.meshgrid(y.astype(np.float32), v.astype(np.float32)); el = np.pi/2-np.abs(v-np.pi/2); sg = np.sign(v-np.pi/2); n1 = ns((H, W), 104, 21)*.5+ns((H, W), 36, 22)*.25; ed = np.pi/2*.0
    for up in (1, 0):
        s = .30; gx = y*1.; gy = (v-np.pi/2)*.30; sz = np.interp(y, [-.3, .35, .75, 1], [.027, .029, .050, .075]); pts = []; r = np.random.RandomState(4+up); yy = -.33
        while yy < 1.03:
            z = np.interp(yy, [-.3, .35, .75, 1], [.027, .029, .050, .075]); g = np.arange(-.52, .52, z*.95)+(len(pts) % 2)*z*.47; pts.append(np.stack([yy+r.uniform(-.10, .10, len(g))*z, g+r.uniform(-.10, .10, len(g))*z], 1)); yy += z*.92
        from scipy.spatial import cKDTree; P = np.concatenate(pts); D, I = cKDTree(P).query(np.stack([gx.ravel(), gy.ravel()], 1), k=2); e = ((D[:, 1]-D[:, 0]).reshape(H, W)/sz); I = I[:, 0].reshape(H, W); j = np.random.RandomState(9).rand(len(P))[I]; cy = P[I, 0]; cv = P[I, 1]/.30; ce = np.pi/2-np.abs(cv); h = np.clip(e/.42, 0, 1)**.6; yj = y*.5+cy*.5; ej = el*.5+ce*.5
        lb = (1-st(el, .235, .26))*st(y, .0, .06); f = (y/.082+.3) % 1; hl = np.clip(np.minimum(np.minimum(f, 1-f)/.10, np.clip((.25-el)/.03, 0, 1)), 0, 1)**.6; h = h*(1-lb)+hl*lb; jl = hsh(np.floor(y/.082+.3), sg)
        fine = ns((H, W), 3, 51)*.5+ns((H, W), 9, 52)*.5; h = np.clip(h, 0, 1); h = h*.86+.05*fine*(h > .25)+.10*gf(h, 14); 
        if up:
            col = mix(np.broadcast_to(C('#3f4322'), (H, W, 3)).copy(), C('#5d5a2b'), st(-ej+.08*n1, -1.0, -.45)); col = mix(col, C('#77703a'), (1-st(ej+.05*n1, .20, .42))); mid = np.interp(y, [-.3, .0, .45, .66], [.42, .40, .56, .74]); t = (ej-mid)/np.interp(y, [-.3, .2, .66], [.20, .17, .06]); on = (1-st(y, .60, .66))*st(y+.05*n1, -.20, .02); col = mix(col, C('#15150d'), (1-st(np.abs(t-.0)+.12*n1, 1.75, 2.0))*on*.96); col = mix(col, C('#8f5a2a'), (1-st(np.abs(t-.35)+.10*n1, .42, .60))*on*.9)      # black, orange, black, from the eye back
            col = mix(col, C('#17170f'), (1-st(np.abs(yj-(.80-.10*(ej-.3)))/.028+.3*n1, .8, 1.2))*(1-st(ej, .55, .75))*.8); col = mix(col, C('#1b1b10'), st(n1, 1.0, 1.25)*st(ej, 1.0, 1.2)*.75)
        else: col = mix(np.broadcast_to(C('#a89a62'), (H, W, 3)).copy(), C('#7a7038'), (1-st(ej, .10, .45))); col = mix(col, C('#1b1910'), st(ns((H, W), 136, 31), .95, 1.2)*.85)
        bar = lb*(jl > .70)*.34; col = mix(col, C('#1a1a10'), bar); col *= (.80+.34*j)[..., None]; col *= (1+.055*fine)[..., None]; col = mix(col, C('#a39a52'), np.clip(ns((H, W), 22, 55)-1.1, 0, 1)*.30); col *= (.52+.48*st(h, .0, .6))[..., None]; save(d, 'head' if up else 'jaw', col, h)
def save(d, n, col, h): Image.fromarray((np.clip(col, 0, 1)*255).astype(np.uint8)[::-1]).save(f'{d}/snake_{n}.jpg', quality=93); Image.fromarray((np.clip(h, 0, 1)*255).astype(np.uint8)[::-1]).save(f'{d}/snake_{n}_h.jpg', quality=93)
if __name__ == '__main__': (head if sys.argv[2:] == ['head'] else body)(sys.argv[1])
