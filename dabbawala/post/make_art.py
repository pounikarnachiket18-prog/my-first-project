"""Paints lid codes, floor numbers and the logo (PIL)."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/assets/fonts/';O=R+'/assets/art/';os.makedirs(O,exist_ok=True)
f=lambda n,s:ImageFont.truetype(F+n,s)
PM='PermanentMarker-Regular.ttf'
def text(d,xy,s,size,col,font=PM):
    d.text(xy,s,font=f(font,size),fill=col,anchor='mm')
# hero lid: five separate layers so each part can paint itself on
parts={'vlp':((512,235),'VLP',215),'st':((512,515),'3',360),'dw':((235,775),'9',215),'bl':((500,790),'EX',215),'fl':((770,775),'12',215)}
allim=Image.new('RGBA',(1024,1024),(255,255,255,0));da=ImageDraw.Draw(allim)
for k,(xy,s,z) in parts.items():
    im=Image.new('RGBA',(1024,1024),(255,255,255,0));text(ImageDraw.Draw(im),xy,s,z,(255,250,238,255));im.save(O+f'hero_{k}.png');text(da,xy,s,z,(255,250,238,255))
allim.save(O+'hero_all.png')
random.seed(4)
ORI=['BO','AND','GOR','KAN','MLD','SCZ','KHR','BA','DR','GHA','MUL','THN'];BL=['EX','MB','AI','NP','LIC','TA','SB','RB']
COL=[(160,14,20),(12,40,120),(16,16,18),(10,90,50),(190,80,0)]
for i in range(20):
    im=Image.new('RGBA',(512,512),(0,0,0,0));d=ImageDraw.Draw(im);c=random.choice(COL)+(255,);c2=random.choice(COL)+(255,)
    text(d,(256,115),random.choice(ORI),100,c);text(d,(256,250),str(random.choice([1,2,4,5,6,7,8,10,11])),170,c2)
    text(d,(256,395),f"{random.randint(1,14)} {random.choice(BL)} {random.randint(1,22)}",88,c)
    im.rotate(random.uniform(-6,6)).save(O+f'code_{i:02d}.png')
for n in '1234':
    im=Image.new('RGBA',(512,512),(255,255,255,0));text(ImageDraw.Draw(im),(256,250),n,400,(255,255,255,255),'Poppins-ExtraBold.ttf');im.save(O+f'num_{n}.png')
# logo: brain traced from the user's own film, wordmark reset in the matching face
src=Image.open(sys.argv[1]).crop((560,0,900,360)) if len(sys.argv)>1 else None
if src:
    u=[x for x in os.listdir(F) if x.startswith('Unbounded')][0];q=f(u,150);q.set_variation_by_axes([740])
    w=int(q.getlength('Just KnowIt'));L=Image.new('RGBA',(w+60,620),(255,255,255,0))
    L.paste(src,((w+60-340)//2,10),src);ImageDraw.Draw(L).text(((w+60)//2,490),'Just KnowIt',font=q,fill='white',anchor='mm')
    L=L.crop(L.getbbox());L.save(O+'logo.png')
    b=Image.new('RGBA',(2048,512),(255,255,255,0));z=L.resize((int(L.width*440/L.height),440),3);b.paste(z,((2048-z.width)//2,36),z);b.save(O+'logo_band.png')
