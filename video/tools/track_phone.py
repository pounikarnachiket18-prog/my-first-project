"""Track the green phone screen in a clip -> JSON of per-frame rect {cx,cy,w,h,angle} (smoothed)."""
import cv2, json, numpy as np, sys
cap = cv2.VideoCapture(sys.argv[1])
raw = []
while True:
    ok, f = cap.read()
    if not ok: break
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, (40, 60, 60), (85, 255, 255))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if cs and cv2.contourArea(max(cs, key=cv2.contourArea)) > 50000:
        (cx, cy), (w, h), a = cv2.minAreaRect(max(cs, key=cv2.contourArea))
        if w > h: w, h, a = h, w, a - 90
        if a < -45: a += 90
        if a > 45: a -= 90
        raw.append([cx, cy, w, h, a, float(hsv[..., 2][m > 0].mean())])
    else:
        raw.append(None)
first = next(i for i, r in enumerate(raw) if r)
arr = np.array([r if r else raw[first] for r in raw], float)
k = 9
sm = arr.copy()
for j in range(5):
    col = np.pad(arr[first:, j], (k // 2, k // 2), mode="edge")
    sm[first:, j] = np.convolve(col, np.ones(k) / k, mode="valid")
out = {"first": first, "frames": [dict(zip(["cx", "cy", "w", "h", "a", "v"], [round(x, 2) for x in r])) for r in sm]}
json.dump(out, open(sys.argv[2], "w"))
print("first green frame", first, "of", len(raw))
for i in range(first - 2, len(raw), 15): print(i, out["frames"][i])
