from kit import *
def build(dur=10,paint=False):
    """sea of dabbas, dive to the hero"""
    F=Film(dur);world(STUDIO,.55,rot=1.1);r=random.Random(3)
    B().box((0,0,-.05),(200,200,.1),mat('floor1',(.006,.075,.085),.32,coat=.3,noise=6)).obj()
    area((-9,7,14),(0,0,0),7,2600,(1,.9,.78));area((12,-6,9),(0,0,0),5,1100,(.7,.85,1))
    for j in range(-13,14):
        d=1 if j%2 else -1
        for i in range(-10,11):
            he=i==0 and j==0;x=i*1.16+(.58 if j%2 else 0);y=j*1.02
            o=dabba((x,y,0),he,r,**({'parts':True} if he else {}));rz=o.rotation_euler.z
            def fn(t,x=x,y=y,d=d,rz=rz,he=he):
                k=0 if paint else 1-sm(t/6.2);off=d*2.9*k*1.0
                return (x+off,y,0),(0,0,rz+off*(.0 if he else .7)),None
            F.move(o,fn)
    def cam(t):
        k=seg(t,.4,9.6);h=lerp(19,3.35,k**1.0);a=lerp(.55,0,seg(t,0,9));tilt=lerp(.33,.02,seg(t,2,9.4))
        return (h*tilt*math.sin(a)*-1,-h*tilt,h+1),(0,0,1),(math.sin(a),math.cos(a),0)
    if paint:
        cam0=cam
        for i,(k,a,b) in enumerate([('vlp',.28,.72),('st',.38,.62),('dw',.14,.32),('bl',.36,.62),('fl',.62,.9)]):
            n=M['h_'+k].node_tree.nodes['reveal'].inputs[1];t0=.7+i*.85
            F.prop(n,'default_value',lambda t,a=a,b=b,t0=t0:0 if t<t0 else lerp(a,b,min(1,(t-t0)/.6))+(1 if t>t0+.6 else 0))
        def cam(t):
            h=lerp(3.35,2.75,sm(t/5.2));z=seg(t,5.05,6.1);h=lerp(h,1.25,z);c=(0,.27*z,1)
            return (c[0],c[1]-.02*h,h+1),c,(0,1,0)
    F.cam(cam,46);return F
