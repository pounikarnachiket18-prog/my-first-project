"""fill the skipped in-between frames of smooth shots with RIFE (never across a cut). usage: tween.py [shot ...]"""
import sys,os,glob,numpy as np,onnxruntime as ort
from PIL import Image
F="/home/user/data/film"; T="/home/user/data/film_tween"; so=ort.SessionOptions(); so.intra_op_num_threads=int(os.environ.get("TH","4")); S=ort.InferenceSession("/home/user/data/rife/rife.onnx",so)
def L(p): x=np.asarray(Image.open(p).convert("RGB"),np.float32)/255; h,w=x.shape[:2]; return np.pad(x,((0,-h%64),(0,-w%64),(0,0)),mode="edge").transpose(2,0,1)[None],h,w
def mid(a,b,out):
    x,h,w=L(a); y,_,_=L(b); o=S.run(None,dict(img0=x,img1=y,timestep=np.array([.5],np.float32)))[0][0].transpose(1,2,0)[:h,:w]; Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(out)
if __name__=="__main__":
    for s in sys.argv[1:] or sorted(os.listdir(F)):
        if not os.path.isdir(f"{F}/{s}"): continue
        os.makedirs(f"{T}/{s}",exist_ok=True); have={int(os.path.basename(p)[:4]) for p in glob.glob(f"{F}/{s}/[0-9]*.png")}; k=0
        for i in range(max(have,default=0)):
            o=f"{T}/{s}/{i:04d}.png"
            if i not in have and i-1 in have and i+1 in have and not os.path.exists(o): mid(f"{F}/{s}/{i-1:04d}.png",f"{F}/{s}/{i+1:04d}.png",o); k+=1
        print("TWEEN",s,k,flush=True)
