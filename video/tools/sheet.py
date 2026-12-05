import sys, glob
from PIL import Image, ImageDraw
fs = sys.argv[2:]
ims = [Image.open(f) for f in fs]
w, h = ims[0].size; cols = 6; rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (w * cols, h * rows), 'black')
for i, (f, im) in enumerate(zip(fs, ims)):
    sheet.paste(im, ((i % cols) * w, (i // cols) * h)); ImageDraw.Draw(sheet).text(((i % cols) * w + 5, (i // cols) * h + 5), f.split('/')[-1], fill='yellow')
sheet.save(sys.argv[1], quality=85)
