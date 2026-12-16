"""The replacement fuel bottle: a clear glass bottle with a 'देसी दारू' label.

The bottle is built as a set of 2-D 'shader' maps in its own upright sprite space
(glass coverage, refraction strength, tint, highlights, label/cap colour + alpha),
then warped per frame to the old bottle's pose and lit against the clean plate:
see-through glass that refracts the background, a liquid level that stays level
with gravity (it runs into the neck while pouring), and a pour stream into the stove.
"""
import os, json, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTS = os.environ.get('FONTS', '/tmp/claude-0/s/938365207597/scratchpad/fonts')
SW, SH = 260, 480          # sprite canvas
CX, TIP_Y, BOT_Y = 130, 6, 468
BODY_HW = 100


def half_width(y):
    """Bottle profile: spout, cap, neck, shoulder, body."""
    y = np.asarray(y, np.float32)
    hw = np.zeros_like(y)
    hw = np.where((y >= TIP_Y) & (y < 32), 5 + (y - TIP_Y) * 0.12, hw)            # pour spout
    hw = np.where((y >= 32) & (y < 64), 21, hw)                                     # screw cap
    hw = np.where((y >= 64) & (y < 150), 19 + (y - 64) * 0.06, hw)                  # neck
    t = np.clip((y - 150) / 70, 0, 1)
    hw = np.where((y >= 150) & (y < 220), 24 + (BODY_HW - 24) * (0.5 - 0.5 * np.cos(np.pi * t)), hw)  # shoulder
    hw = np.where((y >= 220) & (y <= BOT_Y), BODY_HW, hw)
    rb = np.clip((y - (BOT_Y - 14)) / 14, 0, 1)                                      # rounded base
    hw = np.where(y > BOT_Y - 14, hw - 14 * (1 - np.sqrt(1 - rb ** 2)), hw)
    return hw


def make_label(w=240, h=170):
    img = Image.new('RGBA', (w, h), (243, 232, 205, 255))
    d = ImageDraw.Draw(img)
    red = (176, 28, 32, 255); gold = (214, 160, 40, 255); maroon = (110, 16, 22, 255)
    d.rectangle([0, 0, w, 22], fill=red); d.rectangle([0, h - 22, w, h], fill=red)
    d.rectangle([0, 25, w, 28], fill=gold); d.rectangle([0, h - 28, w, h - 25], fill=gold)
    f = ImageFont.truetype(f'{FONTS}/YatraOne-Regular.ttf', 58)
    lines = ['देसी', 'दारू']
    y = 36
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=f)
        d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), ln, font=f, fill=maroon)
        y += 54
    for x in (22, w - 22):       # little ornaments
        d.regular_polygon((x, h / 2 - 4, 9), 4, rotation=45, fill=gold)
    return np.asarray(img).astype(np.float32) / 255.0


def build_sprite():
    y, x = np.mgrid[0:SH, 0:SW].astype(np.float32)
    hw = half_width(y[:, :1])
    xn = (x - CX) / np.maximum(hw, 1e-3)
    inside = (np.abs(xn) <= 1) & (y >= TIP_Y) & (y <= BOT_Y)
    cov = np.clip((hw - np.abs(x - CX)) + 0.5, 0, 1) * ((y >= TIP_Y) & (y <= BOT_Y))
    is_cap = (y >= 32) & (y < 64)
    is_spout = (y >= TIP_Y) & (y < 32)
    glass = inside & ~is_cap & ~is_spout
    xc = np.clip(xn, -1, 1)
    nz = np.sqrt(1 - xc ** 2)                      # cylinder normal z
    # glass shading terms
    edge = (1 - nz) ** 1.6                          # Fresnel-ish rim
    hl = 0.75 * np.exp(-((xc + 0.52) / 0.07) ** 2) + 0.45 * np.exp(-((xc - 0.72) / 0.045) ** 2)
    hl *= np.where(y < 150, 0.8, 1.0)
    base = np.clip((y - (BOT_Y - 18)) / 18, 0, 1)   # thick glass bottom
    sprite = dict(cov=cov.astype(np.float32), glass=glass.astype(np.float32), xn=xc.astype(np.float32),
                  edge=edge.astype(np.float32), hl=(hl * glass).astype(np.float32), base=base.astype(np.float32))
    # opaque layers: cap/spout (red-gold metal) and the label
    col = np.zeros((SH, SW, 3), np.float32); alpha = np.zeros((SH, SW), np.float32)
    metal = np.array([0.15, 0.22, 0.78], np.float32)          # BGR: deep red-orange
    ridges = 0.85 + 0.15 * np.sin((x - CX) * 0.9) ** 2
    shade = (0.45 + 0.55 * nz) * ridges
    capm = (is_cap | is_spout) & inside
    col[capm] = (metal * shade[..., None])[capm] + (0.6 * np.exp(-((xc + 0.45) / 0.12) ** 2))[..., None][capm]
    alpha[capm] = 1
    lab = make_label()
    lh, lw = lab.shape[:2]
    ly0, ly1 = 262, 262 + lh
    span = 0.86
    rows = (y >= ly0) & (y < ly1) & (np.abs(xc) <= span) & glass
    uu = np.arcsin(np.clip(xc, -span, span)) / np.arcsin(span)          # wrap around the cylinder
    lx = ((uu + 1) / 2 * (lw - 1)).astype(np.float32)
    lyy = np.clip(y - ly0, 0, lh - 1).astype(np.float32)
    samp = cv2.remap(lab, lx, lyy, cv2.INTER_LINEAR)
    lshade = (0.62 + 0.38 * nz)[..., None]
    lab_bgr = samp[..., [2, 1, 0]] * lshade + (0.35 * np.exp(-((xc + 0.52) / 0.09) ** 2))[..., None]
    col[rows] = lab_bgr[rows]
    alpha[rows] = samp[..., 3][rows] * np.clip((span - np.abs(xc[rows])) * 40, 0, 1)
    sprite['col'] = col; sprite['alpha'] = alpha
    return sprite


