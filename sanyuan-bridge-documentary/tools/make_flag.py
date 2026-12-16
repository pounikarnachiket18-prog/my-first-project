"""Draw the flag of the People's Republic of China from its official construction sheet.

3:2 field, red; the hoist-upper quarter is a 15 x 10 grid. Large star: centre (5, 5), radius 3,
one point straight up. Four small stars (radius 1) at (10, 2), (12, 4), (12, 7), (10, 9),
each with one point aimed at the large star's centre.
"""
import math, os, sys
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1800, 1200
u = W / 30.0                        # one grid unit (field is 30 x 20 units)
RED, YEL = (238, 28, 37), (255, 255, 0)
img = Image.new("RGB", (W * 2, H * 2), RED)   # 2x supersampled
d = ImageDraw.Draw(img)


def star(cx, cy, r, ang):
    """ang: direction (radians, image coords) of the first point."""
    pts = []
    for k in range(10):
        a = ang + k * math.pi / 5
        rr = r if k % 2 == 0 else r * math.sin(math.radians(18)) / math.sin(math.radians(54))
        pts.append(((cx + rr * math.cos(a)) * 2, (cy + rr * math.sin(a)) * 2))
    d.polygon(pts, fill=YEL)


star(5 * u, 5 * u, 3 * u, -math.pi / 2)
for gx, gy in ((10, 2), (12, 4), (12, 7), (10, 9)):
    star(gx * u, gy * u, 1 * u, math.atan2(5 - gy, 5 - gx))
out = os.path.join(ROOT, "blender", "assets", "flag_prc.png")
img.resize((W, H), Image.LANCZOS).save(out)
print(out)
