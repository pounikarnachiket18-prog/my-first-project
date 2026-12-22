import sys, os
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, features
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G=R+"/assets/gen/"; FD=R+"/assets/fonts/"
if len(sys.argv)>1:
    for w in (600,800):
        f=TTFont(f"{sys.argv[1]}/@fontsource/mukta/files/mukta-devanagari-{w}-normal.woff"); f.flavor=None; f.save(FD+f"mukta-dev-{w}.ttf")
assert features.check("raqm")
D=lambda s,w=800: ImageFont.truetype(FD+f"mukta-dev-{w}.ttf",s,layout_engine=ImageFont.Layout.RAQM)
E=lambda s: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf",s)
def sign(name,mr,en,bg,fg,w=2048,h=400,fm=190,fe=92,border=True):
    im=Image.new("RGB",(w,h),bg); d=ImageDraw.Draw(im)
    if border: d.rectangle([14,14,w-14,h-14],outline=fg,width=8)
    d.text((w/2,h*.36),mr,font=D(fm),fill=fg,anchor="mm",language="mr"); d.text((w/2,h*.78),en,font=E(fe),fill=fg,anchor="mm"); im.save(G+f"sign_{name}.png")
sign("main","कोकण किनारा हवाई तळ","KONKAN COAST AIRFIELD",(18,52,96),(244,240,226))
sign("maint","विमान देखभाल केंद्र","AIRCRAFT MAINTENANCE",(150,40,24),(246,240,226))
sign("tower","नियंत्रण मनोरा","CONTROL TOWER",(236,230,212),(24,34,58),1400,420,190,96)
sign("fuel","विमान इंधन","AVIATION FUEL",(214,140,20),(26,22,18),1200,420,190,96)
sign("ops","उड्डाण कक्ष","FLIGHT OFFICE",(20,92,84),(244,240,226),1200,420,190,96)
sign("store","भांडार","STORES",(70,78,60),(244,240,226),900,420,190,96)
