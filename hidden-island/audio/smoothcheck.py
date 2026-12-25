import cv2,numpy as np,sys,glob
for n in sys.argv[1:]:   # frames that differ far more than both neighbours
    p=None;d=[]
    for f in sorted(glob.glob(f'g_{n}/*.png')):
        a=cv2.imread(f,cv2.IMREAD_REDUCED_COLOR_8).astype(float)
        if p is not None:d.append(abs(a-p).mean())
        p=a
    d=np.array(d); m=np.array([np.median(np.r_[d[max(0,i-4):i],d[i+1:i+5]]) for i in range(len(d))]); r=d/(m+.3); print(n,'lone jumps',[(i+1,round(r[i],2),round(d[i],1)) for i in np.where(r>1.5)[0]],'near-still',[i+1 for i in np.where(r<.5)[0]])
