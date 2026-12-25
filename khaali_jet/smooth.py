"""Computes the missing odd frames of a shot from its two rendered neighbours, for smooth 30 fps motion. A real odd frame is always used as it is.
RIFE 4.9 as ONNX: huggingface.co/yuvraj108c/rife-onnx, rife49_ensemble_True_scale_1_sim.onnx (path in $RIFE)
usage: RIFE=<model.onnx> smooth.py <out_dir> <in_dir> [<in_dir> ...]   earlier folders win where they hold the whole shot"""
import sys, os, re, time, numpy as np, cv2
def job(net, p, q, o):
    if os.path.exists(o): return
    A, B = cv2.imread(p), cv2.imread(q); h, w = A.shape[:2]; H, W = -h % 64, -w % 64
    f = lambda im: (cv2.copyMakeBorder(im, 0, H, 0, W, cv2.BORDER_REPLICATE)[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None]
    r = net.run(None, dict(img0=f(A), img1=f(B), timestep=np.array([.5], np.float32)))[0][0][:, :h, :w]
    cv2.imwrite(o + ".tmp.png", (r.clip(0, 1) * 255 + .5).astype(np.uint8).transpose(1, 2, 0)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(o + ".tmp.png", o)
if __name__ == "__main__":
    import onnxruntime as ort; op = ort.SessionOptions(); op.intra_op_num_threads = int(os.environ.get("THREADS", 2)); net = ort.InferenceSession(os.environ["RIFE"], op); t0 = time.time()
    out, dirs = sys.argv[1], sys.argv[2:]; os.makedirs(out, exist_ok=True); J = []; have = {}
    for d in dirs[::-1]:
        F = {}
        for n in os.listdir(d):
            m = re.match(r"([a-zA-Z]+)_(\d{4})\.png$", n)
            if m: F.setdefault(m[1], {})[int(m[2])] = os.path.realpath(f"{d}/{n}")
        for s, v in F.items():
            if s not in have or len(v) >= len(have[s]) * .98: have[s] = v
    for s, v in have.items():
        for i in sorted(v):
            o = f"{out}/{s}_{i:04d}.png"
            if os.path.realpath(o) != v[i]:
                if os.path.lexists(o): os.remove(o)
                if os.path.exists(f"{out}/{s}_{i - 1:04d}.png") and i % 2 == 0 and not os.path.islink(f"{out}/{s}_{i - 1:04d}.png"): os.remove(f"{out}/{s}_{i - 1:04d}.png")
                os.symlink(v[i], o)
            if i + 2 in v and i + 1 not in v: J.append((v[i], v[i + 2], f"{out}/{s}_{i + 1:04d}.png"))
    print(len(J), "in-between frames", flush=True)
    for n, k in enumerate(J):
        job(net, *k)
        if n % 50 == 0: print(n, round(time.time() - t0), flush=True)
    print("done", round(time.time() - t0))
