"""EXR → finished frame: light shafts, suspended matter, grade.  usage: comp_water.py prefix out.png [clarity] [exposure] [shaft gain]"""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import water, cv2
p, o = sys.argv[1:3]; cl, ex, g = [float(x) for x in (sys.argv[3:6] + ["1.2", "1.0", "1.0"][len(sys.argv[3:6]):])]
rgb, z = water.read_exr(p+".exr"); print("mean", rgb.mean((0, 1)), "z", z.min(), z.max())
x = water.shafts(rgb, z, json.load(open(p+"_cam.json")), water.caustic(1.3), cl, g); cv2.imwrite(o, water.grade(x, ex)[..., ::-1])
