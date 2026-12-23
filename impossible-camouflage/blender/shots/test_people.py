import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.core import *; from lib.people import *
names=sys.argv[2].split(','); reset(); sky(); sun(); 
box((40,40,.1),(0,0,-.05),planks('deck','#c9834f'),uvm=True)
E_=['stern','happy','talk','worry','smirk','calm','cheer','shock']
for i,n in enumerate(names):
    p=cast(n,E_[i%8]); p.place(((i-(len(names)-1)/2)*.95,0,0),8 if i%2 else -8)
camera((0,-6.4,1.5),(0,0,.95),32)
render(sys.argv[1],1100,700,24)
