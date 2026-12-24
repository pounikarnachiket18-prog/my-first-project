"""Same picture, less ray tracing: contour shells become their own camera-only objects,
so shadow and bounce rays no longer have to pass through hundreds of invisible outlines."""
from lib.core import *

def split_ink():
    cache = {}; n = 0
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or not o.data or not len(o.data.polygons): continue
        md = [m for m in o.modifiers if m.type == 'SOLIDIFY' and m.name.startswith('ink')]
        if len(md) != 1 or len(o.modifiers) != 1: continue           # moving cloth keeps the live modifier
        w = round(md[0].thickness, 5); key = (o.data.name, w)
        if key not in cache:
            me = o.data; k = len(me.vertices); co = np.empty(k*3, np.float32); me.vertices.foreach_get('co', co)
            nr = np.array([v.normal[:] for v in me.vertices], np.float32); V = co.reshape(-1, 3)+nr*w
            F = [tuple(p.vertices)[::-1] for p in me.polygons]; q = bpy.data.meshes.new('inkshell'); q.from_pydata(V.tolist(), [], F); q.materials.append(ink_mat()); q.update(); cache[key] = q
        e = bpy.data.objects.new('inkshell', cache[key])
        for c in o.users_collection: c.objects.link(e)
        e.parent = o; e.hide_render = o.hide_render; e.hide_viewport = o.hide_viewport
        e.visible_shadow = e.visible_diffuse = e.visible_glossy = e.visible_transmission = e.visible_volume_scatter = False
        o.modifiers.remove(md[0]); n += 1
    return n
