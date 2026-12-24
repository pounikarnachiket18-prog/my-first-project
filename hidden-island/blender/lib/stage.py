"""Animated world: ship on moving sea, wind in sails, walking and working crew. Every shot is a function of time."""
from .core import *
from . import ship as S, refisland as RF
from .people import cast, _capsule
FPS = 30
class Ship:
    def __init__(s, pos, yaw=90, sails=True, disguise=False, wilt=0, on=None, struck=None):
        s.K = S.build(sails=sails and not disguise, struck=disguise if struck is None else struck, on=(not disguise) if on is None else on); s.root = s.K['root']; s.pos = Vector(pos); s.yaw = yaw
        s.leaves = RF.disguise(s.K, wilt=wilt) if disguise else None
        s.wind = link(bpy.data.objects.new('wind', None)); tx = bpy.data.textures.new('gust', 'CLOUDS'); tx.noise_scale = 2.6
        for o in list(bpy.data.objects):     # sails breathe, flags ripple; hoist edge stays pinned
            k = o.name.split('.')[0]
            if k not in ('sail', 'jib', 'spanker', 'flag'): continue
            vg = o.vertex_groups.new(name='free'); uv = [v.co for v in o.data.vertices]; xs = [c.x for c in uv]; x0, x1 = min(xs), max(xs)
            for v in o.data.vertices: vg.add([v.index], ((v.co.x-x0)/(x1-x0))**.8 if k == 'flag' else (.25+.75*min(1, max(0, (v.co.x-x0)/(x1-x0+1e-6)))), 'REPLACE')
            d = o.modifiers.new('wind', 'DISPLACE'); d.texture = tx; d.texture_coords = 'OBJECT'; d.texture_coords_object = s.wind; d.strength = 1.1 if k == 'flag' else .42; d.mid_level = .5; d.vertex_group = 'free'
            while o.modifiers[0].name != 'wind': o.modifiers.move(len(o.modifiers)-1, 0)
        s.wake = s._wake()
    def _wake(s):
        """Foam carpet that travels with the hull but breaks up in world space."""
        x = np.concatenate([np.linspace(-95, -24, 60), np.linspace(-23, 27, 90)]); y = np.linspace(-24, 24, 90); X, Y = np.meshgrid(x, y, indexing='ij'); f = S.wake_fn()(X.ravel(), Y.ravel()); V = np.stack([X.ravel(), Y.ravel(), np.full(X.size, .24)], 1); n = len(y)
        F = [(i*n+j, i*n+n+j, i*n+n+j+1, i*n+j+1) for i in range(len(x)-1) for j in range(n-1) if max(f[i*n+j], f[i*n+n+j+1]) > .02]
        m, t = newmat('wake'); p = t.node('ShaderNodeNewGeometry').outputs['Position']; a = t.node('ShaderNodeAttribute', attribute_name='foam').outputs['Fac']; b = t.step(t.math('ADD', t.noise(p, .55, 7, .9, .65), t.math('MULTIPLY', a, .55)), .70, .92); b = t.math('MULTIPLY', b, t.step(a, .03, .35))
        d = t.node('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = hx('#f3fbfb'); tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], b); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(d.outputs[0], mx.inputs[2]); o_ = t.node('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o_.inputs[0])
        o = mesh('wake', V, F, m); o.data.attributes.new('foam', 'FLOAT', 'POINT').data.foreach_set('value', f.astype(np.float32)); o.visible_shadow = False; return o
    def at(s, pos, t, amp=1.):
        s.root.location = (pos[0], pos[1], .22*amp*math.sin(t*1.15)); s.root.rotation_euler = (R(1.3*amp*math.sin(t*.95+.6)), R(.75*amp*math.sin(t*1.15+1.2)), R(s.yaw)); s.wind.location = (t*3.2, t*.7, t*.5); s.wake.location = (pos[0], pos[1], 0); s.wake.rotation_euler = (0, 0, R(s.yaw))
        s.K['wheel'].rotation_euler = (R(18*math.sin(t*.8)), 0, 0)
def crew(ship, name, x, y, yaw, expr='calm'):
    p = cast(name, expr); p.root.parent = ship.root; p.expr_now = (expr, (0, 0), False); p.place((x, y, S.deckz(x)), yaw); return p
def face(p, expr, look=(0, 0), blink=False):
    if getattr(p, 'expr_now', None) != (expr, look, blink): p.expr(expr, look, blink); p.expr_now = (expr, look, blink)
def blinks(t, seed): return (t*1.0+seed*.77) % 2.9 < .12
def ease(t, a, b): t = min(1, max(0, (t-a)/(b-a))); return t*t*(3-2*t)
def mixv(a, b, k): return tuple(p+(q-p)*k for p, q in zip(a, b))
def walk(p, t, start, yaw, speed=.95, stride=.46, carry=None, phase=0, ground=S.deckz):
    """No foot sliding: a planted foot moves back in body space exactly as fast as the body moves forward."""
    T = 2*stride/speed; u = (t/T+phase) % 1; feet = []
    for k in (0, .5):
        q = (u+k) % 1
        if q < .5: y = -stride/2+stride*q/.5; z = 0; 
        else: w = (q-.5)/.5; w2 = w*w*(3-2*w); y = stride/2-stride*w2; z = .10*math.sin(math.pi*w)
        feet.append((y, z))
    sw = math.sin(2*math.pi*u); bob = -.022+.018*abs(math.cos(2*math.pi*u)); hl = (-.32, -.02+.17*sw, .66+.03*abs(sw)); hr = (.32, -.02-.17*sw, .66+.03*abs(sw))
    if carry: hl, hr = carry
    p.pose(hl=hl, hr=hr, fl=(-.095, feet[0][0], .055+feet[0][1]), fr=(.095, feet[1][0], .055+feet[1][1]), bob=bob, lean=(4, 0, 3*sw), head=(-2, 0, -3*sw)); d = Vector((math.sin(R(yaw)), -math.cos(R(yaw)), 0)); x, y = start[0]+d.x*speed*p.scale*t, start[1]+d.y*speed*p.scale*t
    p.place((x, y, ground(x)), yaw)
def idle(p, t, seed=0, **k):
    b = .008*math.sin(t*2.1+seed); hd = k.pop('head', (0, 0, 0)); p.pose(bob=-.012+b, lean=(1.2*math.sin(t*1.3+seed), 0, 2*math.sin(t*.7+seed)), head=(hd[0]+1.5*math.sin(t*1.7+seed), hd[1], hd[2]+3*math.sin(t*.9+seed)), **k)
def day(az=-52):
    sky('#3f86cc', '#bfe0ea', .55, 1., seed=3); sun(43, az, 6.0, '#fff0cc', .6); set_haze(1150, '#a9d6e0')
def rope(p, q, r=.022):
    o = bpy.data.objects.get('haul') or link(bpy.data.objects.new('haul', mesh('hl', *_capsule(), S.mats()['ropel'], smooth=True).data)); v = Vector(q)-Vector(p); o.matrix_world = Matrix.LocRotScale(Vector(p), v.to_track_quat('Z', 'Y'), Vector((r, r, v.length))); return o
def run(shot, out, frames, w=540, h=960, spp=6, threads=2):
    """Render frames in one process so the heavy scene stays loaded. Finished frames are skipped."""
    import time; sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.resolution_x = w; r.resolution_y = h; r.threads_mode = 'FIXED'; r.threads = threads; r.use_persistent_data = True; r.fps = FPS; c = sc.cycles; c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = not os.environ.get('NODN')
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transparent_max_bounces = 10; c.seed = 7; c.caustics_reflective = False; c.caustics_refractive = False; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; os.makedirs(out, exist_ok=True)
    for f in frames:
        p = f'{out}/{f:04d}.png'
        if os.path.exists(p): continue
        t0 = time.time(); sc.frame_set(f); RF.sea_time(f/FPS); shot(f/FPS); bpy.context.view_layer.update(); t1 = time.time(); r.filepath = p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png', p); print('FRAME', f, round(time.time()-t0, 1), 'setup', round(t1-t0, 1), flush=True)
