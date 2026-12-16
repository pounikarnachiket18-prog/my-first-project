import cv2, numpy as np, sys, time
S = sys.argv[1]
rows = []
for n in [46, 331, 560, 736, 420]:
    im = cv2.imread(f'{S}/full/{n:04d}.png'); m = cv2.imread(f'{S}/capmask/{n:04d}.png', 0)
    y0, y1, x0, x1 = 860, 1040, 100, 620
    crop = im[y0:y1, x0:x1].copy(); mc = (m[y0:y1, x0:x1] == 0).astype(np.uint8)  # xphoto: 0 = missing
    t = time.time(); out = np.zeros_like(crop)
    cv2.xphoto.inpaint(crop, mc, out, cv2.xphoto.INPAINT_FSR_FAST)
    tel = cv2.inpaint(crop, 1 - mc, 5, cv2.INPAINT_TELEA)
    print(n, round(time.time() - t, 2))
    rows.append(np.hstack([crop, out, tel]))
cv2.imwrite(f'{S}/inp_test.png', np.vstack(rows))
