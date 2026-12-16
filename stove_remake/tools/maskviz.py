import cv2, numpy as np, sys
S = sys.argv[1]; frames = [int(x) for x in sys.argv[2].split(',')]
lo = np.array([int(x) for x in sys.argv[3].split(',')]); hi = np.array([int(x) for x in sys.argv[4].split(',')])
out = sys.argv[5]
tiles = []
for n in frames:
    im = cv2.imread(f'{S}/full/{n:04d}.png'); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    if lo[0] > hi[0]:
        m = (cv2.inRange(hsv, lo, np.array([180, hi[1], hi[2]])) | cv2.inRange(hsv, np.array([0, lo[1], lo[2]]), hi))
    else:
        m = cv2.inRange(hsv, lo, hi)
    o = im.copy(); o[m > 0] = (0, 255, 255) if False else (255, 0, 255)
    tiles.append(cv2.resize(np.hstack([im, o]), (480, 427)))
rows = [np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)]
w = max(r.shape[1] for r in rows)
rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in rows]
cv2.imwrite(out, np.vstack(rows))
