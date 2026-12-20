"""Bilingual (Marathi + English) highway sign textures for the Samruddhi reel.

Only verified facts appear: the road name, destination names and the 120 km/h car limit.
No exit numbers or distances. Writes PNGs to assets/textures/signs/ and a sizes.json
(width/height in metres) used by the Blender sign builder.
"""
from PIL import Image, ImageDraw, ImageFont
import json, os, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets/textures/signs")
os.makedirs(OUT, exist_ok=True)
FONT_MR = os.path.join(ROOT, "assets/fonts/Mukta-ExtraBold.ttf")
FONT_MR_SB = os.path.join(ROOT, "assets/fonts/Mukta-Bold.ttf")
FONT_EN = os.path.join(ROOT, "assets/fonts/Poppins-Bold.ttf")
PPM = 200                      # pixels per metre of sign face
GREEN = (0, 110, 56)
BLUE = (16, 70, 160)
YELLOW = (250, 200, 0)
WHITE = (255, 255, 255)
BLACK = (15, 15, 15)
RED = (205, 20, 20)
sizes = {}


def font(path, px):
    return ImageFont.truetype(path, int(px), layout_engine=ImageFont.Layout.RAQM)


def text_c(d, cx, y, s, f, fill, lang=None):
    kw = {"language": lang} if lang else {}
    bb = d.textbbox((0, 0), s, font=f, **kw)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y - bb[1]), s, font=f, fill=fill, **kw)
    return bb[3] - bb[1]


def stack(d, x0, x1, y0, y1, lines, gap=0.18):
    """Fit lines [(text, font_path, rel_size, fill, lang)] into box, scaled to fit, centred."""
    def measure(scale):
        out = []
        for t, fp, rs, col, lang in lines:
            f = font(fp, rs * scale)
            kw = {"language": lang} if lang else {}
            bb = d.textbbox((0, 0), t, font=f, **kw)
            out.append((t, f, col, kw, bb))
        return out
    scale = PPM
    for _ in range(40):
        m = measure(scale)
        wmax = max(bb[2] - bb[0] for *_, bb in m)
        htot = sum(bb[3] - bb[1] for *_, bb in m) + gap * scale * (len(m) - 1)
        if wmax <= (x1 - x0) and htot <= (y1 - y0):
            break
        scale *= 0.95
    y = y0 + ((y1 - y0) - htot) / 2
    cx = (x0 + x1) / 2
    for t, f, col, kw, bb in m:
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y - bb[1]), t, font=f, fill=col, **kw)
        y += (bb[3] - bb[1]) + gap * scale


def board(w_m, h_m, bg, border=WHITE, radius=0.18, bw=0.07):
    W, H = int(w_m * PPM), int(h_m * PPM)
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    m = int(0.05 * PPM)
    d.rounded_rectangle([m, m, W - m, H - m], radius=int(radius * PPM), outline=border, width=int(bw * PPM))
    return im, d, W, H


def arrow_up(d, cx, y0, h, col, w=None):
    w = w or h * 0.55
    sh = h * 0.42
    d.polygon([(cx, y0), (cx + w / 2, y0 + sh), (cx - w / 2, y0 + sh)], fill=col)
    d.rectangle([cx - w * 0.16, y0 + sh - 2, cx + w * 0.16, y0 + h], fill=col)


def arrow_diag(d, cx, cy, s, col):
    """up-right exit arrow"""
    pts = [(-0.12, 0.45), (0.12, 0.45), (0.12, -0.05), (0.32, 0.15), (0.45, 0.02),
           (0.0, -0.45), (-0.45, 0.02), (-0.32, 0.15), (-0.12, -0.05)]
    a = math.radians(45)
    P = [(cx + s * (x * math.cos(a) - y * math.sin(a)), cy + s * (x * math.sin(a) + y * math.cos(a))) for x, y in pts]
    d.polygon(P, fill=col)


def save(name, im, w_m, h_m):
    im.save(os.path.join(OUT, name + ".png"))
    sizes[name] = [w_m, h_m]


# 1. Gantry: road name panel
w, h = 7.0, 2.2
im, d, W, H = board(w, h, GREEN)
stack(d, 0.35 * PPM, W - 0.35 * PPM, 0.3 * PPM, H - 0.3 * PPM,
      [("समृद्धी महामार्ग", FONT_MR, 0.9, WHITE, "mr"), ("SAMRUDDHI MAHAMARG", FONT_EN, 0.45, WHITE, None)])
save("gantry_name", im, w, h)

