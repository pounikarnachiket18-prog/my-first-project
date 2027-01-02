"""Sets: the pizza shop at midnight, her flat. Metres; people face -Y."""
import base, bpy, math, random
from mathutils import Vector, Matrix
from lib import materials as M
from lib.sets import box, cyl, lathe, plane_img, imgmat, pbr, glow, area, model, world, link, paper, desk_lamp
IMG = base.IMG; srgb = M.srgb
def grp(n, obs, loc, rz=0, rx=0):
    e = link(bpy.data.objects.new(n, None)); bpy.context.view_layer.update()
    for o in obs: o.parent = e
    e.location = loc; e.rotation_euler = (rx, 0, rz); return e
def clock(loc, R=.17):
    """dial with separate hands (ClkH, ClkM, ClkS), faces -Y"""
    x, y, z = loc; blk = M.simple("clk_blk", (.012, .012, .014), .3); rim = M.simple("clk_rim", srgb("#1a1c22"), .25, .3); o = []
    d = cyl("clk_body", (x, y+.012, z), R*1.03, .03, blk, rot=(math.pi/2, 0, 0), seg=96); plane = plane_img("clk_dial", (x, y-.0045, z), 2*R, 2*R, imgmat("dial", IMG("dial"), 0, .55)); me = plane.data
    import bmesh; bm = bmesh.new(); uv = bm.loops.layers.uv.new(); vs = [bm.verts.new((R*math.cos(a), R*math.sin(a), 0)) for a in [2*math.pi*i/96 for i in range(96)]]; fc = bm.faces.new(vs)
    for lp in fc.loops: lp[uv].uv = (.5+lp.vert.co.x/(2*R)*.985, .5+lp.vert.co.y/(2*R)*.985)
    bm.to_mesh(me); bm.free()
    bpy.ops.mesh.primitive_torus_add(major_radius=R*1.03, minor_radius=R*.075, location=(x, y-.010, z), rotation=(math.pi/2, 0, 0), major_segments=128, minor_segments=20); t = bpy.context.object; t.data.materials.append(rim); bpy.ops.object.shade_smooth()
    def hand(n, L, w, back, dy, m):
        me = bpy.data.meshes.new(n); V = [(a, b, c) for b in (-.0008, .0008) for a, c in ((-w, -back), (w, -back), (w*.45, L), (-w*.45, L))]; me.from_pydata(V, [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); me.materials.append(m); h = link(bpy.data.objects.new(n, me)); h.location = (x, y-dy, z); return h
    hand("ClkH", R*.50, R*.045, R*.10, .009, blk); hand("ClkM", R*.78, R*.032, R*.12, .012, blk); hand("ClkS", R*.86, R*.012, R*.22, .015, M.simple("clk_red", srgb("#c4202c"), .35)); cyl("clk_pin", (x, y-.015, z), R*.045, .008, M.simple("clk_red", srgb("#c4202c"), .35), rot=(math.pi/2, 0, 0))
def set_clock(h, m, s):
    bpy.data.objects["ClkS"].rotation_euler[1] = math.radians(6*s); bpy.data.objects["ClkM"].rotation_euler[1] = math.radians(6*(m+s/60)); bpy.data.objects["ClkH"].rotation_euler[1] = math.radians(30*(h % 12+m/60))
def pizza_box(n, loc, rz=0, s=.33, h=.042):
    m = pbr("card", "white_plaster_02", 3, "#e9dfc9", .85); o = [box(n+"_b", (0, 0, h/2), (s, s, h), m, .003), plane_img(n+"_t", (0, 0, h+.0008), s*.995, s*.995, imgmat("boxtop", IMG("box"), 0, .6), (0, 0, 0)), plane_img(n+"_f", (0, -s/2-.0008, h/2), s*.99, h*.95, imgmat("boxside", IMG("boxside"), 0, .6))]; return grp(n, o, loc, rz)
def telephone(loc, rz=0):
    """red desk phone; the handset (PhHand) is a separate object, long axis Z, ear end up"""
    red = M.simple("ph_red", srgb("#b3141d"), .22); red.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .5; dk = M.simple("ph_dk", (.02, .02, .022), .4); wh = M.simple("ph_wh", srgb("#e9e4d8"), .4)
    o = [box("ph_base", (0, 0, .030), (.18, .22, .052), red, .016, 0, .10), box("ph_pad", (0, -.045, .060), (.085, .095, .008), dk, .003, 0, .10)]+[box("ph_key", ((i-1)*.026, -.045+(1.5-j)*.022, .0665+(1.5-j)*.0022), (.019, .015, .006), wh, .002, 0, .10) for i in range(3) for j in range(4)]+[box("ph_cr", (sg*.062, .062, .070), (.040, .055, .030), red, .008) for sg in (-1, 1)]
    grp("Phone", o, loc, rz); return handset("PhHand", red, dk)
def handset(n, red, dk):
    P = [(0, -.004, -.082), (0, .016, -.05), (0, .022, 0), (0, .016, .05), (0, -.004, .082)]; cu = bpy.data.curves.new(n+"_c", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0125; cu.bevel_resolution = 6; s = cu.splines.new('NURBS'); s.points.add(4); s.use_endpoint_u = True; s.order_u = 4; cu.use_fill_caps = True
    for p, q in zip(s.points, P): p.co = (*q, 1)
    cu.materials.append(red); h = link(bpy.data.objects.new(n+"_h", cu)); return grp(n, [h]+[cyl(n+"_cup", (0, -.014, z), .0255, .030, red, r2=.021, rot=(math.pi/2, 0, 0)) for z in (-.078, .078)]+[cyl(n+"_cap", (0, -.0295, z), .0215, .002, dk, rot=(math.pi/2, 0, 0)) for z in (-.078, .078)], (0, 0, 0))
CT = .94        # shop counter top
def shop():
    tile = pbr("tile", "interior_tiles", .55, "#d9d6cf", .28); wall = pbr("swall", "painted_plaster_wall", .5, "#c9cfd8", .8); red = M.simple("sred", srgb("#a81a24"), .35); navy = M.simple("snavy", srgb("#143a78"), .4); steel = M.simple("ssteel", (.55, .56, .58), .28, 1.); dark = M.simple("sdark", (.03, .032, .036), .45); wood = pbr("swood", "teak_veneer", 1.2, "#b98a63", .45, coat=.2, rot=(0, 0, math.pi/2)); yb = 2.5
    box("floor", (0, 0, -.02), (8, 9, .04), pbr("sfloor", "marble_01", .6, "#8f8b86", .22), 0); box("wall_b", (0, yb+.05, 1.6), (8, .1, 3.3), wall, 0); [box("wall_s", (s*2.6, 0, 1.6), (.1, 9, 3.3), wall, 0) for s in (-1, 1)]; box("ceil", (0, 0, 3.22), (8, 9, .04), M.simple("sceil", srgb("#3a3d45"), .9), 0)
    box("splash", (0, yb-.004, 1.18), (5.2, .012, .62), tile, 0)
    # counter
    box("ct_body", (0, 0, .45), (4.2, .56, .90), navy, .004); box("ct_strip", (0, -.285, .62), (4.2, .012, .16), red, .002); box("ct_kick", (0, -.27, .05), (4.2, .05, .10), dark, 0); box("ct_top", (0, -.02, CT-.02), (4.3, .68, .04), wood, .010)
    # back bench, oven with glowing mouth, warming shelf with boxes
    box("bk_body", (.9, 2.17, .44), (3.0, .60, .86), steel, .004); box("bk_top", (.9, 2.15, .89), (3.05, .66, .03), steel, .006); ox, oz = -1.35, 1.12
    box("ov_low", (ox, 2.12, .42), (1.35, .72, .84), dark, .008); box("ov_body", (ox, 2.12, oz+.03), (1.35, .72, .60), steel, .02)
    for k in (0, 1):
        z = oz-.10+k*.27; box("ov_mouth", (ox-.08, 1.757, z), (1.02, .012, .17), glow("oglow", (1., .16, .015), 2.6), 0); box("ov_fr", (ox-.08, 1.752, z+.095), (1.08, .03, .022), dark, .003); box("ov_fr", (ox-.08, 1.752, z-.095), (1.08, .03, .022), dark, .003); [box("ov_bar", (ox-.08+(i-2)*.2, 1.748, z), (.008, .01, .17), dark, 0) for i in range(5)]; area(f"ovl{k}", (ox-.08, 1.68, z), (ox, 0, .9), .9, 16, (1., .42, .14), .15); cyl("ov_kn", (ox+.56, 1.75, z), .024, .03, dark, rot=(math.pi/2, 0, 0))
    box("flue", (ox-.42, 2.33, 2.35), (.24, .24, 1.8), steel, .02); r = random.Random(4)
    for x, n in ((.15, 7), (.56, 10), (1.0, 5)):
        for i in range(n): pizza_box("pb", (x+r.uniform(-.012, .012), 2.10+r.uniform(-.015, .015), .905+i*.0432), r.uniform(-.06, .06))
    box("shelf", (.95, 2.34, 1.62), (2.7, .30, .03), wood, .006); [lathe("jar", (-.2+i*.17, 2.33, 1.635), [(0, 0), (.045, 0), (.048, .02), (.048, .12), (.036, .14), (.036, .155), (0, .155)], M.simple(f"jar{i%4}", srgb(["#a3261d", "#5d7a34", "#c98f2b", "#d8cdb5"][i % 4]), .3)) for i in range(8)]; [cyl("tin", (1.35+i*.13, 2.33, 1.71), .052, .15, M.simple(f"tin{i%2}", srgb(["#b3261e", "#d8d0c0"][i % 2]), .3, .2)) for i in range(6)]
    # lit menu boards, sign, clock
    for k in range(3): x = -.10+k*1.02+.05; box("mb", (x, yb-.05, 2.13), (.97, .06, .70), dark, .008); plane_img(f"menu{k}", (x, yb-.0815, 2.13), .92, .65, imgmat(f"menu{k}", IMG(f"menu{k}"), 1.25, .4))
    box("sg", (.65, yb-.06, 2.80), (1.95, .08, .46), dark, .01); plane_img("sign", (.65, yb-.101, 2.80), 1.90, .43, imgmat("sign", IMG("sign"), 1.9, .4)); clock((-1.02, yb-.02, 2.10), .23)
    # on the counter
    telephone((-.42, -.04, CT), .25); blk = M.simple("mon", (.014, .014, .016), .4); scr = [box("pos_b", (0, .012, .20), (.36, .022, .25), blk, .008), plane_img("pos_s", (0, -.0005, .20), .335, .2235, imgmat("pos", IMG("screen"), 1.4, .25)), box("pos_n", (0, .035, .06), (.05, .03, .12), blk), box("pos_f", (0, .03, .006), (.18, .13, .012), blk, .004)]; grp("Pos", scr, (.62, -.03, CT), math.radians(205))
    pizza_box("cb", (1.18, -.06, CT), .12); pizza_box("cb2", (1.175, -.055, CT+.0432), .07); box("tray", (-1.15, -.05, CT+.01), (.36, .26, .02), dark, .006); [lathe("shaker", (-1.02-i*.09, -.02, CT+.02), [(0, 0), (.024, 0), (.026, .07), (.018, .09), (.018, .105), (0, .108)], M.simple(f"shk{i}", srgb(["#b3261e", "#d8cdb5", "#5d7a34"][i]), .35)) for i in range(3)]; paper("pad", (.13, -.10, CT+.002), .10, .14, IMG("slip"), .1); cyl("pen", (.21, -.09, CT+.006), .004, .14, M.simple("penb", srgb("#1b3f9c"), .3), rot=(math.pi/2, 0, .35))
    # staff hooks: Rohan's hanger is empty
    hx, hz, wr = -2.22, 1.86, M.simple("hwire", (.55, .55, .57), .3, 1.); box("hk_b", (hx, yb-.012, hz+.10), (.42, .02, .09), wood, .004); plane_img("hk_tag", (hx, yb-.0235, hz+.10), .17, .06, imgmat("tag", IMG("tag"), .2, .5)); cyl("hk", (hx, yb-.05, hz+.035), .005, .08, wr, rot=(math.pi/2, 0, 0)); tubew("hanger", [(hx, yb-.07, hz+.04), (hx, yb-.07, hz-.02), (hx-.20, yb-.07, hz-.13), (hx+.20, yb-.07, hz-.13), (hx, yb-.07, hz-.02)], .004, wr)
    # pendant lamps over the counter
    for x in (-1.15, 0., 1.15): cyl("cord", (x, -.05, 2.80), .004, .80, dark); lathe("pend", (x, -.05, 2.22), [(.15, 0), (.13, .06), (.06, .14), (.025, .18), (0, .185)], red); lathe("bulb", (x, -.05, 2.235), [(0, 0), (.035, .02), (.03, .06), (0, .07)], glow("bulb", (1., .74, .42), 14)); l = bpy.data.lights.new("pl", 'SPOT'); l.energy = 70; l.color = (1., .78, .50); l.spot_size = 2.3; l.spot_blend = .7; l.shadow_soft_size = .06; o = link(bpy.data.objects.new("pl", l)); o.location = (x, -.05, 2.23)
    area("nightL", (-2.4, -2.6, 2.0), (0, .4, 1.2), 1.4, 42, (.42, .58, 1.)); area("rim", (1.7, 1.9, 2.5), (0, .5, 1.4), .6, 46, (1., .62, .34)); area("menuL", (.6, 2.0, 2.1), (0, .4, 1.3), 1.6, 14, (.7, .8, 1.), .5); area("face", (-.7, -1.5, 1.25), (0, .45, 1.5), .7, 8, (1., .82, .62), spec=False); world((.16, .22, .36), .20)
def tubew(n, pts, r, mat):
    cu = bpy.data.curves.new(n, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; s = cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    cu.materials.append(mat); return link(bpy.data.objects.new(n, cu))
def hall():
    """her front door (y=0). Inside is +y, the building corridor is -y; DoorH is the turning handle inside"""
    wall = pbr("hwall", "painted_plaster_wall", .5, "#8a90a4", .9); cw = pbr("hcor", "white_plaster_02", .5, "#c9bd9c", .9); teak = pbr("hteak", "walnut_veneer", 1.1, "#a87c5c", .42, coat=.25); brass = M.simple("hbrass", srgb("#c99a45"), .25, 1.); iron = M.simple("hiron", (.03, .03, .035), .45, .6)
    box("floor_i", (0, 2.5, -.02), (5, 5, .04), pbr("hfl", "marble_01", .5, "#a99c8a", .25), 0); box("floor_c", (0, -2.5, -.02), (5, 5, .04), pbr("hfc", "terrazzo_tiles", .6, "#9d978c", .35), 0); box("ceil", (0, 0, 2.92), (5, 10, .04), M.simple("hceil", srgb("#a9a7a4"), .95), 0)
    for a, b, z0, z1 in ((-2.5, -.48, 0, 2.9), (.48, 2.5, 0, 2.9), (-.48, .48, 2.12, 2.9)): box("w_i", ((a+b)/2, .05, (z0+z1)/2), (b-a, .08, z1-z0), wall, 0); box("w_c", ((a+b)/2, -.03, (z0+z1)/2), (b-a, .08, z1-z0), cw, 0)
    [box("side_i", (s*1.9, 2.5, 1.45), (.1, 5, 2.9), wall, 0) for s in (-1, 1)]; [box("side_c", (s*1.35, -2.5, 1.45), (.1, 5, 2.9), cw, 0) for s in (-1, 1)]; box("end_c", (0, -4.2, 1.45), (5, .1, 2.9), cw, 0)
    [box("jamb", (s*.50, .01, 1.06), (.08, .24, 2.14), teak, .006) for s in (-1, 1)]; box("lint", (0, .01, 2.15), (1.08, .24, .08), teak, .006); d = [box("leaf", (0, .01, 1.06), (.92, .045, 2.10), teak, .004)]
    for z, h in ((.52, .70), (1.50, .88)):
        for sx in (-1, 1): d += [box("pan", (sx*.21, .01+sy*.026, z), (.31, .012, h), teak, .010) for sy in (-1, 1)]
    d += [cyl("peep", (0, .01, 1.56), .014, .075, brass, rot=(math.pi/2, 0, 0)), box("rose", (-.39, .040, 1.02), (.045, .012, .17), brass, .004), box("rose_o", (-.39, -.020, 1.02), (.045, .012, .17), brass, .004)]; d.append(plane_img("plate", (0, -.0245, 1.72), .17, .085, imgmat("plate", IMG("plate"), .1, .35))); grp("Door", d, (0, 0, 0))
    grp("DoorH", [cyl("hs", (0, .02, 0), .010, .05, brass, rot=(math.pi/2, 0, 0)), box("hl", (.055, .045, 0), (.13, .016, .020), brass, .006)], (-.39, .045, 1.05)); [cyl("chain", (.30+i*.018, .055, 1.30-.0009*(i-5)**2*-1), .006, .016, brass, rot=(0, math.pi/2, 0)) for i in range(11)]
    box("bell", (.66, -.075, 1.25), (.07, .02, .10), M.simple("hbell", srgb("#e9e4d8"), .4), .004); model("potted_plant_04", (-.95, -1.5, 0), .4, 1.2); model("hanging_picture_frame_01", (-1.05, .10, 1.62), math.pi, .8) if False else None
    tube = box("tl", (0, -1.1, 2.86), (.9, .07, .04), glow("tube", (1., .90, .66), 9), .01); area("cor", (0, -1.1, 2.80), (0, -.9, 0), .8, 46, (1., .86, .60), 1.); area("cor2", (.9, -2.9, 2.2), (0, -.8, 1.4), .6, 20, (1., .55, .30)); area("undr", (0, -.10, .02), (0, .8, .25), .8, 5, (1., .8, .5), .03)
    area("moon", (1.5, 2.6, 2.3), (0, .3, 1.3), .9, 30, (.46, .60, 1.)); area("key", (-1.1, 2.0, 1.75), (0, .3, 1.5), .5, 17, (1., .76, .54)); world((.12, .17, .32), .20)
def room():
    """her flat at night: sofa by a cold window, a lit doorway behind"""
    wall = pbr("rwall", "painted_plaster_wall", .5, "#8d93a6", .9); teak = pbr("rteak", "walnut_veneer", 1.2, "#b08a70", .5, coat=.15); yb = 2.7
    box("floor", (0, 0, -.02), (9, 9, .04), pbr("rfloor", "marble_01", .5, "#b9ab98", .25), 0); [box("wall_s", (s*3.0, 0, 1.5), (.1, 9, 3), wall, 0) for s in (-1, 1)]; box("ceil", (0, 0, 3.02), (9, 9, .04), M.simple("rceil", srgb("#b9b7b4"), .95), 0); dx = -.72
    for a, b, z0, z1 in ((-3., dx-.46, 0, 3), (dx+.46, 3., 0, 3), (dx-.46, dx+.46, 2.14, 3)): box("wall_b", ((a+b)/2, yb+.05, (z0+z1)/2), (b-a, .1, z1-z0), wall, 0)
    [box("jamb", (dx+s*.49, yb-.0, 1.08), (.07, .16, 2.18), teak, .008) for s in (-1, 1)]; box("lintel", (dx, yb, 2.18), (1.05, .16, .08), teak, .008); box("dleaf", (dx+.46-.03, yb+.50, 1.06), (.04, .88, 2.10), teak, .005); box("corr", (dx, yb+2.0, 1.5), (3, .05, 3), pbr("rcor", "white_plaster_02", .4, "#d9c6a4", .9), 0); area("corl", (dx+.1, yb+1.1, 2.75), (dx, yb+.6, 0), .7, 75, (1, .78, .48)); area("corr2", (dx, yb+1.6, 1.5), (dx+.3, 0, 1.0), .8, 55, (1, .74, .44), 1.8)
    # window with moonlight on her left
    wx = 1.35; box("win", (wx, yb-.004, 1.62), (1.15, .02, 1.25), glow("night", (.10, .19, .42), 1.1), 0); [box("grill", (wx-.575+i*.164, yb-.03, 1.62), (.012, .012, 1.25), M.simple("riron", (.03, .03, .035), .5, .6)) for i in range(8)]; [box("wf", (wx, yb-.03, z), (1.25, .07, .06), teak) for z in (.98, 1.62, 2.26)]; [box("wf", (wx+s*.60, yb-.03, 1.62), (.06, .07, 1.32), teak) for s in (-1, 1)]; cur = M.cloth("rcurt", "#4e3f63", "cotton", rough=.9)
    for s in (-1, 1):
        K, H = 90, 14; V = [(wx+s*(.36+.46*i/K), yb-.13+.035*math.sin(i/K*46+.5*math.sin(j/H*3))*(.6+.4*j/H), 2.41-2.2*j/H) for j in range(H+1) for i in range(K+1)]; me = bpy.data.meshes.new("cur"); me.from_pydata(V, [], [(j*(K+1)+i, j*(K+1)+i+1, (j+1)*(K+1)+i+1, (j+1)*(K+1)+i) for j in range(H) for i in range(K)]); me.materials.append(cur); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); link(bpy.data.objects.new("cur", me)); a = me.attributes.new("rco", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", [q for v in V for q in v])
    model("sofa_02", (0, .28, 0), 0, 1.0); model("side_table_01", (1.25, .35, 0), 0, 1.0); desk_lamp(1.25, .35, .56, M.simple("rbrass", srgb("#c99a45"), .28, 1.)); model("potted_plant_04", (2.45, 2.0, 0), .5, 1.6); model("painted_wooden_cabinet", (-2.3, 2.35, 0), 0, 1.0)
    cyl("medb", (1.12, .20, .60), .018, .06, M.simple("med", srgb("#b86a24"), .2)); box("rug", (0, -.8, .005), (2.4, 1.9, .012), pbr("rrug", "quatrefoil_jacquard_fabric", 1.1, "#5a4a6a", .95), .004)
    area("moon", (2.3, -1.6, 2.3), (0, .1, 1.0), 1.0, 46, (.46, .60, 1.)); area("key", (-1.25, -1.5, 1.55), (0, .1, 1.05), .6, 24, (1., .74, .50)); area("rimw", (-1.1, 1.9, 2.2), (0, .1, 1.2), .5, 34, (1, .66, .36)); world((.12, .17, .32), .22)
