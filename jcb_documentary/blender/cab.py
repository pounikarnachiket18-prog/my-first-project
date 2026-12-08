"""Operator cab interior. UPPER-local coordinates, cab floor top at z=0.32, operator faces -X."""
import math, os
from PIL import Image, ImageDraw, ImageFont
from lib import *
V5 = os.environ.get('JCB_V5', '0') == '1'

FLOOR = 0.32
LJOY = (-0.36, -1.20, 0.86)
RJOY = (-0.36, -0.47, 0.86)
LOCK_PIVOT = (-0.44, -1.315, 0.74)
THROTTLE = (-0.16, -0.455, 0.865)
START = (-0.05, -0.505, 0.865)
TRAVEL_Y = (-0.905, -0.775)   # left lever, right lever
TRAVEL_PIVOT = (-0.80, 0.43)  # x, z
DISPLAY = (-1.02, -0.45, 1.16)
FOOTREST_Y = (-1.09, -0.6)


class Cab:
    pass


def make_display_images(outdir):
    os.makedirs(outdir, exist_ok=True)
    W, H = 640, 480
    try:
        f_big = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 34)
        f_sm = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 22)
    except Exception:
        f_big = f_sm = ImageFont.load_default()

    def base(on=True):
        im = Image.new('RGB', (W, H), (4, 5, 7))
        if not on:
            return im, ImageDraw.Draw(im)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, 56], fill=(20, 22, 26))
        d.text((20, 12), '08:42', fill=(220, 224, 228), font=f_sm)
        d.text((W - 150, 12), '1450 rpm', fill=(220, 224, 228), font=f_sm)
        # fuel + temp bars
        for i, (lab, v, col) in enumerate((('FUEL', 0.72, (244, 196, 0)), ('TEMP', 0.48, (120, 200, 120)))):
            y = 380 + i * 44
            d.text((20, y), lab, fill=(170, 176, 182), font=f_sm)
            d.rounded_rectangle([110, y + 4, 600, y + 26], 6, outline=(70, 74, 80), width=2)
            d.rounded_rectangle([114, y + 8, 114 + int(482 * v), y + 22], 4, fill=col)
        d.rounded_rectangle([20, 80, 300, 350], 18, outline=(244, 196, 0), width=4)
        d.text((330, 100), 'TRAVEL', fill=(170, 176, 182), font=f_sm)
        d.text((330, 130), 'SPEED', fill=(170, 176, 182), font=f_sm)
        return im, d

    def turtle(d, cx, cy, s, col):
        d.ellipse([cx - 80 * s, cy - 55 * s, cx + 80 * s, cy + 40 * s], fill=col)  # shell
        for lx in (-55, 55):
            d.ellipse([cx + lx * s - 18 * s, cy + 20 * s, cx + lx * s + 18 * s, cy + 62 * s], fill=col)
        d.ellipse([cx + 70 * s, cy - 20 * s, cx + 118 * s, cy + 18 * s], fill=col)  # head
        d.polygon([(cx - 78 * s, cy), (cx - 108 * s, cy + 12 * s), (cx - 78 * s, cy + 18 * s)], fill=col)
        d.ellipse([cx + 98 * s, cy - 8 * s, cx + 106 * s, cy], fill=(4, 5, 7))
        for hx in (-40, 0, 40):  # shell plates
            d.arc([cx + hx * s - 26 * s, cy - 45 * s, cx + hx * s + 26 * s, cy + 15 * s], 200, 340, fill=(4, 5, 7),
                  width=max(2, int(5 * s)))
        d.line([cx - 78 * s, cy + 18 * s, cx + 78 * s, cy + 18 * s], fill=(4, 5, 7), width=max(2, int(5 * s)))

    def rabbit(d, cx, cy, s, col):
        d.ellipse([cx - 85 * s, cy - 30 * s, cx + 45 * s, cy + 55 * s], fill=col)  # body
        d.ellipse([cx + 20 * s, cy - 55 * s, cx + 90 * s, cy + 5 * s], fill=col)  # head
        d.polygon([(cx + 35 * s, cy - 40 * s), (cx + 10 * s, cy - 125 * s), (cx + 30 * s, cy - 130 * s),
                   (cx + 55 * s, cy - 45 * s)], fill=col)
        d.polygon([(cx + 52 * s, cy - 42 * s), (cx + 48 * s, cy - 128 * s), (cx + 68 * s, cy - 126 * s),
                   (cx + 70 * s, cy - 42 * s)], fill=col)
        d.ellipse([cx - 105 * s, cy - 15 * s, cx - 70 * s, cy + 20 * s], fill=col)  # tail
        d.ellipse([cx - 40 * s, cy + 35 * s, cx + 30 * s, cy + 62 * s], fill=col)  # hind foot
        d.ellipse([cx + 62 * s, cy - 32 * s, cx + 70 * s, cy - 24 * s], fill=(4, 5, 7))

    paths = {}
    im, d = base(False)
    paths['off'] = os.path.join(outdir, 'display_off.png'); im.save(paths['off'])
    for name, fn, lab in (('turtle', turtle, 'LOW'), ('rabbit', rabbit, 'HIGH')):
        im, d = base(True)
        fn(d, 160, 225, 1.0, (244, 196, 0))
        d.text((330, 200), lab, fill=(244, 196, 0), font=f_big)
        paths[name] = os.path.join(outdir, f'display_{name}.png'); im.save(paths[name])
    return paths


