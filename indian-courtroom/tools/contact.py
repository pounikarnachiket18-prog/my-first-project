"""Contact sheet of finished frames. contact.py OUT.png N SHOT..."""
import sys, glob, os
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); n = int(sys.argv[2]); S = sys.argv[3:]; o = Image.new("RGB", (n*273, len(S)*483))
for j, s in enumerate(S):
    f = sorted(glob.glob(f"{R}/frames/{s}/*.jpg"))
    for i in range(n): p = f[i*(len(f)-1)//(n-1)]; im = Image.open(p).resize((270, 480)); ImageDraw.Draw(im).text((5, 4), s+" "+os.path.basename(p)[:4], fill="yellow"); o.paste(im, (i*273, j*483))
o.save(sys.argv[1])
