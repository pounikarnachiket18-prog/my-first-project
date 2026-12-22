"""1920s New York: a trolley avenue under an elevated railway, and the Brooklyn Bridge with trams crossing. Modelled from scratch."""
from sets import *
W2, KERB, FRONT = 1.7, 7.7, 11.6                             # track centre, kerb line, building line (metres from the street axis)

def wall_mat(name, tex, scale, tint=(1, 1, 1), rough=.85):
    """Brick/stone photo texture laid by object position, so every face of a block gets level courses."""
    m, t, out = new_mat(name); co = t.n('ShaderNodeTexCoord').outputs['Object']; b = f"{PH}/{tex}/"; s = t.n('ShaderNodeSeparateXYZ', {0: co})
    v = t.n('ShaderNodeCombineXYZ', {0: t.math('MULTIPLY', t.math('ADD', s.outputs[0], s.outputs[1]), scale), 1: t.math('MULTIPLY', s.outputs[2], scale)}); g = t.noise(co, .35, 6, .6); rd = t.n('ShaderNodeObjectInfo').outputs['Random']
    c = t.mix(1., t.img(b+"Diffuse.jpg", v).outputs[0], tint, 'MULTIPLY'); c = t.mix(t.ramp(g, .42, .78, 0, .55), c, (.05, .045, .04)); c = t.mix(1., c, t.mix(rd, (.80, .78, .76), (1.12, 1.05, 1.0)), 'MULTIPLY')
    t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': rough, 'Normal': t.n('ShaderNodeBump', {'Height': t.img(b+"Displacement.jpg", v, True).outputs[0], 'Strength': .6, 'Distance': .03})})); return m

def mats():
    M = dict(red=wall_mat("BrickRed", "brick_wall_006", .33, (.72, .60, .55)), tan=wall_mat("BrickTan", "brick_wall_11", .33, (1.5, 1.35, 1.15)), dark=wall_mat("BrickDark", "brick_wall_001", .55, (1.1, .9, .8)), stone=wall_mat("Stone", "granite_wall", .13, (1.15, 1.28, 1.42)))
    M |= dict(iron=tram.aged("CastIron", (.025, .030, .030), .5, .5), green=tram.aged("ShopGreen", (.02, .075, .05), .45), wine=tram.aged("ShopWine", (.13, .02, .02), .45), trim=simple("Limestone", (.52, .47, .38), .8), wood=simple("TankWood", (.13, .075, .04), .85), tar=simple("Roof", (.03, .03, .032), .95), gilt=simple("Gilt", (.75, .52, .16), .35, .9), blind=simple("Blind", (.55, .50, .38), .9), frame=simple("Sash", (.34, .32, .27), .7))
    m, t, out = new_mat("Window"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': (.012, .016, .018), 'Roughness': .06, 'Normal': t.n('ShaderNodeBump', {'Height': t.noise(P, .8, 2), 'Strength': .10, 'Distance': .1})})); M['glass'] = m
    m, t, out = new_mat("ShopGlow"); t.set(out.inputs[0], t.n('ShaderNodeAddShader', {0: t.n('ShaderNodeBsdfPrincipled', {'Base Color': (.05, .035, .025), 'Roughness': .08}), 1: t.n('ShaderNodeEmission', {0: (1, .60, .28), 1: t.ramp(t.noise(t.n('ShaderNodeTexCoord').outputs['Object'], .9, 4), .35, .7, .05, .8)})})); M['shop'] = m
    for n, a, b in (('awnA', (.30, .035, .03), (.62, .56, .44)), ('awnB', (.03, .14, .10), (.62, .56, .44))):
        m, t, out = new_mat(n); s = t.n('ShaderNodeSeparateXYZ', {0: t.n('ShaderNodeTexCoord').outputs['Object']}); t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(t.math('GREATER_THAN', t.math('FRACT', t.math('MULTIPLY', s.outputs[0], 2.2)), .5), a, b), 'Roughness': .9})); M[n] = m
    return M

