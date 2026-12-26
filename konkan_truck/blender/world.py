"""Monsoon ghat road in the Konkan. The road runs along +X, hill on +Y (truck's left), valley on -Y."""
from kit import *
import numpy as np
from mathutils import noise as N
A,K=16.,math.tau/130; HW=3.6; XA,XB=-200,430
yc=lambda x:A*np.sin(K*x); dyc=lambda x:A*K*np.cos(K*x); zr=lambda x:.045*x
def P(x,d,h=0): return Vector((x,float(yc(x)+d*math.sqrt(1+dyc(x)**2)),float(zr(x)+h)))
def fb(x,y,s,o=4,z=0): return N.fractal(Vector((x*s,y*s,z)),1.,2.,o)
FALLS=[(36,2.6,8),(52,.7,0),(90,1.6,4),(112,2.6,9),(148,.9,1),(171,2.4,7),(205,1.4,4),(238,.8,0),(262,2.8,9)]
VIS=lambda loc,R:True
sm=lambda a,b,v:(lambda t:t*t*(3-2*t))(min(1,max(0,(v-a)/(b-a))))
def H(x,d):
    if d>=3.7:
        cut=5.5+3.2*fb(x,3,.03,3)+sum(h*math.exp(-((x-c)/7)**2) for c,w,h in FALLS if abs(x-c)<24); e=4.9+.5*fb(x,0,.12,3); w=2.4+fb(x,9,.06,2)
        h=-.28*sm(3.7,4.15,d)+.28*sm(4.4,4.9,d)
        t=sm(e,e+w+1,d); h+=cut*t
        r=t*(1-sm(e+w,e+w+7,d)); h+=r*(1.5*fb(x*1.0,d*2.2,.33,6,h*.4)+.55*fb(x*2.2,d*3,.8,4,h)-.5*abs(fb(x,h*2.5,.5,3)))
        q=max(0,d-e-w); h+=.62*(q if q<90 else 90+45*(1-math.exp(-(q-90)/45)))+q/(q+9)*2.4*fb(x,d,.035,5); return h
    if d<=-3.7:
        q=-d; h=-.06*sm(3.7,4.3,q)+.10*fb(x,d,.8,3)*sm(4,5,q); u=max(0,q-5.0-1.2*fb(x,5,.05,2)); h-=.72*u*(1 if u<95 else 95/u)
        return h+u/(u+8)*3.2*fb(x,d,.035,5)
    return .05*(1-(d/HW)**2)
def phimg(ph,n): return f'{ph}/tex/{n}.jpg'
def boxtex(t,path,vec,data=False,bl=.35):
    x=t.n('TexImage',projection='BOX',projection_blend=bl); x.image=bpy.data.images.load(path,check_existing=True)
    if data: x.image.colorspace_settings.name='Non-Color'
    t.l(vec,x.inputs[0]); return x.outputs[0]
def scaled(t,sc,co='Object'):
    m=t.n('Mapping'); t.l(t.n('TexCoord').outputs[co],m.inputs[0]); m.inputs['Scale'].default_value=(sc,)*3; return m.outputs[0]
