import sys, numpy as np; what, shot, n = sys.argv[1:4]; n=int(n); import os; a0,a1=[int(x) for x in os.environ.get('PART','0-%d'%n).split('-')]; LIGHT=os.environ.get('LIGHT'); sys.argv=['x']; sys.path.insert(0,'shots'); exec(f'from {what} import *'); 
if LIGHT:      # bodies only: no water surface, no crowd
    for c in [v for v in list(globals().values()) if isinstance(v,type) and v.__name__ in ('Sea','Company','Swell')]: c.at=lambda s,*a,**k: None
reset(); f=globals()[shot]()
sc=bpy.context.scene; cam=sc.camera; O=None; A=[]; X=[]; R_=[]
for i in range(a0,a1):
    f(i/30); bpy.context.view_layer.update()
    if O is None: ROOT=[o for o in bpy.data.objects if o.type=='EMPTY' and not o.parent and sum(1 for _ in o.children)>20]; O=[o for o in bpy.data.objects if o.type=='EMPTY' and any(k in o.name for k in ('head','torso','hand','foot','mate_root','_root')) ]; NM=[o.name for o in O]
    A.append([tuple(o.matrix_world.to_quaternion()@Vector((1,0,0))) for o in ROOT]); X.append([tuple(o.matrix_world.translation) for o in O]+[tuple(cam.matrix_world.translation)]); q=cam.matrix_world.to_quaternion()@Vector((0,0,-1)); R_.append(tuple(q))
X=np.array(X); D=np.linalg.norm(np.diff(X,axis=0),axis=2); C=np.degrees(np.linalg.norm(np.diff(np.array(R_),axis=0),axis=1)); NM.append('CAMERA'); out=[]
med=np.array([np.median(D[max(0,i-3):i+4],axis=0) for i in range(len(D))])      # a pop: one step far longer than its neighbours
P=np.argwhere((D>.10)&(D>4*med+.05)); g={}
for i,j in P: g.setdefault(int(i)+1+a0,[]).append((round(float(D[i,j]),2),NM[j]))
print('JERK',what,shot,'objs',len(O),'|',' ; '.join(f'f{k}: {len(v)}x max {max(v)}' for k,v in sorted(g.items())[:12]) or 'smooth','| cam', [int(i)+1 for i in np.where((C>1.2)&(C>4*np.array([np.median(C[max(0,i-3):i+4]) for i in range(len(C))])))[0]][:6],flush=True)

if ROOT: a=np.array(A); v=np.degrees(np.linalg.norm(np.diff(a,axis=0),axis=2)); print('TURN',shot,'| fastest turn per frame, degrees:',v.max(0).round(2),'| nose up/down range',np.degrees(np.arcsin(a[...,2])).min().round(1),np.degrees(np.arcsin(a[...,2])).max().round(1),'OK' if v.max()<2 else 'TOO FAST',flush=True)
if a0: sys.exit()
k=n//3; f((n-1)/30); f(k/30); bpy.context.view_layer.update(); y=np.array([tuple(o.matrix_world.translation) for o in O]+[tuple(cam.matrix_world.translation)]); e=np.linalg.norm(y-X[k],axis=1); w=[(round(float(e[i]),3),NM[i]) for i in np.argsort(-e)[:3] if e[i]>.02]; print('SAME',shot,'| same frame, other order:',w or 'identical',flush=True)
