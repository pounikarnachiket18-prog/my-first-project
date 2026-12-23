"""Puts the video-call buttons on rendered feed frames: frames/<feed>/ -> frames/<feed>_ui/"""
import os, sys
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); UI = {q: Image.open(f"{R}/assets/build/ui_{q}.png").convert("RGBA") for q in ("live", "muted")}; MODE = dict(fw02=lambda f: "live" if f < 24 else "muted", fw08=lambda f: "muted", fw10=lambda f: "muted", fw21=lambda f: "muted")
for k in sys.argv[1:]:
    o = f"{R}/frames/{k}_ui"; os.makedirs(o, exist_ok=True)
    for n in sorted(os.listdir(f"{R}/frames/{k}")):
        im = Image.open(f"{R}/frames/{k}/{n}").convert("RGBA"); u = UI[MODE.get(k, lambda f: "live")(int(n[:4]))]
        if not (u.width <= im.width and im.width < 500): u = u.resize((int(im.height*.8*480/624), int(im.height*.8)))
        im.alpha_composite(u, ((im.width-u.width)//2, im.height-u.height)); im.convert("RGB").save(f"{o}/{n}", quality=95)
    print(k, n)
