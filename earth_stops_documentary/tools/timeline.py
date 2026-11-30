import json, sys
S=sys.argv[1]; TEMPO=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
# (vo_time, video_time) anchors: VO phrase onset -> burned-in caption onset of same word
A=[(0.00,0.20),(1.16,1.0),(2.84,1.75),(4.90,3.25),(5.51,5.0),(11.44,9.0),(13.41,10.0),
(14.87,10.75),(16.76,12.0),(17.73,12.75),(19.19,13.75),(20.76,15.0),(21.71,15.75),(22.55,16.25),(23.72,17.0),
(26.32,20.25),(27.33,21.25),(28.85,22.25),(30.53,23.25),(31.87,24.75),(33.96,28.25),(35.09,29.0),(36.83,30.5),
(37.59,30.75),(38.39,31.25),(39.76,32.5),(40.62,33.0),(42.24,37.0),(42.87,37.5),(44.68,39.25),(46.56,40.75),
(47.37,41.25),(49.61,42.25),(50.59,43.0),(52.29,44.0),(56.37,45.8),(59.86,49.4)]
VIDEO_END=49.9; PMIN=0.14
SIL=[tuple(map(float,l.split())) for l in open(f'{S}/src/sil.txt')]; FOLLOW=(60.33,63.85)
blocks=[]; t=0.0
first_lead=0.0
for k in range(len(A)):
    vo0,v0=A[k]
    if k+1<len(A): vo1,v1=A[k+1]
    else: vo1,v1=60.33,VIDEO_END
    if k==0: v0=0.0
    # speech end = start of the silence that ends nearest vo1
    se=vo1
    for a,b in SIL:
        if abs(b-vo1)<0.03: se=a
    vlen=v1-v0; volen=(se-vo0)/TEMPO+PMIN
    L=max(vlen,volen)
    blocks.append(dict(out=round(t,4),L=round(L,4),v0=v0,v1=v1,vo0=vo0,vo1=round(se,3),speed=round(vlen/L,3)))
    t+=L
# shift VO for block 0 so 'Socho' starts at caption onset
json.dump(dict(blocks=blocks,video_out_end=t,follow=FOLLOW,tempo=TEMPO),open(f"{S}/src/timeline.json","w"),indent=1)
print("video part:",round(t,2)); 
for b in blocks: print(f"out {b['out']:6.2f} L {b['L']:5.2f}  vid {b['v0']:5.2f}-{b['v1']:5.2f} vo {b['vo0']:5.2f}-{b['vo1']:5.2f} speed {b['speed']}")