# 2. Gantry: destination panels, straight ahead (lane arrow)
w, h = 6.0, 2.2
for key, mr, en in (("gantry_mumbai", "मुंबई", "MUMBAI"), ("gantry_nagpur", "नागपूर", "NAGPUR")):
    im, d, W, H = board(w, h, GREEN)
    stack(d, 0.35 * PPM, W * 0.68, 0.3 * PPM, H - 0.3 * PPM,
          [(mr, FONT_MR, 0.9, WHITE, "mr"), (en, FONT_EN, 0.5, WHITE, None)])
    arrow_up(d, W * 0.83, 0.35 * PPM, 1.5 * PPM, WHITE)
    save(key, im, w, h)

# 3. Exit / ramp
w, h = 4.6, 2.4
im, d, W, H = board(w, h, GREEN)
stack(d, 0.3 * PPM, W * 0.70, 0.3 * PPM, H - 0.3 * PPM,
      [("बाहेर पडण्याचा", FONT_MR, 0.6, WHITE, "mr"), ("मार्ग", FONT_MR, 0.6, WHITE, "mr"), ("EXIT", FONT_EN, 0.45, WHITE, None)], gap=0.1)
arrow_diag(d, W * 0.85, H * 0.5, 1.2 * PPM, WHITE)
save("exit", im, w, h)


def caution(name, mr_lines, en, w=3.2, h=2.0):
    im, d, W, H = board(w, h, YELLOW, border=BLACK, bw=0.06)
    lines = [(t, FONT_MR, 0.6, BLACK, "mr") for t in mr_lines] + [(en, FONT_EN, 0.27, BLACK, None)]
    stack(d, 0.25 * PPM, W - 0.25 * PPM, 0.25 * PPM, H - 0.25 * PPM, lines, gap=0.12)
    save(name, im, w, h)


caution("sharp_curve", ["पुढे तीव्र वळण"], "SHARP CURVE AHEAD", h=1.6)
caution("safe_distance", ["सुरक्षित अंतर ठेवा"], "KEEP SAFE DISTANCE", w=3.8, h=1.6)
caution("bridge_ahead", ["पुढे पूल आहे"], "BRIDGE AHEAD", h=1.6)

# 4. Speed limit: IRC style red ring, plus a supplementary plate
w = h = 1.2
S = int(w * PPM)
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.ellipse([2, 2, S - 2, S - 2], fill=WHITE)
d.ellipse([2, 2, S - 2, S - 2], outline=RED, width=int(0.13 * PPM))
text_c(d, S / 2, S * 0.27, "120", font(FONT_EN, 0.48 * PPM), BLACK)
save("speed_120", im, w, h)
w, h = 1.6, 1.0
im, d, W, H = board(w, h, WHITE, border=BLACK, radius=0.08, bw=0.04)
text_c(d, W / 2, 0.08 * PPM, "वेग मर्यादा", font(FONT_MR_SB, 0.34 * PPM), BLACK, "mr")
text_c(d, W / 2, 0.58 * PPM, "SPEED LIMIT · CAR", font(FONT_EN, 0.16 * PPM), BLACK)
save("speed_plate", im, w, h)

# 5. Warning triangle (curve), IRC style
w = h = 1.2
S = int(w * PPM)
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
tri = [(S / 2, 6), (S - 6, S - 14), (6, S - 14)]
d.polygon(tri, fill=RED)
inner = [(S / 2, 0.2 * S), (S - 0.17 * S, S - 0.2 * S), (0.17 * S, S - 0.2 * S)]
d.polygon(inner, fill=WHITE)
d.arc([S * 0.36, S * 0.46, S * 0.70, S * 0.86], 180, 300, fill=BLACK, width=int(0.06 * PPM))
d.line([S * 0.36, S * 0.66, S * 0.36, S * 0.76], fill=BLACK, width=int(0.06 * PPM))
d.polygon([(S * 0.64, S * 0.40), (S * 0.72, S * 0.52), (S * 0.58, S * 0.52)], fill=BLACK)
save("warn_curve", im, w, h)