def mats(ph):
    M={}
    t=NT('road'); uv=scaled(t,1/3.2,'UV'); col=t.img(phimg(ph,'asphalt_02_diff'),uv); u=t.n('SeparateXYZ'); t.l(t.n('TexCoord').outputs['UV'],u.inputs[0])
    pud=t.ramp(t.noise(.33,6),.47,.58); ab=t.n('Math',operation='ABSOLUTE'); t.l(u.outputs[1],ab.inputs[0]); e=t.n('MapRange'); [setattr(e.inputs[i],'default_value',v) for i,v in((1,2.7),(2,3.6))]; t.l(ab.outputs[0],e.inputs[0])
    en=t.n('Math',operation='MULTIPLY_ADD'); t.l(e.outputs[0],en.inputs[0]); en.inputs[1].default_value=1.; sub=t.n('Math',operation='SUBTRACT'); t.l(t.noise(1.4,8),sub.inputs[0]); sub.inputs[1].default_value=.55; t.l(sub.outputs[0],en.inputs[2]); mud=t.ramp(en.outputs[0],.25,.75)
    c=t.mix(.62,col,(.030,.031,.034)); c=t.mix(t.mix(.55,(0,0,0),pud),c,(.012,.013,.015)); c=t.mix(mud,c,t.mix(t.noise(3),(.035,.021,.013),(.085,.047,.027)))
    ln=t.n('Math',operation='COMPARE'); t.l(ab.outputs[0],ln.inputs[0]); ln.inputs[1].default_value=3.05; ln.inputs[2].default_value=.055; wn=t.ramp(t.noise(6,8),.42,.55); c=t.mix(t.mix(ln.outputs[0],(0,0,0),t.mix(.75,(0,0,0),wn)),c,(.55,.53,.47))
    rg=t.mix(pud,(.33,.33,.33),(.035,.035,.035)); rg=t.mix(mud,rg,(.45,.45,.45)); d=t.mix(pud,t.img(phimg(ph,'asphalt_02_disp'),uv,True),(.5,.5,.5)); t.bump(d,.7,.02); M['road']=t.set(Base_Color=c,Roughness=rg,Specular_IOR_Level=.6)
    t=NT('ground'); g=t.n('NewGeometry'); sp=t.n('SeparateXYZ'); t.l(g.outputs['Normal'],sp.inputs[0]); v=scaled(t,1/4.5); rk=boxtex(t,phimg(ph,'cliff_side_diff'),v); red=boxtex(t,phimg(ph,'cracked_red_ground_diff'),scaled(t,1/2.6)); gr=boxtex(t,phimg(ph,'aerial_grass_rock_diff'),scaled(t,1/6))
    lat=t.mix(.62,t.mix(1.,rk,(.62,.27,.15),'MULTIPLY'),t.mix(1.,red,(.42,.17,.09),'MULTIPLY')); lat=t.mix(t.ramp(t.noise(.5,8),.45,.7),lat,t.mix(1.,lat,(.30,.26,.24),'MULTIPLY'))
    a=t.n('Math',operation='MULTIPLY_ADD'); t.l(t.noise(.55,8),a.inputs[0]); a.inputs[1].default_value=.9; t.l(sp.outputs[2],a.inputs[2]); ms=t.ramp(a.outputs[0],1.02,1.22) if 0 else None
    b=t.n('MapRange'); t.l(a.outputs[0],b.inputs[0]); b.inputs[1].default_value=.98; b.inputs[2].default_value=1.2
    green=t.mix(.55,t.mix(1.,gr,(.26,.42,.12),'MULTIPLY'),t.mix(t.noise(.9,7),(.010,.026,.005),(.034,.062,.012)))
    c=t.mix(b.outputs[0],lat,green); nb=t.n('Bump',_Strength=.9,_Distance=.25); t.l(boxtex(t,phimg(ph,'cliff_side_disp'),v,True),nb.inputs['Height']); t.l(nb.outputs[0],t.p.inputs['Normal'])
    M['ground']=t.set(Base_Color=c,Roughness=t.mix(b.outputs[0],(.38,.38,.38),(.8,.8,.8)))
    for i,(p,q) in enumerate((((.020,.052,.008),(.095,.155,.022)),((.030,.060,.008),(.15,.175,.025)),((.012,.036,.010),(.060,.115,.022)))):
        t=NT('leaf%d'%i); r=t.n('ObjectInfo').outputs['Random']; c=t.mix(t.n('NewGeometry').outputs['Random Per Island'],p,q); h=t.n('HueSaturation'); t.l(c,h.inputs['Color']); m=t.n('MapRange'); t.l(r,m.inputs[0]); m.inputs[3].default_value=.65; m.inputs[4].default_value=1.35; t.l(m.outputs[0],h.inputs['Value']); m2=t.n('MapRange'); t.l(r,m2.inputs[0]); m2.inputs[3].default_value=.475; m2.inputs[4].default_value=.52; t.l(m2.outputs[0],h.inputs['Hue'])
        tr=t.n('BsdfTranslucent'); t.l(h.outputs[0],tr.inputs[0]); mx=t.n('MixShader'); mx.inputs[0].default_value=.35; o=t.t.nodes['Material Output']; t.set(Base_Color=h.outputs[0],Roughness=.45); t.l(t.p.outputs[0],mx.inputs[1]); t.l(tr.outputs[0],mx.inputs[2]); t.l(mx.outputs[0],o.inputs[0]); M['leaf%d'%i]=t.m
    M['bark']=plain('barkp',(.13,.095,.07),.8,0,.5,6,.8)
    t=NT('far'); n=t.noise(.02,12); n2=t.noise(.14,8); c=t.mix(n,(.014,.038,.010),(.06,.095,.022)); c=t.mix(t.ramp(n2,.4,.65),t.mix(1.,c,(.45,.5,.45),'MULTIPLY'),c); t.bump(n2,1.,6.); M['far']=t.set(Base_Color=c,Roughness=.85)
    t=NT('water'); t.bump(t.noise(.25,4),.12,.4); M['water']=t.set(Base_Color=(.06,.07,.06),Roughness=.08)
    M['kb']=painted('kb',(.012,.012,.013),wear=.25,rough=.6); M['kw']=painted('kw',(.60,.57,.50),wear=.55,rough=.6); M['mile']=painted('mile',img='mile.png',wear=.25,rough=.6); M['yel']=painted('yel',(.72,.36,.03),wear=.4,rough=.6)
    M['tile']=plain('tile',(.36,.095,.04),.7,0,.35,2); M['wall']=plain('wall',(.62,.56,.45),.8)
    t=NT('fall'); m=t.n('Mapping'); t.l(t.n('TexCoord').outputs['UV'],m.inputs[0]); m.inputs['Scale'].default_value=(9,1.1,1); t.m['map']=m.name; n=t.noise(1.9,8,vec=m.outputs[0]); u=t.n('SeparateXYZ'); t.l(t.n('TexCoord').outputs['UV'],u.inputs[0])
    ed=t.n('ValToRGB'); el=ed.color_ramp.elements; el[0].position=0;el[1].position=1;el[1].color=(0,0,0,1);x=el.new(.5);x.color=(1,1,1,1); t.l(u.outputs[0],ed.inputs[0]); al=t.mix(1.,t.ramp(n,.34,.56),ed.outputs[0],'MULTIPLY'); M['fall']=t.set(Base_Color=(.85,.88,.9),Roughness=.25,Alpha=al,Emission_Color=(.8,.85,.9),Emission_Strength=.13)
    return M
