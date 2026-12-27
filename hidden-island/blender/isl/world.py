"""A sea that moves every frame, and a heavy ship that answers to it. Everything is a pure function of time, so any frame can be rendered alone."""
from lib.core import *
from lib import ship as S
BIG = 1.5                                    # the approved ship at true warship scale: 65 m hull, 38 m mainmast, crew still 1.7 m tall
S.deckz = lambda x: S.rail(x)-.80            # planks raised so the bulwark stays chest high on a sailor at that scale
from lib import stage as ST
from lib.stage import ease, mixv, idle, face, blinks, walk
def crew(ship, *a, **k):
    """Main cast at human size on the enlarged ship (positions are in ship units; 1 unit = BIG metres)."""
    p = ST.crew(ship, *a, **k); p.scale /= BIG; p.root.scale = [p.scale]*3; return p
from lib.people import CAST
for _k in CAST.values(): _k.setdefault('hairlow', .02)      # hair reaches the nape, so heads read correctly from behind; faces untouched
CAST['captain']['side'] = .15                 # closes the pale gap between beard and hair when they turn away
G9 = 9.81
CALM = [(82, 34, .32), (60, 21, .20), (110, 12.5, .10), (30, 7.5, .06), (140, 4.6, .035)]            # (travel direction deg, length m, amplitude m)
SWELL = [(70, 62, 1.15), (40, 36, .55), (100, 19, .26), (15, 11, .14), (130, 6.2, .07)]
STORM = [(62, 92, 3.3), (28, 57, 1.75), (95, 31, .85), (5, 17, .42), (130, 9.5, .22), (50, 5.6, .11)]

