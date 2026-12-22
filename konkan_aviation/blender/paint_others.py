from paint_livery import *
SIL=(176,180,184); GREY=(150,156,164)
def emblem(s=512):
    """Fictional club badge: solid teal kite, amber sun over two waves. Deliberately not round and without
    concentric rings, so it cannot read as a national roundel when small or motion-blurred."""
    k=4*s; im=Image.new("RGBA",(k,k),(0,0,0,0)); d=ImageDraw.Draw(im); c=k/2
    kite=lambda r:[(c,c-r),(c+r*.86,c),(c,c+r),(c-r*.86,c)]
    d.polygon(kite(k*.5),fill=(244,190,60,255)); d.polygon(kite(k*.445),fill=(10,92,98,255))
    d.pieslice([k*.34,k*.27,k*.66,k*.59],180,360,fill=(244,190,60,255))
    for i,w in enumerate((.25,.17)):
        z=k*(.53+i*.12); pts=[(x,z+k*.024*math.sin((x/k)*math.pi*9+i)) for x in np.linspace(c-k*w,c+k*w,400)]
        for x,y in pts: d.ellipse([x-k*.025,y-k*.025,x+k*.025,y+k*.025],fill=(244,190,60,255))
    return im.resize((s,s),Image.LANCZOS)
EMB=emblem()
def rivets(d,hd,p0,p1,n,r=3):
    for t in np.linspace(0,1,n):
        x=p0[0]+(p1[0]-p0[0])*t; y=p0[1]+(p1[1]-p0[1])*t
        d.ellipse([x-r,y-r,x+r,y+r],fill=(120,123,128)); hd.ellipse([x-r-1,y-r-1,x+r+1,y+r+1],fill=235)
def line(d,hd,a,b,w=4,c=(84,88,94)): d.line([a,b],fill=c,width=w); hd.line([a,b],fill=10,width=w+3)
def text_big(t,size,fill): 
    f=F(size,"ExtraBold"); bb=f.getbbox(t); im=Image.new("RGBA",(bb[2]-bb[0]+8,bb[3]-bb[1]+8),(0,0,0,0)); ImageDraw.Draw(im).text((4-bb[0],4-bb[1]),t,font=f,fill=(*fill,255)); return im
# CHASE sides: x -5.6..3.1 (8.7 m), z -.9..1.1 (2 m), 640 px/m
PX=640; XA,XB,ZA,ZB=-5.6,3.1,-.9,1.1
def chase_side(right):
    W,H=int((XB-XA)*PX),int((ZB-ZA)*PX); im=Image.new("RGB",(W,H),SIL); d=ImageDraw.Draw(im); hm=Image.new("L",(W,H),128); hd=ImageDraw.Draw(hm)
    X=lambda x:(x-XA)*PX if right else W-(x-XA)*PX
    Z=lambda z:(ZB-z)*PX
    r=np.random.default_rng(5)
    xs=[2.0,1.3,.62,-.1,-.62,-1.25,-1.85,-2.45,-3.1,-3.8,-4.5]
    for a,b in zip(xs,xs[1:]):     # subtle tone change per panel
        for z0,z1 in ((.6,.14),(.14,-.3),(-.3,-.9)):
            t=int(r.integers(-9,9)); d.rectangle([min(X(a),X(b)),Z(z0),max(X(a),X(b)),Z(z1)],fill=tuple(c+t for c in SIL))
    # saffron band with green edge around the rear fuselage
    for a,b,c in ((-3.55,-3.95,(228,92,24)),(-3.95,-4.03,(236,234,224)),(-4.03,-4.25,(14,96,52))): d.rectangle([min(X(a),X(b)),0,max(X(a),X(b)),H],fill=c)
    for x in xs:
        line(d,hd,(X(x),0),(X(x),H)); rivets(d,hd,(X(x)+13,0),(X(x)+13,H),46); rivets(d,hd,(X(x)-13,0),(X(x)-13,H),46)
    for z in (.14,-.3):
        line(d,hd,(X(2.0),Z(z)),(X(-5.2),Z(z*.6+.06))); rivets(d,hd,(X(2.0),Z(z)-13),(X(-5.2),Z(z*.6+.06)-13),190)
    for (x,z,w,h) in ((-1.45,-.09,.22,.16),(-2.15,.0,.26,.2),(.95,-.1,.3,.22)):   # hatches
        d.rounded_rectangle([X(x)-w/2*PX,Z(z)-h/2*PX,X(x)+w/2*PX,Z(z)+h/2*PX],14,outline=(70,74,80),width=5); hd.rounded_rectangle([X(x)-w/2*PX,Z(z)-h/2*PX,X(x)+w/2*PX,Z(z)+h/2*PX],14,outline=0,width=8)
    t=text_big("417",int(.62*PX/.73),(24,26,32)); im.paste(t,(int(X(-.15)-t.width/2),int(Z(-.12)-t.height/2)),t)
    put(im,EMB,X(-2.95),Z(-.02),.52*PX)
    d.rectangle([min(X(2.05),X(3.1)),0,max(X(2.05),X(3.1)),H],fill=(26,34,58))
    d.rectangle([min(X(2.72),X(3.1)),0,max(X(2.72),X(3.1)),H],fill=(228,92,24))
    for i in range(9): d.line([(X(2.08+.0),Z(-.6+i*.14)),(X(1.96),Z(-.6+i*.14))],fill=(40,42,46),width=6)
    a=np.asarray(weather(im,.12,(60,58,54)),float); st=cloud(W,H,5)-.5; a+=(st*7)[...,None]
    im=Image.fromarray(np.clip(a,0,255).astype('uint8')); n="R" if right else "L"
    im.save(G+f"chase_side_{n}.png"); hm.filter(ImageFilter.GaussianBlur(1)).save(G+f"chase_side_{n}_h.png")
