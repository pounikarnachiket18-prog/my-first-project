"""Core helpers: noise, numpy->mesh, materials, instancing, camera, render settings."""
import bpy, numpy as np, math, os
from numba import njit, prange
import geo
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
TEX=ROOT+'/assets/tex/'
# ---------- noise ----------
@njit(cache=True,inline='always')
def _h(i,j,s):
    n=(i*374761393+j*668265263+s*2147483647)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff
    return ((n^(n>>16))&0xffffff)/16777215.0
@njit(parallel=True,cache=True)
def _vn(x,y,s):
    o=np.empty(x.size,np.float64)
    for k in prange(x.size):
        i=math.floor(x[k]);j=math.floor(y[k]);fx=x[k]-i;fy=y[k]-j
        u=fx*fx*fx*(fx*(fx*6-15)+10);v=fy*fy*fy*(fy*(fy*6-15)+10)
        i=int(i);j=int(j)
        a=_h(i,j,s);b=_h(i+1,j,s);c=_h(i,j+1,s);d=_h(i+1,j+1,s)
        o[k]=(a+(b-a)*u)+((c+(d-c)*u)-(a+(b-a)*u))*v
    return o
def noise(x,y,scale,seed=0):
    x=np.asarray(x,'f8');y=np.broadcast_to(np.asarray(y,'f8'),x.shape)
    return _vn((x/scale).ravel(),(y/scale).ravel(),seed).reshape(x.shape)*2-1
def fbm(x,y,scale,octs=4,seed=0,gain=.5,ridge=False):
    o=0;a=1;t=0
    for k in range(octs):
        c,s=math.cos(k*.9+.3),math.sin(k*.9+.3)
        n=noise(x*c-y*s,x*s+y*c,scale/2**k,seed+k*17)
        if ridge:n=1-2*np.abs(n)
        o=o+n*a;t+=a;a*=gain
    return o/t
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------- meshes ----------
def mesh(name,V,F,mats=(),mi=None,col=None,smooth=False,uv=None,attrs=None,link=True,coll=None):
    """F: (n,3|4) array or list of arrays (mixed)."""
    V=np.asarray(V,'f4').reshape(-1,3)
    Fs=F if isinstance(F,list) and np.ndim(F[0])==2 else [F]
    Fs=[np.asarray(f,'i4') for f in Fs if len(f)]
    me=bpy.data.meshes.new(name)
    nl=sum(f.size for f in Fs); nf=sum(len(f) for f in Fs)
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel())
    me.loops.add(nl); me.loops.foreach_set('vertex_index',np.concatenate([f.ravel() for f in Fs]))
    st=[];o=0
    for f in Fs: st.append(o+np.arange(len(f))*f.shape[1]); o+=f.size
    me.polygons.add(nf); me.polygons.foreach_set('loop_start',np.concatenate(st).astype('i4'))
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,'i4'))
    me.polygons.foreach_set('use_smooth',np.full(nf,bool(smooth)) if np.isscalar(smooth) else np.asarray(smooth,bool))
    for m in mats: me.materials.append(m)
    if col is not None:
        a=me.attributes.new('Col','FLOAT_COLOR','POINT'); c=np.ones((len(V),4),'f4'); c[:,:3]=col; a.data.foreach_set('color',c.ravel())
    for k,v in (attrs or {}).items():
        v=np.asarray(v,'f4')
        if v.ndim==1: a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',v)
        else: a=me.attributes.new(k,'FLOAT_COLOR','POINT'); c=np.ones((len(v),4),'f4'); c[:,:3]=v; a.data.foreach_set('color',c.ravel())
    if uv is not None:
        u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.asarray(uv,'f4')[np.concatenate([f.ravel() for f in Fs])].ravel())
    me.update(calc_edges=True); me.validate()
    if not link: return me
    return obj(name,me,coll)
def obj(name,me,coll=None,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1)):
    o=bpy.data.objects.new(name,me); (coll or bpy.context.scene.collection).objects.link(o)
    o.location=loc;o.rotation_euler=rot;o.scale=scale; return o
def lib_coll(name):
    c=bpy.data.collections.new(name); return c   # unlinked: source only