class Sea:
    """Trochoidal waves on a sheet that is fine around the action and coarse at the horizon."""
    def __init__(s, waves, centre=(0, 0), pal='calm', chop=.8, n=300, fine=62, far=3200, foam=1., seed=1):
        s.W = [(math.cos(R(a)), math.sin(R(a)), 2*math.pi/L, A, math.sqrt(G9*2*math.pi/L), i*1.9+seed) for i, (a, L, A) in enumerate(waves)]; s.chop = chop; s.c = np.array(centre, float); s.foamk = foam
        u = np.linspace(-1, 1, n); g = np.sign(u)*(np.abs(u)**4*far+np.abs(u)*fine); s.g = g; X, Y = np.meshgrid(g, g, indexing='ij'); sp = np.gradient(g); s.sp = np.maximum(*np.meshgrid(sp, sp, indexing='ij')); s.X = X; s.Y = Y
        i, j = np.meshgrid(np.arange(n-1), np.arange(n-1), indexing='ij'); a = (i*n+j).ravel(); F = np.stack([a, a+n, a+n+1, a+1], 1)
        me = bpy.data.meshes.new('sea'); me.vertices.add(n*n); me.loops.add(len(F)*4); me.polygons.add(len(F)); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.foreach_set('loop_start', np.arange(len(F))*4); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True)
        me.attributes.new('foam', 'FLOAT', 'POINT'); me.attributes.new('crest', 'FLOAT', 'POINT'); me.materials.append(s.material(pal)); s.o = link(bpy.data.objects.new('sea', me)); s.hull = None; s.extra = []
    def h(s, x, y, t):
        x = np.asarray(x, float); y = np.asarray(y, float); return sum(A*np.cos(k*(dx*x+dy*y)-w*t+p) for dx, dy, k, A, w, p in s.W)
    def material(s, pal):
        P = dict(calm=('#1c5a8c', '#24809f', '#2f9fae', '#63c3bb', '#9adfce', .16), storm=('#0f2631', '#173a47', '#1f515b', '#33777a', '#6aa9a3', .13), bay=('#1d5f74', '#24808a', '#3a9f9c', '#6cc3b4', '#a4dccb', .15), grey=('#33555f', '#426b74', '#537f86', '#739d9f', '#a3c2bf', .15))[pal]
        m, t = newmat('sea_'+pal); p = t.node('ShaderNodeNewGeometry').outputs['Position']; s.time = t.node('ShaderNodeValue'); f = t.mapping(p, (1, 1, 0))
        def wv(vec, sc, det, dist, rough=.5): nd = t.noise(vec, sc, det, dist, rough).node; nd.noise_dimensions = '4D'; t.set(nd.inputs['W'], s.time.outputs[0]); return nd.outputs[0]
        a = wv(f, .055, 4, .5, .55); b = wv(t.mapping(p, (1, .55, 0)), .32, 5, .9, .6); cr = t.node('ShaderNodeAttribute', attribute_name='crest').outputs['Fac']
        k = t.math('ADD', t.math('ADD', t.math('MULTIPLY', a, .62), t.math('MULTIPLY', b, .26)), t.math('MULTIPLY', cr, .30)); col = t.ramp(k, [(.38, hx(P[0])), (.49, hx(P[1])), (.57, hx(P[2])), (.68, hx(P[3])), (.80, hx(P[4]))])
        fo = t.node('ShaderNodeAttribute', attribute_name='foam').outputs['Fac']; br = t.math('ADD', t.math('MULTIPLY', wv(f, .42, 6, 1.1, .66), .62), t.math('MULTIPLY', wv(t.mapping(p, (.5, 1.7, 0)), 1.5, 4, .6), .38)); mask = t.math('MULTIPLY', t.step(t.math('ADD', br, t.math('MULTIPLY', fo, .55)), .66, .80), t.step(fo, .02, .25))
        col = t.mix(mask, col, hx('#eef8f7' if pal != 'storm' else '#c3d6d6')); q = t.node('ShaderNodeBsdfPrincipled'); t.set(q.inputs['Base Color'], col); t.set(q.inputs['Roughness'], t.math('ADD', P[5], t.math('MULTIPLY', mask, .6))); q.inputs['Specular IOR Level'].default_value = .5
        bp = t.node('ShaderNodeBump'); bp.inputs['Strength'].default_value = .32; bp.inputs['Distance'].default_value = .3; t.set(bp.inputs['Height'], wv(f, .8, 5, .7)); t.l.new(bp.outputs[0], q.inputs['Normal']); finish(t, q.outputs[0]); return m
    def at(s, t, centre=None):
        if centre is not None: s.c = np.array(centre, float)
        X = s.X+round(s.c[0], 1); Y = s.Y+round(s.c[1], 1); Z = np.zeros_like(X); DX = np.zeros_like(X); DY = np.zeros_like(X); J = np.zeros_like(X)
        for dx, dy, k, A, w, p in s.W:
            L = 2*math.pi/k; v = np.clip(L/(s.sp*3.2)-.35, 0, 1); ph = k*(dx*X+dy*Y)-w*t+p; c = np.cos(ph)*A*v; si = np.sin(ph)*A*v; Z += c; DX -= s.chop*dx*si; DY -= s.chop*dy*si; J += k*c*s.chop
        T = sum(w[3] for w in s.W); foam = np.clip((J-.30)*2.4, 0, 1)*np.clip(T/2.2-.25, 0, 1)*s.foamk
        if s.hull is not None: Z, foam = s.hull(X+DX, Y+DY, Z, foam)
        for fn in s.extra: Z, foam = fn(X+DX, Y+DY, Z, foam)
        V = np.stack([X+DX, Y+DY, Z], -1).reshape(-1, 3).astype(np.float32); me = s.o.data; me.vertices.foreach_set('co', V.ravel()); me.attributes['foam'].data.foreach_set('value', foam.ravel().astype(np.float32)); me.attributes['crest'].data.foreach_set('value', np.clip(Z/(T+1e-6), -.6, 1).ravel().astype(np.float32)); me.update(); s.time.outputs[0].default_value = t*.16