def block(M, name, w, floors, wallm, nb, seed, sign, d=13., gf=4.4, fh=3.7, escape=True, tank=True):
    """One building; its street front faces local -Y at y=0, recessed windows, shopfront, cornice, fire escape."""
    r = np.random.default_rng(seed); q = MB(); B, st = M[wallm], M['trim']; H = gf+floors*fh; re = .28; q.box((0, d/2+re, H/2), (w, d, H), B); bw = w/nb; ww = bw*.50; hh = fh*.60
    for i in range(nb+1): x = -w/2+i*bw; a, b = max(x-(bw-ww)/2, -w/2), min(x+(bw-ww)/2, w/2); q.box(((a+b)/2, re/2, (gf+H)/2), (b-a, re, H-gf), B)
    for f in range(floors):
        z = gf+f*fh; q.box((0, re/2+.002, z+.42), (w-.02, re-.004, .84), B); q.box((0, re/2+.002, z+fh-.32), (w-.02, re-.004, .64), B)
        for i in range(nb):
            x = -w/2+(i+.5)*bw; zc = z+.84+(fh-1.48)/2; h = fh-1.48; q.box((x, re-.02, zc), (ww, .03, h), M['glass']); q.box((x, -.05, z+.80), (ww+.30, .34, .13), st); q.box((x, -.03, z+fh-.55), (ww+.34, .22, .22), st); q.box((x, -.06, z+fh-.55), (.18, .24, .30), st)
            for s in (-1, 1): q.box((x+s*(ww/2-.03), re-.07, zc), (.07, .09, h), M['frame'])
            q.box((x, re-.07, zc), (ww, .08, .07), M['frame']); q.box((x, re-.06, zc), (.035, .05, h), M['frame']); q.box((x, re-.07, zc+h/2-.03), (ww, .08, .07), M['frame']); k = r.random()
            if k < .75: q.box((x, re-.045, zc+h/2-h*k*.42), (ww-.1, .012, h*k*.84), M['blind'])
    sh = M['green' if seed % 2 else 'wine']; q.box((0, re, gf/2), (w-.1, .06, gf-.9), M['shop']); q.box((0, .10, gf-.42), (w, .42, .84), sh); q.box((0, -.02, gf-.02), (w+.15, .62, .14), st); q.box((0, .16, .30), (w, .26, .60), sh)
    for x in np.linspace(-w/2+.15, w/2-.15, nb+1): q.box((x, .08, gf/2), (.28, .40, gf), sh)
    for x in np.linspace(-w/2, w/2, nb*3+1): q.box((x, .20, gf/2), (.05, .10, gf-.9), M['frame'])
    q.box((0, .2, gf*.66), (w, .10, .07), M['frame'])
    for i in range(nb):                                                          # canvas awnings
        if r.random() < .6: x = -w/2+(i+.5)*bw; a = bw*.46; A = M['awnA' if seed % 2 else 'awnB']; z1, z0 = gf-.85, gf-1.75; q.add([(x-a, -.12, z1), (x+a, -.12, z1), (x+a, -1.55, z0), (x-a, -1.55, z0), (x-a, -1.56, z0-.24), (x+a, -1.56, z0-.24), (x-a, -.12, z1-.03), (x+a, -.12, z1-.03), (x+a, -1.53, z0-.03), (x-a, -1.53, z0-.03)], [(0, 1, 2, 3), (3, 2, 5, 4), (6, 9, 8, 7), (0, 3, 9, 6), (1, 7, 8, 2)], A)
    for z, o, k in ((H-1.15, .16, .16), (H-.12, .62, .34), (H+.16, .80, .22)): q.box((0, .3-o/2, z), (w+o*.5, .6+o, k), st)
    for x in np.arange(-w/2+.3, w/2, .75): q.box((x, -.14, H-.52), (.20, .46, .56), st)
    q.box((0, .45, H+.65), (w, .3, .8), B); q.box((0, d/2, H+.02), (w-.2, d-.4, .06), M['tar'])
    if escape:
        x0, ew, I = -w/2+bw*(nb//2), bw*1.75, M['iron']; x0 = np.clip(x0, -w/2+ew/2+.2, w/2-ew/2-.2)
        for f in range(floors):
            z = gf+f*fh+.70; y0, y1 = -1.25, -.02
            for y in np.linspace(y0, y1, 9): q.box((x0, y, z), (ew, .05, .035), I)
            for x in (-1, 1): q.box((x0+x*ew/2, (y0+y1)/2, z), (.05, y1-y0, .07), I); q.tube([(x0+x*ew/2, y1, z-.95), (x0+x*ew/2, y0+.1, z)], .022, I, 6)
            for h in (.45, .95): q.tube([(x0-ew/2, y1, z+h), (x0-ew/2, y0, z+h), (x0-ew/2+.01, y0, z+h), (x0+ew/2, y0, z+h), (x0+ew/2, y1, z+h)], .018, I, 6)
            for x in np.linspace(-ew/2, ew/2, 15): q.tube([(x0+x, y0, z), (x0+x, y0, z+.95)], .010, I, 5)
            if f < floors-1:
                sg = 1 if f % 2 else -1
                for y in (-.95, -.45): q.tube([(x0-sg*ew*.36, y, z), (x0+sg*ew*.30, y, z+fh)], .024, I, 6)
                for k in np.linspace(.04, .96, 13): q.box((x0-sg*ew*.36+sg*ew*.66*k, -.70, z+fh*k), (.18, .5, .025), I)
    if tank:
        x, y, z, R_ = r.uniform(-w/4, w/4), 5.0, H+3.0, 1.75; q.lathe([(.01, 0), (R_, 0), (R_*.97, 3.6), (R_*1.06, 3.62), (.02, 5.0)], (x, y, z), 'z', M['wood'], 26)
        for k in np.linspace(.3, 3.3, 6): q.lathe([(R_+.015, k-.03), (R_+.03, k), (R_+.015, k+.03)], (x, y, z), 'z', M['iron'], 26)
        for a in (-1, 1):
            for b in (-1, 1): q.tube([(x+a*1.35, y+b*1.35, H), (x+a*1.15, y+b*1.15, z)], .07, M['iron'], 6)
            q.tube([(x+a*1.35, y-1.35, H), (x-a*1.15, y-1.15, z)], .03, M['iron'], 5)
    for _ in range(2): x = r.uniform(-w/2+.8, w/2-.8); q.box((x, 7, H+1.1), (.8, .8, 2.2), B); q.box((x, 7, H+2.25), (.95, .95, .14), st)
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); q.obj(name, col=c); tram.text(sign, .50, (0, -.13, gf-.42), (math.pi/2, 0, 0), M['gilt'], c, .012); return stash(c), w

