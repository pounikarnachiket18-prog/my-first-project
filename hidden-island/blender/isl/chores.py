"""Work on a fair day: drawing the chart, the long glass, the guns, the mop. Each prop belongs to the hands that use it. Sizes in body metres (1 ship unit = BIG metres)."""
from isl.company import *
from isl.company import _LIMB
ART_ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'art', '')
def stand(ship, x, y, yaw=0, z=0): g = empty('stand', (x, y, D(x)+z), ship.root); g.rotation_euler = (0, 0, R(yaw)); g.scale = [1/BIG]*3; return g
def glass(p):
    br = mat('gold', '#e6a92c', .2, .3, .55); dk = mat('leather', '#4a2a1c', .3, .6); g = empty('spy', parent=p.root); ink(lathe([(.026, -.05), (.030, -.03), (.030, .14), (.034, .15), (.034, .34), (.041, .35), (.041, .58), (.048, .59), (.048, .63), (.02, .63)], br, 18, g), .006); ink(lathe([(.036, .16), (.036, .33)], dk, 18, g), .004); g.rotation_euler = (R(90), 0, 0); return g
def scope_pose(p, g, t, sd, up=0., sway=18):      # the glass and the head turn together
    a = sway*math.sin(t*.55+sd)+2*osc(t, sd, 1.7); b = osc(t, sd, 1.3); c, s = math.cos(R(a)), math.sin(R(a)); f = lambda x, y, z: (x*c-y*s, x*s+y*c, z); z = 1.31+up*.1; g.location = f(.075, -.27, z); g.rotation_euler = (Matrix.Rotation(R(a), 3, 'Z')@Matrix.Rotation(R(90+up*30), 3, 'X')).to_euler(); return dict(hl=f(.02, -.60, z-.02+up*.10), hr=f(.10, -.36, z-.03), lean=(4+b, 0, 0), head=(-2-up*14, 0, a), bob=-.01+.006*b, fl=(-.13, -.10, .055), fr=(.13, .10, .055))
def scope(p, x, y, yaw, sd):
    p.place((x, y, D(x)), yaw); g = glass(p); return lambda t, rl: p.pose(**scope_pose(p, g, t, sd))
def pole(p, L, r=.016, col='#c89a5c', head=None):
    g = empty('pole', parent=p.root); tube([(0, 0, -L/2), (0, 0, L/2)], r, mat('polew', col, .4, .7), 7, g)
    if head == 'mop': ink(lathe([(.001, -L/2-.10), (.10, -L/2-.09), (.085, -L/2), (.02, -L/2+.05)], mat('mophead', '#d9d2c0', .5, .9), 12, g), .006)
    if head == 'sponge': ink(lathe([(.001, -L/2-.02), (.07, -L/2-.01), (.07, -L/2+.17), (.001, -L/2+.18)], mat('spongeh', '#e8dcc0', .5, .9), 12, g), .006)
    return g
def lay(g, a, b, k=.5): a, b = Vector(a), Vector(b); g.location = a.lerp(b, k); g.rotation_euler = (b-a).to_track_quat('Z', 'Y').to_euler()
def mop(p, x, y, yaw, sd):
    p.place((x, y, D(x)), yaw); g = pole(p, 1.25, head='mop')
    def f(t, rl):
        u = math.sin(t*3.1+sd); a = Vector((.10*u, -.62-.20*u, .10)); b = Vector((.06, -.10, 1.16)); lay(g, a, b); p.pose(hl=tuple(a.lerp(b, .52)+Vector((-.02, 0, 0))), hr=tuple(a.lerp(b, .84)), bob=-.06-.02*u, lean=(20-6*u, 0, 5*u), head=(4, 0, 8*u), fl=(-.14, .14, .055), fr=(.14, -.14, .055))
    return f