def leafclump(name,mat,M,sd,lobes=9,per=330,ls=.115,trunk=True):
    r=np.random.default_rng(sd); V=[];F=[]
    for l in range(lobes):
        a=l*2.4; q=.62*math.sqrt(l/lobes); c=np.array((q*math.cos(a),q*math.sin(a),.95+r.uniform(-.15,.25)-q*.45)); R=r.uniform(.36,.52)
        d=r.normal(size=(per,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d[:,2]=np.abs(d[:,2])*1.1-.25
        for n in d:
            p=c+n*R*r.uniform(.78,1.06); t=np.cross(n,r.normal(size=3)); t/=np.linalg.norm(t); b=np.cross(n,t); t=t+n*r.uniform(-.5,.5); s=ls*r.uniform(.6,1.2); k=len(V)
            V+=[tuple(p-t*s*.6),tuple(p+b*s*.34),tuple(p+t*s*.6),tuple(p-b*s*.34)]; F.append((k,k+1,k+2,k+3))
    k=len(V); nl=len(F)
    if trunk:
        for i in range(6): V+=[(.045*math.cos(i*math.tau/6),.045*math.sin(i*math.tau/6),-.4),(.03*math.cos(i*math.tau/6),.03*math.sin(i*math.tau/6),1.)]
        for i in range(6): j=(i+1)%6; F.append((k+2*i,k+2*j,k+2*j+1,k+2*i+1))
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(M[mat]); me.materials.append(M['bark'])
    for p in me.polygons[nl:]: p.material_index=1
    return me
def palm(name,M,sd):
    r=random.Random(sd); V=[];F=[];h=9; lean=r.uniform(.6,1.6); n=8
    for i in range(13):
        t=i/12; x=lean*t*t; q=.17-.07*t+(.08 if i==0 else 0)
        V+=[(x+q*math.cos(k*math.tau/n),q*math.sin(k*math.tau/n),h*t-.4) for k in range(n)]
    for i in range(12):
        for k in range(n): F.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    nt=len(F); top=Vector((lean,0,h-.4))
    for f in range(24):
        a=f*2.4; el=1.15-1.65*f/24+r.uniform(-.1,.1); L=r.uniform(3.2,4.1); p=top.copy(); pts=[]
        for i in range(17):
            e=el-1.5*(i/16)**1.4; pts.append((p.copy(),e)); p=p+Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))*L/16
        sd_=Vector((-math.sin(a),math.cos(a),0))
        for i in range(1,17):
            for u in(0,.33,.66):
                q=pts[i-1][0].lerp(pts[i][0],u); t=(i+u)/17; l=.95*math.sin(math.pi*min(1,t*.86+.12))**.6
                fw=(pts[i][0]-pts[i-1][0]).normalized()
                for s in(-1,1):
                    tip=q+sd_*s*l*.8+fw*l*.45-Vector((0,0,l*r.uniform(.25,.5))); k=len(V); w=fw*.045; V+=[tuple(q-w),tuple(q+w),tuple(q.lerp(tip,.6)+w*.9),tuple(tip),]; F.append((k,k+1,k+2,k+3))
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(M['bark']); me.materials.append(M['leaf1'])
    for p in me.polygons[nt:]: p.material_index=1
    return me
