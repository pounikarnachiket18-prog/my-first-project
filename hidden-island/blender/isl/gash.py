"""What the wave did to her: a hole in the port side big enough to row through. It must be in every later picture of that side."""
from isl.world import *
GX, GZ = 2.0, 1.15      # middle of the hole, ship units; the lower edge is under water
def gash(E, rx=2.7, rz=1.75, seed=6):
    r = random.Random(seed); G = E.root; vo = mat('gvoid', '#070607', .1, 1); raw = mat('graw', '#dcae6c', .45, .8, scale=9, rnd=.35); ok = mat('gplank', '#8a5230', .45, .7, scale=6, rnd=.3); rib = mat('grib', '#5a3822', .4, .8, scale=5, rnd=.3)
    for o in list(G.children):      # the gun ports that were there are gone with the planks
        if o.name.startswith('port') and o.location.y > 0 and abs(o.location.x-GX) < rx+.35: [setattr(q, 'hide_render', True) for q in [o]+list(o.children_recursive)]
    for o in list(G.children):      # the long wales across the hole are broken too
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name in ('darkoak', 'ivory', 'trimred') and o.dimensions.x > 25:
            q = np.array([v.co[:] for v in o.data.vertices])+np.array(o.location); k = (q[:, 1] > .5) & (((q[:, 0]-GX)/(rx*.96))**2+((q[:, 2]-GZ)/(rz*.96))**2 < 1)
            if k.any(): bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[int(i)] for i in np.where(k)[0]], context='VERTS'); bm.to_mesh(o.data); bm.free()
    def P(x, z, out=0.): a, b = S.hp(x, z, out); return Vector((a, b, z))
    n = 72; R_ = [1+.20*math.sin(5*a+1)+.13*math.sin(9*a+2)+r.uniform(-.13, .13) for a in np.linspace(0, 2*math.pi, n, endpoint=False)]; rad = lambda a: np.interp(a % (2*math.pi), np.linspace(0, 2*math.pi, n+1), R_+R_[:1]); V = []; F = []; m = 7
    for i in range(n):
        a = 2*math.pi*i/n
        for j in range(m+1): k = j/m*R_[i]; V.append(P(GX+rx*k*math.cos(a), GZ+rz*k*math.sin(a), .035)[:])
    for i in range(n): F += [(i*(m+1)+j, i*(m+1)+j+1, ((i+1) % n)*(m+1)+j+1, ((i+1) % n)*(m+1)+j) for j in range(m)]
    mesh('gash', V, F, vo, parent=G)
    for x in np.arange(GX-rx*.8, GX+rx*.85, .62):      # her ribs
        h = rz*math.sqrt(max(0, 1-((x-GX)/rx)**2))*1.0; ink(tube([P(x, z, -.02)[:] for z in np.linspace(GZ-h, GZ+h, 7)], .10, rib, 8, G), .016)
    for z in np.arange(GZ-rz*1.0, GZ+rz*1.12, .235):      # every plank ends in a splintered tongue
        c = (z-GZ)/rz
        for sd in (-1, 1):
            a = math.atan2(c, sd*math.sqrt(max(.02, 1-min(.98, c*c)))); xe = GX+rx*rad(a)*math.cos(a); L = r.uniform(.15, .85); b_ = r.uniform(-.02, .30); hh = .105; Q = []
            for k in np.linspace(-.5, 1, 9): x = xe-sd*L*k; o = .06+b_*max(0, k)**1.6; p = P(x, z, o); w = hh*(1 if k < .55 else 1-.85*(k-.55)/.45); Q += [(p.x, p.y, z-w+(.05*r.random() if k > .5 else 0)), (p.x, p.y, z+w-(.05*r.random() if k > .5 else 0))]
            o_ = mesh('splint', Q, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(8)], [ok, raw], mi=[0]*5+[1]*3, parent=G); s_ = o_.modifiers.new('t', 'SOLIDIFY'); s_.thickness = .07; s_.offset = 0; ink(o_, .012)
    for x, z, a, L in ((GX-1.0, GZ+1.35, 62, 1.5), (GX+.9, GZ+1.5, 104, 1.2), (GX+1.7, GZ-.1, 160, 1.3)):      # boards left hanging
        p = P(x, z, .16); ink(box((L, .07, .20), p+Vector((math.cos(R(a))*L*.4, .05, -math.sin(R(a))*L*.4)), raw, .01, (0, R(a), 0), G), .012)
    def foam(X, Y, Z, F_):      # the sea goes in and out of her
        M = np.array(G.matrix_world.inverted()); x = M[0, 0]*X+M[0, 1]*Y+M[0, 3]; y = M[1, 0]*X+M[1, 1]*Y+M[1, 3]; hb = P(GX, 0).y; k = np.exp(-((x-GX)/2.7)**2-((y-hb-.3)/1.0)**2); return Z, np.maximum(F_, .95*k)
    E.sea.extra.append(foam); return P
