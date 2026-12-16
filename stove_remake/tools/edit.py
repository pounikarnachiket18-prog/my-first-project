"""Final per-frame composite of all edits, written at 1080x1920.

Order per frame:
  1. caption-free frame (per-range choice of caption fill, see CAPTION_SRC)
  2. bottle frames: clean background plate where the old squeeze bottle was
  3. cans (frames 1-57): original energy-drink label (TOOFAN) wrapped on the cans
  4. utility cutter -> graphite metal
  5. push-pin -> metallic black
  6. new glass "देसी दारू" bottle + pour stream
  7. stove flames blue -> red/orange (and the light they cast)
  8. upscale to 1080x1920 (Lanczos + light unsharp mask)

usage: edit.py WORK_DIR OUT_DIR FIRST LAST     (1-based, inclusive)
WORK_DIR holds full/ (original frames), capmask/, clean2/, pinfill/, fixbest/, flowfix/,
bplate3/, pin.npy and canH.pkl."""
import os, sys, pickle
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cans, masks, recolor, bottle, bottle_track as bt

W_, OUT, F0, F1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(OUT, exist_ok=True)
cv2.setNumThreads(2)
P = lambda *a: os.path.join(W_, *a)

# which caption-removal result to use per frame range (first match wins; default clean2)
CAPTION_SRC = [
    ((1, 748), 'cap'),           # per-range combination, see decap_combine.py
]
EXTRA = os.environ.get('CAPTION_EXTRA', '')     # "a-b:dir,a-b:dir" overrides
for item in filter(None, EXTRA.split(',')):
    r, d = item.split(':'); a, b = map(int, r.split('-'))
    CAPTION_SRC.insert(0, ((a, b), d))

FLAMES_FROM = 325
canH = pickle.load(open(P('canH.pkl'), 'rb'))
can_assets = {k: cans.keyframe_assets((1280, 720), cans.CANS[k]) for k in cans.ORDER}
PIN = {int(r[0]): (int(r[1]), int(r[2]), r[3]) for r in np.load(P('pin.npy'), allow_pickle=True)}


def caption_free(n):
    for (a, b), d in CAPTION_SRC:
        if a <= n <= b and os.path.exists(P(d, f'{n:04d}.png')):
            return cv2.imread(P(d, f'{n:04d}.png'))
    return cv2.imread(P('clean2', f'{n:04d}.png'))


def pin_mask(n, im):
    if n not in PIN:
        return None
    x, y, m = PIN[n]
    M = np.zeros(im.shape[:2], np.uint8)
    M[y:y + m.shape[0], x:x + m.shape[1]] = m
    # the tracked mask comes from the captioned frame: re-detect the red pin near it in
    # the caption-free frame so parts that were under a caption are included
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
    red = (((h[..., 0] <= 9) | (h[..., 0] >= 168)) & (h[..., 1] > 90) & (h[..., 2] > 40)).astype(np.uint8)
    near = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    M = M | (red & near)
    M = cv2.morphologyEx(M, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    cs, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(M, cs, -1, 1, -1)
    return M


def upscale(im):
    up = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(up, (0, 0), 1.2)
    return cv2.addWeighted(up, 1.35, blur, -0.35, 0)


for n in range(F0, F1 + 1):
    orig = cv2.imread(P('full', f'{n:04d}.png'))
    im = caption_free(n)
    # 2. bottle background
    if os.path.exists(P('bplate3', f'mask_{n:04d}.png')):
        plate = cv2.imread(P('bplate3', f'{n:04d}.png'))
        bm = cv2.imread(P('bplate3', f'mask_{n:04d}.png'), 0) > 0
        a = cv2.GaussianBlur(bm.astype(np.float32), (0, 0), 3)[..., None]
        a = np.maximum(a, bm[..., None].astype(np.float32))
        # plate is the original frame outside the hole, so keep the caption-free pixels there
        im = (im * (1 - a) + plate * a).astype(np.uint8)
    # 3. cans
    for k in cans.ORDER:
        if n in canH[k]:
            cans.apply(im, can_assets[k], canH[k][n])
    # 4. cutter: detected on the original frame (colour unaltered) and on the
    #    caption-free frame (the part the caption hid)
    cm = masks.cutter_mask(orig, n)
    cm2 = masks.cutter_mask(im, n)
    if cm is None or cm2 is None:
        cm = cm if cm2 is None else cm2
    else:
        cm = np.maximum(cm, cm2)
    if cm is not None and cm.any():
        im = recolor.graphite(im, cm)
    # 5. pin
    pm = pin_mask(n, im)
    if pm is not None:
        im = recolor.black_metal(im, pm)
    # 6. new bottle
    p = bt.pose(n)
    if p is not None:
        im = bottle.render(im, p, n, fill=0.62, stream=bt.stream(n))
    # 7. flames
    if n >= FLAMES_FROM:
        im = recolor.flames(im)
    cv2.imwrite(os.path.join(OUT, f'{n:04d}.png'), upscale(im), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    print(n, flush=True)