RAD={}
def scan(ph,m,pick,tint=None):
    f=f'{ph}/models/{m}/{m}.blend'
    with bpy.data.libraries.load(f) as(a,b): b.objects=[o for o in a.objects if pick(o)]
    R=[]
    for o in b.objects:
        if o and o.type=='MESH':
            me=o.data; me.transform(Matrix.Diagonal((*o.scale,1))); R.append(me)
            for mt in me.materials:
                if tint and mt and not mt.get('tinted'):
                    mt['tinted']=1; i=next((q for n in mt.node_tree.nodes for q in n.inputs if q.links and q.type=='RGBA' and (q.name in('Base Color','Diffuse','Color')) and n.type in('BSDF_PRINCIPLED','GROUP','BSDF_DIFFUSE')),None)
                    if i is None: print('untinted',mt.name,[(n.type,[q.name for q in n.inputs if q.links]) for n in mt.node_tree.nodes])
                    else: x=mt.node_tree.nodes.new('ShaderNodeMixRGB'); x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[2].default_value=(*tint,1); s=i.links[0].from_socket; mt.node_tree.links.new(s,x.inputs[1]); mt.node_tree.links.new(x.outputs[0],i)
    return R
def put(me,loc,s,rz,c,tilt=(0,0)):
    if not VIS(loc,RAD.setdefault(me.name,max(v.co.length for v in me.vertices))*(max(s) if hasattr(s,'__len__') else s)): return
    o=bpy.data.objects.new(me.name,me); o.location=loc; o.scale=s if hasattr(s,'__len__') else(s,)*3; o.rotation_euler=(tilt[0],tilt[1],rz); c.objects.link(o); return o
def far_h(x,y):
    v=abs(y+330-70*math.sin(x*.004)); a=sm(60,900,v); r=1-abs(N.fractal(Vector((x*.0013,y*.0013,3)),1,2,6))*1.5
    return -78+330*a*max(.1,r)+14*fb(x,y,.008,4)*sm(60,200,v)