SQ = None
class Evergreen(ST.Ship):
    """The approved ship, unchanged, floating on Sea: mean height and slope of the water under the hull set heave, pitch and roll."""
    def __init__(s, sea, pos=(0, 0), yaw=90, **k):
        super().__init__(pos, yaw, **k); bpy.data.objects.remove(s.wake); s.root.scale = [BIG]*3; s.sea = sea; sea.hull = s._water; s.p = (pos[0], pos[1]); s.speed = 1.; s.wk = .62; s.dmg = None; s.heel = 0; s.kick = lambda t: (0, 0, 0)
        s.mod = [m for o in bpy.data.objects for m in o.modifiers if m.name == 'wind']; s.base = [m.strength for m in s.mod]; s.wake_f = S.wake_fn(); s.local = None
    def _water(s, X, Y, Z, foam):
        M = s.root.matrix_world.inverted(); near = (np.abs(X-s.p[0]) < 160) & (np.abs(Y-s.p[1]) < 160); x = X[near]; y = Y[near]; z = Z[near]; A = np.array(M); lx = A[0, 0]*x+A[0, 1]*y+A[0, 2]*z+A[0, 3]; ly = A[1, 0]*x+A[1, 1]*y+A[1, 2]*z+A[1, 3]; lz = A[2, 0]*x+A[2, 1]*y+A[2, 2]*z+A[2, 3]
        w = np.interp(lx, np.linspace(S.L0, S.L1, 60), [S.half(v) for v in np.linspace(S.L0, S.L1, 60)], 0, 0); ins = np.clip((w*.93-np.abs(ly))/.5, 0, 1); lim = np.where(ins > 0, 1.2-2.6*ins, 99); z = z-BIG*np.maximum(0, lz-lim); f = s.wake_f(lx, ly)*min(1.25, s.speed)*s.wk; Z = Z.copy(); foam = foam.copy(); Z[near] = z; foam[near] = np.maximum(foam[near], f); return Z, foam
    def sail(s, t, x, y, yaw, wind=1., gust=1.):
        s.p = (x, y); c, si = math.cos(R(yaw)), math.sin(R(yaw)); lx = np.linspace(-19, 19, 9)*BIG; ly = np.array([-4., 0, 4.])*BIG; LX, LY = np.meshgrid(lx, ly); PX = x+LX*c-LY*si; PY = y+LX*si+LY*c
        H = s.sea.h(PX, PY, t-.10); Hr = s.sea.h(PX, PY, t-.42); heave = H.mean()*.92; pitch = -math.degrees(math.atan((H*LX).sum()/(LX**2).sum()))*.88; roll = math.degrees(math.atan((Hr*LY).sum()/(LY**2).sum()))*1.15
        kr, kp, kh = s.kick(t); s.att = (roll+s.heel+kr+1.0*math.sin(t*.83+.6), pitch+kp, heave+kh); s.root.location = (x, y, s.att[2]); s.root.rotation_euler = (R(s.att[0]), R(s.att[1]), R(yaw)); s.wind.location = (t*3.2*gust, t*.7*gust, t*.5*gust); s.K['wheel'].rotation_euler = (R(18*math.sin(t*.8)), 0, 0)
        for m, b in zip(s.mod, s.base): m.strength = b*wind
        bpy.context.view_layer.update()
    def w(s, p): return s.root.matrix_world@Vector(p)

class DeckCam:
    """Operator standing on the moving deck: follows position fully but absorbs part of the roll, so the horizon still swings."""
    def __init__(s, ship, lens=30, keep=.55): s.c = camera((0, 0, 10), (0, 1, 10), lens); s.sh = ship; s.keep = keep; s.c.data.clip_start = .05
    def at(s, loc, tgt, lens=None, shake=0, t=0, roll=0):
        a, b = s.sh.w(loc), s.sh.w(tgt); n = lambda f, q: math.sin(t*f+q)*.6+math.sin(t*f*2.3+q*2)*.4; a = a+Vector((n(4.1, 1), n(3.6, 4), n(4.7, 2)))*.030*shake; aim(s.c, a, b); q = s.c.rotation_euler.to_quaternion(); f = q@Vector((0, 0, -1)); up = (s.sh.root.matrix_world.to_quaternion()@Vector((0, 0, 1))).lerp(Vector((0, 0, 1)), 1-s.keep)
        r = f.cross(up).normalized(); u = r.cross(f); M = Matrix((r, u, -f)).transposed().to_quaternion()@__import__('mathutils').Quaternion((0, 0, 1), R(roll+.5*shake*n(3.1, 3))); s.c.rotation_euler = M.to_euler()
        if lens: s.c.data.lens = lens
