"""EXR → finished frame for the above-water yard: warm depth haze, bloom, grade."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import water, cv2, numpy as np
p, o = sys.argv[1:3]; rgb, z = water.read_exr(p+".exr"); f = (1-np.exp(-np.maximum(np.minimum(z, 260)-14, 0)/170))[..., None]*(z < 1e6)[..., None]
f = cv2.GaussianBlur(f.astype(np.float32), (0, 0), 1.3)[..., None]; x = rgb*(1-f) + f*np.array([.46, .22, .15])*.42; cv2.imwrite(o, water.grade(x, float(sys.argv[3]) if len(sys.argv) > 3 else 1., 1.1, 1.05, .30, .008, .6)[..., ::-1])
