import sys,glob
from PIL import Image,ImageDraw
O=sys.argv[1];F=[f for s in sys.argv[2:] for f in sorted(glob.glob(f'{O}/{s}/*.png')) if not f.endswith('.tmp.png')]
if not F: sys.exit('no frames')
im=[Image.open(f).convert('RGB') for f in F];w,h=im[0].size;c=min(6,len(im));S=Image.new('RGB',(w*c,h*((len(im)+c-1)//c)));d=ImageDraw.Draw(S)
for k,(f,i) in enumerate(zip(F,im)): S.paste(i,(k%c*w,k//c*h));d.text((k%c*w+5,k//c*h+5),f[len(O)+1:-4],fill=(255,255,0))
S.save(O+'/sheet.jpg',quality=88);print(O+'/sheet.jpg',S.size)