SPRITE = None


def affine(pose):
    """Sprite -> screen affine for a pose (tip xy, up angle deg, body width px)."""
    s = pose['W'] / (2 * BODY_HW)
    a = np.radians(pose['up'])
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) * s
    t = np.array(pose['tip']) - R @ np.array([CX, TIP_Y])
    return np.hstack([R, t[:, None]]).astype(np.float32), s


def render(plate, pose, n=None, fill=0.62, stream=None):
    """Composite the glass bottle over plate (BGR uint8). Returns new image."""
    global SPRITE
    if SPRITE is None:
        SPRITE = build_sprite()
    sp = SPRITE
    H, W = plate.shape[:2]
    M, s = affine(pose)
    wp = lambda a, interp=cv2.INTER_LINEAR: cv2.warpAffine(a, M, (W, H), flags=interp, borderValue=0)
    cov = wp(sp['cov']); glass = wp(sp['glass']); xn = wp(sp['xn']); edge = wp(sp['edge'])
    hl = wp(sp['hl']); base = wp(sp['base']); col = wp(sp['col']); alpha = wp(sp['alpha'])
    if cov.max() <= 0:
        return plate
    gl = (glass > 0.5)
    # liquid: everything in the glass below a level (horizontal in screen space) holding `fill` of the volume
    ys = np.where(gl)[0]
    liquid = np.zeros((H, W), np.float32)
    if len(ys):
        lvl = np.percentile(ys, 100 * (1 - fill))
        yy = np.arange(H, dtype=np.float32)[:, None]
        liquid = (np.clip((yy - lvl) / 1.5, 0, 1) * glass).astype(np.float32)
        meniscus = (np.exp(-((yy - lvl) / 1.6) ** 2) * glass).astype(np.float32)
    else:
        meniscus = liquid
    # refraction: the filled cylinder acts as a strong lens (mirrors the background sideways)
    a = np.radians(pose['up']); side = np.array([np.cos(a), np.sin(a)], np.float32)
    k = (0.18 + 0.55 * liquid) * xn * (BODY_HW * s)
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    k = k.astype(np.float32)
    bg = cv2.remap(plate, (gx - k * side[0]).astype(np.float32), (gy - k * side[1]).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    bg = cv2.GaussianBlur(bg, (3, 3), 0)
    glass_tint = np.array([0.95, 0.98, 0.93], np.float32)                   # BGR, faint green glass
    liq_tint = np.array([0.55, 0.80, 0.97], np.float32)                     # BGR, pale amber spirit
    tint = glass_tint * (1 - liquid[..., None]) + glass_tint * liq_tint * liquid[..., None]
    out_g = bg * tint * (1 - 0.45 * edge[..., None]) + 255 * (0.55 * edge[..., None] * np.array([0.9, 0.92, 0.95]))
    out_g = out_g * (1 - 0.35 * base[..., None])
    out_g += 255 * (hl[..., None] + 0.5 * meniscus[..., None])
    out = plate.astype(np.float32)
    g = (glass * cov)[..., None]
    out = out * (1 - g) + out_g * g
    al = alpha[..., None]
    out = out * (1 - al) + col * 255 * al
    if stream is not None:
        out = draw_stream(out, *stream)
    return np.clip(out, 0, 255).astype(np.uint8)


def silhouette(pose, shape):
    """Screen-space coverage (0..1 float32) of the bottle for a pose."""
    global SPRITE
    if SPRITE is None:
        SPRITE = build_sprite()
    M, _ = affine(pose)
    return cv2.warpAffine(SPRITE['cov'], M, (shape[1], shape[0]), flags=cv2.INTER_LINEAR, borderValue=0)


def spout_tip(pose):
    return np.array(pose['tip'], np.float32)


def draw_stream(img, p0, direction, p1, width=3.0, t=0, span=(0.0, 1.0)):
    """Thin pour stream from p0 (spout), leaving along `direction`, falling into p1.
    span limits it to part of the curve (stream starting / tail falling)."""
    H, W = img.shape[:2]
    p0 = np.asarray(p0, np.float32); p1 = np.asarray(p1, np.float32); d = np.asarray(direction, np.float32)
    c = p0 + d * 0.35 * np.linalg.norm(p1 - p0)
    ts = np.linspace(span[0], span[1], 120)[:, None]
    pts = (1 - ts) ** 2 * p0 + 2 * (1 - ts) * ts * c + ts ** 2 * p1
    m = np.zeros((H, W), np.uint8)
    cv2.polylines(m, [np.round(pts * 4).astype(np.int32)], False, 255, int(width * 4), cv2.LINE_AA, shift=2)
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (3, 3), 0)[..., None]
    core = np.zeros((H, W), np.uint8)
    cv2.polylines(core, [np.round((pts + [0.8, 0]) * 4).astype(np.int32)], False, 255, max(1, int(width * 1.2)), cv2.LINE_AA, shift=2)
    cr = core.astype(np.float32)[..., None] / 255
    # flicker along the stream so it reads as moving liquid
    wob = 0.85 + 0.15 * np.sin(np.arange(H)[:, None, None] * 0.35 + t * 1.7)
    out = img * (1 - 0.55 * a) + (img * 0.6 + 255 * 0.45 * np.array([0.8, 0.9, 1.0])) * 0.55 * a * wob
    out = out * (1 - 0.7 * cr) + 255 * 0.7 * cr
    return out