def motorcar(name, paint):
    """Generic closed car of the 1920s, nose along +X."""
    q = MB(); P = simple(name+"Paint", paint, .22, .0, **{'Coat Weight': .6}); K = simple(name+"Black", (.012, .012, .013), .35); T_ = simple(name+"Tyre", (.025, .024, .023), .85); C = simple(name+"Nickel", (.6, .57, .5), .2, 1.); Wd = simple(name+"Spoke", (.36, .22, .07), .5); G = simple(name+"Glass", (.012, .016, .018), .05); L = simple(name+"Lamp", (.8, .78, .7), .1)
    hood = [(.55, .40, .62, 1.22), (1.55, .30, .66, 1.16)]; V = [(x, s*w, z) for x, w, a, b in hood for s, z in ((-1, a), (1, a), (1, b-.10), (.6, b), (-.6, b), (-1, b-.10))]; q.add(V, [(i, (i+1) % 6, 6+(i+1) % 6, 6+i) for i in range(6)]+[(5, 4, 3, 2, 1, 0), (6, 7, 8, 9, 10, 11)], P); q.box((1.57, 0, .90), (.07, .62, .56), C)
    q.box((-.50, 0, .92), (2.10, 1.36, .72), P); q.box((-.50, 0, 1.93), (2.22, 1.42, .09), K); q.box((-.50, 0, 1.60), (1.98, 1.26, .62), G)
    for x in (-1.51, -.52, .52):
        for s in (-1, 1): q.box((x, s*.65, 1.60), (.07, .07, .66), P)
    q.box((-.1, 0, .52), (3.3, .8, .14), K)
    for s in (-1, 1):
        q.box((-.12, s*.80, .46), (1.5, .30, .05), K); q.lathe([(.02, 0), (.12, .02), (.14, .10)], (1.62, s*.42, 1.08), 'x', L, 16); q.lathe([(.145, .10), (.15, .06), (.10, -.10), (.02, -.14)], (1.62, s*.42, 1.08), 'x', C, 16)
        for x in (1.28, -1.36):
            q.lathe([(.29, -.05), (.36, -.06), (.385, 0), (.36, .06), (.29, .05), (.29, -.05)], (x, s*.72, .385), 'y', T_, 28); q.lathe([(.02, -.09), (.07, -.08), (.07, .08), (.02, .09)], (x, s*.72, .385), 'y', C, 14)
            for a in np.arange(12)*math.pi/6: q.tube([(x, s*.72, .385), (x+.29*math.cos(a), s*.72, .385+.29*math.sin(a))], .017, Wd, 6)
            a = np.linspace(-.15, math.pi+.15, 14); f = [(x+.47*math.cos(k), y, .385+.46*math.sin(k)) for k in a for y in (s*.58, s*.92)]; q.add(f, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(13)], K, True)
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); q.obj(name, col=c, bevel=.015); return stash(c)

