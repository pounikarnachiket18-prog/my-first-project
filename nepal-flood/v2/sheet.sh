# sheet.sh out.png w h img... : side-by-side contact sheet
/tmp/claude-0/s/242091218956/scratchpad/bl/bin/python - "$@" <<'P'
import sys
from PIL import Image
o,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);f=sys.argv[4:];n=min(len(f),max(1,1600//w));s=Image.new('RGB',(w*n,h*-(-len(f)//n)))
for i,x in enumerate(f):
    try:s.paste(Image.open(x).convert('RGB').resize((w,h)),(i%n*w,i//n*h))
    except Exception as e:print(x,e)
s.save(o)
P
