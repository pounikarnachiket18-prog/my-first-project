# Blender 4.x — procedural Napoleon documentary map shot
# Run: blender -b --python napoleon_map.py
import bpy, math
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=1920; scene.render.resolution_y=1080; scene.render.resolution_percentage=100
scene.render.fps=30; scene.frame_end=150
scene.world.color=(0.018,0.016,0.014)
def mat(name,color,metal=0,rough=.65,emission=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
 if emission: p.inputs['Emission Color'].default_value=(*color,1); p.inputs['Emission Strength'].default_value=emission
 return m
paper=mat('Aged parchment',(0.42,.34,.23)); france=mat('Imperial French red',(.38,.035,.025),.15,.42)
gold=mat('Antique gold',(.72,.52,.24),.65,.3,.12); dark=mat('Deep charcoal',(.018,.016,.014))
# broad parchment plane
bpy.ops.mesh.primitive_plane_add(size=20); board=bpy.context.object; board.name='Parchment map'; board.data.materials.append(paper)
# abstract Europe landmass, deliberately stylised cartographic silhouette
coords=[(-5,-1),(-4,1),(-3.2,2.6),(-1.8,2.3),(-.8,3.5),(.5,2.8),(1.8,3.2),(3,2.1),(4.7,1.6),(4.2,.2),(4.8,-1.2),(3.2,-2),(2.5,-3.6),(1.2,-3.1),(.1,-4),(-1,-3),(-2.2,-3.4),(-3.3,-2),(-4.7,-1.8)]
mesh=bpy.data.meshes.new('Europe silhouette mesh'); verts=[(x,y,.08) for x,y in coords]; mesh.from_pydata(verts,[],[list(range(len(verts)))]); mesh.materials.append(mat('Europe ink',(.16,.14,.11)))
land=bpy.data.objects.new('Europe',mesh); bpy.context.collection.objects.link(land)
# France highlight patch
bpy.ops.mesh.primitive_circle_add(vertices=64, radius=1.35, fill_type='NGON', location=(-.55,-.35,.12)); patch=bpy.context.object; patch.name='France highlighted'; patch.data.materials.append(france)
# gold border rings
for radius in (1.42,1.52):
 bpy.ops.mesh.primitive_torus_add(major_radius=radius,minor_radius=.018,major_segments=96,minor_segments=8,location=(-.55,-.35,.15))
 bpy.context.object.data.materials.append(gold)
# cartographic grid
for x in range(-8,9):
 bpy.ops.mesh.primitive_cube_add(size=1, location=(x,0,.025)); o=bpy.context.object; o.name='Map grid'; o.dimensions=(.012,12,.008); o.data.materials.append(gold)
for y in range(-5,6):
 bpy.ops.mesh.primitive_cube_add(size=1, location=(0,y,.026)); o=bpy.context.object; o.name='Map grid'; o.dimensions=(16,.012,.008); o.data.materials.append(gold)
# lighting and camera
bpy.ops.object.light_add(type='AREA', location=(-4,5,8)); key=bpy.context.object; key.data.energy=1800; key.data.shape='DISK'; key.data.size=8
bpy.ops.object.camera_add(location=(0,-1,13)); cam=bpy.context.object; cam.data.lens=48; cam.rotation_euler=(0,0,0); cam.rotation_euler[0]=math.radians(0); scene.camera=cam
cam.keyframe_insert(data_path='location',frame=1); cam.location=(0,-.3,8.5); cam.keyframe_insert(data_path='location',frame=150)
scene.render.image_settings.file_format='PNG'; scene.render.filepath='//napoleon-map-frame.png'
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath='//napoleon-map.blend')
bpy.ops.render.render(write_still=True)