def uv_quad(name, w, h, mat, parent, loc, rot):
    me = D.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    me.materials.append(mat)
    ob = D.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    return link(ob, parent)


def grip_loft(name, mat, parent, n=28):
    prof = [(0.092, 0.014, 0.014), (0.104, 0.022, 0.022), (0.118, 0.027, 0.026), (0.14, 0.029, 0.027),
            (0.165, 0.030, 0.028), (0.19, 0.0315, 0.029), (0.212, 0.033, 0.030), (0.23, 0.034, 0.031),
            (0.245, 0.033, 0.030), (0.256, 0.028, 0.026), (0.263, 0.018, 0.017), (0.266, 0.004, 0.004)]
    v, f = [], []
    for z, rx, ry in prof:
        lean = -(z - 0.09) * 0.22
        tilt = 0.004 if z > 0.24 else 0.0
        for i in range(n):
            a = 2 * math.pi * i / n
            ca, sa = math.cos(a), math.sin(a)
            r = 1.0
            if ca < 0 and 0.125 < z < 0.21:           # finger grooves on the front (-X) face
                r -= 0.05 * (-ca) ** 2 * (0.5 + 0.5 * math.cos((z - 0.125) / 0.0283 * 2 * math.pi))
            v.append((lean + rx * ca * r, ry * sa * r, z + tilt * ca))
    for j in range(len(prof) - 1):
        for i in range(n):
            a = j * n + i; b = j * n + (i + 1) % n
            f.append((a, b, b + n, a + n))
    f.append(tuple(range(n))[::-1])
    f.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
    return mesh_ob(name, v, f, mat, parent, smooth_angle=70)


def joystick(name, base, mat_grip, mats, parent):
    """Returns (pivot empty, list of bellows rings)."""
    rub, steel = mats['rubber'], mats['steel']
    bp = empty(name + '_base', base, parent)
    cyl(name + '_plate', 0.085, 0.015, (0, 0, -0.012), mat=mats['plastic'], parent=bp, n=28)
    rings = []
    for k in range(6):
        r = 0.072 - k * 0.008
        rings.append(torus_ring(f'{name}_bellow{k}', r, 0.012, (0, 0, 0.012 + k * 0.016), mat=mat_grip, parent=bp, n=24,
                                m=8))
    pv = empty(name + '_pivot', (0, 0, 0.02), bp)
    cyl(name + '_shaft', 0.012, 0.13, (0, 0, 0), mat=steel, parent=pv, n=12)
    # ergonomic grip (v2): lofted, leans forward, finger grooves on the front, angled thumb head
    grip_loft(name + '_grip', mat_grip, pv)
    for k, (dx, dy, mk) in enumerate(((0.012, -0.013, 'plastic'), (0.012, 0.013, 'plastic'), (-0.004, 0.0, 'button_red'))):
        b = cyl(f'{name}_btn{k}', 0.0068, 0.01, (dx - 0.022, dy, 0.262 + dx * 0.4), (0, -0.35, 0), mats[mk], pv, n=12,
                bevel=0.002)
    box(name + '_trigger', (0.012, 0.03, 0.022), (-0.052, 0, 0.218), mats['plastic'], pv, rot=(0, 0.3, 0), bevel=0.005)
    return bp, pv, rings


