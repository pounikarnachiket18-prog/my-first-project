"""Reel cover / thumbnail (1080x1920): the train running from Earth to the Moon, with the hook in big type.

All text sits inside the centre 1080x1350 area so the 4:5 grid crop keeps it.
Usage: python3 make_thumbnail.py OUT.jpg
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mg

ROOT = mg.ROOT
W, H = 1080, 1920


def frame(shot, k):
    im = Image.open(os.path.join(ROOT, "renders/final/%s/%04d.png" % (shot, k))).convert("RGB")
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 70, 2))
    a = np.asarray(im, dtype=np.float32) / 255.0
    a = 1 - (1 - a) ** 1.5                     # same lift as the space shots in the reel
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def main(out):
    base = frame("s06", 70)                    # Moon ahead, train climbing towards it
    earth = frame("s05", 75)                   # whole Earth on black
    # Earth: cut the disc out and drop it at the bottom where the track begins
    e = earth.crop((14, 770, 674, 1430)).resize((900, 900), Image.LANCZOS)
    base = ImageChops.lighter(base, Image.new("RGB", (W, H)))
    layer = Image.new("RGB", (W, H))
    layer.paste(e, (260, 1330))
    base = ImageChops.lighter(base, layer)
    img = base.convert("RGBA")
    # top gradient for the type
    g = Image.linear_gradient("L").transpose(Image.FLIP_TOP_BOTTOM).resize((W, 900)).point(lambda v: int(v * 0.55))
    al = Image.new("L", (W, H), 0)
    al.paste(g, (0, 0))
    sc = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    sc.putalpha(al)
    img.alpha_composite(sc)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mg.place(ov, mg.shadowed(mg.text_img("147 करोड़ लोग", 156)), W / 2, 420)
    mg.place(ov, mg.shadowed(mg.text_img("1 ट्रेन में!", 150, box=mg.RED)), W / 2, 620, rot=-3)
    mg.place(ov, mg.shadowed(mg.text_img("चाँद तक पहुँचेगी?", 84)), W / 2, 1480)
    # confetti accents
    import random
    rnd = random.Random(5)
    d = ImageDraw.Draw(ov)
    for _ in range(26):
        x, y = rnd.uniform(60, W - 60), rnd.uniform(300, 1650)
        if 300 < y < 720 and 120 < x < 960:
            continue
        s = rnd.uniform(8, 16)
        d.rectangle((x, y, x + s, y + s * 0.7), fill=rnd.choice(mg.CONF) + (230,))
    img.alpha_composite(ov)
    logo = Image.open(os.path.join(ROOT, "assets/justknowit-white.png")).convert("RGBA")
    logo = logo.resize((240, int(logo.height * 240 / logo.width)), Image.LANCZOS)
    img.alpha_composite(logo, ((W - 240) // 2, 1560))
    img.convert("RGB").save(out, quality=92)


if __name__ == "__main__":
    main(sys.argv[1])
