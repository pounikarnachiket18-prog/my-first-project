"""The turning propeller on its own, for EVERY frame (the pictures in between are computed, and that cannot follow a propeller).
usage: prop.py <outdir> <shots> <w> <h> <spp> <threads> [every]     -> <shot>_<frame>.png (cut out) + <shot>.json (where it sits)
The rest of the plane is a hole in the picture, so wings, wires and engine stay in front of the blades. No scenery is built."""
import json
import film
from film import *
TURN, ARC = 50., 21.          # degrees from frame to frame; degrees swept while the shutter is open (two blades: they read as turning, not as a frozen stick)
def blades():
    o = bpy.data.objects["BI_blades"]; o.hide_render = False; me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); r = np.abs(co[:, 2]); co[:, 1] *= 1.55; co[:, 0] *= 1.3; co[:, 1:] *= 1.06; me.vertices.foreach_set("co", co.ravel()); me.update()
    me.materials[0].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .55
    m = bpy.data.materials.new("tip"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.95, .62, .06, 1); b.inputs["Roughness"].default_value = .4; me.materials.append(m)
    for f in me.polygons:
        if np.mean([r[i] for i in f.vertices]) > 1.04: f.material_index = 1
def run():
    out, which, w, h, spp, th = sys.argv[1], sys.argv[2], *[int(v) for v in sys.argv[3:7]]; ev = int(sys.argv[7]) if len(sys.argv) > 7 else 1; os.makedirs(out, exist_ok=True)
    for m in (mapi, andes, huaca, pampa): m.build = lambda *a, **k: None
    for n in which.split(","):
        s = SH[n]; N = round(s["L"] * FPS); Bi.k = AIR.get(n, 1.); reset(); mapi.jungle.mats.__globals__['_m'].clear(); film.W_ = coll("W"); setup_render(w, h, spp, s["expo"], th); sc = bpy.context.scene; sc.cycles.max_bounces = 2; sky(s["rot"], 1., *s["sun"]); mv = s["f"](s["L"]); co = look_cam((0, 0, 0), (0, 1, 0), 50); co.data.clip_start = .03
        for o in bpy.data.objects:
            if o.type in ('MESH', 'CURVE') and o.name != "BI_blades": o.is_holdout = True
        bpy.data.objects["BI_disc"].hide_render = True; blades(); pr = bpy.data.objects["BI_prop"]; R = sc.render; R.film_transparent = True; R.image_settings.file_format = 'PNG'; R.image_settings.color_mode = 'RGBA'; R.use_motion_blur = True; R.motion_blur_shutter = s["shutter"]; R.use_border = R.use_crop_to_border = True; sc.cycles.use_denoising = False; J = {}; T0 = time.time()
        for f in range(0, N, ev):
            Kc, Kp = [], []
            for j in (-1, 1, 0):
                r = mv((f + j) / FPS); c = r["cam"]; d = (Vector(c[1]) - Vector(c[0])).normalized(); x = d.cross(Vector(r.get("up", (0, 0, 1)))).normalized(); y = x.cross(d); Kc.append((j, Vector(c[0]), Matrix((x, y, -d)).transposed().to_quaternion())); Kp.append((j, r["plane"].p.copy(), r["plane"].R.to_quaternion()))
            root = r["plane"].root; k = root.scale[0]; e = r["plane"].p + r["plane"].R @ (Vector(pr.location) * k) - Vector(c[0]); z = e.dot(d)
            if z < .5: continue
            t = math.tan(math.radians(c[2]) / 2); u, v, q = e.dot(x) / z / t * h / w * .5 + .5, e.dot(y) / z / t * .5 + .5, 1.55 * k / z / t * .5; x0, x1, y0, y1 = max(0, round((u - q * h / w) * w)), min(w, round((u + q * h / w) * w)), max(0, round((v - q) * h)), min(h, round((v + q) * h))
            if x1 - x0 < 3 or y1 - y0 < 3: continue
            key(co, Kc); key(root, Kp); pr.animation_data_clear(); a = math.radians(TURN * f); g = math.radians(ARC / s["shutter"])
            for j in (-1, 0, 1): pr.rotation_euler = (a + j * g, 0, 0); pr.keyframe_insert("rotation_euler", frame=10 + j)
            for cb in pr.animation_data.action.layers[0].strips[0].channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
            co.data.angle = math.radians(c[2]); R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = x0 / w, x1 / w, y0 / h, y1 / h; sc.frame_set(10); R.filepath = f"{out}/{n}_{f:04d}.png"; bpy.ops.render.render(write_still=True); J[f] = (x0, h - y1)
        json.dump(dict(size=(w, h), at=J), open(f"{out}/{n}.json", "w")); print("prop", n, len(J), "frames", round(time.time() - T0), "s", flush=True)
run()
