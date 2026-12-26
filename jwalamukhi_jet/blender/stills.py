"""Look-development pictures. usage: stills.py <shot> <out.png> [w h spp threads]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from night import *
import volcano as V, jumbo, time, json
from terrain import *
a = sys.argv; shot, out = a[1:3]; w, h, spp, th = [int(x) for x in a[3:7]] if len(a) > 6 else (576, 1024, 16, 2); t = time.time(); reset(); world(); S = coll("SET"); s = setup_render(w, h, spp, .75, th); s.cycles.transparent_max_bounces = 10; s.view_settings.look = 'AgX - Medium High Contrast'
lamp = lambda p, e, c, r: (lambda l, o: (setattr(l, 'energy', e), setattr(l, 'color', c), setattr(l, 'shadow_soft_size', r), setattr(o, 'location', p), S.objects.link(o)))(*(lambda l: (l, bpy.data.objects.new("lamp", l)))(bpy.data.lights.new("lamp", 'POINT')))
def key(P, side, e=1.):
    """Big soft film lamps that travel with the jet, so it stays bright and readable at night."""
    for off, en, c, sz in ((Vector((45, side * 85, 38)), 3.4e5, (.80, .88, 1), 45), (Vector((60, side * 50, -14)), 1.1e5, (1, .86, .68), 40), (Vector((-70, -side * 60, 45)), 3.2e5, (.62, .76, 1), 30)):
        l = bpy.data.lights.new("key", 'AREA'); l.energy = en * e * .24; l.color = c; l.size = sz; o = bpy.data.objects.new("key", l); o.location = P + off; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = off.to_track_quat('Z', 'Y'); o.visible_camera = False; o.visible_glossy = False; S.objects.link(o); o.light_linking.receiver_collection = bpy.data.collections['JUMBO']      # the ground and clouds stay night
MOON = (.62, -.72, .55); cam = None; N3 = dict(moon=MOON, mcol=[.62, .78, 1.05], sky=[.030, .048, .095], hcol=[.018, .030, .060])
if shot in ("volcano", "hero", "peak"):
    world(); moon(MOON, 1.5); mountain(S, os.environ["MTN"]); bombs(S); firelight(S); chain(S)
    if shot == "volcano": cam = ((9900, -7700, 5000), (0, 0, 3750), 62)
    if shot == "peak": cam = ((3000, -3300, 2950), (120, 0, 3080), 42)
    if shot == "hero": root, C, m, eng = jumbo.build(); P = Vector((8200, -5200, 3650)); place(root, P, -62, 1, 6); key(P, 1, .8); lamp(P + Vector((-120, 60, -60)), 9e5, (1, .36, .10), 30); cam = (P + Vector((66, -62, 13)), P + Vector((-9, 5, 10)), 58)
    look_cam(*cam); s.view_layers[0].use_pass_z = True; s.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; s.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; json.dump(dict(cam=[list(cam[0]), list(cam[1]), cam[2]], lights=N3), open(out + ".json", "w"))
if shot == "nose":
    moon((.55, -.75, .6), 2.2); deck(S, 1500, (8000, -4700), 14000, 700); root, C, m, eng = jumbo.build(); P = Vector((8200, -4700, 3650)); place(root, P, -62, 1, 4); R = root.rotation_quaternion; look_cam(P + R @ Vector((52, 17, 5.5)), P + R @ Vector((25, 2, 1.6)), 42)
if shot == "engine":
    moon((.55, -.75, .5), 2.2); deck(S, 1500, (8000, -4700), 14000, 700); root, C, m, eng = jumbo.build(); P = Vector((8200, -4700, 3650)); place(root, P, -62, 1, 4); R = root.rotation_quaternion; look_cam(P + R @ Vector((25, 26, -2.2)), P + R @ Vector((5, 14, -1.6)), 40)
if shot in ("line", "side", "lift"):
    import airport; moon((-.5, -.7, .6), .35); airport.build(); root, C, m, eng = jumbo.build(); jumbo.gear(C, m, root); jumbo.landing_lights(C, root); z = -jumbo.GROUND
    if shot == "line": P = Vector((-1650, 0, z)); place(root, P); key(P, -1); look_cam((-1552, -15, 2.4), (-1642, 0, 7), 40)
    if shot == "side": P = Vector((-420, 0, z)); place(root, P); key(P, -1, 1.2); look_cam((-352, -33, 2.), (-412, 2, 8.5), 62)
    if shot == "lift": P = Vector((60, 0, z + 20)); place(root, P, 0, 11, 0); key(P, -1, 1.2); look_cam((150, -27, 1.6), (64, 3, 23), 52)
still(out); print(shot, round(time.time() - t, 1))
