"""Tham Luang entrance: a limestone face with a dark mouth, jungle clearing and muddy path in front.
Local frame: cliff face at y~0 (normal -Y), mouth centred at x=0, the passage runs +Y. Ground z=0 in front."""
import os, math, random
from lib import core, world as W, cave, materials as M
from mathutils import Vector, noise

def ground_h(x, y):
    z = noise.fractal(Vector((x, y, 0)) * 0.05, 0.6, 2.0, 4) * 0.4
    z += max(0.0, -y - 25) * 0.08                       # gentle rise away from the cave
    z += max(0.0, abs(x) - 14) ** 1.3 * 0.25            # hillsides at the sides
    return z

def build(trees=260, night=False, wet=False, sky=True):
    import bpy
    P = M._photo()
    gmat = (P.forest_floor() if P and not wet else None) or M.mud((0.11, 0.08, 0.05), wet=0.85 if wet else 0.12, name="EntranceMud")
    W.terrain(ground_h, size=(160, 160), center=(0, -55), res=220, mat=gmat)
    cliff = W.cliff_with_mouth((0, 0.6, 0), size=(70, 36), opening=(5.5, 4.6), depth=3.5, seed=11)
    cliff.data.materials[0] = M.darken_with_depth(cliff.data.materials[0], axis=1, start=1.6, end=4.6, floor=0.04)   # funnel into the mouth falls into shadow
    tun = cave.tunnel([(0, 2.5, 1.9), (0.3, 9, 1.6), (-0.8, 16, 1.2), (0.5, 24, 0.8), (1.5, 34, 0.5)], radius=3.4, width=1.15, height=0.9,
                      radius_fn=lambda s: 1.0 - 0.35 * s, floor=0.6, seed=12, rough=1.1, stalactites=20,
                      wall_mat=M.limestone((0.3, 0.28, 0.24), wet=0.25), name="EntranceTunnel")
    deep = M.darken_with_depth(tun.data.materials[0], axis=1, start=1.0, end=9.0, floor=0.012)
    tun.data.materials[0] = deep
    tun.data.materials[1] = M.darken_with_depth(tun.data.materials[1], axis=1, start=1.0, end=9.0, floor=0.012)
    # solid rock mass behind the face: fills any gap around the mouth and closes the far end of the passage
    import bpy
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 22.5, 14)); blk = bpy.context.object; blk.name = "RockMass"
    blk.scale = (90, 37, 42); blk.data.materials.append(M.darken_with_depth(M.limestone((0.2, 0.19, 0.17), wet=0.3, name="RockMassMat"), axis=1, start=-0.5, end=2.5, floor=0.008))
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=3.0, depth=8, location=(0, 4.5, 2.4), rotation=(math.pi / 2, 0, 0))
    cut = bpy.context.object; cut.scale = (1.15, 0.95, 1)
    bo = blk.modifiers.new("hole", 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut
    cut.hide_render = True; cut.hide_viewport = True
    # hill mass above/behind the cliff so the sky never shows through
    hill = lambda x, y: 34 + noise.fractal(Vector((x, y, 0)) * 0.02, 0.6, 2.0, 5) * 10 - abs(x) * 0.05
    W.terrain(hill, size=(220, 120), center=(0, 62), res=60)
    def avoid(x, y): return abs(x) < 6 and y > -40 or y > -3
    near = (lambda x, y: avoid(x, y) or (abs(x) < 42 and y > -42)) if P else avoid
    tr = W.forest(ground_h, trees if not P else trees // 2, (-60, 60, -90, -4), seed=21, scale=(7, 13), avoid=near, sub=3)
    if P:
        clear = lambda x, y: (abs(x) < 3.2 and y < -1) or y > -1.2
        tr += W.jungle(ground_h, (-40, 40, -48, -1), seed=23, trees=0, shrubs=140, ferns=260, grass=380, rocks=24,
                       avoid=lambda x, y: clear(x, y), tree_scale=(2.4, 3.6))
        # hero trees framing the clearing (sides), kept off the path and away from the cliff foot
        tr += W.jungle(ground_h, (-40, 40, -48, -5), seed=25, trees=int(os.environ.get('HERO_TREES', 8)), shrubs=0, ferns=0, rocks=0,
                       avoid=lambda x, y: abs(x) < 7.5 or y > -6, tree_scale=(2.6, 3.8))
        mouth_w, mouth_h = 5.5, 4.6
        W.rock_face_wall(cliff, step=(6.5, 5.5), scale=(2.4, 3.4), avoid=lambda x, z0, z1, hw: abs(x) - hw < mouth_w * 0.75 and z0 < mouth_h + 0.8, seed=27)
        # an arch of smaller slabs sculpting the mouth itself
        rf = P.pick("rock_face_01", ()) + P.pick("rock_face_02", ())
        for i, (ax, az, asc, arot) in enumerate(((-6.6, -0.6, 1.25, 15), (6.8, -0.5, 1.35, -20), (-7.2, 3.0, 1.1, 30), (7.4, 3.2, 1.15, -30),
                                                 (-3.2, 5.6, 1.0, 5), (3.0, 5.7, 1.05, -8), (0.0, 6.9, 1.4, 180), (-9.5, 0.5, 1.5, 10), (9.8, 0.8, 1.6, -15))):
            o = P.place(rf[i % len(rf)], (ax, -1.4 - 0.15 * abs(ax), az), math.radians(arot), asc)
            o.scale = (asc * (1 if i % 2 else -1), asc * 0.6, asc)
        bpy.context.view_layer.update()
        # boulders framing the mouth hide the seam between cliff and passage
        for i, (bx, by, bs, br) in enumerate(((-4.4, -0.6, 1.6, 20), (4.6, -0.4, 1.9, 160), (-6.2, -1.6, 1.2, 75), (6.6, -1.3, 1.4, 250))):
            P.place(P.pick("boulder_01", ("LOD2",))[0], (bx, by, ground_h(bx, by) - 0.3), math.radians(br), bs)
        # dense undergrowth in the clearing the cameras look across
        W.jungle(ground_h, (-22, 22, -34, -2), seed=28, trees=0, shrubs=80, ferns=320, grass=520, rocks=10,
                 avoid=lambda x, y: (abs(x) < 2.6 + 0.04 * max(0, -y - 10)) or (abs(x) < 5 and y > -4))
        # ferns and shrubs right at the foot of the cliff and in its cracks
        W.jungle(lambda x, y: ground_h(x, y), (-30, 30, -4, -0.5), seed=24, trees=0, shrubs=30, ferns=60, grass=40, rocks=10,
                 avoid=lambda x, y: abs(x) < 4.2)
    W.forest(lambda x, y: hill(x, y) - 1, 90, (-90, 90, 20, 90), seed=22, scale=(9, 15))
    W.sway(tr, amp=1.0)
    for i in range(0 if P else 14):
        r = random.Random(300 + i)
        x = r.choice([-1, 1]) * r.uniform(3.5, 12); y = r.uniform(-14, -1)
        cave.rock((x, y, ground_h(x, y) - 0.2), size=r.uniform(0.4, 1.3), seed=300 + i, squash=0.6)
    return cliff, tun

def overcast(strength=0.9):
    P = M._photo()
    if P: P.hdri_world("kloofendal_overcast", strength=strength * 0.9, rot_deg=40, tint=(0.95, 1.0, 0.97), sat=0.85)
    else: core.set_world_color((0.62, 0.63, 0.62), strength * 0.55)
    s = core.light('SUN', (0, 0, 50), 1.6 * strength, color=(0.95, 0.95, 0.98), size=20, name="Sun")
    s.rotation_euler = (math.radians(40), 0, math.radians(200))
    return s
