import bpy, time, math, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=int(sys.argv[-2]); sc.eevee.volumetric_tile_size='4'
sc.cycles.samples=int(sys.argv[-2]); sc.cycles.use_denoising=True
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.render.resolution_x=1280; sc.render.resolution_y=720
sc.cycles.max_bounces=4; sc.cycles.volume_bounces=0
# cave tube
bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=4,depth=40,rotation=(math.pi/2,0,0))
cave=bpy.context.object
m=cave.modifiers.new('s','SUBSURF'); m.levels=3; m.render_levels=3
tex=bpy.data.textures.new('n','VORONOI'); tex.noise_scale=1.5
d=cave.modifiers.new('d','DISPLACE'); d.texture=tex; d.strength=1.2
mat=bpy.data.materials.new('rock'); mat.use_nodes=True
bsdf=mat.node_tree.nodes['Principled BSDF']; bsdf.inputs['Base Color'].default_value=(0.35,0.3,0.25,1); bsdf.inputs['Roughness'].default_value=0.6
cave.data.materials.append(mat)
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-2.5))
w=bpy.context.object; wm=bpy.data.materials.new('w'); wm.use_nodes=True
b=wm.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=0.05; b.inputs['Transmission Weight'].default_value=1
w.data.materials.append(wm)
bpy.ops.object.light_add(type='SPOT',location=(0,-8,0),rotation=(math.pi/2,0,0)); L=bpy.context.object; L.data.energy=3000; L.data.spot_size=0.5
world=bpy.data.worlds.new('w'); sc.world=world; world.use_nodes=True
vol=world.node_tree.nodes.new('ShaderNodeVolumeScatter'); vol.inputs['Density'].default_value=float(sys.argv[-1])
world.node_tree.links.new(vol.outputs[0], world.node_tree.nodes['World Output'].inputs['Volume'])
bpy.ops.object.camera_add(location=(0,-12,0),rotation=(math.pi/2,0,0)); sc.camera=bpy.context.object
sc.render.filepath='/home/user/my-first-project/thailand-cave-rescue/blender/bench/out_eevee.png'
sc.frame_start=1; sc.frame_end=6
cam=sc.camera; cam.keyframe_insert('location',frame=1); cam.location.y=-6; cam.keyframe_insert('location',frame=6)
sc.render.filepath='/home/user/my-first-project/thailand-cave-rescue/blender/bench/seq_'
t=time.time(); bpy.ops.render.render(animation=True); print('ANIM6_SECONDS',round(time.time()-t,1))