# 6. Emergency help: blue info board with an SOS phone pictogram (no phone number)
w, h = 2.8, 1.9
im, d, W, H = board(w, h, BLUE)
cx, cy, r = 0.6 * PPM, 0.95 * PPM, 0.42 * PPM
d.rounded_rectangle([cx - r * 0.75, cy - r, cx + r * 0.75, cy + r], radius=int(0.1 * PPM), fill=WHITE)
text_c(d, cx, cy - 0.15 * PPM, "SOS", font(FONT_EN, 0.22 * PPM), BLUE)
stack(d, 1.15 * PPM, W - 0.25 * PPM, 0.3 * PPM, H - 0.3 * PPM,
      [("आपत्कालीन", FONT_MR, 0.45, WHITE, "mr"), ("मदत", FONT_MR, 0.45, WHITE, "mr"), ("EMERGENCY HELP", FONT_EN, 0.17, WHITE, None)], gap=0.08)
save("emergency", im, w, h)


# 7. Wayside amenities (fictional, no real brands)
w, h = 3.6, 2.2
im, d, W, H = board(w, h, BLUE)
stack(d, 0.3 * PPM, W - 0.3 * PPM, 0.25 * PPM, H - 0.25 * PPM,
      [("पुढे इंधन व भोजन", FONT_MR, 0.55, WHITE, "mr"), ("FUEL & FOOD AHEAD", FONT_EN, 0.3, WHITE, None)], gap=0.15)
save("amenity_ahead", im, w, h)

w, h = 6.0, 1.4
im, d, W, H = board(w, h, (0, 120, 70), border=WHITE, radius=0.1, bw=0.05)
stack(d, 0.3 * PPM, W - 0.3 * PPM, 0.15 * PPM, H - 0.15 * PPM,
      [("पेट्रोल पंप", FONT_MR, 0.6, WHITE, "mr"), ("FUEL STATION", FONT_EN, 0.3, (255, 220, 60), None)], gap=0.08)
save("fuel_fascia", im, w, h)

w, h = 7.0, 1.6
im, d, W, H = board(w, h, (150, 20, 25), border=(255, 210, 90), radius=0.1, bw=0.06)
stack(d, 0.3 * PPM, W - 0.3 * PPM, 0.15 * PPM, H - 0.15 * PPM,
      [("हॉटेल सह्याद्री", FONT_MR, 0.7, WHITE, "mr"), ("HOTEL SAHYADRI · PURE VEG", FONT_EN, 0.28, (255, 210, 90), None)], gap=0.06)
save("hotel_sign", im, w, h)

w, h = 1.2, 3.6
im = Image.new("RGB", (int(w * PPM), int(h * PPM)), (0, 120, 70))
d = ImageDraw.Draw(im)
W, H = im.size
d.rectangle([10, 10, W - 10, H - 10], outline=WHITE, width=8)
stack(d, 0.12 * PPM, W - 0.12 * PPM, 0.2 * PPM, 1.3 * PPM, [("इंधन", FONT_MR, 0.4, WHITE, "mr"), ("FUEL", FONT_EN, 0.25, (255, 220, 60), None)], gap=0.05)
for k, (lab, col) in enumerate((("पेट्रोल", WHITE), ("डिझेल", WHITE), ("CNG", (255, 220, 60)))):
    y0 = (1.5 + k * 0.7) * PPM
    d.rectangle([0.1 * PPM, y0, W - 0.1 * PPM, y0 + 0.55 * PPM], fill=(0, 80, 45))
    stack(d, 0.15 * PPM, W - 0.15 * PPM, y0 + 0.05 * PPM, y0 + 0.5 * PPM, [(lab, FONT_MR_SB if k < 2 else FONT_EN, 0.3, col, "mr" if k < 2 else None)])
save("fuel_totem", im, w, h)


# dhabas (fictional names; painted roadside boards)
w, h = 6.4, 1.7
im, d, W, H = board(w, h, (200, 30, 20), border=(255, 214, 0), radius=0.08, bw=0.08)
stack(d, 0.3 * PPM, W - 0.3 * PPM, 0.14 * PPM, H - 0.14 * PPM,
      [("गावरान ढाबा", FONT_MR, 0.8, (255, 230, 60), "mr"), ("GAVRAN DHABA · VEG & NON-VEG", FONT_EN, 0.26, WHITE, None)], gap=0.04)
save("dhaba_a", im, w, h)

w, h = 6.4, 1.7
im, d, W, H = board(w, h, (255, 196, 0), border=(150, 20, 20), radius=0.08, bw=0.08)
stack(d, 0.3 * PPM, W - 0.3 * PPM, 0.14 * PPM, H - 0.14 * PPM,
      [("हायवे ढाबा", FONT_MR, 0.8, (150, 20, 20), "mr"), ("HIGHWAY DHABA · 24 HRS", FONT_EN, 0.28, (20, 20, 20), None)], gap=0.04)
