"""The Evergreen as a heavy body. Nothing here is a preset wobble: roll, pitch, heave, yaw and drift are integrated from the waves under the hull,
the storm wind, the tornado's own wind field, and the rudder in the captain's hands. The result is stored, so any frame can still be rendered alone."""
from .world import *
# the same big seas, plus a steep cross-sea running in from the beam, close to the ship's own roll period: that is what throws her from side to side
CROSS = [(62, 92, 2.7), (-14, 53, 1.15), (28, 57, 1.1), (174, 44, .55), (95, 31, .8), (5, 17, .42), (130, 9.5, .22), (50, 5.6, .11)]
def storm_wind(base=(13., -5.)):
    def f(t, x, y): g = 1+.28*math.sin(t*.9+1)+.17*math.sin(t*2.1+.5)+.09*math.sin(t*4.3); return base[0]*g, base[1]*g
    return f
def tornado_wind(path, vmax=62., core=42., base=(13., -5.)):
    """Rankine vortex: air races round the funnel and is dragged in towards it; strongest at the core edge."""
    amb = storm_wind(base)
    def f(t, x, y):
        bx, by = path(t); dx, dy = x-bx, y-by; d = math.hypot(dx, dy)+1e-3; v = vmax*(d/core if d < core else (core/d)**.8); g = 1+.22*math.sin(t*1.3)+.16*math.sin(t*2.9+2)+.10*math.sin(t*5.3+1); ax, ay = amb(t, x, y); v *= g; return ax-dy/d*v-dx/d*v*.55, ay+dx/d*v-dy/d*v*.55
    return f
class Voyage:
    """x, y, heading, speed at t=0; wind(t, x, y). Natural periods: roll 5.6 s, pitch 4.2 s, heave 4.6 s."""
    def __init__(s, ship, x=0, y=0, yaw=88., speed=3.4, wind=None, T=9., heel=.0050, wave=1.15, seed=0., dt=1/60, t0=-14.):
        sea = ship.sea; wind = wind or storm_wind(); lx = np.linspace(-19, 19, 9)*BIG; ly = np.array([-4., 0, 4.])*BIG; LX, LY = np.meshgrid(lx, ly); SX = (LX**2).sum(); SY = (LY**2).sum(); s.t0 = t0; s.dt = dt
        w = lambda T_: 2*math.pi/T_; wr, wp, wh = w(5.6), w(4.2), w(4.6); st = np.zeros(6); X, Y, hd = x-speed*math.cos(R(yaw))*-t0, y-speed*math.sin(R(yaw))*-t0, yaw; vy = r = 0.; rud = whl = 0.; rows = []; n = int((T-t0)/dt)+1
        for i in range(n):
            t = t0+i*dt; c, si = math.cos(R(hd)), math.sin(R(hd)); H = sea.h(X+LX*c-LY*si, Y+LX*si+LY*c, t+seed); ws = math.degrees(math.atan((H*LY).sum()/SY)); ps = -math.degrees(math.atan((H*LX).sum()/SX)); k = ease(t, t0, t0+5)
            wx, wy = wind(t, X, Y); lat = -wx*si+wy*c; lon = wx*c+wy*si; he = max(-15, min(15, -heel*lat*abs(lat)))*k*(.55+.75*math.sin(t*1.12+seed))
            ro, vr, pi_, vp, he_, vh = st; vr += (wr*wr*(wave*ws+he-ro)-2*.075*wr*vr-.012*vr*abs(vr))*dt; ro += vr*dt; vp += (wp*wp*(ps+.004*lon*abs(lon)-pi_)-2*.32*wp*vp)*dt; pi_ += vp*dt; vh += (wh*wh*(H.mean()-he_)-2*.38*wh*vh)*dt; he_ += vh*dt; st = np.array([ro, vr, pi_, vp, he_, vh])
            err = (yaw-hd); want = max(-32, min(32, 3.0*err-4.5*r)); rud += max(-24*dt, min(24*dt, (want-rud)*2.2*dt)); r += (.22*rud*speed/3.4*.55+.010*lat*k+.42*ws*k-.55*r)*dt; hd += r*dt*1.0; vy += ((.085*lat*k)-vy)*.5*dt; X += (speed*c-vy*si)*dt; Y += (speed*si+vy*c)*dt; rows.append((X, Y, hd, ro, pi_, he_, rud*3.8, vr))
        A = np.array(rows); i0 = int(round(-t0/dt)); A[:, 0] += x-A[i0, 0]; A[:, 1] += y-A[i0, 1]; s.A = A
        lag = np.zeros(n); q = 0.; v = 0.; a = np.sin(np.radians(A[:, 3]))   # people who lost their footing slide downhill, late and with friction
        for i in range(n):
            g = -9.81*a[i]; g = 0 if abs(g) < 1.0 and abs(v) < .12 else g*.62; v += (g-1.5*v-1.1*q)*dt; q += v*dt; lag[i] = q
        s.sl = lag
    def at(s, t): u = np.clip((t-s.t0)/s.dt, 0, len(s.A)-1.001); i = int(u); k = u-i; return s.A[i]*(1-k)+s.A[i+1]*k
    def slide(s, t): u = np.clip((t-s.t0)/s.dt, 0, len(s.sl)-1.001); i = int(u); k = u-i; return float(s.sl[i]*(1-k)+s.sl[i+1]*k)
