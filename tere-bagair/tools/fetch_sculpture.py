"""Scans of Indian sculpture and temples -> assets/sculpt/*.glb -> assets/build/sculpt.blend (each piece 1 unit tall, standing on z=0, front to -Y)
All CC0 or CC-BY 4.0, from the Objaverse 1.0 mirror of Sketchfab. Credits: docs/CREDITS.md. Run with the bpy python."""
import bpy, os, sys, json, gzip, time, math, urllib.request, numpy as np
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); D = R+"/assets/sculpt"; HF = "https://huggingface.co/datasets/allenai/objaverse/resolve/main/"; os.makedirs(D, exist_ok=True)
T = {   # name: (uid, faces kept, texture size)
 "uma": ("892b7917f41346ceb4cf9bc0bb7d9c33", 70000, 2048), "ganesha": ("375c670515684977b6ec05be115366ac", 50000, 2048), "nataraja": ("6862a3c673d4434a8dc39ced2a5b5720", 70000, 2048), "shiva": ("010fea0fb44442bc8d0c6888b9d03f18", 50000, 2048),
 "dancers": ("937a401d910b43f99d906c37661ac42f", 40000, 2048), "floral": ("f00af376b5214281b66b848fc4978d5f", 40000, 2048), "nandi": ("1ebadf6a706d4f05af8f616d159adda9", 40000, 1024), "elephant": ("34426897925b459d827a8eaad0a9dfd6", 60000, 2048),
 "temples": ("12b72dbe488f4800a080d352c724247f", 400000, 2048), "parvati": ("f24dc2620b9d4e0f9bb63a98d5a3e96a", 60000, 2048), "belur": ("874fda1f754248659c84605dccc66e79", 160000, 4096)}
def fetch():
    P = None
    for n, (u, _, _) in T.items():
        f = f"{D}/{u}.glb"
        if os.path.exists(f): continue
        if P is None: P = json.loads(gzip.decompress(urllib.request.urlopen(HF+"object-paths.json.gz", timeout=90).read()))
        for k in range(5):
            try: b = urllib.request.urlopen(HF+P[u], timeout=120).read(); open(f, "wb").write(b); break
            except Exception as e: print(n, e); time.sleep(15)
def norm(o, name, faces):
    me = o.data; v = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); a, b = v.min(0), v.max(0); v = (v-[(a[0]+b[0])/2, (a[1]+b[1])/2, a[2]])/(b[2]-a[2]); me.vertices.foreach_set("co", v.ravel()); me.update(); o.name = "SC_"+name
    if len(me.polygons) > faces: m = o.modifiers.new("d", 'DECIMATE'); m.ratio = faces/len(me.polygons); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="d")
    w = np.ptp(v, 0); print("PIECE", name, [round(float(q), 2) for q in w], len(o.data.polygons), flush=True)
def main():
    fetch(); bpy.ops.wm.read_factory_settings(use_empty=True)
    for n, (u, faces, ts) in T.items():
        old = {o.name for o in bpy.data.objects}; bpy.ops.import_scene.gltf(filepath=f"{D}/{u}.glb"); new = [o for o in bpy.data.objects if o.name not in old]; M = [o for o in new if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
        for o in M: w = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(w); o.matrix_world.identity(); o.select_set(True)
        bpy.context.view_layer.objects.active = M[0]
        if len(M) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.type != 'MESH']
        if n == "temples":      # three separate temples side by side
            import bmesh; v = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co", v); x = v.reshape(-1, 3)[:, 0]; h, e = np.histogram(x, 200); gaps = [(e[i]+e[i+1])/2 for i in range(1, 199) if h[i] == 0]; c1 = np.median([g for g in gaps if g < e[100]]); c2 = np.median([g for g in gaps if g >= e[100]]); cuts = [-1e9, c1, c2, 1e9]
            for i in range(3):
                q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[w for w in bm.verts if not cuts[i] <= w.co.x < cuts[i+1]], context='VERTS'); bm.to_mesh(q.data); bm.free(); norm(q, f"temple{i}", 120000)
            bpy.data.objects.remove(o)
        else: norm(o, n, faces)
        for im in bpy.data.images:
            if max(im.size) > ts and not im.get("ok"): k = ts/max(im.size); im.scale(int(im.size[0]*k), int(im.size[1]*k)); im.pack()
            im["ok"] = 1
    for o in bpy.data.objects: o.data.name = o.name; o.use_fake_user = True
    os.makedirs(R+"/assets/build", exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=R+"/assets/build/sculpt.blend", compress=True); print("SAVED")
main()