save("dhaba_b", im, w, h)

w, h = 6.4, 1.7
im, d, W, H = board(w, h, (20, 110, 60), border=(255, 214, 0), radius=0.08, bw=0.08)
stack(d, 0.3 * PPM, W - 0.3 * PPM, 0.14 * PPM, H - 0.14 * PPM,
      [("सावजी ढाबा", FONT_MR, 0.8, WHITE, "mr"), ("SAOJI DHABA · FAMILY", FONT_EN, 0.28, (255, 214, 0), None)], gap=0.04)
save("dhaba_c", im, w, h)


# 9. road-safety / advisory boards (bilingual, no distances or numbers)
for key, mr, en, bg, fg in (
        ("seatbelt", "सीट बेल्ट लावा", "WEAR SEAT BELT", BLUE, WHITE),
        ("lane_disc", "लेन शिस्त पाळा", "FOLLOW LANE DISCIPLINE", BLUE, WHITE),
        ("no_drink", "मद्यपान करून वाहन चालवू नका", "DON'T DRINK AND DRIVE", WHITE, RED),
        ("take_break", "थकल्यास विश्रांती घ्या", "TIRED? TAKE A BREAK", BLUE, WHITE),
        ("happy_journey", "शुभ प्रवास", "HAPPY JOURNEY", GREEN, WHITE),
        ("no_overtake", "डावीकडून ओव्हरटेक करू नका", "DO NOT OVERTAKE FROM LEFT", WHITE, RED)):
    w, h = 3.6, 2.0
    im, d, W, H = board(w, h, bg, border=fg if bg == WHITE else WHITE, bw=0.09 if bg == WHITE else 0.07)
    stack(d, 0.3 * PPM, W - 0.3 * PPM, 0.25 * PPM, H - 0.25 * PPM,
          [(mr, FONT_MR, 0.5, fg if bg == WHITE else WHITE, "mr"), (en, FONT_EN, 0.26, BLACK if bg == WHITE else WHITE, None)], gap=0.12)
    save(key, im, w, h)

w, h = 0.9, 1.2                      # curve chevron (yellow on black)
im = Image.new("RGB", (int(w * PPM), int(h * PPM)), (15, 15, 15))
d = ImageDraw.Draw(im)
W, H = im.size
for k in range(2):
    x0 = W * (0.18 + 0.32 * k)
    d.polygon([(x0, H * 0.15), (x0 + W * 0.22, H * 0.15), (x0 + W * 0.52, H * 0.5), (x0 + W * 0.22, H * 0.85),
               (x0, H * 0.85), (x0 + W * 0.3, H * 0.5)], fill=YELLOW)
save("chevron", im, w, h)
save("chevron_l", im.transpose(Image.FLIP_LEFT_RIGHT), w, h)


# 8. Toll plaza (generic: no agency name or logo, no rates, no distances)
w, h = 24.0, 2.0
im, d, W, H = board(w, h, (20, 60, 140), border=(255, 205, 40), radius=0.1, bw=0.08)
stack(d, 0.6 * PPM, W - 0.6 * PPM, 0.2 * PPM, H - 0.2 * PPM,
      [("टोल नाका  ·  TOLL PLAZA", FONT_MR, 1.4, WHITE, "mr")], gap=0.05)
save("toll_fascia", im, w, h)

w, h = 3.6, 2.2
im, d, W, H = board(w, h, BLUE)
stack(d, 0.3 * PPM, W - 0.3 * PPM, 0.25 * PPM, H - 0.25 * PPM,
      [("पुढे टोल नाका", FONT_MR, 0.55, WHITE, "mr"), ("TOLL PLAZA AHEAD", FONT_EN, 0.3, WHITE, None)], gap=0.15)
save("toll_ahead", im, w, h)

w, h = 1.0, 1.0                      # lane-open signal: green down arrow on black
im = Image.new("RGB", (int(w * PPM), int(h * PPM)), (12, 12, 12))
d = ImageDraw.Draw(im)
S = im.size[0]
d.polygon([(S * 0.38, S * 0.15), (S * 0.62, S * 0.15), (S * 0.62, S * 0.52), (S * 0.8, S * 0.52), (S * 0.5, S * 0.86),
           (S * 0.2, S * 0.52), (S * 0.38, S * 0.52)], fill=(40, 230, 90))
save("toll_lane", im, w, h)

json.dump(sizes, open(os.path.join(OUT, "sizes.json"), "w"), indent=1)
print("signs:", ", ".join(sizes))