def build(M, mats, tex_dir):
    cab = Cab()
    P = M.cab
    plas, dark, rub, steel = mats['plastic'], mats['plastic_dark'], mats['rubber'], mats['steel']
    # floor + mat
    box('floor_mat', (1.55, 0.98, 0.02), (-0.33, -0.84, FLOOR + 0.01), rub, P, bevel=0.004)
    for i in range(14):
        box(f'mat_rib{i}', (0.012, 0.9, 0.006), (-1.0 + i * 0.1, -0.84, FLOOR + 0.022), rub, P, bevel=0)
    # seat: suspension base, cushion, backrest, headrest
    box('seat_base', (0.42, 0.42, 0.28), (0.12, -0.84, FLOOR + 0.16), dark, P, bevel=0.02)
    box('seat_cush', (0.52, 0.5, 0.12), (0.08, -0.84, 0.75), mats['fabric'], P, bevel=0.045, seg=4)
    box('seat_back', (0.13, 0.5, 0.62), (0.36, -0.84, 1.12), mats['fabric'], P, rot=(0, -0.2, 0), bevel=0.05, seg=4)
    box('seat_head', (0.1, 0.32, 0.2), (0.45, -0.84, 1.55), mats['fabric'], P, rot=(0, -0.2, 0), bevel=0.04, seg=4)
    box('seatbelt', (0.02, 0.06, 0.3), (0.02, -1.06, 0.88), mats['belt'], P, rot=(0.3, 0, 0), bevel=0.004)
    # consoles (left / right) with armrests
    for nm, yc in (('L', -1.2), ('R', -0.48)):
        prism(f'console{nm}', [(-0.58, FLOOR), (0.32, FLOOR), (0.32, 0.86), (-0.5, 0.84), (-0.6, 0.74)],
              yc - 0.11, yc + 0.11, 'Y', plas, P, bevel=0.02, seg=3)
        box(f'armrest{nm}', (0.3, 0.12, 0.06), (0.2, yc, 0.93), mats['fabric'], P, bevel=0.025, seg=3)
        box(f'armpost{nm}', (0.06, 0.05, 0.08), (0.2, yc, 0.875), dark, P, bevel=0.01)
    # joysticks (highlightable grips)
    cab.lj_base, cab.lj, cab.lj_rings = joystick('ljoy', LJOY, mats['hl_ljoy'], mats, P)
    cab.rj_base, cab.rj, cab.rj_rings = joystick('rjoy', RJOY, mats['hl_rjoy'], mats, P)
    # safety lock lever on outer side of left console
    cab.lock = empty('lock_pivot', LOCK_PIVOT, P)
    cyl('lock_hub', 0.04, 0.04, (0, 0.0, 0), (math.pi / 2, 0, 0), dark, cab.lock, n=20)
    hl = mats['hl_lock']
    box('lock_arm', (0.035, 0.025, 0.3), (0.0, -0.02, 0.15), hl, cab.lock, bevel=0.008)
    box('lock_grip', (0.04, 0.08, 0.1), (-0.005, 0.0, 0.32), hl, cab.lock, rot=(0.3, 0, 0), bevel=0.018, seg=3)
    # throttle dial with scale ticks
    cyl('throttle_ring', 0.05, 0.006, (THROTTLE[0], THROTTLE[1], THROTTLE[2] - 0.004), mat=dark, parent=P, n=32)
    for k in range(9):
        a = math.radians(225 - k * 33.75)
        box(f'thr_tick{k}', (0.012, 0.003, 0.002),
            (THROTTLE[0] + 0.058 * math.cos(a), THROTTLE[1] + 0.058 * math.sin(a), THROTTLE[2] + 0.002),
            mats['white_print'], P, rot=(0, 0, a), bevel=0)
    cab.throttle = empty('throttle_knob', THROTTLE, P)
    cyl('thr_knob', 0.036, 0.028, (0, 0, 0), mat=mats['hl_throttle'], parent=cab.throttle, n=28, bevel=0.004)
    box('thr_ridge', (0.062, 0.012, 0.012), (0, 0, 0.032), mats['hl_throttle'], cab.throttle, bevel=0.004)
    box('thr_mark', (0.012, 0.004, 0.002), (0.024, 0, 0.0395), mats['white_print'], cab.throttle, bevel=0)
    # start button
    cyl('start_bezel', 0.032, 0.008, (START[0], START[1], START[2] - 0.004), mat=steel, parent=P, n=28)
    cab.start = empty('start_btn', START, P)
    cyl('start_cap', 0.024, 0.014, (0, 0, 0), mat=mats['hl_start'], parent=cab.start, n=24, bevel=0.003)
    # extra switch panel
    for k in range(4):
        box(f'switch{k}', (0.022, 0.03, 0.012), (0.03, -0.42 - k * 0.035, 0.862), dark, P, bevel=0.003)
    # travel levers + pedals (rotate together about pivot, axis Y)
    pedestal = box('travel_pedestal', (0.22, 0.32, 0.12), (TRAVEL_PIVOT[0], sum(TRAVEL_Y) / 2, FLOOR + 0.06), dark, P,
                   bevel=0.015)
    cab.travel = []
    for k, y in enumerate(TRAVEL_Y):
        pv = empty(f'travel_pivot{k}', (TRAVEL_PIVOT[0], y, TRAVEL_PIVOT[1]), P)
        m = mats['hl_travel']
        cyl(f'travel_hub{k}', 0.025, 0.05, (0, -0.025, 0), (-math.pi / 2, 0, 0), dark, pv, n=14)
        tube_between(f'travel_rod{k}', (0, 0, 0), (0.2, 0, 0.56), 0.013, m, pv)
        box(f'travel_handle{k}', (0.05, 0.1, 0.035), (0.205, 0, 0.575), m, pv, bevel=0.012, seg=3)
        # pedal: plate forward of pivot, ribbed
        ped = box(f'travel_pedal{k}', (0.3, 0.125, 0.025), (-0.17, 0, 0.07), m, pv, rot=(0, 0.6, 0), bevel=0.006)
        for r in range(6):
            box(f'pedal_rib{k}{r}', (0.01, 0.1, 0.008), (-0.06 - r * 0.045, 0, 0.0 + 0.087 + r * 0.03), m if V5 else rub, pv,
                rot=(0, 0.6, 0), bevel=0)
        cab.travel.append(pv)
    # foot rests
    for k, y in enumerate(FOOTREST_Y):
        box(f'footrest{k}', (0.28, 0.17, 0.025), (-0.92, y, FLOOR + 0.09), mats['hl_footrest'], P, rot=(0, 0.45, 0),
            bevel=0.008)
        for r in range(5):
            box(f'fr_rib{k}{r}', (0.01, 0.15, 0.006), (-0.82 - r * 0.05, y, FLOOR + 0.06 + 0.104 + r * 0.023 - 0.06),
                mats['hl_footrest'] if V5 else rub, P, rot=(0, 0.45, 0), bevel=0)
    # front kick panel / lower dash
    box('kick_panel', (0.05, 0.9, 0.12), (-1.1, -0.84, FLOOR + 0.06), plas, P, bevel=0.01)
    # monitor on front-right pillar
    imgs = make_display_images(tex_dir)
    cab.display_imgs = {k: D.images.load(v) for k, v in imgs.items()}
    dmat = mats['display']
    dmat.node_tree.nodes['IMG'].image = cab.display_imgs['off']
    cab.display_mat = dmat
    mon = empty('monitor', DISPLAY, P, rot=(0, -0.15, 0.55))
    box('mon_housing', (0.05, 0.25, 0.2), (-0.012, 0, 0), dark, mon, bevel=0.012)
    cab.screen = uv_quad('mon_screen', 0.2, 0.15, dmat, mon, (0.014, 0, 0.005), (math.pi / 2, 0, math.pi / 2))
    for k in range(4):
        cyl(f'mon_btn{k}', 0.006, 0.006, (0.014, -0.075 + k * 0.05, -0.085), (0, math.pi / 2, 0), dark, mon, n=10)
    tube_between('mon_arm', (DISPLAY[0] - 0.02, DISPLAY[1], DISPLAY[2] - 0.1), (-1.1, -0.36, 1.0), 0.015, dark, P)
    # right side panel / AC vents / radio
    box('right_panel', (0.7, 0.04, 0.45), (-0.05, -0.355, 1.0), plas, P, bevel=0.01)
    for k in range(3):
        box(f'vent{k}', (0.08, 0.02, 0.04), (-0.25 + k * 0.18, -0.38, 1.12), dark, P, bevel=0.005)
    box('radio', (0.2, 0.06, 0.06), (0.1, -0.38, 1.02), dark, P, bevel=0.006)
    box('rear_trim', (0.04, 0.95, 0.9), (0.5, -0.84, 0.8), plas, P, bevel=0.01)
    box('roof_liner', (1.6, 0.98, 0.03), (-0.3, -0.84, 1.99), plas, P, bevel=0.01)
    cab.state = {}
    return cab
