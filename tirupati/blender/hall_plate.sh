#!/bin/bash
# makes data/cache/hall_in.png, the view through the open gate in si1 (first frame of si2)
cd "$(dirname "$0")"; python3 render.py si2 --frames 1 --pct 100 --spp 12 --threads 4 --out /tmp/hall_plate && python3 -c "
import cv2;x=cv2.imread('/tmp/hall_plate/0001.png');h,w=x.shape[:2];cv2.imwrite('../data/cache/hall_in.png',x[int(h*.376):int(h*.661),int(w*.175):int(w*.825)])"