class Geo:
    """accumulates coloured primitives into one mesh: material slot by name"""
    def __init__(s): s.V=[];s.Q=[];s.T=[];s.C=[];s.qm=[];s.tm=[];s.n=0;s.M=[];s.qs=[];s.ts=[]
    def m(s,mat):
        if mat not in s.M: s.M.append(mat)
        return s.M.index(mat)
    def add(s,V,F,mat,col=(1,1,1),smooth=False):
        V=np.asarray(V,'f4').reshape(-1,3);F=np.asarray(F,'i4')
        if F.ndim==1:F=F[None]
        k=s.m(mat); (s.Q if F.shape[1]==4 else s.T).append(F+s.n); (s.qm if F.shape[1]==4 else s.tm).append(np.full(len(F),k))
        (s.qs if F.shape[1]==4 else s.ts).append(np.full(len(F),smooth))
        s.V.append(V); s.C.append(np.broadcast_to(np.asarray(col,'f4'),(len(V),3))); s.n+=len(V)
    def box(s,c,d,mat,col=(1,1,1),rz=0,taper=1.0):
        x,y,z=np.array(d)/2.; t=taper
        V=np.array([[-x,-y,-z],[x,-y,-z],[x,y,-z],[-x,y,-z],[-x*t,-y*t,z],[x*t,-y*t,z],[x*t,y*t,z],[-x*t,y*t,z]])
        if rz: a,b=math.cos(rz),math.sin(rz); V=np.stack([V[:,0]*a-V[:,1]*b,V[:,0]*b+V[:,1]*a,V[:,2]],1)
        s.add(V+np.array(c),[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],mat,col)
    def lathe(s,c,prof,mat,col=(1,1,1),n=16,sx=1,sy=1,smooth=True,phase=0):
        """prof [(r,z)]"""
        p=np.array(prof,'f8');a=np.arange(n)/n*2*math.pi+phase
        V=np.stack([np.outer(p[:,0],np.cos(a))*sx+c[0],np.outer(p[:,0],np.sin(a))*sy+c[1],np.repeat(p[:,1:2],n,1)+c[2]],-1).reshape(-1,3)
        i,j=np.meshgrid(np.arange(len(p)-1),np.arange(n),indexing='ij');j2=(j+1)%n
        s.add(V,np.stack([i*n+j,i*n+j2,(i+1)*n+j2,(i+1)*n+j],-1).reshape(-1,4),mat,col,smooth)
    def rectsweep(s,c,hx,hy,prof,mat,col=(1,1,1),cap=True):
        """molding: prof [(offset,z)] around rectangle hx,hy"""
        V=[]
        for o,z in prof: V+= [[-hx-o,-hy-o,z],[hx+o,-hy-o,z],[hx+o,hy+o,z],[-hx-o,hy+o,z]]
        V=np.array(V)+np.array(c); F=[]
        for i in range(len(prof)-1):
            for j in range(4): F.append([i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j])
        if cap: k=(len(prof)-1)*4; F.append([k,k+1,k+2,k+3])
        s.add(V,F,mat,col)
    def extr(s,P,z0,z1,mat,col=(1,1,1),top=None,tcol=None):
        """extrude polygon P (n,2) walls + earcut top"""
        P=np.asarray(P,'f8')
        if len(P)>2 and np.allclose(P[0],P[-1]):P=P[:-1]
        if np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])<0:P=P[::-1]
        n=len(P);i=np.arange(n);j=(i+1)%n
        V=np.concatenate([np.c_[P,np.full(n,z0)],np.c_[P,np.full(n,z1)]]); s.add(V,np.stack([i,j,j+n,i+n],1),mat,col)
        from mathutils.geometry import tessellate_polygon
        T=tessellate_polygon([[(a,b,0) for a,b in P]])
        T=np.array([t for t in T]); 
        if len(T):
            a=P[T]; ar=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,2,0]-a[:,0,0])*(a[:,1,1]-a[:,0,1]); T[ar<0]=T[ar<0][:,::-1]
            s.add(np.c_[P,np.full(n,z1)],T,top or mat,tcol if tcol is not None else col)
    def merge(s,g,loc=(0,0,0),rz=0,scale=1):
        a,b=math.cos(rz),math.sin(rz); sc=np.broadcast_to(np.asarray(scale,'f8'),(3,))
        V,C,F,M,S=g.arr(); V=V*sc; V=np.stack([V[:,0]*a-V[:,1]*b,V[:,0]*b+V[:,1]*a,V[:,2]],1)+np.array(loc)
        mp=np.array([s.m(x) for x in g.M]); 
        s.V.append(V.astype('f4'));s.C.append(C)
        for f,m,sm in zip(F,M,S):
            if f.shape[1]==4: s.Q.append(f+s.n);s.qm.append(mp[m]);s.qs.append(sm)
            else: s.T.append(f+s.n);s.tm.append(mp[m]);s.ts.append(sm)
        s.n+=len(V)
    def arr(s):
        F=[];M=[];S=[]
        if s.Q:F.append(np.concatenate(s.Q));M.append(np.concatenate(s.qm));S.append(np.concatenate(s.qs))
        if s.T:F.append(np.concatenate(s.T));M.append(np.concatenate(s.tm));S.append(np.concatenate(s.ts))
        return np.concatenate(s.V),np.concatenate(s.C),F,M,S
    def build(s,name,link=True,coll=None):
        V,C,F,M,S=s.arr()
        return mesh(name,V,F,[MAT(m) if isinstance(m,str) else m for m in s.M],np.concatenate(M),C,np.concatenate(S),link=link,coll=coll)