def build(ph,keep=()):
    """keep: camera ground points that must stay clear of vegetation"""
    M=mats(ph); C=coll('World'); rnd=random.Random(11)
    # road
    xs=np.arange(XA,XB,.5); ds=np.linspace(-3.75,3.75,16); V=[];U=[]
    for x in xs:
        for d in ds: V.append(tuple(P(x,d,H(x,max(-3.69,min(3.69,d)))-(0 if abs(d)<3.7 else .06)))); U.append((x,d))
    n=len(ds); F=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(xs)-1) for j in range(n-1)]; obj('road',V,F,M['road'],None,True,'World',U)
    def strip(name,ds,step):
        xs=np.arange(XA,XB+step,step); V=[tuple(P(x,d,H(x,d))) for x in xs for d in ds]; n=len(ds)
        F=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(xs)-1) for j in range(n-1)]; return obj(name,V,F,M['ground'],None,True,'World')
    strip('cut',np.concatenate([np.arange(3.7,10,.16),np.arange(10,24,.5)]),.22); strip('upper',np.concatenate([np.arange(21.8,60,1.5),np.arange(60,260,5)]),2.)
    strip('verge',np.concatenate([np.arange(-30,-9,.7),np.arange(-9,-3.68,.2)]),.4); strip('lower',np.concatenate([np.arange(-130,-60,4),np.arange(-60,-29.6,1.5)]),2.)
    xs=np.linspace(-2600,2600,260); ys=np.concatenate([np.linspace(-3600,-900,90),np.linspace(-880,-92,90)]); n=len(ys)
    V=[(x,y,far_h(x,y)) for x in xs for y in ys]; obj('far',V,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(xs)-1) for j in range(n-1)],M['far'],None,True,'World')
    # hillsides that close the view behind and ahead of the road corridor
    for x0,x1 in():
        xs=np.linspace(x0,x1,90); ys=np.concatenate([np.linspace(-110,140,60),np.linspace(150,1100,40)]); n=len(ys); V=[]
        for x in xs:
            xe=XA if x<0 else XB; g=abs(x-xe); 
            for y in ys: V.append((x,y,zr(xe)+(.62 if y>0 else .72)*y*1.0+22*fb(x,y,.008,5)*sm(0,80,g)+ (5 if y>5 else 0)-3))
        obj('side',V,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(xs)-1) for j in range(n-1)],M['far'],None,True,'World')
    # river
    xs=np.linspace(-2600,2600,200); V=[]
    for x in xs: y=-330+70*math.sin(x*.004); V+=[(x,y-46,-76.4),(x,y+46,-76.4)]
    obj('river',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(199)],M['water'],None,False,'World')
    # painted kerb stones and milestones
    kb=[box('k%d'%i,(0,0,-500),(.92,.30,.52),M['kb' if i else 'kw'],b=.035,col='World') for i in(0,1)]; x=XA+2;i=0
    while x<XB-2:
        a=math.atan(dyc(x)); o=bpy.data.objects.new('kerb',kb[i%2].data); C.objects.link(o); m=o.modifiers.new('b','BEVEL'); m.width=.035; m.segments=2; o.location=P(x,-4.0,.17+rnd.uniform(-.015,.01)); o.rotation_euler=(rnd.uniform(-.02,.02),0,a+rnd.uniform(-.02,.02)); x+=.97*math.cos(a); i+=1
    # vegetation
    clear=lambda p,r:any((p-Vector(k)).length<r for k in keep)
    T=[leafclump('t%d'%i,'leaf%d'%(i%3),M,i,trunk=True) for i in range(6)]; B_=[leafclump('b%d'%i,'leaf%d'%(i%3),M,20+i,4,170,.13,False) for i in range(3)]; Pm=[palm('palm%d'%i,M,i) for i in range(4)]
    ferns=scan(ph,'fern_02',lambda o:True,(.75,1.,.5)); shr=scan(ph,'shrub_02',lambda o:'LOD1' in o,(.7,.95,.45)); gr=scan(ph,'grass_medium_01',lambda o:'LOD1' in o and 'tiny' not in o,(.75,1.,.42)); nt=scan(ph,'pachira_aquatica_01',lambda o:'leaves' in o,(.75,1,.5)); rk=scan(ph,'rock_moss_set_01',lambda o:True,(.85,.52,.38)); jac=scan(ph,'jacaranda_tree',lambda o:o=='jacaranda_tree_LOD1',(.62,.85,.35))
    print('scan',len(ferns),len(shr),len(gr),len(nt),len(rk),len(jac))
    def scat(ms,n,d0,d1,s0,s1,cr=0,sink=.05,tilt=.12,x0=XA,x1=XB,pw=1,f=None):
        for _ in range(n):
            x=rnd.uniform(x0,x1); d=d0+(d1-d0)*rnd.random()**pw
            if 4.3<d<16 and any(abs(x-c)<w*.75 for c,w,h in FALLS): continue
            if f and fb(x,d,f,3)<rnd.uniform(-.35,.25): continue
            p=P(x,d,H(x,d)-sink); s=rnd.uniform(s0,s1)
            if clear(p,cr+s*.6): continue
            put(rnd.choice(ms),p,s,rnd.uniform(0,6.28),C,(rnd.uniform(-tilt,tilt),rnd.uniform(-tilt,tilt)))
    scat(T,2400,15,150,3,6.5,6,.3); scat(T,2300,-125,-13,3,6,13,1.2,pw=1); scat(B_,4300,8.5,40,.7,2.0,3,.2,.3,pw=1.5); scat(B_,5200,-34,-7.5,.6,1.7,11,.25,.3,pw=1.4)
    scat(ferns,9000,4.95,10,.8,1.9,1.2,.05,.45,f=.25); scat(ferns,6500,-11,-4.5,.7,1.5,.8,.05,.3); scat(shr,1500,8,13,.8,1.6,2,.1,.3); scat(shr,1900,-11,-5.2,.6,1.2,2.2,.1,.2); scat(nt,1200,7.5,12,.8,1.7,2,.1,.3)
    scat(gr,26000,-8.5,-4.3,1.2,2.6,.25,.02,.25,pw=.7); scat(gr,13000,4.4,5.6,1.0,2.4,.25,.02,.3); scat(gr,5000,8,12,1.5,3,.5,.02,.3)
    for q in keep:   # dense undergrowth where the camera sits close to the verge
        for ms,n,s0,s1,sp in((gr,15000,1.0,2.3,17),(ferns,2600,.6,1.3,17),(shr,170,.45,.8,17)):
            for _ in range(n):
                x=q[0]+rnd.uniform(-sp,sp); d=-4.3-7*rnd.random()**1.2; p=P(x,d,H(x,d)-.03)
                if (p-Vector(q)).length>(.5 if ms is gr else 1.8): put(rnd.choice(ms),p,rnd.uniform(s0,s1),rnd.uniform(0,6.28),C,(rnd.uniform(-.25,.25),rnd.uniform(-.25,.25)))
    scat(rk,150,4.35,5.3,.10,.32,.4,.02,.4); scat(rk,60,-6.5,-4.6,.12,.35,.5,.03,.4)
    scat(Pm,120,-120,-22,.9,1.5,12,.3,.12)
    if jac:
        for x,d,s in((22,13.5,.62),(58,12.5,.55),(118,13,.6),(150,14,.7),(190,12.5,.6),(228,13,.65),(262,13,.6),(296,13,.6),(-20,13,.6),(-60,14,.6),(340,13,.6),(84,-13,.5),(196,-15,.55)):
            p=P(x,d,H(x,d)-.3)
            if not clear(p,9): put(jac[0],p,s,rnd.uniform(0,6),C)
    for _ in range(5500):
        x=rnd.uniform(-900,1300); y=-95-760*rnd.random()**1.4
        if abs(y+330-70*math.sin(x*.004))<62: continue
        pal=abs(y+330-70*math.sin(x*.004))<190 and rnd.random()<.55; put(rnd.choice(Pm if pal else T),(x,y,far_h(x,y)-.6),rnd.uniform(1,1.5) if pal else rnd.uniform(4.5,8.5),rnd.uniform(0,6),C)
    for _ in range(26):
        x=rnd.uniform(-350,600); y=-330+70*math.sin(x*.004)+rnd.choice((-1,1))*rnd.uniform(72,170); z=far_h(x,y); e=empty('house',None,(x,y,z),'World'); e.rotation_euler[2]=rnd.uniform(0,3); w,l=rnd.uniform(4,6),rnd.uniform(6,10)
        box('hw',(0,0,1.6),(2*l*.5,w,3.6),M['wall'],e,0,col='World'); obj('hr',[(-l*.62,-w*.72,3),(l*.62,-w*.72,3),(l*.62,w*.72,3),(-l*.62,w*.72,3),(-l*.3,0,5.6),(l*.3,0,5.6)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],M['tile'],e,c='World')
    # waterfalls on the laterite cutting
    for x0,w,hh in FALLS:
        for lay in range(3 if hh else 1):   # layered sheets, the outer ones falling free of the rock
            V=[];U=[];F=[]; D=np.arange(14.5,4.35,-.10); acc=lay*3.7; pr=None; wl=w*(1,.62,.4)[lay]; off=(-.12,.35,-.4)[lay]*w*.6 if lay else 0; m=11
            for d in D:
                mx=x0+off+.22*math.sin(d*1.3+lay); c=P(mx,d,H(mx,d)); acc+=(c-pr).length if pr else 0; pr=c
                for k in range(m): xx=mx+(k/(m-1)-.5)*wl*(1+.45*(14.5-d)/10); p=P(xx,d-.12-.16*lay,H(xx,d)+.08+.05*lay); V.append(tuple(p)); U.append((k/(m-1),acc*.35))
            F=[(i*m+j,i*m+j+1,i*m+j+m+1,i*m+j+m) for i in range(len(D)-1) for j in range(m-1)]; obj('fall',V,F,M['fall'],None,True,'World',U)
    for x in(62,122,206):
        a=math.atan(dyc(x)); e=empty('mile',None,P(x,-4.75,-.05),'World'); e.rotation_euler[2]=a-math.pi/2 ; pr=[(-.23,0),(.23,0),(.23,.52)]+[(.23*math.cos(t*math.pi/12),.52+.2*math.sin(t*math.pi/12)) for t in range(1,12)]+[(-.23,.52)]
        for s in(-1,1): obj('mf',[(q[0],s*.09,q[1]) for q in pr],[tuple(range(len(pr)))[::(1 if s<0 else -1)]],M['mile'],e,c='World',uv=[((.5+(q[0])/.46*(1 if s<0 else -1)),q[1]/.72) for q in pr])
        loft('ms',[[(q[0],s*.09,q[1]) for q in pr] for s in(-1,1)],M['kw'],e,cap=False,c='World',smooth=False)
    return M