def fly(c, loc, tgt, lens=None, roll=0):
    aim(c, loc, tgt)
    if roll: c.rotation_euler.rotate_axis('Z', R(roll))
    if lens: c.data.lens = lens
def lerp(a, b, k): return Vector(a).lerp(Vector(b), k)
def wet(k=1.):
    """Rain-soaked timber: darker, glossier planks."""
    for n in ('decking', 'oak', 'darkoak', 'ivory', 'spar', 'trimred'):
        m = MATS.get(n)
        if not m: continue
        b = next(x for x in m.node_tree.nodes if x.bl_idname == 'ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .55-.33*k; t = NT(m.node_tree); l = b.inputs['Base Color'].links
        if l and l[0].from_node.name != 'wet': h = t.node('ShaderNodeHueSaturation'); h.name = 'wet'; s = l[0].from_socket; t.l.new(s, h.inputs['Color']); t.l.new(h.outputs[0], b.inputs['Base Color']); h.inputs['Value'].default_value = 1-.42*k; h.inputs['Saturation'].default_value = 1+.1*k
from isl.act import *
BLUR = not os.environ.get('NOBLUR')
# Widescreen. The shots were first framed for a tall screen; on a wide one the lens is opened by k (1 = same lens across the width, 1.78 = same height as the tall version) and the picture may be lifted by sh.
WIDE = dict(gather=(1., 0), breeze=(1.1, 0), freshen=(1., 0), roughen=(1., 0), sunset=(1., 0), evening=(1.1, 0), golden=(1.05, 0), chart=(1.05, 0), guns=(1.05, 0), glass_=(1.05, 0), diary=(1.55, 0), ots=(1.1, 0), deck=(1.15, 0), trail=(1.12, .015), face=(1.5, 0), north=(1.0, 0), swing_west=(1.0, 0), crack=(1.0, 0), torn=(1.1, 0))
def frame_wide(shot, w, h):
    d = bpy.context.scene.camera.data
    if w <= h: return
    k, sh = WIDE.get(shot.__qualname__.split('.')[0], (1.3, 0)); k = float(os.environ.get('WK', k)); d.sensor_fit = 'HORIZONTAL'; d.sensor_width = 36*k; d.shift_y = sh
def run(shot, out, frames, w=648, h=1152, spp=5, threads=4, dn=True):
    import time; frame_wide(shot, w, h); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.resolution_x = w; r.resolution_y = h; r.threads_mode = 'FIXED'; r.threads = threads; r.use_persistent_data = True; c = sc.cycles; c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = dn; c.denoising_quality = 'FAST'; c.use_light_tree = False; c.auto_scrambling_distance = True
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transparent_max_bounces = 48; c.seed = 7; c.caustics_reflective = c.caustics_refractive = False; sc.world.cycles.sampling_method = 'MANUAL'; sc.world.cycles.sample_map_resolution = 256; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; os.makedirs(out, exist_ok=True)
    r.use_motion_blur = BLUR; r.motion_blur_shutter = .5; r.fps = 30
    for f in frames:
        p = f'{out}/{f:04d}.png'
        if os.path.exists(p): continue
        if os.path.exists('/tmp/STOP_ISL'): break
        t0 = time.time(); act.__globals__['CHG'][0] = False; act.__globals__['MOUTHS'].clear(); blur_pose(shot, f) if BLUR else shot(f/30)
        if os.environ.get('LIPS') and not act.__globals__['CHG'][0]: continue      # a frame in which no mouth has changed
        sc.frame_set(f); bpy.context.view_layer.update(); t1 = time.time();
        if os.environ.get('LIPS'):
            B = act.__globals__['mouth_box'](sc.camera)
            if not B: continue
            json.dump(B, open(p[:-3]+'box', 'w'))
        r.filepath = p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png', p); print('FRAME', f, round(time.time()-t0, 1), 'setup', round(t1-t0, 1), flush=True)