# ---------- materials ----------
_img={}
def img(f,cs='sRGB'):
    if f not in _img: _img[f]=bpy.data.images.load(f if f[0]=='/' else TEX+f); _img[f].colorspace_settings.name=cs
    return _img[f]
class NT:
    def __init__(s,name):
        s.mat=bpy.data.materials.new(name); s.mat.use_nodes=True; s.t=s.mat.node_tree; s.t.nodes.clear()
        s.out=s.n('ShaderNodeOutputMaterial'); s.b=s.n('ShaderNodeBsdfPrincipled'); s.l(s.b.outputs[0],s.out.inputs[0]); s.b.inputs['Roughness'].default_value=.8
        s.b.inputs['Specular IOR Level'].default_value=.25
    def n(s,t,**k):
        x=s.t.nodes.new(t)
        for a,v in k.items(): setattr(x,a,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def attr(s,n): return s.n('ShaderNodeAttribute',attribute_name=n)
    def val(s,x,sock):
        if hasattr(x,'links') or isinstance(x,bpy.types.NodeSocket): s.l(x,sock)
        else: sock.default_value=x if not isinstance(x,tuple) or len(x)==4 or sock.type=='VECTOR' else (*x,1)
    def mix(s,f,a,b,mode='MIX'):
        m=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); s.val(f,m.inputs[0]); s.val(a,m.inputs[6]); s.val(b,m.inputs[7]); return m.outputs[2]
    def math(s,op,a,b=0.,c=None,clamp=False):
        m=s.n('ShaderNodeMath',operation=op,use_clamp=clamp); s.val(a,m.inputs[0]); s.val(b,m.inputs[1])
        if c is not None: s.val(c,m.inputs[2])
        return m.outputs[0]
    def rng(s,v,a,b,c=0.,d=1.):
        m=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.val(v,m.inputs[0]); [setattr(m.inputs[i+1],'default_value',x) for i,x in enumerate((a,b,c,d))]; return m.outputs[0]
    def noise(s,scale,detail=3,co=None):
        m=s.n('ShaderNodeTexNoise'); m.inputs['Scale'].default_value=scale; m.inputs['Detail'].default_value=detail
        s.l(co or s.coord(),m.inputs['Vector']); return m.outputs[0]
    def coord(s,kind='Object'):
        if not hasattr(s,'_tc'): s._tc=s.n('ShaderNodeTexCoord')
        return s._tc.outputs[kind]
    def tex(s,base,size,kind='d',box=True,co=None):
        mp=s.n('ShaderNodeVectorMath',operation='SCALE'); s.l(co or s.coord(),mp.inputs[0]); mp.inputs['Scale'].default_value=1/size
        t=s.n('ShaderNodeTexImage',image=img(f'{base}_{kind}.jpg','sRGB' if kind=='d' else 'Non-Color'),projection='BOX' if box else 'FLAT')
        if box:t.projection_blend=.3
        s.l(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    def bump(s,h,strength=.5,dist=.05):
        b=s.n('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist; s.l(h,b.inputs['Height']); s.l(b.outputs[0],s.b.inputs['Normal'])
    def base(s,x): s.val(x,s.b.inputs['Base Color'])
    def set(s,**k):
        for a,v in k.items(): s.b.inputs[a.replace('_',' ')].default_value=v
_M={}
def MAT(name):
    """named material registry (vertex colour 'Col' multiplies)"""
    if name in _M: return _M[name]
    m=NT(name); C=m.attr('Col').outputs[0]
    def tx(b,size,tint=1.,bump=.5,dist=.04,mixc=1.):
        d=m.tex(b,size); m.base(m.mix(mixc,C,m.mix(1.,d,C,'MULTIPLY'))); m.bump(m.tex(b,size,'r'),bump,dist)
    if name=='plain': m.base(C)
    elif name=='cloth':
        m.base(C); m.set(Roughness=.85,Specular_IOR_Level=.15); w=m.n('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=7; w.inputs['Detail'].default_value=2; v=m.n('ShaderNodeVectorMath',operation='MULTIPLY'); m.l(m.coord(),v.inputs[0]); v.inputs[1].default_value=(1,1,.22); m.l(v.outputs[0],w.inputs[0]); m.bump(w.outputs[0],.8,.03)
    elif name=='plaster':
        n=m.noise(.6,4); m.base(m.mix(m.rng(n,.35,.75,0.,.28),C,m.mix(1.,C,(.62,.56,.48),'MULTIPLY'))); m.set(Roughness=.75); m.bump(m.noise(9,3),.15,.02)
    elif name=='granite':  # prakaram block masonry
        d=m.tex('granite_wall',3.2); m.base(m.mix(1.,m.mix(.35,d,(.44,.37,.30)),C,'MULTIPLY')); m.bump(m.tex('granite_wall',3.2,'r'),.6,.05)
    elif name=='stone': tx('rock_tile_floor',2.2,bump=.5)
    elif name=='carved': # weathered pillar stone
        d=m.tex('rock_face_03',2.5); m.base(m.mix(.55,m.mix(1.,d,C,'MULTIPLY'),m.mix(1.,C,(.5,.43,.34),'MULTIPLY'))); m.bump(m.noise(5,4),.4,.04)
    elif name=='steps': 
        d=m.tex('rock_tile_floor',3.0); m.base(m.mix(1.,m.mix(.4,d,(.55,.47,.37)),C,'MULTIPLY')); m.bump(m.tex('rock_tile_floor',3.0,'r'),.5,.02); m.set(Roughness=.7)
    elif name=='wetsteps':
        d=m.tex('rock_tile_floor',3.0); m.base(m.mix(1.,m.mix(.4,d,(.42,.37,.31)),C,'MULTIPLY')); m.bump(m.tex('rock_tile_floor',3.0,'r'),.5,.02); m.set(Roughness=.22,Specular_IOR_Level=.5)
    elif name=='pave':
        d=m.tex('patio_tiles',1.6); m.base(m.mix(1.,m.mix(.5,d,(.6,.52,.46)),C,'MULTIPLY')); m.bump(m.tex('patio_tiles',1.6,'r'),.4,.02)
    elif name=='asphalt':
        d=m.tex('asphalt_02',5); m.base(m.mix(1.,m.mix(.3,d,(.16,.155,.15)),C,'MULTIPLY')); m.bump(m.tex('asphalt_02',5,'r'),.3,.01)
    elif name=='roof': tx('clay_roof_tiles_02',2.5)
    elif name=='metalroof':
        w=m.n('ShaderNodeTexWave',bands_direction='DIAGONAL'); w.inputs['Scale'].default_value=1.6; m.l(m.coord(),w.inputs[0]); m.base(C); m.bump(w.outputs[1],.3,.04); m.set(Roughness=.45,Metallic=.2)
    elif name=='gold':
        n=m.noise(3,4); m.base(m.mix(m.rng(n,.35,.7,0.,.45),(1.,.66,.2,1),(.78,.42,.09,1))); m.set(Metallic=1.,Roughness=.27); m.bump(m.noise(14,2),.25,.02)
    elif name=='goldpaint': m.base(m.mix(1.,C,(.95,.62,.16),'MULTIPLY')); m.set(Metallic=.55,Roughness=.4)
    elif name=='paint': m.base(C); m.set(Roughness=.3,Specular_IOR_Level=.5,Coat_Weight=.4)
    elif name=='glass': m.base((.02,.03,.04,1)); m.set(Roughness=.06,Specular_IOR_Level=.8)
    elif name=='metal': m.base(C); m.set(Metallic=.7,Roughness=.4)
    elif name=='skin': m.base(C); m.set(Roughness=.52,Specular_IOR_Level=.4,Subsurface_Weight=.12,Subsurface_Scale=.01); m.bump(m.noise(900,2),.10,.0006)
    elif name=='deity': m.base(C); m.set(Roughness=.30,Specular_IOR_Level=.6,Metallic=.0,Coat_Weight=.3,Coat_Roughness=.2); sp=m.n('ShaderNodeSeparateColor'); m.l(C,sp.inputs[0]); m.l(m.rng(sp.outputs[0],.60,.80),m.b.inputs['Metallic'])
    elif name=='silver': m.base(C); m.set(Metallic=1.,Roughness=.28); m.bump(m.noise(14,2),.25,.02)
    elif name=='polish':
        d=m.tex('granite_wall',3.2); m.base(m.mix(1.,m.mix(.5,d,(.5,.42,.34)),C,'MULTIPLY')); m.set(Roughness=.16,Specular_IOR_Level=.6); m.bump(m.tex('granite_wall',3.2,'r'),.10,.02)
    elif name=='laddu': m.base(C); m.set(Roughness=.34,Specular_IOR_Level=.55,Coat_Weight=.25,Coat_Roughness=.25)
    elif name=='dark': m.base((.012,.01,.009,1)); m.set(Roughness=.9)
    elif name=='emit': m.base(C); m.l(C,m.b.inputs['Emission Color']); m.set(Emission_Strength=1.5)
    elif name=='foliage':
        r=m.n('ShaderNodeObjectInfo').outputs['Random']
        v=m.mix(r,(.62,.96,.46,1),(.84,1.18,.56,1)); m.base(m.mix(1.,C,v,'MULTIPLY')); m.set(Roughness=.65,Specular_IOR_Level=.2)
        # cheap translucency
        tr=m.n('ShaderNodeBsdfTranslucent'); m.l(m.mix(1.,C,(1.3,1.35,.55,1),'MULTIPLY'),tr.inputs[0]); mx=m.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.25
        m.l(m.b.outputs[0],mx.inputs[1]); m.l(tr.outputs[0],mx.inputs[2]); m.l(mx.outputs[0],m.out.inputs[0])
    elif name=='rock':
        d=m.mix(m.rng(m.noise(.12,3),.4,.6),m.tex('cliff_side',9),m.tex('rock_face_03',7)); m.base(m.mix(1.,d,C,'MULTIPLY')); m.bump(m.tex('cliff_side',9,'r'),.9,.35)
    elif name=='water':
        m.base((.028,.052,.042,1)); m.set(Roughness=.06,Specular_IOR_Level=.6,IOR=1.33)
        t=m.n('ShaderNodeVectorMath',operation='ADD'); m.l(m.coord(),t.inputs[0]); t.inputs[1].default_value=(0,0,0); t.name='flow'
        m.bump(m.noise(1.3,3,t.outputs[0]),.25,.06)
    else: raise KeyError(name)
    _M[name]=m.mat; return m.mat
def signmat(path,emit=.25):
    m=NT('sign_'+os.path.basename(path)); t=m.n('ShaderNodeTexImage',image=img(path)); m.base(t.outputs[0]); m.l(t.outputs[0],m.b.inputs['Emission Color']); m.set(Emission_Strength=emit,Roughness=.5); return m.mat
# ---------- instancing via geometry nodes ----------
def scatter(name,coll,P,idx,rot,scale,coll_link=None):
    """P (n,3); idx variant number (alphabetical in coll); rot (n,) z or (n,3); scale (n,)"""
    n=len(P); me=bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set('co',np.asarray(P,'f4').ravel())
    R=np.zeros((n,3),'f4'); rot=np.asarray(rot,'f4'); 
    if rot.ndim==1:R[:,2]=rot
    else:R=rot
    me.attributes.new('irot','FLOAT_VECTOR','POINT').data.foreach_set('vector',R.ravel())
    me.attributes.new('iscl','FLOAT','POINT').data.foreach_set('value',np.broadcast_to(np.asarray(scale,'f4'),(n,)).copy())
    me.attributes.new('iidx','INT','POINT').data.foreach_set('value',np.asarray(idx,'i4'))
    o=obj(name,me,coll_link); md=o.modifiers.new('inst','NODES')
    t=bpy.data.node_groups.new(name,'GeometryNodeTree'); t.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); t.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=t.nodes.new; gi=N('NodeGroupInput');go=N('NodeGroupOutput');ip=N('GeometryNodeInstanceOnPoints');ci=N('GeometryNodeCollectionInfo')
    ci.inputs['Collection'].default_value=coll; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    def na(nm,ty): a=N('GeometryNodeInputNamedAttribute'); a.data_type=ty; a.inputs['Name'].default_value=nm; return next(s for s in a.outputs if s.enabled and s.name=='Attribute')
    L=t.links.new; mp=N('GeometryNodeMeshToPoints'); L(gi.outputs[0],mp.inputs[0]); L(mp.outputs[0],ip.inputs['Points']); L(ci.outputs[0],ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value=True
    L(na('iidx','INT'),ip.inputs['Instance Index']); e=N('FunctionNodeEulerToRotation'); L(na('irot','FLOAT_VECTOR'),e.inputs[0]); L(e.outputs[0],ip.inputs['Rotation']); L(na('iscl','FLOAT'),ip.inputs['Scale']); L(ip.outputs[0],go.inputs[0])
    md.node_group=t; return o
def move(o,P=None,idx=None,rot=None):
    me=o.data
    if P is not None: me.vertices.foreach_set('co',np.asarray(P,'f4').ravel())
    if idx is not None: me.attributes['iidx'].data.foreach_set('value',np.asarray(idx,'i4'))
    if rot is not None: R=np.zeros((len(rot),3),'f4');R[:,2]=rot; me.attributes['irot'].data.foreach_set('vector',R.ravel())
    me.update(); o.update_tag()
# ---------- scene ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _img.clear(); _M.clear()
    _GROUND[0]=None; sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'
    sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.fps=30
    c.samples=12; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='FAST'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_quality='BALANCED'
    c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=1; c.transparent_max_bounces=8; c.volume_bounces=0
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.sample_clamp_direct=8; c.use_light_tree=False; c.blur_glossy=1
    sc.render.use_persistent_data=True; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.compression=30
    return sc
_SUN=[None]
def _hdr_sun(hdr):
    im=img(hdr);w,h=im.size;a=np.empty(w*h*4,'f4');im.pixels.foreach_get(a);l=a.reshape(h,w,4)[h//2:,:,:3].sum(-1); k=max(1,w//256); l=l[:l.shape[0]//k*k,:w//k*k].reshape(l.shape[0]//k,k,w//k,k).mean((1,3)); u=(l.argmax()%l.shape[1]+.5)/l.shape[1]
    p=(u-.5)*2*math.pi; return math.atan2(math.sin(p),-math.cos(p))
def world(hdr,strength=1.,rot=0.,sun_dir=None,sun=4.,sun_col=(1,.86,.66),angle=.6,tint=(1,1,1),cam_gain=1.,horizon=None,glow=None):
    """sun_dir: (azimuth deg clockwise from north, elevation deg). horizon: (colour, falloff) painted over the sky near the horizon so it meets the haze"""
    sc=bpy.context.scene; w=bpy.data.worlds.new('W'); rot=math.degrees(_hdr_sun(hdr)-(math.pi/2-math.radians(sun_dir[0]))) if sun_dir else rot; sc.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); N=t.nodes.new;L=t.links.new
    tc=N('ShaderNodeTexCoord');mp=N('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,math.radians(rot)); e=N('ShaderNodeTexEnvironment');e.image=img(hdr); b=N('ShaderNodeBackground');o=N('ShaderNodeOutputWorld')
    mx=N('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[7].default_value=(*tint,1)
    cl=N('ShaderNodeMix');cl.data_type='RGBA';cl.blend_type='DARKEN';cl.inputs[0].default_value=1;cl.inputs[7].default_value=(6,6,6,1)
    L(tc.outputs['Generated'],mp.inputs[0]);L(mp.outputs[0],e.inputs[0]);L(e.outputs[0],cl.inputs[6]);L(cl.outputs[2],mx.inputs[6])
    va=N('ShaderNodeVectorMath');va.operation='MULTIPLY_ADD';va.inputs[1].default_value=(.42,)*3;va.inputs[2].default_value=(1,)*3;vd=N('ShaderNodeVectorMath');vd.operation='DIVIDE';L(mx.outputs[2],va.inputs[0]);L(mx.outputs[2],vd.inputs[0]);L(va.outputs[0],vd.inputs[1])
    vs=N('ShaderNodeVectorMath');vs.operation='MULTIPLY_ADD';vs.inputs[1].default_value=(.92,)*3;vs.inputs[2].default_value=(.055,.07,.085);L(vd.outputs[0],vs.inputs[0]);c=vs.outputs[0]
    if horizon:
        sp=N('ShaderNodeSeparateXYZ');L(tc.outputs['Generated'],sp.inputs[0]); mr=N('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';L(sp.outputs[2],mr.inputs[0]); [setattr(mr.inputs[i+1],'default_value',v) for i,v in enumerate((0.,horizon[1],1.,0.))]
        h=N('ShaderNodeMix');h.data_type='RGBA';L(mr.outputs[0],h.inputs[0]);L(c,h.inputs[6]);h.inputs[7].default_value=(*[x/strength for x in horizon[0]],1);c=h.outputs[2]
    _SUN[0]=None
    if sun_dir and glow:
        a,el=map(math.radians,sun_dir);dv=(math.sin(a)*math.cos(el),math.cos(a)*math.cos(el),math.sin(el)); _SUN[0]=(dv,glow)
        for pw,am in((6,glow[1]*.35),(60,glow[1]),(2600,glow[1]*14)):
            dt=N('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L(tc.outputs['Generated'],dt.inputs[0]);dt.inputs[1].default_value=dv; p=N('ShaderNodeMath');p.operation='POWER';p.use_clamp=True;cm=N('ShaderNodeMath');cm.operation='MAXIMUM';L(dt.outputs['Value'],cm.inputs[0]);cm.inputs[1].default_value=0;L(cm.outputs[0],p.inputs[0]);p.inputs[1].default_value=pw
            ad=N('ShaderNodeMix');ad.data_type='RGBA';ad.blend_type='ADD';ad.inputs[0].default_value=1;sc_=N('ShaderNodeVectorMath');sc_.operation='SCALE';sc_.inputs[0].default_value=[q*am/strength for q in glow[0]];L(p.outputs[0],sc_.inputs['Scale']);L(c,ad.inputs[6]);L(sc_.outputs[0],ad.inputs[7]);c=ad.outputs[2]
    L(c,b.inputs[0]);b.inputs[1].default_value=strength;L(b.outputs[0],o.inputs[0])
    w.cycles.sampling_method='AUTOMATIC'; 
    if sun_dir:
        a,el=map(math.radians,sun_dir); l=bpy.data.lights.new('sun','SUN'); l.energy=sun;l.color=sun_col;l.angle=math.radians(angle); s=obj('sun',l)
        from mathutils import Vector
        d=Vector((math.sin(a)*math.cos(el),math.cos(a)*math.cos(el),math.sin(el))); s.rotation_euler=d.to_track_quat('Z','Y').to_euler()
def haze(col,start,length,height=None,floor=0.,mist=None):
    """aerial perspective added in every material's output: mix to haze emission by camera distance (cheap, noise free).
    height=(z0,z1): haze fades out above z1. mist=(z0,z1,amount): extra dense layer under z0"""
    g=bpy.data.node_groups.new('Haze','ShaderNodeTree'); g.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
    N=g.nodes.new;L=g.links.new; gi=N('NodeGroupInput');go=N('NodeGroupOutput');cd=N('ShaderNodeCameraData');lp=N('ShaderNodeLightPath')
    def M(op,a,b=0.,cl=False):
        m=N('ShaderNodeMath');m.operation=op;m.use_clamp=cl
        for s,v in zip(m.inputs,(a,b)):
            if isinstance(v,(int,float)):s.default_value=v
            else:L(v,s)
        return m.outputs[0]
    D=M('MAXIMUM',M('SUBTRACT',cd.outputs['View Distance'],start),0.)
    gm=N('ShaderNodeNewGeometry');sp=N('ShaderNodeSeparateXYZ');L(gm.outputs['Position'],sp.inputs[0]); z=sp.outputs[2]
    k=M('DIVIDE',D,length)
    if height: k=M('MULTIPLY',k,M('ADD',floor,M('MULTIPLY',1-floor,M('SUBTRACT',1.,M('DIVIDE',M('SUBTRACT',z,height[0]),height[1]-height[0],True),True))))
    f=M('SUBTRACT',1.,M('EXPONENT',M('MULTIPLY',k,-1.)))
    if mist:
        no=N('ShaderNodeTexNoise');no.inputs['Scale'].default_value=mist[3] if len(mist)>3 else .01;no.inputs['Detail'].default_value=3;ad=N('ShaderNodeVectorMath');ad.name='mistflow';L(gm.outputs['Position'],ad.inputs[0]);L(ad.outputs[0],no.inputs[0])
        lay=M('SUBTRACT',1.,M('DIVIDE',M('SUBTRACT',z,mist[0]),mist[1]-mist[0],True),True)
        nn=M('MULTIPLY',M('SUBTRACT',no.outputs[0],.38),3.2,True); dd=M('SUBTRACT',1.,M('EXPONENT',M('DIVIDE',D,-mist[4] if len(mist)>4 else -400.)))
        m2=M('MULTIPLY',M('MULTIPLY',lay,nn),M('MULTIPLY',dd,mist[2])); f=M('SUBTRACT',1.,M('MULTIPLY',M('SUBTRACT',1.,f),M('SUBTRACT',1.,m2)))
    f=M('MULTIPLY',f,lp.outputs['Is Camera Ray'])
    em=N('ShaderNodeEmission');em.inputs[0].default_value=(*col,1)
    if _SUN[0]:
        dv,gw=_SUN[0];dt=N('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L(gm.outputs['Incoming'],dt.inputs[0]);dt.inputs[1].default_value=[-q for q in dv];pw=M('MULTIPLY',M('POWER',M('MAXIMUM',dt.outputs['Value'],0.),5.),gw[1]*.55); va=N('ShaderNodeVectorMath');va.operation='MULTIPLY_ADD';cb=N('ShaderNodeCombineXYZ');[L(pw,cb.inputs[q]) for q in range(3)];L(cb.outputs[0],va.inputs[0]);va.inputs[1].default_value=gw[0];va.inputs[2].default_value=col;L(va.outputs[0],em.inputs[0])
    mx=N('ShaderNodeMixShader');L(f,mx.inputs[0]);L(gi.outputs[0],mx.inputs[1]);L(em.outputs[0],mx.inputs[2]);L(mx.outputs[0],go.inputs[0])
    for m in bpy.data.materials:
        if not m.node_tree: continue
        o=next((n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links: continue
        src=o.inputs[0].links[0].from_socket; gn=m.node_tree.nodes.new('ShaderNodeGroup');gn.node_tree=g; m.node_tree.links.new(src,gn.inputs[0]);m.node_tree.links.new(gn.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'
    return g
_GROUND=[None]
def camera(keys,nf,lens=28,roll=None,warp=None,clip=40000,mono=False,clear=.3):
    """keys: [(t 0..1, pos, target[, lens])] smooth C2 spline baked per frame"""
    from scipy.interpolate import CubicSpline,PchipInterpolator
    from mathutils import Vector
    bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
    T=np.array([k[0] for k in keys],'f8'); P=np.array([k[1] for k in keys],'f8'); G=np.array([k[2] for k in keys],'f8'); Ls=np.array([k[3] if len(k)>3 else lens for k in keys],'f8')
    I=(lambda y:CubicSpline(T,y,bc_type='natural')) if len(T)>3 and not mono else (lambda y:PchipInterpolator(T,y)) if len(T)>2 else (lambda y:lambda t:y[0]+(y[1]-y[0])*((t-T[0])/(T[1]-T[0]))[:,None] if y.ndim>1 else y[0]+(y[1]-y[0])*(t-T[0])/(T[1]-T[0]))
    t=np.arange(-1,nf+2)/(nf-1)
    if warp: t=warp(t)
    p,g,l=I(P)(t),I(G)(t),I(Ls)(t)
    from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mf
    if mono: p,g,l=[gf(q,5,axis=0,mode='nearest') for q in(p,g,l)]
    if _GROUND[0] is not None:      # never let the path dip into the hillside
        need=_GROUND[0](p[:,0],p[:,1])+clear-p[:,2]
        if need.max()>0: print('at camera lifted',round(float(need.max()),2),'m near frame',int(need.argmax())); p[:,2]+=gf(mf(np.maximum(need,0),15),4,mode='nearest')
    cam=bpy.data.cameras.new('cam');cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.clip_end=clip;cam.clip_start=.1;c=obj('cam',cam);bpy.context.scene.camera=c;c.rotation_mode='QUATERNION'
    q0=None
    for i in range(len(t)):
        f=i; c.location=p[i]; q=Vector(g[i]-p[i]).to_track_quat('-Z','Y')
        if q0 is not None and q.dot(q0)<0:q.negate()
        q0=q; c.rotation_quaternion=q; cam.lens=float(l[i]); c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f);cam.keyframe_insert('lens',frame=f)
    bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=nf
    return p[1:-2],g[1:-2]