def daylight(sun=(-26, -30, 26), e=4.2, sk=.75):
    sky(150, sk, "kloofendal_48d_partly_cloudy_puresky", False); light('SUN', e, (1., .80, .58), sun, (0, 0, 0), angle=.012)

def towers(spots, seed=3):
    """Distant skyscrapers with setbacks; windows are procedural because they are only seen through haze."""
    r = np.random.default_rng(seed); Q = []
    for k, tint in enumerate(((.50, .44, .35), (.36, .27, .21), (.44, .41, .37))):
        m, t, out = new_mat(f"Tower{k}"); s = t.n('ShaderNodeSeparateXYZ', {0: t.n('ShaderNodeNewGeometry').outputs['Position']}); u = t.math('FRACT', t.math('MULTIPLY', t.math('ADD', s.outputs[0], s.outputs[1]), .42)); v = t.math('FRACT', t.math('MULTIPLY', s.outputs[2], .27)); w = t.math('MULTIPLY', t.math('MULTIPLY', t.ramp(u, .36, .42), t.ramp(u, .94, .88)), t.math('MULTIPLY', t.ramp(v, .28, .33), t.ramp(v, .90, .85)))
        t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(w, tint, (.03, .04, .05)), 'Roughness': t.ramp(w, 0, 1, .85, .18)})); Q.append(m)
    q = MB()
    for i, (x, y, w, h) in enumerate(spots):
        m = Q[i % 3]; q.box((x, y, h*.5), (w, w, h), m); q.box((x, y, h+.6), (w+1, w+1, 1.2), m)
        if h > 60:
            z = h
            for a, b in ((.72, .22), (.50, .16), (.30, .10)): q.box((x, y, z+h*b/2), (w*a, w*a, h*b), m); q.box((x, y, z+h*b), (w*a+.7, w*a+.7, .9), m); z += h*b
            q.lathe([(w*.17, 0), (w*.13, h*.03), (w*.03, h*.10), (.15, h*.13), (.1, h*.21)], (x, y, z), 'z', m, 8)
        elif r.random() < .6: q.box((x+w*.1, y, h+3), (w*.4, w*.4, 6), m)
    return q.obj("Towers")

def rails(q, X, y0, y1, st, dk, z=.012):
    c, L = (y0+y1)/2, y1-y0
    for x in X:
        for s in (-1, 1): p = x+s*.7175; q.box((p, c, z-.004), (.066, L, .02), st); q.box((p-s*.055, c, z-.006), (.045, L, .012), dk)

def crowd(spots):
    import people; P = people.append(); lo = {}
    for n, o in P.items(): V = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co", V); lo[n] = V.reshape(-1, 3)[:, 2].min(), V.reshape(-1, 3)[:, 2].max(); o.data.shape_keys.key_blocks['alt'].value = .4
    for n, x, y, z, a in spots: o = link(bpy.data.objects.new("walker", P[n].data)); k = min(1, 1.80/(lo[n][1]-lo[n][0])) if n in ('boss', 'typist', 'shopper', 'student', 'reader', 'teacher') else 1.; o.scale = (k,)*3; o.location = (x, y, z-lo[n][0]*k); o.rotation_euler = (0, 0, a)
    for o in P.values():
        for c in list(o.users_collection): c.objects.unlink(o)

