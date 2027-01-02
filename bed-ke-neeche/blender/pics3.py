"""the live call on Riya's phone: Mummy's picture, a running timer and a voice meter. img_lcSK.png (second S, meter state K)"""
import base, art, os, math
from art import *
face = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "mummy_dp.png")).convert("RGB").resize((300, 300), Image.LANCZOS)
mask = Image.new("L", (1200, 1200), 0); ImageDraw.Draw(mask).ellipse((0, 0, 1199, 1199), fill=255); mask = mask.resize((300, 300), Image.LANCZOS)
for s in range(8):
    for k in range(4):
        im = Image.new("RGB", (540, 1140)); d = ImageDraw.Draw(im)
        for y in range(1140): q = y/1140; d.line((0, y, 540, y), fill=(int(20-8*q), int(74-44*q), int(92-38*q)))
        d.text((270, 120), "मम्मी", font=f("d", 128), fill="white", anchor="mm"); d.text((270, 232), "कॉल चालू है", font=f("d", 46), fill="#9fe8b4", anchor="mm"); d.text((270, 312), f"02:{14+s:02d}", font=f("Inter-Medium", 78), fill="white", anchor="mm")
        r = 166+10*k; d.ellipse((270-r, 560-r, 270+r, 560+r), fill=(40, 120-k*8, 110)); d.ellipse((112, 402, 428, 718), fill="#e2b24a"); im.paste(face, (120, 410), mask)
        for i in range(11): h = 8+(44*abs(math.sin(i*1.3+k*1.9)) if k else 4); d.rounded_rectangle((270+(i-5)*28-7, 800-h, 270+(i-5)*28+7, 800+h), 7, fill="#9fe8b4")
        for x, c in ((120, "#2b5a70"), (270, "#e0303c"), (420, "#2b5a70")): d.ellipse((x-62, 918, x+62, 1042), fill=c)
        d.rounded_rectangle((236, 970, 304, 990), 9, fill="white"); d.rounded_rectangle((108, 946, 132, 990), 11, fill="white"); d.line((120, 992, 120, 1012), fill="white", width=6); d.polygon([(398, 970), (412, 970), (430, 952), (430, 1008), (412, 990), (398, 990)], fill="white")
        im.save(base.IMG(f"lc{s}{k}"))
