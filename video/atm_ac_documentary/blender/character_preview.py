"""Character approval sheets for Jugnu Bhaiya (the JUST KNOW IT comedy lead).
  python character_preview.py body  out.png [scale%] [samples]
  python character_preview.py faces out.png [scale%] [samples]
Same rig, same materials in both sheets."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import jki_assets as A
import jki_character as C

mode = sys.argv[1] if len(sys.argv) > 1 else 'body'
out = sys.argv[2] if len(sys.argv) > 2 else f'/tmp/jugnu_{mode}.png'
pct = int(sys.argv[3]) if len(sys.argv) > 3 else 100
spp = int(sys.argv[4]) if len(sys.argv) > 4 else 96

s = A.reset(frames=1)
s.render.resolution_percentage = pct
s.cycles.samples = spp

# bright studio: cream floor, sunny orange wall, brand light bars
bpy.ops.mesh.primitive_plane_add(size=30)
bpy.context.object.data.materials.append(A.mat('Cyclorama cream', (0.85, 0.72, 0.52), rough=0.6))
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 4, 15), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(A.mat('Cyclorama wall', (0.95, 0.50, 0.16), rough=0.7))
for i, c in enumerate((A.ORANGE, A.RED, A.YELLOW)):
    A.box('Accent bar', (5.5, 0.05, 0.05), (0, 3.95, 2.3 - i * 0.12), A.mat(f'bar{i}', c, emit=6.0), 0.01)

def area(loc, rot, size, energy, color):
    bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot)
    L = bpy.context.object; L.data.size = size; L.data.energy = energy; L.data.color = color
area((-3, -4, 4), (math.radians(55), 0, math.radians(-35)), 4, 650, (1, 0.95, 0.88))
area((4, -3, 2), (math.radians(70), 0, math.radians(50)), 3, 220, (1, 0.8, 0.6))
area((0, 3, 3.5), (math.radians(-60), 0, 0), 3, 450, (0.7, 0.85, 1.0))

if mode == 'body':
    # 1) curious thinker: hand on chin, one brow up, eyes up toward the AC
    c1 = C.build_character('Jugnu A', (-1.2, 0, 0), math.radians(22))
    C.pose(c1, None, **{'upperarm.R': (120, 0, 50), 'forearm.R': (100, 0, 0), 'upperarm.L': (10, 0, 8),
                        'forearm.L': (60, 0, 0), 'head': (-10, 0, -10), 'spine': (-3, 0, 0)})
    C.face(c1, None, brows=0.3, asym=0.8, look=(10, 18), smile=0.3)
    C.hand(c1, 'R', None, curl=0.6); C.hand(c1, 'L', None, curl=0.4)
    # 2) shocked: hands thrown up, mouth wide, eyes wide, leaning back
    c2 = C.build_character('Jugnu B', (0, -0.25, 0), 0)
    C.pose(c2, None, **{'upperarm.L': (0, 90, 80), 'upperarm.R': (0, 90, 80), 'forearm.L': (100, 0, 0),
                        'forearm.R': (100, 0, 0), 'spine': (-10, 0, 0), 'head': (-8, 0, 0),
                        'thigh.L': (0, 0, 5), 'thigh.R': (0, 0, 5)})
    C.face(c2, None, brows=1.0, lids=-0.5, mouth=1.0, moustache=1.0)
    C.hand(c2, 'L', None, curl=0.0); C.hand(c2, 'R', None, curl=0.0)
    # 3) pointing up at the AC while scratching his head
    c3 = C.build_character('Jugnu C', (1.2, 0, 0), math.radians(-22))
    C.pose(c3, None, **{'upperarm.R': (140, 0, -25), 'forearm.R': (5, 0, 0),
                        'upperarm.L': (150, 0, 30), 'forearm.L': (25, 0, 0),
                        'head': (-12, 0, 8), 'spine': (-4, 0, 0)})
    C.face(c3, None, brows=0.2, asym=0.9, look=(-10, 22), mouth=0.2, brow_tilt=0.3)
    C.hand(c3, 'R', None, point=True); C.hand(c3, 'L', None, curl=0.5)
    cam = A.camera('Preview cam', lens=40, fstop=5.6)
    cam.location = (0, -5.8, 1.2)
    A.aim(cam, A.empty('cam target', (0, 0, 0.98)))
    cam.data.dof.focus_object = c2['rig']
else:
    # expression sheet: curious / shocked / feeling the heat / cool & happy
    exprs = [dict(brows=0.4, asym=0.8, look=(-12, 12), smile=0.2),
             dict(brows=1.0, lids=-0.5, mouth=1.0, moustache=1.0),
             dict(brows=-0.4, brow_tilt=-0.8, lids=0.45, mouth=0.45, look=(0, -8)),
             dict(brows=0.3, lids=0.35, smile=1.0, moustache=0.6, look=(10, 0))]
    for i, e in enumerate(exprs):
        c = C.build_character(f'Jugnu F{i}', (-1.05 + i * 0.7, 0, 0), 0)
        C.face(c, None, **e)
        if i == 2:   # sweat drops for the heat reaction
            sw = A.mat('Sweat drop', (0.8, 0.9, 1.0), rough=0.02, transmission=1.0)
            for dx, dz in ((0.15, 0.04), (-0.14, 0.08)):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.014, location=(-1.05 + i * 0.7 + dx, -0.13, 1.5 + dz))
                o = bpy.context.object; o.scale = (1, 1, 1.5); o.data.materials.append(sw); bpy.ops.object.shade_smooth()
    cam = A.camera('Face cam', lens=85, fstop=8)
    cam.location = (0, -6.2, 1.58)
    A.aim(cam, A.empty('cam target', (0, 0, 1.53)))
    for x, lbl in zip((-1.05, -0.35, 0.35, 1.05), ('CURIOUS', 'SHOCKED', 'FEELING THE HEAT', 'COOL & HAPPY')):
        A.text('Label', lbl, (x, -0.3, 1.86), 0.05, A.mat('Label graphite', A.GRAPH, rough=0.4))

s.render.filepath = out
bpy.ops.render.render(write_still=True)
print('WROTE', out)