def avenue():
    """Builds the street; returns the tick that keeps the traffic moving."""
    M = mats(); r = np.random.default_rng(4); m, t, out = new_mat("BelgianBlock"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; v = t.n('ShaderNodeMapping', {'Vector': P, 'Scale': (.42,)*3}); b = PH+"/cobblestone_floor_08/"; h = t.img(b+"Displacement.jpg", v, True).outputs[0]; wet = t.ramp(t.noise(P, .5, 6, .6), .50, .62)
    t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(1., t.img(b+"Diffuse.jpg", v).outputs[0], t.mix(wet, (.78, .72, .64), (.34, .32, .30)), 'MULTIPLY'), 'Roughness': t.math('SUBTRACT', .85, t.math('MULTIPLY', wet, .55)), 'Normal': t.n('ShaderNodeBump', {'Height': h, 'Strength': .9, 'Distance': .03})})); g = MB(); g.add([(-90, -40, 0), (90, -40, 0), (90, 420, 0), (-90, 420, 0)], [(0, 1, 2, 3)], m); g.obj("Street")
    m, t, out = new_mat("Sidewalk"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; v = t.n('ShaderNodeMapping', {'Vector': P, 'Scale': (.30,)*3}); t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(1., t.img(PH+"/concrete_pavement/Diffuse.jpg", v).outputs[0], t.mix(t.noise(P, .6, 6), (.6, .56, .5), (1.2, 1.1, 1.)), 'MULTIPLY'), 'Roughness': .85})); q = MB()
    for s in (-1, 1):
        for a, b_ in ((-40, 40), (56, 420)): q.box((s*(KERB+3), (a+b_)/2, .02), (6, b_-a, .26), m); q.box((s*(KERB-.02), (a+b_)/2, .02), (.24, b_-a, .27), M['trim'])
    st, dk = tram.aged("Rail", (.42, .40, .38), .22, 1.), simple("Groove", (.01, .01, .01), .9); rails(q, (-W2, W2), -40, 420, st, dk); q.obj("Kerbs", bevel=.01)
    V = [block(M, "BlockA", 12, 5, 'red', 5, 1, "BAKERY & LUNCH"), block(M, "BlockB", 10, 4, 'tan', 4, 2, "HARDWARE"), block(M, "BlockC", 14, 7, 'stone', 6, 3, "HOTEL", escape=False), block(M, "BlockD", 9, 5, 'dark', 4, 4, "TAILOR"), block(M, "BlockE", 13, 6, 'red', 5, 5, "FURNITURE", tank=False), block(M, "BlockF", 11, 8, 'tan', 5, 6, "CIGARS  NEWS")]
    for s, order in ((-1, (2, 0, 3, 5, 4, 1, 2, 0, 5, 3, 4, 1, 0, 2)), (1, (4, 1, 5, 0, 2, 3, 4, 0, 1, 5, 2, 3, 5, 0))):
        y = -22.
        for k in order:
            c, w = V[k]
            if y < 40 < y+w: y = 56.5
            inst(c, (s*FRONT, y+w/2, .14), (0, 0, -s*math.pi/2)); y += w+.05
    I = M['iron']; q = MB(); gl = simple("Globe", (.8, .76, .66), .25)                                                 # overhead line, lamps, elevated railway
    for y in np.arange(14, 200, 24.):
        if 40 < y < 56: continue
        for s in (-1, 1):
            x = s*(KERB+.45); q.lathe([(.20, 0), (.20, .5), (.13, .65), (.10, .8)], (x, y, .14), 'z', I, 16); q.tube([(x, y, .8), (x, y, 7.6)], [.095, .06], I, 12); a = np.linspace(math.pi, 0, 14); q.tube([(x-s*.62-s*.62*math.cos(k)*1., y+9, 6.0+1.1*math.sin(k)) for k in a], .035, I, 8)
            q.lathe([(.19, 0), (.19, .5), (.10, .7), (.055, 6.0-.14)], (x, y+9, .14), 'z', I, 14); q.lathe([(.05, .02), (.22, -.10), (.23, -.14)], (x-s*1.24, y+9, 6.0), 'z', I, 16); q.lathe([(.02, -.50), (.14, -.44), (.19, -.30), (.17, -.14)], (x-s*1.24, y+9, 6.0), 'z', gl, 16)
        q.tube([(-KERB-.45, y, 6.6), (-W2, y, 5.72), (W2, y, 5.72), (KERB+.45, y, 6.6)], .010, I, 5)
    for x in (-W2, W2): q.tube([(x, y, 5.62) for y in np.linspace(-30, 220, 60)], .009, I, 6)
    q.obj("StreetIron"); q = MB(); Y, Z, HW_ = 48., 8.1, 4.1
    for x in np.arange(-66, 67, 11.):
        x = x if abs(x) > 6 else None
        if x is None: continue
        for s in (-1, 1):
            q.box((x, Y+s*HW_*.72, Z/2-.4), (.10, .42, Z-.8), I); [q.box((x+k*.19, Y+s*HW_*.72, Z/2-.4), (.05, .46, Z-.8), I) for k in (-1, 1)]; q.box((x, Y+s*HW_*.72, .35), (.8, .8, .7), M['trim'])
            q.tube([(x, Y+s*HW_*.72, Z-2.4), (x+1.7, Y+s*HW_*.72, Z-.8)], .07, I, 6); q.tube([(x, Y+s*HW_*.72, Z-2.4), (x-1.7, Y+s*HW_*.72, Z-.8)], .07, I, 6)
        q.box((x, Y, Z-.75), (.35, HW_*2, .7), I)
    for s in (-1, 1):                                                          # riveted lattice girders and railings
        y = Y+s*HW_
        for z in (Z-1.05, Z+.10): q.box((0, y, z), (150, .30, .16), I)
        for x in np.arange(-66, 66, 1.15): q.tube([(x, y, Z-1.0), (x+1.15, y, Z+.05)], .035, I, 5); q.tube([(x+1.15, y, Z-1.0), (x, y, Z+.05)], .035, I, 5); q.box((x, y, Z-.47), (.09, .16, 1.1), I)
        for z in (Z+.65, Z+1.15): q.tube([(-66, y, z), (66, y, z)], .025, I, 6)
        for x in np.arange(-66, 66, 1.15): q.box((x, y, Z+.62), (.04, .04, 1.05), I)
    for x in np.arange(-40, 40, .62): q.box((x, Y, Z+.12), (.22, HW_*2-.3, .16), M['wood'])
    for y in (-1.9, 1.9):
        for s in (-1, 1): q.box((0, Y+y+s*.72, Z+.26), (150, .07, .13), st)
    q.obj("Elevated"); el = stash(tram.build("el", 'classic', "214", lit=.3, polefit=False)[0]); EL = [inst(el, (0, 0, 0)) for _ in range(6)]
    A, B_ = stash(tram.build("ny1", number="1907", lit=.25)[0]), stash(tram.build("ny2", number="1912", lit=.25)[0]); C = [motorcar("carA", (.02, .025, .03)), motorcar("carB", (.03, .07, .05)), motorcar("carC", (.13, .03, .025))]
    down = [(inst([A, B_][i % 2], (0, 0, 0), (0, 0, -math.pi/2)), y) for i, y in enumerate((17.5, 62, 96, 140))]; up = [(inst([B_, A][i % 2], (0, 0, 0), (0, 0, math.pi/2)), y) for i, y in enumerate((8.5, 36, 84, 122))]
    cars = [(inst(C[(i*2+(s > 0)) % 3], (0, 0, 0), (0, 0, s*math.pi/2)), s, y, sp) for i, (s, y, sp) in enumerate([(-1, 12, 5.), (-1, 31, 6.5), (-1, 60, 6.), (-1, 78, 6.4), (1, 1.5, 6.4), (1, 20, 6.), (1, 33, 5.6), (1, 66, 6.)])]; [inst(C[i % 3], (s*(KERB-1.05), y, 0), (0, 0, s*math.pi/2)) for i, (s, y) in enumerate(((-1, 25), (1, 14), (1, 27), (-1, 66)))]
    N = ['boss', 'typist', 'shopper', 'reader', 'teacher', 'student', 'lawyer', 'docker']; crowd([(N[i % (6 if y < 22 else 8)], s*(KERB+r.uniform(.9, 3.0)), y, .15, r.choice([0, math.pi])+r.normal(0, .4)) for i, (s, y) in enumerate([(s, y+r.uniform(-1, 1)) for y in np.arange(-1, 74, 3.4) for s in (-1, 1) if not 38 < y < 58])])
    towers([(-9, 262, 26, 92), (15, 300, 30, 128), (-34, 240, 24, 60), (38, 236, 26, 70), (3, 210, 16, 44), (-22, 330, 34, 150), (44, 330, 30, 105), (-52, 300, 28, 88), (24, 218, 15, 38), (-16, 215, 14, 36)]); daylight((-10, -34, 30), 5.0, 1.0)
    def tick(t):
        for e, y in down: e.location = (-W2, y-6.*t, .012)
        for e, y in up: e.location = (W2, y+5.4*t, .012)
        for e, s, y, v in cars: e.location = (s*4.75, y+s*v*t, 0)
        for i, e in enumerate(EL): e.location = (-27+9.1*i+7.5*t-16, Y-1.9, Z+.32)
    return tick

