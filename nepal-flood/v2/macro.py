"""helpers for the close-up worlds: panorama sky, droplets"""
from rig import *
import bmesh
from terrain import _perlin
def pano_world(blur=0.,st=1.,rot=0.,camst=None,grey=0.):
    """real Himalaya panorama as light source; camera rays may see a defocused copy"""
    P=np.load(SIM+"/pano.npy");P=P*(1-grey)+P.mean(-1,keepdims=True)*np.array([.96,1.,1.06],np.float32)*grey;w=bpy.data.worlds.new("P");bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new;o=N('ShaderNodeOutputWorld');tc=N('ShaderNodeTexCoord');mp=N('ShaderNodeMapping');L(tc.outputs['Generated'],mp.inputs[0]);mp.inputs['Rotation'].default_value=(0,0,rot)
    def tex(a,n):
        # Blender equirect: u=.5 looks along -Y... build it so that north stays +Y
        h,w_=a.shape[:2];im=bpy.data.images.new(n,w_,h,float_buffer=True);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(np.concatenate([a[::-1],np.ones_like(a[...,:1])],-1).astype(np.float32).ravel());im.pack();e=N('ShaderNodeTexEnvironment');e.image=im;L(mp.outputs[0],e.inputs[0]);b=N('ShaderNodeBackground');L(e.outputs[0],b.inputs[0]);b.inputs[1].default_value=st;return b
    # Blender: u=(atan2(y,-x)+pi)/2pi ; our column c <-> lon (x=sin,y=cos)
    h,w_=P.shape[:2];u=(np.arange(w_)+.5)/w_;ph=u*2*np.pi-np.pi;x,y=-np.cos(ph),np.sin(ph);lon=np.arctan2(x,y);c=((lon/(2*np.pi)+.5)*w_).astype(int)%w_;P=P[:,c];a=tex(P,"pano")
    if blur:
        b=tex(gaussian_filter(np.concatenate([P[:,-300:],P,P[:,:300]],1),(blur,blur,0))[:,300:-300],"panob");b.inputs[1].default_value=camst or st;mx=N('ShaderNodeMixShader');lp=N('ShaderNodeLightPath');L(lp.outputs['Is Camera Ray'],mx.inputs[0]);L(a.outputs[0],mx.inputs[1]);L(b.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs[0])
    else:L(a.outputs[0],o.inputs[0])
    return mp
def glass(tint=(.97,.99,1.),ior=1.33):m=Mat("Drop");return m.done(m.N('ShaderNodeBsdfGlass',{'Color':(*tint,1),'Roughness':0.,'IOR':ior}).outputs[0],None)
def ball(name,mat,r=1.,seg=96):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(mat);o.name=name;return o