chase_side(True); chase_side(False)
def metal_wing(name,base,emb_at,emb_w,span,chord,txt=None,tip=None,dark=False):
    W,H=4096,2048; im=Image.new("RGB",(W,H),base); d=ImageDraw.Draw(im); hm=Image.new("L",(W,H),128); hd=ImageDraw.Draw(hm); r=np.random.default_rng(8)
    xs=np.linspace(0,W,15); vs=[.03,.12,.24,.36,.45,.55,.64,.76,.88,.97]
    for a,b in zip(xs,xs[1:]):
        for u,v in zip(vs,vs[1:]):
            t=int(r.integers(-8,8)); d.rectangle([a,u*H,b,v*H],fill=tuple(max(0,c+t) for c in base))
    lc=(90,94,100) if not dark else (32,38,46)
    for x in xs: line(d,hd,(x,0),(x,H),4,lc); [rivets(d,hd,(x+q,0),(x+q,H),120,2) for q in (10,)] if not dark else 0
    for v in vs: line(d,hd,(0,v*H),(W,v*H),4,lc); rivets(d,hd,(0,v*H+11),(W,v*H+11),240,2) if not dark else 0
    for v0,v1 in ((0,.13),(.87,1)): d.line([(W*.5,(v1 if v0==0 else v0)*H),(W*.96,(v1 if v0==0 else v0)*H)],fill=(40,42,46),width=9); d.line([(W*.5,v0*H),(W*.5,v1*H)],fill=(40,42,46),width=9)
    if tip: d.rectangle([W*.90,0,W,H],fill=tip)
    if emb_at:
        w=emb_w/span*W; h=emb_w/chord*H*.5
        for v in (.26,.74): e=EMB.resize((int(w),int(h)),Image.LANCZOS); im.paste(e,(int(emb_at*W-w/2),int(v*H-h/2)),e)
    weather(im,.12,(60,58,54)).transpose(Image.FLIP_TOP_BOTTOM).save(G+name+".png"); hm.filter(ImageFilter.GaussianBlur(1)).transpose(Image.FLIP_TOP_BOTTOM).save(G+name+"_h.png")
metal_wing("chase_wing",SIL,.62,1.25,6.4,1.9,tip=(228,92,24))
metal_wing("jet_wing",(186,192,200),.72,1.2,5.6,2.3)
metal_wing("navy_wing",(66,82,98),.62,1.2,5.7,2.2,dark=True)
EMB.save(G+"emblem.png")
