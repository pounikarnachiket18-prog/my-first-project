"""Wing paint with the name turned round, for shots that watch the plane fly away overhead. Writes assets/gen/yel_wing_{L,R}_flip.png"""
import os
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); A = H + "/../../konkan_aviation/assets/gen/"; O = H + "/../assets/gen/"
for n in "LR":
    a = Image.open(A + f"yel_wing_{n}.png").convert("RGB"); W, h = a.size; k = W / 1000
    for y0, y1 in ((95, 185), (315, 405)):
        b = tuple(int(v * k) for v in (140, y0, 745, y1)); c = a.crop(b).rotate(180); m = Image.new("L", c.size, 0); e = int(8 * k); m.paste(255, (e, e, c.size[0] - e, c.size[1] - e)); a.paste(c, b[:2], m.filter(ImageFilter.GaussianBlur(e / 3)))
    a.save(O + f"yel_wing_{n}_flip.png")