def tower_gothic(M, y, H=44., foot=-40.):
    """Granite suspension tower with two pointed arches over the roadway."""
    q = MB(); st, tr = M['stone'], M['trim']; T, pier, op = 11., (14.6, 1.9), (3.1, 12.4); zs, zt = 22., H-5   # arch spring, top of arch panel
    for s in (-1, 1): q.box((s*(op[1]+2.6), y, (H-3+foot)/2), (5.2, T, H-3-foot), st); q.box((s*(op[1]+2.6), y, (zs+foot)/2), (5.9, T+1.4, zs-foot-3), st); q.box((s*(op[1]+5.3), y, (H-9+foot)/2), (1.1, T*.45, H-9-foot), st)
    q.box((0, y, (H-3+foot)/2), (op[0]*2, T, H-3-foot), st); q.box((0, y, (foot-1.5)/2), (36, T+3, -foot-1.5), st)
    for s in (-1, 1):
        c, a = s*(op[0]+op[1])/2, (op[1]-op[0])/2; R_ = 2.5*a; x = np.linspace(-a, a, 41); z = zs+np.sqrt(np.maximum(R_**2-(np.abs(x)+R_-a)**2, 0)); n = 41
        for f in (-1, 1): q.add([(c+u, y+f*T/2, w) for u, w in zip(x, z)]+[(c+u, y+f*T/2, H-3) for u in x], [(i, i+1, n+i+1, n+i) for i in range(n-1)], st)
        q.add([(c+u, y+f*T/2, w) for f in (-1, 1) for u, w in zip(x, z)], [(i, i+1, n+i+1, n+i) for i in range(n-1)], st)
        for f in (-1, 1): q.tube([(c+u*1.04, y+f*(T/2+.05), w+.25) for u, w in zip(x, z)], .32, tr, 8)
    for z, o, h in ((H-3, 1.0, .8), (H-1.6, 2.0, 1.0), (H-.4, 3.0, 1.4), (zs, .5, .5), (H-9, .5, .5)):
        if z > H-8: q.box((0, y, z), (36+o, T+o, h), tr)
        else: [q.box((s*(op[1]+2.6), y, z), (5.2+o, T+o, h), tr) for s in (-1, 1)]; q.box((0, y, z), (op[0]*2+o*.3, T+o, h), tr)
    for x in np.arange(-17, 17.1, 1.7): q.box((x, y-T/2-.7, H-1.9), (.7, 1.2, 1.5), tr)
    return q.obj("GothicTower")

