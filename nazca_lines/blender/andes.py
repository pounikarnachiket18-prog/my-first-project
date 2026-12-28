"""Salkantay, 6271 m, from its real relief and satellite colour."""
from land import *
Z0 = 5000.
def ridged(x, y, s, o, sd): return 1 - np.abs(fbm(x, y, s, o, sd) * 2 - 1) * 2
def shape(x, y, z): h = np.clip((z - 4300) / 900, 0, 1); return z + h * (34 * (ridged(x, y, .0042, 6, 7) - .6) + 9 * (ridged(x, y, .018, 4, 8) - .6))
LAND = Land("andes", Z0, .8, shape)
def ground():
    k = M("andes", rough=.9, Specular_IOR_Level=.2); p = k.pos(); m = k.math; n1, n2, n3 = k.noise(.010, 8, p, .68), k.noise(.07, 7, p, .72), k.noise(.0035, 5, p, .6); raw = satcolour(k, "andes", 1., 1., 1.); lum = k.node("RGBToBW", {0: raw}).outputs[0]; sl = k.node("Attribute", attribute_name="slope").outputs[2]
    c = k.node("HueSaturation", {"Color": raw, "Saturation": .92, "Value": 1.75}).outputs[0]; c = k.mix(1., c, k.mix(mapr(k, m('ADD', m('MULTIPLY', n1, .5), m('MULTIPLY', n2, .5)), .36, .64), (.42, .40, .39, 1), (1.35, 1.32, 1.28, 1)), 'MULTIPLY'); rk = k.mix(mapr(k, k.noise(1., 7, k.scale(p, (.006, .006, .05)), .72), .38, .62), (.050, .046, .046, 1), (.25, .22, .195, 1)); steep = mapr(k, m('ADD', sl, m('MULTIPLY', m('SUBTRACT', n2, .5), .9)), 1.05, 1.5); c = k.mix(m('MULTIPLY', steep, .8), c, rk)
    sn = mapr(k, m('ADD', m('SUBTRACT', lum, m('MULTIPLY', steep, .55)), m('MULTIPLY', m('SUBTRACT', n1, .5), .35)), .22, .42); c = k.mix(sn, c, k.mix(n2, (.74, .81, .90, 1), (.90, .93, .96, 1))); k.base(c); k.rough(mapr(k, sn, 0, 1, .92, .5)); k.bump(m('ADD', m('MULTIPLY', n1, 34.), m('MULTIPLY', n2, 7.)), m('SUBTRACT', .85, m('MULTIPLY', sn, .35)), 1.); return fog(k).m
def build(C, cam, tr=True):
    FOG.update(col=(.50, .66, .88), low=(.93, .95, .97), dist=52000., h=10., dens=.0, maxi=.9); g = ground()
    def at(X, Y, Z): gx, gy = np.gradient(Z, X[1, 0] - X[0, 0], Y[0, 1] - Y[0, 0]); return dict(slope=np.hypot(gx, gy))
    LAND.patch("an_near", -5900, 5900, -5900, 5900, 9., g, C, attrs=at); LAND.patch("an_far", -27900, 27900, -27900, 27900, 60., g, C, holes=((-5830, 5830, -5830, 5830),), attrs=at, sink=20.)
VIEWS = dict(peak=dict(cam=((2300, 5600, 1050), (120, 0, 660), 50), sun=(38, 100, 8.), expo=.0, rot=120, plane=((2288.5, 5563, 1051.5), 3.55, .06, -.30)))