def ride(ship, t, wind=1.8, gust=2.4):
    """Put the ship where the simulation says she is."""
    x, y, hd, ro, pi_, he, wh, _ = ship.voy.at(t); ship.p = (x, y); ship.att = (ro, pi_, he); ship.root.location = (x, y, he); ship.root.rotation_euler = (R(ro), R(pi_), R(hd)); ship.wind.location = (t*3.2*gust, t*.7*gust, t*.5*gust); ship.K['wheel'].rotation_euler = (R(wh), 0, 0); ship.wheel = wh
    for m, b in zip(ship.mod, ship.base): m.strength = b*wind
    bpy.context.view_layer.update()
def helm_station(s):
    """Wheel, post and binnacle at human size, so the man steering is seen above the spokes."""
    z = S.deckz(-11); s.K['wheel'].scale = [.56]*3; s.K['wheel'].location = (-10.9, 0, z+.66/BIG*1.02)
    for o in s.root.children:
        if o.type != 'MESH': continue
        if (o.location-Vector((-11.1, 0, z+.5))).length < .02: o.scale = (.5, .7, .46); o.location = (-10.74, 0, z+.23)
        elif (o.location-Vector((-9.9, 0, z))).length < .02: o.scale = (.62,)*3; o.location = (-9.95, .95, z)
def furl(s):
    """Storm canvas: courses, spanker and jibs are off her; a tight roll of canvas stays on each lower yard."""
    gone = [s.K['sails'][i] for i in (2, 5)]+[o for o in s.K['sails'] if o.name.startswith(('jib', 'spanker'))]; P = []
    for o in gone: o.hide_render = True; P.append(np.array([v.co[:] for v in o.data.vertices]))
    from scipy.spatial import cKDTree; kd = cKDTree(np.concatenate(P))
    for o in s.root.children:      # reef lines and sheets that belonged to those sails go with them
        if o.type != 'MESH' or not o.data.materials or o.data.materials[0] is None or o.data.materials[0].name != 'rope' or len(o.data.vertices) < 400: continue
        bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); kill = []
        for v in bm.verts:
            if v in seen: continue
            q = [v]; isl = []; seen.add(v)
            while q:
                a = q.pop(); isl.append(a)
                for e in a.link_edges:
                    b = e.other_vert(a)
                    if b not in seen: seen.add(b); q.append(b)
            if len(isl) < 24 and kd.query([a.co[:] for a in isl])[0].min() < .10: kill += isl
        bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free()
    M = S.mats()
    for m in (1, 2):
        x, H = S.MASTS[m]; z0 = S.deckz(x)-.5; q = H/25.5; w = 5.0*(.55+.45*q); ink(tube([(x+.42, y, z0+H*.50-.20-.05*math.sin(y*3)) for y in np.linspace(-w*.96, w*.96, 25)], [.17+.05*abs(math.sin(i*1.25)) for i in range(25)], M['sail'], 9, s.root), .02)
def steer(p, s, t, scream=False):
    """The captain drives her: both fists on the rim, walking the wheel round hand over hand, bracing against the heel of the deck."""
    a = s.wheel; r = .62*.56*BIG/1.06; hub = (s.K['wheel'].location.z-S.deckz(-11.17))*BIG/1.06; dy = (-10.93+11.17)*BIG/1.06; H = []
    for b, ph in ((60, .0), (-60, .5)):     # angle from the top, one hand each side; they re-grip in turn
        u = ((a/92)+ph) % 1; g = (u/.62-.5) if u < .62 else .5-sm(u, .62, .38); th = R(b+g*57); lift = .05*math.sin(math.pi*(u-.62)/.38)**2 if u > .62 else 0; H.append((-math.sin(th)*r, -dy-.055+lift, hub+math.cos(th)*r))
    H.sort(key=lambda q: q[0]); ro = s.att[0]; vr = s.voy.at(t)[7]
    p.place((-11.17, 0, S.deckz(-11.17)), 90); p.pose(hl=H[0], hr=H[1], bob=-.06-.0011*abs(ro)-.006*abs(vr)*.25+.008*math.sin(t*2.3), lean=(7+.25*s.att[1], -ro*.62, max(-14, min(14, a*.12))), head=(-6-.3*s.att[1], ro*.25, -max(-9, min(9, a*.08))), fl=(-.23, .07, .055), fr=(.23, -.02, .055))
    for k in ('handl', 'handr'): p.limbs[k].scale = [v*1.35 for v in p.limbs[k].scale]      # big fists, so the grip reads
