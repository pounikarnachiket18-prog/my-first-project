"""Projects the building's base and roofline through the scene-6 camera, so the 80 ft rule stays locked to it."""
import sys, os, json, math; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, R+"/blender/film"); import shots, numpy as np, bpy
S = shots.s06(); from bpy_extras.object_utils import world_to_camera_view as w2c; from mathutils import Vector; sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; o = {}
for f in range(1060, 1245):
    t = f/30; pos, tg = (shots.keys(k, t) for k in S.camk); pos = pos+np.array([.03*math.sin(t*.9), .02*math.sin(t*.7+1), .035*math.sin(t*.8+2)]); S.cam.location = pos; S.cam.rotation_euler = Vector(tg-pos).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
    o[f] = [round(v, 5) for k in ('base', 'top') for v in (lambda q: (q.x, 1-q.y))(w2c(sc, S.cam, Vector(S.meta['points'][k])))]
json.dump(o, open(R+"/remotion/src/marker.json", "w")); print(o[1060], o[1240])