def sponge(p, x, y, yaw, sd):      # the long staff down the gun, in and out
    p.place((x, y, D(x)), yaw); g = pole(p, 1.5, .018, head='sponge')
    def f(t, rl):
        u = .5+.5*math.sin(t*2.6+sd); a = Vector((0, -1.30-.34*u, .78)); b = Vector((.04, .12-.34*u, .98)); lay(g, a, b); p.pose(hl=tuple(a.lerp(b, .56)), hr=tuple(a.lerp(b, .82)), bob=-.05-.04*u, lean=(8+16*u, 0, 0), head=(-4, 0, 0), fl=(-.12, -.26, .055), fr=(.13, .20, .055))
    return f
def ball(p, r=.105): return ink(sphere(r, (0, 0, 0), mat('shot', '#2b2f36', .25, .45, .5), 18, parent=p.root), .008)
def carry(p, x, y, yaw, sd, speed=.85):
    o = ball(p); return lambda t, rl: (walk(p, t, (x, y), yaw, speed, .5, phase=sd*.37 % 1, ground=D), p.pose(hl=(-.10, -.30, .80), hr=(.10, -.30, .80), lean=(-5, 0, 0), bob=-.03, fl=tuple(p.limbs['footl'].location) if False else (-.11, .16*math.sin(t*5+sd), .055+.05*max(0, math.cos(t*5+sd))), fr=(.11, -.16*math.sin(t*5+sd), .055+.05*max(0, -math.cos(t*5+sd)))), setattr(o, 'location', (0, -.34, .84)))
def polish(p, x, y, yaw, sd):      # a rag on brass and iron
    p.place((x, y, D(x)), yaw); return lambda t, rl: p.pose(hl=(-.20, -.36, .72), hr=(.10+.13*math.sin(t*6+sd), -.42, .80+.05*math.cos(t*6+sd)), bob=-.08, lean=(18, 0, 3*math.sin(t*6+sd)), head=(-4, 0, 8*osc(t, sd, .7)), fl=(-.14, .10, .055), fr=(.14, -.10, .055))
def shot_pile(ship, x, y):
    g = stand(ship, x, y); m = mat('shot', '#2b2f36', .25, .45, .5); q = .21
    for k, n in enumerate((3, 2, 1)):
        for i in range(n):
            for j in range(n): ink(sphere(.105, ((i-(n-1)/2)*q, (j-(n-1)/2)*q, .11+k*.15), m, 16, parent=g), .008)
    ink(box((.74, .74, .06), (0, 0, .03), mat('polew', '#8a5a32', .4, .7), .01, parent=g), .008)
def table(ship, x, y, yaw):
    g = stand(ship, x, y, yaw); w = mat('tablew', '#8c5630', .45, .55, scale=5, rnd=.2); ink(box((1.30, .84, .05), (0, 0, .66), w, .012, parent=g), .010); [ink(box((.07, .07, .64), (sx*.56, sy*.34, .32), w, .008, parent=g), .008) for sx in (-1, 1) for sy in (-1, 1)]
    n, m_ = 18, 10; V = [((i/n-.5)*1.12, (j/m_-.5)*.74, .688+.030*max(0, abs(i/n-.5)*2-.86)/.14+.004*math.sin(i*1.7)) for i in range(n+1) for j in range(m_+1)]; mesh('chart', V, [(i*(m_+1)+j, (i+1)*(m_+1)+j, (i+1)*(m_+1)+j+1, i*(m_+1)+j+1) for i in range(n) for j in range(m_)], image_mat('im_capchart', ART_+'chart.png', .8), uv=[(i/n, j/m_) for i in range(n+1) for j in range(m_+1)], smooth=True, parent=g)
    k = ink(lathe([(.001, .69), (.045, .69), (.045, .75), (.02, .765), (.02, .775), (.001, .775)], mat('inkpot', '#23314a', .2, .3), 16, g, (.50, .28, 0)), .005); d = empty('dividers', (-.30, .14, .705), g); d.rotation_euler = (0, 0, R(35)); br = mat('gold', '#e6a92c', .2, .3, .55); [tube([(0, 0, 0), (sx*.055, -.20, 0)], [.009, .004], br, 6, d) for sx in (-1, 1)]; return g
