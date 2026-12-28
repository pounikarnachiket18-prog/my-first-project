"""The figures on the pampa as one continuous line each, traced from aerial photographs (bird: Diego Delso, CC BY-SA). Writes textures/lines.png.
usage: glyphs.py (python with numpy and OpenCV)"""
import os, numpy as np, cv2
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIRD = [(38,346),(300,352),(533,358),(545,345),(560,338),(590,345),(612,348),(612,335),(509,112),(512,104),(522,104),(527,112),(632,340),(645,342),(650,332),(577,180),(583,172),(595,172),(602,182),(672,330),(684,336),(689,326),(643,222),(650,214),(660,217),(706,330),(720,336),(730,326),(724,262),(730,255),(737,260),(736,308),(743,313),(751,308),(747,262),(753,257),(760,262),(760,310),(768,317),(776,312),(774,266),(781,260),(789,266),(791,312),(780,326),(762,331),(766,338),(810,343),(925,330),(931,337),(925,343),(815,352),(811,360),(820,367),(990,350),(1000,355),(994,362),(830,378),(820,384),(826,391),(1140,358),(1150,366),(1140,373),(830,403),(823,409),(830,415),(1018,395),(1027,401),(1018,407),(840,424),(833,430),(842,436),(958,421),(967,428),(958,436),(835,446),(795,454),(793,461),(803,464),(845,480),(851,490),(843,500),(808,474),(802,481),(836,507),(834,516),(822,514),(804,495),(794,500),(818,522),(816,535),(806,535),(772,505),(764,485),(753,440),(722,437),(717,445),(736,530),(735,540),(722,540),(697,420),(690,414),(683,420),(716,600),(712,611),(702,608),(668,425),(662,421),(658,428),(707,695),(703,704),(697,698),(644,420),(636,410),(545,378),(533,373),(300,370),(38,360)]
def smooth(p, n=3, closed=False):
    p = np.array(p, float)
    for _ in range(n): a, b = p[:-1], p[1:]; q = np.empty((2 * len(a), 2)); q[0::2] = a * .78 + b * .22; q[1::2] = a * .22 + b * .78; p = np.vstack([p[:1], q, p[-1:]])
    return p
def place(p, mpp, at, rot):
    """photo pixels -> metres on the ground: centre at `at`, turned by rot degrees."""
    p = np.array(p, float); c = (p.min(0) + p.max(0)) / 2; q = (p - c) * mpp * [1, -1]; a = np.radians(rot); return q @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + at
FIG = dict(bird=(place(smooth(BIRD), .135, (0, 0), 90), .62))              # a little over life size so it reads on a phone
BOX = 170.                                                                  # each figure has its own fine drawing, BOX metres square
SIZE, PX = 2400., 8192                                                       # the square of ground the drawing covers, centred on (0, OY)
def main():
    im = np.zeros((PX, PX), np.uint8); s = PX / SIZE; T = lambda p: np.round(np.stack([(p[:, 0] / SIZE + .5) * PX, (.5 - p[:, 1] / SIZE) * PX], 1) * 16).astype(np.int32)
    line = lambda p, w, v=255: cv2.polylines(im, [T(np.asarray(p, float))], False, int(v), max(1, round(w * s)), cv2.LINE_AA, 4)
    for a, b, w, v in (((-1200, -330), (1200, 420), 1.7, 190), ((-1200, 640), (1200, -520), 1.8, 170), ((-700, -1200), (330, 1200), 2.0, 180), ((560, -1200), (150, 1200), 1.6, 165), ((-1200, 130), (1200, 235), 1.5, 150), ((-300, 1200), (-1200, -60), 1.7, 170), ((-1200, -820), (1200, -610), 2.0, 170)): line([a, b], w, v)
    for q in (((-560, -190), (330, 330), (322, 344), (-590, -130)), ((250, -760), (930, 260), (921, 266), (190, -720)), ((-1010, 420), (-240, 700), (-243, 709), (-1035, 490))): cv2.fillPoly(im, [T(np.array(q, float))], 125, cv2.LINE_AA, 4)       # the great trapezoids
    clear = np.zeros_like(im)
    for p, w in FIG.values(): cv2.fillPoly(clear, [cv2.convexHull(T(p))], 255, cv2.LINE_AA, 4)
    clear = cv2.dilate(clear, np.ones((45, 45), np.uint8)); im[clear > 0] = 0
    for n, (p, w) in FIG.items():
        c = (p.min(0) + p.max(0)) / 2; q = 4096; f = np.zeros((q, q), np.uint8); u = np.stack([((p[:, 0] - c[0]) / BOX + .5) * q, (.5 - (p[:, 1] - c[1]) / BOX) * q], 1); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; r = np.random.default_rng(1); wv = w * (1 + .22 * np.interp(d, np.arange(0, d[-1] + 4, 3.), r.normal(0, 1, len(np.arange(0, d[-1] + 4, 3.)))))
        for a, b, t in zip(u, u[1:], wv): cv2.line(f, tuple(np.round(a * 16).astype(int).tolist()), tuple(np.round(b * 16).astype(int).tolist()), 255, max(2, round(t * q / BOX)), cv2.LINE_AA, 4)
        cv2.imwrite(H + f"/textures/fig_{n}.png", cv2.GaussianBlur(f, (0, 0), 2.5))
    cv2.imwrite(H + "/textures/lines.png", im); print("lines", im.mean())
if __name__ == "__main__": main()
