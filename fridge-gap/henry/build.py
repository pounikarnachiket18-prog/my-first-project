"""Build Henry from his film's design file and save him: build.py out.blend"""
import sys, os, bpy, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import cast, south, characters as ch
t = time.time(); A = ch.build(south.SOUTH); bpy.data.collections['CHR_HenrySouth'].name = 'HENRY'
print('J', {k: [round(float(x), 3) for x in A['J'][k]] for k in ('joint-l-eye', 'joint-l-hand', 'joint-pelvis', 'joint-l-shoulder', 'joint-neck')})
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1])); print('saved', round(time.time() - t, 1))
