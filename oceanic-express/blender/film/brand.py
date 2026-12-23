"""Just KnowIt signs on the trams, added to already rendered frames.
Pass 1 (this file): the real shot is rebuilt with every surface black except the signs, so occlusion, perspective, focus and spray are exact.
  python3 film/brand.py SHOT --frames 1,2,3 | (default: every frame found in --src) --out DIR     writes m_%05d.png: G = sign, R = white lettering
Pass 2 is scripts/brand_comp.py, which paints the signs into the frames with the light found on the tram's own paint."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
import shots, cv2, argparse, glob
HERE = os.path.dirname(os.path.abspath(__file__)); LOGO = os.path.join(HERE, "..", "assets_brand", "justknowit_white_horizontal.png")
TR = []; _b = tram.build
def build(name="tram", kind='long', *a, **k):
    r = _b(name, kind, *a, **k)
    if k.get('style', 'heritage') == 'heritage': TR.append((r[0], r[1], r[3], kind))
    return r
tram.build = build
def art(w, h, fill, r=.12, px=900):
    """R = lettering, G = whole sign with rounded corners, plus a thin keyline."""
    W = int(px*w/h/4); H = int(W*h/w); im = np.zeros((H, W, 4), np.float32); im[..., 3] = 1; q = int(H*r); m = np.zeros((H, W), np.uint8)
    cv2.rectangle(m, (q, 0), (W-q, H), 255, -1); cv2.rectangle(m, (0, q), (W, H-q), 255, -1); [cv2.circle(m, (x, y), q, 255, -1, cv2.LINE_AA) for x in (q, W-q-1) for y in (q, H-q-1)]
    L = cv2.imread(LOGO, -1)[..., 3]; lw = int(W*fill); lh = int(lw*L.shape[0]/L.shape[1]); L = cv2.resize(L, (lw, lh), interpolation=cv2.INTER_AREA); y, x = (H-lh)//2, (W-lw)//2; im[y:y+lh, x:x+lw, 0] = L/255.; im[..., 1] = m/255.
    k = cv2.erode(m, np.ones((3, 3), np.uint8), iterations=max(1, int(H*.045)))-cv2.erode(m, np.ones((3, 3), np.uint8), iterations=max(2, int(H*.07))); im[..., 0] = np.maximum(im[..., 0], k/255.*.9)
    i = bpy.data.images.new("sign", W, H, float_buffer=True, is_data=True); i.pixels.foreach_set(im[::-1].ravel()); i.update(); return i
def black(m, img=None):
    nt = m.node_tree; o = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    for l in list(o.inputs['Volume'].links): nt.links.remove(l)
    vol = not o.inputs[0].links; thin = img is None and not m.name.startswith(('Water', 'SeaWater')) and any(n.type == 'BSDF_TRANSPARENT' for n in nt.nodes)      # glass, fins, light beams
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0, 0, 0, 1)
    if img: t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.extension = 'CLIP'; nt.links.new(t.outputs[0], e.inputs[0])
    if thin and m.name.split('.')[0] in ('Masonry', 'Limestone', 'Panes'):       # the building dissolves in and out: keep its fade, only blacken it
        x = o.inputs[0].links[0].from_node; nt.links.new(e.outputs[0], x.inputs[2]); return
    if thin: print("see-through:", m.name)
    if img is None and (vol or thin): e = nt.nodes.new('ShaderNodeBsdfTransparent')
    nt.links.new(e.outputs[0], o.inputs[0])
def sign(col, root, B, sc, zc, w, h, mat, off=.014, n=24):
    S = np.linspace(sc-w/2, sc+w/2, n+1); V = np.concatenate([B.map(S, np.full(n+1, z), np.full(n+1, off)) for z in (zc-h/2, zc+h/2)]); me = bpy.data.meshes.new("sign")
    me.from_pydata([tuple(v) for v in V], [], [(i, i+1, n+2+i, n+1+i) for i in range(n)]); uv = me.uv_layers.new(); u = np.array([[i/n, 0, (i+1)/n, 0, (i+1)/n, 1, i/n, 1] for i in range(n)]).ravel(); uv.data.foreach_set("uv", u); me.materials.append(mat)
    o = bpy.data.objects.new("sign", me); col.objects.link(o); o.parent = root
def brand(s):
    mats = list(bpy.data.materials); side = art(2.9, .50, .86); front = art(1.24, .27, .86)
    for m in mats:
        if m.node_tree and any(n.type == 'OUTPUT_MATERIAL' for n in m.node_tree.nodes): black(m)
    def mk(n, i): m = new_mat(n)[0]; black(m, i); return m
    ms, mf = mk("SignSide", side), mk("SignFront", front)
    for col, root, B, kind in TR:
        for x in ((-2.42, 2.42) if kind == 'long' else (0,)):
            for far in (0, 1): sign(col, root, B, B.side(x, far), 1.17, 2.9, .50, ms)
        for c in (B.front, B.rear): sign(col, root, B, c, 2.905, 1.24, .27, mf, .02)
    w = bpy.context.scene.world
    if w and w.node_tree:
        for n in w.node_tree.nodes:
            if n.type == 'BACKGROUND':
                for l in list(n.inputs[1].links): w.node_tree.links.remove(l)
                n.inputs[1].default_value = 0
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("shot"); ap.add_argument("--frames"); ap.add_argument("--src", nargs='*', default=[]); ap.add_argument("--out", required=True); ap.add_argument("--threads", type=int, default=2); ap.add_argument("--part", default="0/1"); a = ap.parse_args()
    F = [int(x) for x in a.frames.split(",")] if a.frames else sorted({int(os.path.basename(p)[2:7]) for d in a.src for p in glob.glob(f"{d}/{a.shot}/f_?????.jpg")}); i, n = map(int, a.part.split("/")); F = F[i::n]
    d = f"{a.out}/{a.shot}"; os.makedirs(d, exist_ok=True); F = [f for f in F if not os.path.exists(f"{d}/m_{f:05d}.png")]
    if not F: sys.exit()
    s = getattr(shots, a.shot)(); brand(s); tmp = f"{CACHE}/brand_{os.getpid()}.exr"; cycles(720, 1280, 150, 8, tmp, 0); sc = bpy.context.scene; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.cycles.max_bounces = 0; sc.render.threads_mode = 'FIXED'; sc.render.threads = a.threads
    if s.sea: s.sea.tick = lambda t: None
    for f in F:
        t0 = time.time(); s.set(f); sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); rgb, z = water.read_exr(tmp); m = np.clip(rgb.astype(np.float32), 0, 1)
        if m[..., 1].max() > .02 and s.fx:                          # spray, silt and bubbles in front of a sign hide it by the same amount
            one, zero = np.ones_like(m), np.zeros_like(m); cam = water.cam_info(s.cam)
            for g in s.fx: one, zero = g(one, z, cam, f/30.), g(zero, z, cam, f/30.)
            m = m*np.clip((one-zero).mean(-1), 0, 1)[..., None]
        T = np.exp(-np.minimum(z, 200)*.045/s.sea.clarity) if s.sea and s.sea.under else np.ones(m.shape[:2])
        o = np.stack([np.clip(T, 0, 1), m[..., 1], m[..., 0]], -1); p = f"{d}/m_{f:05d}.png"; cv2.imwrite(p+".t.png", (o*65535*(1 if m[..., 1].max() > .02 else 0)).astype(np.uint16)); os.replace(p+".t.png", p); print(f"SIGN {a.shot} {f} {time.time()-t0:.1f}s cover {m[..., 1].mean()*100:.2f}%", flush=True)
