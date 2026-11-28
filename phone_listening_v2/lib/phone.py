"""A detailed, unbranded smartphone at real scale (72 x 152 x 8.2 mm).

Aluminium frame with antenna breaks, cover glass with an emissive display, frosted-glass back, a
three-lens camera plateau with coated optics, USB-C port, speaker grille and primary-mic port on the
bottom edge, side buttons, SIM tray. Origin = centre of the phone; +Y = top; +Z = screen side.
"""
import math

import bmesh
import bpy
from mathutils import Vector

from lib import core as C

W, L, T = 0.0716, 0.1517, 0.0082       # width, length, thickness
R = 0.0095                              # corner radius
EB = 0.0016                             # edge bevel


def _rounded_slab(name, w, l, t, r, edge, m=None, segs=16):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((w, l, t)), verts=bm.verts)
    vert_edges = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).normalized().z) > 0.99]
    bmesh.ops.bevel(bm, geom=vert_edges, offset=r, segments=segs, affect="EDGES", profile=0.5)
    if edge > 0:
        rim = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).normalized().z) < 0.01
               and abs(abs(e.verts[0].co.z) - t / 2) < 1e-6]
        bmesh.ops.bevel(bm, geom=rim, offset=edge, segments=5, affect="EDGES", profile=0.5)
    o = C.obj_from_bm(name, bm, m, smooth=True)
    C.auto_smooth(o, 50)
    return o


