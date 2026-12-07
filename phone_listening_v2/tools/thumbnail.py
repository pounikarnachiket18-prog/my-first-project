"""Reel cover for the phone-listening reel, in the same kinetic style (1080x1920; key text inside the
centre 4:5 area so it also reads in the Instagram grid).

  python3 tools/thumbnail.py
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel as R  # noqa: E402

W, H = R.W, R.H
OUT = os.path.join(R.ROOT, "final")


def cover(variant="burst"):
    if variant == "burst":
        im = R.v1_frame(8.0)                 # the notification pile-up bulging out
    else:
        im = R.shot_frame("S1a_cafe_wide", 1, 93, 0.6, 1.2)
    # punch the colour up a little more for a feed thumbnail
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    lum = a.mean(2, keepdims=True)
    a = np.clip(lum + (a - lum) * 1.15, 0, 1)
    im = Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA")
    # dark band behind the headline so it pops
    y = np.linspace(0, 1, H)[:, None]
    alpha = np.clip(1 - np.abs(y - 0.27) / 0.2, 0, 1) ** 1.2 * 200
    lay = np.zeros((H, W, 4), np.uint8)
    lay[..., 3] = np.repeat(alpha, W, 1).astype(np.uint8)
    im.alpha_composite(Image.fromarray(lay))
    d = ImageDraw.Draw(im)
    # headline: "kya aapka phone" / red box "sun raha hai?" with a hand-drawn circle on "sun"
    f1 = R.PF(112)
    d.text((W / 2, 420), "kya aapka phone", font=f1, fill=(255, 255, 255), anchor="mm")
    R.red_box(im, "sun raha hai?", W / 2, 575, t=10, t0=0, size=128)
    f2 = R.PF(128)
    tw = f2.getlength("sun raha hai?")
    x0 = W / 2 - tw / 2
    R.circle(im, (x0, 575 - 70, x0 + f2.getlength("sun"), 575 + 60), t=10, t0=0, col=(255, 255, 255), width=10)
    # pixel mic with a red strike, as a hook graphic
    R.pixel_icon(im, "mic", W - 190, 760, t=10, t0=0, px=16, col=(255, 255, 255), depth=(150, 20, 16), bob=False)
    d = ImageDraw.Draw(im)
    d.line((W - 265, 680, W - 115, 850), fill=R.RED, width=16)
    # lower tag
    R.red_box(im, "goa ads everywhere?!", W / 2, 1540, t=10, t0=0, size=74)
    # brand
    R.logo_bug(im)
    return im.convert("RGB")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for v in ("burst", "cafe"):
        p = os.path.join(OUT, f"Just_KnowIt_phone_listening_thumbnail_{v}.jpg")
        cover(v).save(p, quality=94)
        print("->", p)
