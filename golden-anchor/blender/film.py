"""The Golden Anchor: every shot returns f(t). Usage: film.py shot outdir f0 f1 step [w h spp threads]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.vessel import *
def ease(t, a, b): t = min(1, max(0, (t-a)/(b-a))); return t*t*(3-2*t)
def lerp(a, b, k): return Vector(a).lerp(Vector(b), k)
def moonlight(pw=2.6, col='#a9cbff', d=(-.085, .93, .30)):
    l = bpy.data.lights.new('moon', 'SUN'); l.energy = pw; l.color = hx(col)[:3]; l.angle = R(1.5); o = link(bpy.data.objects.new('moon', l)); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); return o
def path(keys, t):
    """Smooth (Catmull-Rom, monotone time) camera path: keys (time, pos, target, lens)."""
    T = [k[0] for k in keys]; t = min(max(t, T[0]), T[-1]); i = max(0, min(len(T)-2, int(np.searchsorted(T, t, 'right'))-1)); u = (t-T[i])/(T[i+1]-T[i])
    A = [np.r_[k[1], k[2], k[3]].astype(float) for k in keys]; v = [(A[min(j+1, len(A)-1)]-A[max(j-1, 0)])/(T[min(j+1, len(A)-1)]-T[max(j-1, 0)]) for j in range(len(A))]; h = T[i+1]-T[i]
    p = (2*u**3-3*u*u+1)*A[i]+(u**3-2*u*u+u)*h*v[i]+(-2*u**3+3*u*u)*A[i+1]+(u**3-u*u)*h*v[i+1]; return Vector(p[:3]), Vector(p[3:6]), float(p[6])
def drone():
    night_sky((-.16, .93, .23), 1.); s = Vessel(); sea_ = Ocean(s, centre=(20, 40)); ml = moonlight(2.3, d=(-.16, .93, .30)); lc = bpy.data.collections.new('nosea'); lc.objects.link(sea_.o); ml.light_linking.receiver_collection = lc; lc.collection_objects[0].light_linking.link_state = 'EXCLUDE'      # the water mirrors the sky's own moon instead
    fl = moonlight(2.2, '#86aee6', (.55, -.80, .35)); fl.data.angle = R(25); c = camera((0, -50, 10), (0, 0, 8), 34); dz = OS.deckz(-1.8)
    cap = Captain('flat', look=(24, -16), lids=(44, -38), hl=(-.34, -.20, .72), hr=(.22, -.42, .80), pr='open', head=(16, 0, 20)); ck = Cook('worry', look=(-26, -4), lids=(52, -42), hl=(-.20, -.34, .74), pl='fist'); A = anchor(); M['anchor'].node_tree.nodes['scratch'].outputs[0].default_value = 9
    for o, loc, yaw, sc in ((cap.g, (-2.45, -2.1, dz), 16, 1.12), (ck.g, (-1.10, -1.75, dz), -22, 1.08), (A, (-1.72, -3.15, dz), 4, .92)): o.parent = s.root; o.location = loc; o.rotation_euler = (0, 0, R(yaw)); o.scale = (sc,)*3
    lantern((-2.35, -3.3, dz), 60, s.root, s=1.05); k = area((-1.0, -4.1, dz+2.2), (-1.8, -2, dz+1), .8, 90, '#ffb878'); k.parent = s.root
    K = [(0, (47, -56, 3.2), (6, 0, 9.5), 30), (2.2, (27, -50, 7.0), (2, 0, 9.5), 31), (4.2, (11.5, -27, 10.5), (-.6, -1, 5.6), 33), (6.0, (1.55, -4.9, dz+2.3), (-1.72, -1.75, dz+.92), 30)]
    def f(t): x = 4.2*t; s.at((x, 0), t, .8); sea_.at(t); p, q, L = path(K, t); w = Vector((x, 0, .25*math.sin(t*1.05))); aim(c, p+w, q+w); c.data.lens = L
    return f, 6.0
def deckset():
    night_sky((-.085, .93, .205)); sea(); deck(); mast(.92, 1.35); shrouds(-2.6, -.7, 2.2, (.4, 1.4, 6.4)); pin_rail(1.98, -1.1, .35); barrel((1.62, .78, 0)); barrel((1.95, 1.50, 0), 1.05); coil((-1.35, .55, 0)); lantern((1.62, .74, .93), 26)
    area((-2.6, 3.4, 4.2), (0, 0, .9), 1.0, 330, '#8fc0ff'); area((-2.4, -2.6, 2.6), (0, 0, .9), 2.2, 34, '#6f9fe0'); return area((1.5, -2.6, 1.1), (.1, 0, 1.0), .9, 30, '#ffb36b')
def pair():
    A = anchor(); A.location = (.16, -.90, 0); A.rotation_euler = (R(-8), R(-7), R(4)); A.scale = (.80,)*3; sc = M['anchor'].node_tree.nodes['scratch'].outputs[0]
    c = Captain('flat', lids=(42, -36), browtilt=-.004, hl=(-.42, -.14, .60), hr=(.42, -.14, .60), pr='fist', pl='grip', up=(.5, -.3, .8)); C_ = Actor(c, 'gasp', browup=.022, browtilt=.010, lids=(58, -46)); c.g.location = (-.02, -.44, 0)
    k = Cook('worry', lids=(50, -42), browup=.014, browtilt=.016, hl=(-.44, -.16, .64), hr=(.44, -.16, .64), pl='fist', pr='fist'); K_ = Actor(k); k.g.location = (.80, .18, 0); k.g.scale = (.96,)*3
    kn = knife(C_.hands[1]); kn.matrix_local = Matrix.Translation((.0, -.030, .058))@Matrix.Rotation(R(90), 4, 'Y')@Matrix.Rotation(R(0), 4, 'X'); L = lantern((-.62, -1.12, 0), 16, s=.9); lamp = [o for o in L.children if o.type == 'LIGHT'][0].data; glow = area((.16, -1.35, .42), (.0, -.5, 1.25), .28, 0, '#ff9d1e'); glow.visible_glossy = False; return A, sc, C_, K_, lamp, glow.data
STROKES = [(.9, 1.45), (1.7, 2.2), (2.45, 3.0)]
def act(t, A, sc, C_, K_, lamp, glow):
    """Shared performance for both angles of the discovery."""
    s = 0; lift = 0
    for i, (a, b) in enumerate(STROKES):
        if t > a: s = i+ease(t, a, b)
    ph = 0
    for a, b in STROKES:
        if a <= t <= b: ph = ease(t, a, b)
        elif b < t < b+.25: ph = 1-ease(t, b, b+.25)
    sc.default_value = .80-.44*min(1, s/3) if s else 9; hit = ease(t, 3.25, 3.6); g = c = C_.g; lean = 15*ease(t, .1, .8)*(1-hit)-4*hit; c.rotation_euler = (R(lean+.5*math.sin(t*1.9)), 0, R(4-3*hit)); c.location = (-.02, -.44+.06*hit, .012*math.sin(t*2.1)*.5+.05*math.exp(-((t-3.42)/.10)**2)); H = C_.H.g; H.rotation_euler = (R(20*ease(t, .1, .8)*(1-hit*.45)+1.2*math.sin(t*2.3)), R(2*math.sin(t*1.3)), R(5*(1-hit)+1.5*math.sin(t*1.7)+24*ease(t, 5.0, 5.4)))
    work = ease(t, .35, .9)*(1-hit); down = Vector((.262, -.392, .665-.115*ph)); rest = Vector((.27, -.22, .60)); up_ = Vector((.42, -.20, .70)); hr = rest.lerp(down, work).lerp(up_, hit); hl = Vector((-.30, -.24, .62)).lerp(Vector((-.33, -.28, .84)), hit); C_.reach(tuple(hl), tuple(hr), (0, 0, 0), (0, 0, 0)); C_.look(6-2*hit+26*ease(t, 4.85, 5.1), -30+19*hit, blinkat(t, (.5, 3.32)), hit); C_.shock(t >= 3.32)
    gl = np.interp(t, (0, .55, .75, 1.5, 1.7, 2.5, 2.7, 3.2, 3.5, 9), (-28, -28, 18, 18, -30, -30, 22, 22, -26, -26)); fear = ease(t, 3.2, 3.6); k = K_.g; k.rotation_euler = (R(.8*math.sin(t*2.7)), 0, R(-20+4*fear)); K_.H.g.rotation_euler = (R(3+math.sin(t*2.1)), 0, R(gl*.35)); k.location = (.80+.05*fear+.004*math.sin(t*46)*ease(t, 2.4, 3.4), .18+.08*fear, .010*abs(math.sin(t*3.1))); rub = .018*math.sin(t*7.5); K_.reach((-.055, -.385+rub*.5, .735+rub), (.060, -.385-rub*.5, .725-rub)); K_.look(gl, -4, blinkat(t, (.62, 1.05, 1.6, 2.62, 3.1)), fear)
    lamp.energy = 16*(1+.12*math.sin(t*10.7)+.08*math.sin(t*17.9)); glow.energy = (4*min(1, s/3)+11*hit)*(1+.06*math.sin(t*9))
def reveal():
    deckset(); S_ = pair(); c = camera((0, -5, 1), (0, 0, 1), 46, 4, 3.2)
    def f(t): act(t, *S_); q = ease(t, -.3, 5.0); p = lerp((.50, -5.0, 1.02), (.22, -3.70, .98), q); tg = lerp((.30, 0, 1.02), (.33, -.3, .94), q); aim(c, p, tg); c.data.dof.focus_distance = (p-Vector((.05, -.8, .8))).length
    return f, 5.0
def gold():
    deckset(); S_ = pair(); c = camera((0, -5, 1), (0, 0, 1), 60, 1, 2.8)
    def f(t):
        act(t+2.35, *S_); q = ease(t, 1.0, 2.1); p = lerp((.36, -1.72, .50), (.10, -2.25, .86), q); tg = lerp((.145, -.93, .455), (-.02, -.55, 1.18), q); aim(c, p, tg); c.data.lens = 60-4*q; c.data.dof.focus_distance = lerp(((p-Vector((.15, -.95, .45))).length, 0, 0), ((p-Vector((0, -.72, 1.2))).length, 0, 0), q).x
    return f, 3.4
SHOTS = dict(drone=drone, reveal=reveal, gold=gold)
def main():
    shot, out, f0, f1, st = sys.argv[1], sys.argv[2], *(int(x) for x in sys.argv[3:6]); w, h, spp, th = (int(x) for x in sys.argv[6:10]) if len(sys.argv) > 9 else (648, 1152, 10, 2); os.makedirs(out, exist_ok=True); reset(); f, dur = SHOTS[shot](); n = round(dur*30); f1 = n if f1 < 0 else min(f1, n); setup(w, h, spp, th, exposure=.6, th=.08); bpy.context.scene.render.use_persistent_data = True; bpy.context.scene.cycles.seed = 5
    skip = {'reveal': range(76, 108)}.get(shot, ()) if not os.environ.get('ALL') else ()      # covered by the close-up in the cut
    for i in range(f0, f1, st):
        if i in skip: continue
        p = f'{out}/{i:04d}.png'
        if os.path.exists(p): continue
        t0 = time.time(); f(i/30); bpy.context.view_layer.update(); bpy.context.scene.render.filepath = p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png', p); print('FRAME', i, round(time.time()-t0, 1), flush=True)
if __name__ == '__main__': main()
