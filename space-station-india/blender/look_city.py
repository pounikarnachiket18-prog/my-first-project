import time; from city import *
which,O,W,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); s=reset(W,W*16//9,spp); t=time.time(); import landmarks as LM
getattr(LM,"shot_"+which)(); t1=time.time(); render(O); print("RENDER",which,"build",round(t1-t),"render",round(time.time()-t1))
