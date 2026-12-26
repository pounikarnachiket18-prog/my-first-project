"""final_sheet.py out n [ids]: n frames of each shot that has final frames, for looking at"""
import sys, glob, os, collections; from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../tmp/frames/720_15"); g = collections.OrderedDict(); n = int(sys.argv[2]); want = sys.argv[3].split(",") if len(sys.argv) > 3 else None
for p in sorted(glob.glob(D+"/*.jpg")): g.setdefault(os.path.basename(p)[:3], []).append(p)
P = [v[min(len(v)-1, int((i+.5)*len(v)/n))] for k, v in g.items() if not want or k in want for i in range(n)]; W, H, C = 240, 427, 8; s = Image.new("RGB", (W*C, H*((len(P)+C-1)//C)))
for i, p in enumerate(P): im = Image.open(p).resize((W, H)); ImageDraw.Draw(im).text((4, 4), os.path.basename(p)[:-4], fill="white"); s.paste(im, (i % C*W, i//C*H))
s.save(sys.argv[1], quality=88); print(len(P), s.size)