def bridge():
    M = mats(); I = tram.aged("BridgeSteel", (.21, .17, .13), .6, .3); K = simple("Cable", (.10, .095, .09), .5, .4); r = np.random.default_rng(7); q = MB(); m, t, out = new_mat("Deck"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; v = t.n('ShaderNodeMapping', {'Vector': P, 'Scale': (.45,)*3}); b = PH+"/brown_planks_09/"
    t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(1., t.img(b+"Diffuse.jpg", v).outputs[0], t.mix(t.noise(P, .5, 5), (.45, .40, .35), (.95, .85, .75)), 'MULTIPLY'), 'Roughness': .8, 'Normal': t.n('ShaderNodeBump', {'Height': t.img(b+"Displacement.jpg", v, True).outputs[0], 'Strength': .7, 'Distance': .03})}))
    TY, YB, E = 78., 560., 13.; q.box((0, 270, -.35), (E*2+.6, 720, .7), m); q.box((0, 270, -1.6), (E*2+1, 720, 1.2), I); st, dk = tram.aged("Rail", (.42, .40, .38), .22, 1.), simple("Groove", (.01, .01, .01), .9); X = 5.0; rails(q, (-X, X), -80, 600, st, dk); q.obj("Deck"); q = MB()
    for x, h in ((-E, 2.6), (E, 2.6), (-2.0, 4.4), (2.0, 4.4)):                    # stiffening trusses
        for z in (.35, h): q.box((x, 270, z), (.28, 720, .24), I)
        Y = np.arange(-60, 240, 2.3)
        for y in Y: q.box((x, y, h/2+.1), (.16, .14, h), I); q.tube([(x, y, .35), (x, y+2.3, h)], .045, I, 5); q.tube([(x, y+2.3, .35), (x, y, h)], .045, I, 5)
    q.obj("Trusses"); q = MB(); top = 42.; low = 3.2; mid = -150.
    def cz(y): return low+(top-low)*((y-mid)/(TY-mid))**2 if y <= TY else low+(top-low)*((y-(TY+YB)/2)/((YB-TY)/2))**2
    for x in (-E, E, -2.0, 2.0):
        ys = np.r_[np.linspace(-80, TY, 40), np.linspace(TY+2, YB, 60)]; q.tube([(x, y, cz(y)) for y in ys], .24, K, 10)
        for y in np.arange(-60, 300, 2.3): q.tube([(x, y, 2.4), (x, y, cz(y))], .028, K, 5)
        for d in np.arange(8, 118, 5.5): [q.tube([(x, TY+s*2, top), (x, TY+s*d, 2.4)], .026, K, 5) for s in (-1, 1)]
    q.obj("Cables"); tower_gothic(M, TY); tower_gothic(M, YB)
    q = MB(); J = M['iron']
    for y in np.arange(-22, 240, 22.):
        if abs(y-TY) < 8: continue
        for s in (-1, 1): q.tube([(s*2.0, y, 0), (s*2.0, y, 7.0)], .08, J, 10); q.tube([(s*2.0, y, 6.5), (s*(X+.6), y, 6.1)], .035, J, 6); q.lathe([(.02, .30), (.16, .20), (.19, 0), (.10, -.12)], (s*2.0, y, 7.1), 'z', simple("Globe", (.8, .76, .66), .25), 14)
    for x in (-X, X): q.tube([(x, y, 5.62) for y in np.linspace(-60, 500, 60)], .010, J, 6)
    q.obj("Line"); m, t, out = new_mat("EastRiver"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': (.015, .045, .05), 'Roughness': .14, 'Normal': t.n('ShaderNodeBump', {'Height': t.math('ADD', t.noise(P, .10, 8, .6), t.math('MULTIPLY', t.noise(P, .6, 6), .3)), 'Strength': .5, 'Distance': 1.5})})); q = MB(); q.add([(-2500, -500, -40), (2500, -500, -40), (2500, 4000, -40), (-2500, 4000, -40)], [(0, 1, 2, 3)], m); q.obj("River"); S = []
    for _ in range(150): x = r.uniform(-330, 330); S.append((x, r.uniform(620, 860), r.uniform(16, 32), r.uniform(18, 60)*(r.choice([1, 1.9, 2.6], p=[.72, .18, .10]))*(1.1-.0014*abs(x))))
    o = towers(S, 5); o.location.z = -36; q = MB(); q.box((0, 1000, -38.5), (1400, 800, 5), M['trim']); q.obj("Shore")
    A, B_ = stash(tram.build("br1", number="1907", lit=.25)[0]), stash(tram.build("br2", number="1912", lit=.25)[0]); C = [motorcar("carA", (.02, .025, .03)), motorcar("carB", (.03, .07, .05)), motorcar("carC", (.13, .03, .025))]
    down = [(inst([A, B_][i % 2], (0, 0, 0), (0, 0, -math.pi/2)), y) for i, y in enumerate((21, 58, 104, 160))]; up = [(inst([B_, A][i % 2], (0, 0, 0), (0, 0, math.pi/2)), y) for i, y in enumerate((-2, 40, 88, 140))]
    cars = [(inst(C[i % 3], (0, 0, 0), (0, 0, s*math.pi/2)), s, y, v) for i, (s, y, v) in enumerate([(-1, 34, 7.), (-1, 52, 6.5), (-1, 90, 7.), (1, 6, 7.), (1, 24, 6.4), (1, 60, 7.), (1, 100, 6.6)])]; daylight((-34, -20, 24), 4.4, .8); t0 = 52/30
    def tick(t):
        t -= t0
        for e, y in down: e.location = (-X, y-6.5*t, .012)
        for e, y in up: e.location = (X, y+6.*t, .012)
        for e, s, y, v in cars: e.location = (s*9.6, y+s*v*t, 0)
    return tick