def _squircle_profile(w, l, r, n=12):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, l / 2 - r, 0), (-w / 2 + r, l / 2 - r, 90), (-w / 2 + r, -l / 2 + r, 180),
                       (w / 2 - r, -l / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def materials(body="#2B3440", back="#3B4756"):
    return {
        "frame": C.mat("ph_frame", body, rough=0.28, metal=1.0, aniso=0.5, rough_var=0.06, bump=0.02, bump_scale=900),
        "back": C.mat("ph_back", back, rough=0.42, spec=0.5, coat=0.6, coat_rough=0.25, rough_var=0.05, bump=0.01,
                      bump_scale=2500),
        "glass_black": C.mat("ph_glassblack", "#020203", rough=0.03, coat=1.0, coat_rough=0.01),
        "lens": C.mat("ph_lens", "#05070A", rough=0.02, spec=1.0, coat=1.0, thin_film=380, thin_film_ior=1.45),
        "lensring": C.mat("ph_lensring", "#9AA3AD", rough=0.18, metal=1.0, aniso=0.6),
        "plastic": C.mat("ph_plastic", "#2C3036", rough=0.55),
        "port_dark": C.mat("ph_portdark", "#060606", rough=0.6),
        "contacts": C.mat("ph_contacts", "#C9A35A", rough=0.25, metal=1.0),
        "mesh": C.mat("ph_mesh", "#151515", rough=0.7, metal=0.6),
    }


def build(name="Phone", screen_img="textures/screen_off.png", body="#2B3440", back="#3B4756", screen_strength=1.0,
          screen_b=None):
    M = materials(body, back)
    root = C.empty(name, (0, 0, 0))
    # --- main body (frame) + back glass + front glass
    frame = _rounded_slab(name + "_frame", W, L, T, R, EB, M["frame"])
    frame.parent = root
    # material by normal: back face gets the frosted back glass
    frame.data.materials.append(M["back"])
    for poly in frame.data.polygons:
        if poly.normal.z < -0.97:
            poly.material_index = 1
    # port cutters on the bottom edge (-Y)
    by = -L / 2
    cutters = []
    usb = C.box(name + "_usbcut", (0.0089, 0.006, 0.0032), (0, by, 0), bevel=0.0014, segs=6)
    cutters.append(usb)
    for side in (-1, 1):
        for i in range(6):
            x = side * (0.0118 + i * 0.00205)
            c = C.cyl(name + f"_spk{side}{i}", 0.00055, 0.006, (x, by, 0), verts=20, rot=(math.radians(90), 0, 0))
            cutters.append(c)
    mic = C.cyl(name + "_miccut", 0.00052, 0.006, (-0.0068, by, 0), verts=24, rot=(math.radians(90), 0, 0))
    cutters.append(mic)
    for c in cutters:
        C.boolean(frame, c)
        c.parent = root
    # smoothing must come after the booleans, or the cut faces smear the normals around the holes
    i = frame.modifiers.find("smooth")
    if i >= 0:
        frame.modifiers.move(i, len(frame.modifiers) - 1)
        frame.modifiers["smooth"]["Input_1"] = math.radians(30)
    # dark insides behind the holes
    C.box(name + "_portback", (0.009, 0.0016, 0.0031), (0, by + 0.0035, 0), M["port_dark"], bevel=0.0012).parent = root
    for i in range(5):
        C.box(name + f"_pin{i}", (0.0006, 0.0028, 0.0002), (-0.0024 + i * 0.0012, by + 0.0012, 0), M["contacts"]).parent = root
    C.box(name + "_tongue", (0.0068, 0.0032, 0.0007), (0, by + 0.0014, 0), M["plastic"], bevel=0.0002).parent = root
    for side in (-1, 1):
        C.box(name + f"_spkmesh{side}", (0.013, 0.0006, 0.0016), (side * 0.0169, by + 0.0016, 0), M["mesh"]).parent = root
    mm = C.box(name + "_micmesh", (0.0016, 0.0005, 0.0016), (-0.0068, by + 0.0016, 0), M["mesh"])
    mm.parent = root
    # antenna breaks (plastic strips across the frame)
    for y in (L / 2 - 0.012, -L / 2 + 0.012):
        for x in (-W / 2, W / 2):
            s = C.box(name + "_ant", (0.0012, 0.0011, T * 0.72), (x, y, 0), M["plastic"])
            s.parent = root
    # side buttons and SIM tray
    for y, h in ((0.028, 0.012), (0.010, 0.012)):
        b = C.box(name + "_vol", (0.0012, h, 0.0028), (-W / 2 - 0.0004, y, 0), M["frame"], bevel=0.0005)
        b.parent = root
    C.box(name + "_pwr", (0.0012, 0.017, 0.0028), (W / 2 + 0.0004, 0.022, 0), M["frame"], bevel=0.0005).parent = root
    C.box(name + "_sim", (0.0003, 0.015, 0.0022), (-W / 2 - 0.0001, -0.03, 0), M["frame"], bevel=0.0002).parent = root
    frame.parent = root
    # --- cover glass + display (a thin slab sitting in the frame)
    gw, gl = W - 0.0014, L - 0.0014
    glass = _rounded_slab(name + "_glass", gw, gl, 0.0006, R - 0.0007, 0.0003, None, segs=12)
    glass.location.z = T / 2 + 0.0001
    glass.parent = root
    sm = (C.screen_mat2(name + "_screen", screen_img, screen_b, screen_strength) if screen_b
          else C.screen_mat(name + "_screen", screen_img, screen_strength))
    C.assign(glass, sm)
    # UV-map the top face of the glass to the display texture (planar from above)
    me = glass.data
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = ((v.x + gw / 2) / gw, (v.y + gl / 2) / gl)
    # --- camera plateau on the back (top-left when looking at the back)
    pz = -T / 2
    cw, chh, cr = 0.033, 0.034, 0.0085
    plate = _rounded_slab(name + "_camplate", cw, chh, 0.0014, cr, 0.0005, M["back"], segs=12)
    plate.location = (W / 2 - 0.0045 - cw / 2, L / 2 - 0.0045 - chh / 2, pz - 0.0007)
    plate.parent = root
    px, py = plate.location.x, plate.location.y
    for dx, dy in ((-0.0075, 0.0075), (-0.0075, -0.0075), (0.0080, 0.0)):
        x, y = px - dx, py + dy        # mirrored because we look at the back
        ring = C.lathe(name + "_ring", [(0.0059, 0.0), (0.0062, -0.0004), (0.0062, -0.0018), (0.0058, -0.0021),
                                         (0.0049, -0.0021), (0.0047, -0.0019)], M["lensring"], steps=96)
        ring.location = (x, y, pz - 0.0014)
        ring.parent = root
        lens = C.lathe(name + "_lens", [(0.0, -0.0019), (0.0030, -0.00185), (0.0047, -0.0017), (0.0048, -0.0014)],
                       M["lens"], steps=96)
        lens.location = (x, y, pz - 0.0014)
        lens.parent = root
        inner = C.lathe(name + "_inner", [(0.0, -0.0012), (0.0018, -0.00118), (0.0021, -0.0010)],
                        C.mat("ph_innerlens", "#0A1626", rough=0.05, spec=1.0, coat=1.0, thin_film=520), steps=64)
        inner.location = (x, y, pz - 0.0014)
        inner.parent = root
    fl = C.cyl(name + "_flash", 0.0021, 0.0003, (px + 0.008, py - 0.0105, pz - 0.0015),
               C.mat("ph_flash", "#F3EBD8", rough=0.25, trans=0.3), verts=32)
    fl.parent = root
    return root, glass, sm


def screen_obj(root):
    return bpy.data.objects[root.name + "_glass"]


def bottom_mic_world(root):
    return root.matrix_world @ Vector((-0.0068, -L / 2, 0))
