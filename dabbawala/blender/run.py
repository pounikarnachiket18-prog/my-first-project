import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import argparse,importlib;from kit import *
p=argparse.ArgumentParser();p.add_argument('scene');p.add_argument('--out');p.add_argument('--a',type=int,default=0);p.add_argument('--b',type=int,default=10**6);p.add_argument('--step',type=int,default=1)
p.add_argument('--w',type=int,default=720);p.add_argument('--spp',type=int,default=20);p.add_argument('--at',help='comma seconds');q=p.parse_args()
reset(q.w,q.w*16//9,q.spp);F=importlib.import_module(q.scene).build();out=q.out or R+'/frames/'+q.scene
if q.at:
    for t in q.at.split(','):f=round(float(t)*FPS);F.render(out,f,f+1,2)
else:F.render(out,q.a,min(q.b,F.n),q.step)
