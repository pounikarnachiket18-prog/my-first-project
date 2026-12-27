from fetch import *
from PIL import Image,ImageDraw
L=[f"S2{a}_45RVL_{d}_0_L2A" for a,d in(("A",20221118),("A",20221128),("B",20221113),("B",20221123),("A",20231113),("B",20231118),("A",20231123),("B",20231128),("A",20241107),("B",20241112),("A",20241117),("B",20241122))]
def th(s):
    try:
        with rasterio.open(url(s)) as f:return f.read(out_shape=(3,400,400)),f.crs,f.bounds
    except Exception as e:return None,str(e),0
R=list(ThreadPoolExecutor(12).map(th,L));sh=Image.new("RGB",(1600,1200))
for i,(s,(a,c,b)) in enumerate(zip(L,R)):
    print(s,c,b)
    if a is not None:im=Image.fromarray(a.transpose(1,2,0));ImageDraw.Draw(im).text((5,5),s,fill=(255,0,0));sh.paste(im,(i%4*400,i//4*400))
sh.save(S+"thumbs.png")
