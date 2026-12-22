"""Paints the aircraft texture maps (colour + height) with PIL."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os, math
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G=R+"/assets/gen/"; B=R+"/assets/brand/"
os.makedirs(G,exist_ok=True)
YEL=(246,170,18); RED=(178,8,18); SAF=(232,84,16); GRN=(10,92,44); WHT=(238,236,226); NAVY=(16,26,58)
F=lambda s,w="Bold": ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf",s)
rng=np.random.default_rng(3)
def cloud(w,h,sc):
    a=rng.random((max(2,h//sc),max(2,w//sc))); return np.asarray(Image.fromarray((a*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255
def weather(im,amt=.10,dirt=(70,52,34)):
    a=np.asarray(im,float); h,w=a.shape[:2]; n=.5*cloud(w,h,240)+.3*cloud(w,h,60)+.2*cloud(w,h,12)
    a*= (1-amt/2+amt*(n-.35))[...,None]
    m=np.clip((n-.70)*.9,0,.07)[...,None]; a=a*(1-m)+np.array(dirt)*m
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))
logoH=Image.open(B+"jki_logo_white_horizontal.png"); logoV=Image.open(B+"jki_logo_white.png")
bb=logoV.getbbox(); brain=logoV.crop((0,0,logoV.width,int(logoV.height*.58))); brain=brain.crop(brain.getbbox())
def tint(l,c): 
    o=Image.new("RGBA",l.size,(*c,255)); o.putalpha(l.getchannel("A")); return o
def put(im,l,cx,cy,w,rot=0):
    l=l.resize((int(w),int(w*l.height/l.width)),Image.LANCZOS)
    if rot: l=l.rotate(rot,expand=True,resample=Image.BICUBIC)
    im.paste(l,(int(cx-l.width/2),int(cy-l.height/2)),l)
# ---------------- fuselage sides: x -4.8..2.0, z -1..1  (600 px/m)
PX=600; W=int(6.8*PX); H=2*PX
def side(right):
    im=Image.new("RGB",(W,H),YEL); d=ImageDraw.Draw(im); hm=Image.new("L",(W,H),128); hd=ImageDraw.Draw(hm)
    X=lambda x:(x+4.8)*PX if right else W-(x+4.8)*PX
    Z=lambda z:(1-z)*PX
    def band(z0,z1,c,off=0):      # cheat line, follows the body as it tapers
        pts=[]; 
        xs=np.linspace(2.0,-4.6,80); mid=lambda x: -.06+.0*x+ .10*max(0,(-x-1.2)/3.4)
        k=lambda x: 1-.55*max(0,(-x-1.0)/3.6)
        d.polygon([(X(x),Z(mid(x)+z1*k(x))) for x in xs]+[(X(x),Z(mid(x)+z0*k(x))) for x in xs[::-1]],fill=c)
    band(.012,.062,SAF); band(-.012,.012,WHT); band(-.062,-.012,GRN)
    # brand panel on the rear fuselage
    x0,x1=-3.02,-1.18; zc=-.10; hh=.185
    sl=.16
    d.polygon([(X(x1),Z(zc+hh)),(X(x0-sl*0),Z(zc+hh*.98)),(X(x0+sl),Z(zc-hh)),(X(x1-sl),Z(zc-hh))],fill=RED)
    o=8; d.line([(X(x1),Z(zc+hh)),(X(x0),Z(zc+hh*.98)),(X(x0+sl),Z(zc-hh)),(X(x1-sl),Z(zc-hh)),(X(x1),Z(zc+hh))],fill=WHT,width=o,joint="curve")
    put(im,logoH,X((x0+x1)/2),Z(zc),1.42*PX)
    # panel lines and rivets on the metal cowl, stringers on fabric
    dark=(120,70,6)
    for x in (.95,1.62): d.line([(X(x),0),(X(x),H)],fill=dark,width=4); hd.line([(X(x),0),(X(x),H)],fill=30,width=6)
    d.line([(X(.95),Z(-.36)),(X(1.95),Z(-.30))],fill=dark,width=3)
    for x in np.arange(1.0,1.92,.055):
        for z in (-.33,.13): d.ellipse([X(x)-4,Z(z)-4,X(x)+4,Z(z)+4],fill=(150,92,10)); hd.ellipse([X(x)-5,Z(z)-5,X(x)+5,Z(z)+5],fill=220)
    for i in range(7):            # cowl louvres
        x=1.12+i*.055; d.rounded_rectangle([X(x)-7,Z(-.12)-0,X(x)+7,Z(-.27)],5,fill=(96,52,4)); hd.rounded_rectangle([X(x)-7,Z(-.12),X(x)+7,Z(-.27)],5,fill=20)
    # door outline
    for (a,b) in (((.42,.2),(.42,-.52)),((.42,-.52),(-.32,-.52)),((-.32,-.52),(-.32,.2))): d.line([(X(a[0]),Z(a[1])),(X(b[0]),Z(b[1]))],fill=dark,width=4); hd.line([(X(a[0]),Z(a[1])),(X(b[0]),Z(b[1]))],fill=20,width=6)
    d.rounded_rectangle([min(X(-.24),X(-.12)),Z(-.17),max(X(-.24),X(-.12)),Z(-.20)],4,fill=(60,60,60))
    for z in (-.38,-.22,.08): hd.line([(X(-1.1),Z(z)),(X(-4.4),Z(z*.35+.02))],fill=170,width=10)
    f=F(74); d.text((X(-3.62),Z(-.045)),"KK-07",font=f,fill=NAVY,anchor="mm")
    n="R" if right else "L"
    weather(im,.12).save(G+f"yel_side_{n}.png"); hm.filter(ImageFilter.GaussianBlur(2)).save(G+f"yel_side_{n}_h.png")
side(True); side(False)
# ---------------- wings: u span (root->tip) 5.2 m, v around chord (0-.5 upper TE->LE, .5-1 lower LE->TE)
WW,WH=4096,2048
def wingtex(right,damage):
    im=Image.new("RGB",(WW,WH),YEL); d=ImageDraw.Draw(im); hm=Image.new("L",(WW,WH),120); hd=ImageDraw.Draw(hm); al=Image.new("L",(WW,WH),255)
    U=lambda y: y/5.2*WW
    # tricolour bands near the tip, upper and lower
    for (a,b,c) in ((4.28,4.38,SAF),(4.38,4.48,WHT),(4.48,4.58,GRN)): d.rectangle([U(a),0,U(b),WH],fill=c)
    # ribs
    for i in range(15):
        x=U(.05+i*.36); d.line([(x,0),(x,WH)],fill=(206,122,4) if not (U(4.28)<x<U(4.58)) else None,width=5); hd.line([(x,0),(x,WH)],fill=235,width=16)
    # control surfaces
    for v0,v1 in ((.0,.115),(.885,1.0)):
        e=v1 if v0==0 else v0
        d.line([(0,e*WH),(U(4.95),e*WH)],fill=(90,54,4),width=8); hd.line([(0,e*WH),(U(4.95),e*WH)],fill=0,width=12)
        for y in (.1,2.55,4.95): d.line([(U(y),v0*WH),(U(y),v1*WH)],fill=(90,54,4),width=8); hd.line([(U(y),v0*WH),(U(y),v1*WH)],fill=0,width=12)
    # wordmark. Upper surface reads from behind the aircraft, lower surface reads from ahead/below.
    # chord is ~1.55 m over .5*WH px (cosine spacing removed by the v map), span 5.2 m over WW
    sx=WW/5.2; sy=(WH*.5)/1.55
    def mark(cy,flipx,flipy,cx=2.3,wid=3.0):
        w=int(wid*sx); h=int(wid*logoH.height/logoH.width*sy); l=tint(logoH,RED).resize((w,h),Image.LANCZOS)
        if flipx: l=l.transpose(Image.FLIP_LEFT_RIGHT)
        if flipy: l=l.transpose(Image.FLIP_TOP_BOTTOM)
        im.paste(l,(int(U(cx)-w/2),int(cy*WH-h/2)),l)
    # texture row 0 = v1 (top of image is v=1): convert below via final flip
    # upper: v small at TE. After the flip, image-up = LE. right wing: u increases toward the right (from behind)
    mark(.28,not right,True)
    mark(.72,right,False)
    if damage:
        r=np.random.default_rng(11); a=ImageDraw.Draw(al)
        def hole(x,y,s):
            pts=[(x+s*(.6+.6*r.random())*math.cos(t)*1.0,y+s*(.6+.6*r.random())*math.sin(t)*.9) for t in np.linspace(0,6.28,13)[:-1]]
            ch=[(x+(p-x)*1.7,y+(q-y)*1.7) for p,q in pts]; d.polygon(ch,fill=(46,30,16)); a.polygon(pts,fill=0)
        for k in range(26):
            y=2.7+r.random()*2.1; c=.14+r.random()*.27; hole(U(y),c*WH,8+r.random()*20)
            hole(U(y+r.normal()*.03),(1-c)*WH,8+r.random()*16)
        for (y,c,s) in ((3.55,.16,56),(3.8,.2,44),(3.3,.24,38),(4.1,.14,50),(4.35,.22,34)): hole(U(y),c*WH,s); hole(U(y),(1-c)*WH,s*.8)
    im=weather(im,.10).transpose(Image.FLIP_TOP_BOTTOM); hm=hm.filter(ImageFilter.GaussianBlur(5)).transpose(Image.FLIP_TOP_BOTTOM); al=al.transpose(Image.FLIP_TOP_BOTTOM)
    n="R" if right else "L"
    if damage: im.save(G+"yel_wing_R_dmg.png"); al.save(G+"yel_wing_R_dmg_a.png")
    else: im.save(G+f"yel_wing_{n}.png"); hm.save(G+"yel_wing_h.png")
wingtex(True,False); wingtex(False,False); wingtex(True,True)
# ---------------- fin: x -5.2..-3.8, z -.1..1.3
def fin(right):
    s=1024; im=Image.new("RGB",(s,s),YEL); d=ImageDraw.Draw(im); k=s/1.4
    X=lambda x:(x+5.2)*k if right else s-(x+5.2)*k
    Z=lambda z:(1.3-z)*k
    d.rectangle([0,0,s,Z(.30)],fill=RED)
    for (a,b,c) in ((.27,.30,SAF),(.24,.27,WHT),(.21,.24,GRN)): d.rectangle([0,Z(b),s,Z(a)],fill=c)
    put(im,brain,X(-4.60),Z(.66),.46*k)
    d.line([(X(-4.52),0),(X(-4.52),s)],fill=(80,10,10),width=4)
    weather(im,.08).save(G+f"yel_fin_{'R' if right else 'L'}.png")
fin(True); fin(False)
