import sys, numpy as np; what, shot, n = sys.argv[1:4]; n=int(n); sys.argv=['x']; sys.path.insert(0,'shots'); exec(f'from {what} import *'); reset(); f=globals()[shot]()
sc=bpy.context.scene; cam=sc.camera; O=None; X=[]; R_=[]
for i in range(n):
    f(i/30); bpy.context.view_layer.update()
    if O is None: O=[o for o in bpy.data.objects if o.type=='EMPTY' and any(k in o.name for k in ('head','torso','hand','foot','mate_root','_root')) ]; NM=[o.name for o in O]
    X.append([tuple(o.matrix_world.translation) for o in O]+[tuple(cam.matrix_world.translation)]); q=cam.matrix_world.to_quaternion()@Vector((0,0,-1)); R_.append(tuple(q))
X=np.array(X); D=np.linalg.norm(np.diff(X,axis=0),axis=2); C=np.degrees(np.linalg.norm(np.diff(np.array(R_),axis=0),axis=1)); NM.append('CAMERA'); out=[]
med=np.array([np.median(D[max(0,i-3):i+4],axis=0) for i in range(len(D))])      # a pop: one step far longer than its neighbours
P=np.argwhere((D>.10)&(D>4*med+.05)); g={}
for i,j in P: g.setdefault(int(i)+1,[]).append((round(float(D[i,j]),2),NM[j]))
print('JERK',what,shot,'objs',len(O),'|',' ; '.join(f'f{k}: {len(v)}x max {max(v)}' for k,v in sorted(g.items())[:12]) or 'smooth','| cam', [int(i)+1 for i in np.where((C>1.2)&(C>4*np.array([np.median(C[max(0,i-3):i+4]) for i in range(len(C))])))[0]][:6],flush=True)
