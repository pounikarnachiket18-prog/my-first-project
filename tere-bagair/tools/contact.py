"""contact.py out.jpg cols width file... -> labelled contact sheet"""
import sys; from PIL import Image, ImageDraw
o, c, w, fs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]; ims = [Image.open(f).convert("RGB") for f in fs]; h = max(w*i.height//i.width for i in ims); n = (len(ims)+c-1)//c; S = Image.new("RGB", (c*(w+4), n*(h+4)), "#111"); d = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(fs, ims)): x, y = i % c*(w+4), i//c*(h+4); S.paste(im.resize((w, w*im.height//im.width), 3), (x, y)); d.rectangle((x, y, x+44, y+12), fill="#000"); d.text((x+2, y), f.split("/")[-1][:-4], fill="#fff")
S.save(o, quality=90)
