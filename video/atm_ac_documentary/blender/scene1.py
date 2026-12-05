"""SCENE 1 - THE QUESTION (0-5 s, 150 frames @ 30 fps)

Wide shot of the bright ATM room. The AC is running above the ATM with cool
airflow ribbons. Jugnu Bhaiya pushes the glass door open, bounces in, walks
into the cold stream, does a blissful shiver, then looks up at the AC,
puzzled, and points at it. Slow cinematic push-in throughout.

  python scene1.py <out_dir> [scale%] [samples] [first] [last] [step]
  python scene1.py --still <out.png> <frame> [scale%] [samples]
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import jki_assets as A
import jki_character as C

args = sys.argv[1:]
still = args and args[0] == '--still'
if still:
    out, frame = args[1], int(args[2])
    pct = int(args[3]) if len(args) > 3 else 50
    spp = int(args[4]) if len(args) > 4 else 24
else:
    out = args[0] if args else '/tmp/scene1/'
    pct = int(args[1]) if len(args) > 1 else 50
    spp = int(args[2]) if len(args) > 2 else 24
    first = int(args[3]) if len(args) > 3 else 1
    last = int(args[4]) if len(args) > 4 else 150
    step = int(args[5]) if len(args) > 5 else 1

s = A.reset(frames=150)
s.render.resolution_percentage = pct
s.cycles.samples = spp
s.render.use_persistent_data = True
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 0.4

A.build_room()
atm = A.build_atm()
ac, louver = A.build_ac()
air, air_mat = A.build_airflow()

# ---- glass door swings open (hinge on the back jamb) and closes behind him
hinge = A.empty('Door hinge', (-2.15, 0.98, 0))
for n in ('Door glass', 'Door handle'):
    C.reparent(bpy.data.objects[n], hinge)
for f, deg in ((1, 0), (6, 0), (18, 82), (52, 82), (72, 0)):
    hinge.rotation_euler = (0, 0, math.radians(deg)); hinge.keyframe_insert('rotation_euler', frame=f)
A.ease_all(hinge)

# ---- AC louver gently sweeping (it is clearly running)
for f, deg in ((1, 28), (50, 40), (100, 28), (150, 40)):
    louver.rotation_euler = (math.radians(deg), 0, 0); louver.keyframe_insert('rotation_euler', frame=f)
A.ease_all(louver)

# ---- Jugnu Bhaiya
J = C.build_character('Jugnu', (-2.9, 0.42, 0), math.radians(90))
C.reset_pose(J, 1)
C.face(J, 1, brows=0.2, smile=0.4, look=(0, 0))
C.hand(J, 'L', 1, curl=0.35); C.hand(J, 'R', 1, curl=0.35)
# bouncy entrance: through the door, across the room, ends 3/4 to camera under the AC
C.walk(J, [(-2.9, 0.42, 90), (-2.0, 0.42, 90), (-1.2, 0.36, 78), (-0.55, 0.30, 50), (-0.30, 0.30, 32)],
       8, 76, stride=15, bounce=0.035)
# while walking: glances around the room, curious
C.face(J, 20, brows=0.3, smile=0.4, look=(25, 5))
C.face(J, 40, brows=0.3, smile=0.3, look=(-20, 8))
C.face(J, 60, brows=0.2, smile=0.3, look=(0, 0))
# 78-100: hits the cold stream - blissful shiver (shoulders up, eyes shut, grin)
C.face(J, 80, brows=0.2, smile=0.3)
C.face(J, 86, brows=0.6, lids=0.85, smile=1.0, moustache=0.8)
for f, k in ((84, 1), (88, -1), (92, 1), (96, -1)):
    C.pose(J, f, **{'spine': (0, 0, 3 * k), 'head': (-6, 0, -4 * k),
                    'upperarm.L': (25, 0, -8), 'upperarm.R': (25, 0, -8),
                    'forearm.L': (115, 0, 0), 'forearm.R': (115, 0, 0)})
C.hand(J, 'L', 84, curl=0.7); C.hand(J, 'R', 84, curl=0.7)
C.face(J, 97, brows=0.5, lids=0.7, smile=1.0, moustache=0.6)
# 100-115: eyes pop open, looks straight up at the AC, puzzled
C.face(J, 102, brows=1.0, lids=-0.4, mouth=0.3, look=(0, 25))
C.pose(J, 104, **{'spine': (-6, 0, 0), 'head': (-28, 0, 0), 'neck': (-6, 0, 0),
                  'upperarm.L': (0, 0, 6), 'upperarm.R': (0, 0, 6), 'forearm.L': (20, 0, 0), 'forearm.R': (20, 0, 0)})
C.hand(J, 'L', 102, curl=0.35); C.hand(J, 'R', 102, curl=0.35)
C.face(J, 112, brows=0.4, asym=0.9, brow_tilt=0.2, mouth=0.15, look=(0, 28))
# 118-150: points at the AC and scratches his head - "why is this here?"
C.pose(J, 122, **{'spine': (-6, 0, 0), 'head': (-16, 0, -10), 'neck': (-4, 0, 0),
                  'upperarm.R': (140, 0, -25), 'forearm.R': (5, 0, 0),
                  'upperarm.L': (120, 0, 50), 'forearm.L': (100, 0, 0)})
C.hand(J, 'R', 116, curl=0.35); C.hand(J, 'R', 124, point=True)
C.hand(J, 'L', 122, curl=0.6)
for f, k in ((126, 1), (132, -1), (138, 1), (144, -1)):      # chin-stroking 'hmm'
    C.pose(J, f, **{'forearm.L': (100 + 6 * k, 0, 0), 'head': (-16, 0, -10 + 3 * k)})
C.face(J, 130, brows=0.3, asym=1.0, brow_tilt=0.3, mouth=0.25, look=(-5, 26), moustache=0.4)
C.face(J, 138, brows=0.3, asym=1.0, brow_tilt=0.3, lids=0.2, mouth=0.1, look=(-5, 26), moustache=-0.3)
C.face(J, 150, brows=0.35, asym=1.0, brow_tilt=0.3, mouth=0.25, look=(-3, 26), moustache=0.5)
# blinks
for f in (30, 66):
    C.face(J, f - 2, brows=0.3, smile=0.3, look=(0, 0) if f > 60 else (25, 5))
    C.face(J, f, brows=0.3, smile=0.3, lids=1.0)
    C.face(J, f + 3, brows=0.3, smile=0.3, look=(0, 0) if f > 60 else (-20, 8))

# ---- camera: wide establishing, slow push-in and a slight crane down
cam = A.camera('Scene1 cam', lens=22, fstop=4.0)
tgt = A.empty('Scene1 target', (-0.4, 0.9, 1.35))
A.aim(cam, tgt)
cam.location = (1.55, -3.5, 1.85); cam.keyframe_insert('location', frame=1)
cam.location = (1.30, -2.35, 1.55); cam.keyframe_insert('location', frame=150)
cam.data.lens = 22; cam.data.keyframe_insert('lens', frame=1)
cam.data.lens = 27; cam.data.keyframe_insert('lens', frame=150)
tgt.keyframe_insert('location', frame=1)
tgt.location = (-0.15, 0.85, 1.55); tgt.keyframe_insert('location', frame=150)
for idb in (cam, cam.data, tgt):
    for fc in A._fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'; kp.easing = 'EASE_IN_OUT'
focus = A.empty('Scene1 focus', (-2.4, 0.4, 1.4))
cam.data.dof.focus_object = focus
for f, p in ((1, (-2.4, 0.4, 1.4)), (60, (-1.0, 0.35, 1.4)), (100, (-0.3, 0.3, 1.5)), (150, (-0.2, 0.5, 1.6))):
    focus.location = p; focus.keyframe_insert('location', frame=f)

if still:
    s.frame_set(frame)
    s.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print('WROTE', out)
else:
    os.makedirs(out, exist_ok=True)
    s.render.image_settings.file_format = 'PNG'
    for f in range(first, last + 1, step):
        s.frame_set(f)
        s.render.filepath = os.path.join(out, f'f{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        print('FRAME', f, flush=True)
