"""Letters on the finished pictures. art.py poster|thumb <picture.png> <out.png>   needs make.py's metal letters; the thumbnail's Hindi is set by the browser (art_thumb.js)"""
import sys, cv2, numpy as np, make as M
what, src, out = sys.argv[1:4]
if what == 'poster':
    W, H = 2400, 3600; M.W, M.H = W, H; M.YY, M.XX = np.mgrid[0:H, 0:W].astype(np.float32); YY, XX = M.YY, M.XX; im = cv2.resize(cv2.imread(src), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    l = im.mean(2, keepdims=True); im = np.clip((l+(im-l)*1.12-.5)*1.12+.505, 0, 1.3); im *= np.array([1.10, 1., .92], np.float32)*(1-l)+np.array([.92, 1., 1.06], np.float32)*l; b = cv2.GaussianBlur(cv2.resize(np.clip(im-.66, 0, 1), (300, 450)), (0, 0), 9); im += cv2.resize(b, (W, H))*.9
    y = YY/H; x = XX/W; im *= (1-.90*np.clip((.13-y)/.13, 0, 1)**.8)[..., None]*(1-.55*np.clip(np.abs(x-.5)*2-.62, 0, 1)**1.2*1.6).clip(0, 1)[..., None]; f = np.clip((y-.735)/.115, 0, 1); f = (f*f*(3-2*f))[..., None]; im = im*(1-f*.97)+np.array([.030, .018, .012], np.float32)*f
    r = np.random.RandomState(8); em = np.zeros((H, W), np.float32)      # embers in the air, more of them low
    for _ in range(420): Y = H*(.12+.72*r.rand()**.7); z = r.rand(); cv2.circle(em, (int(r.rand()*W), int(Y)), int(2+z**4*15), float((.25+.6*r.rand())/(1+3*(z > .9))), -1, cv2.LINE_AA)
    em = cv2.GaussianBlur(em, (0, 0), 2)+.6*cv2.GaussianBlur(em, (0, 0), 14); im += em[..., None]*M.hexc('ff9a4a')*.85
    L = [('THE ISLAND', 306, 16, .287*H), ('NOBODY WAS SUPPOSED TO FIND', 96, 10, .354*H)]; li = M.hexc('ffb24a'); cy = H/2+.300*H
    A, X, Y = M.letters(L, (1, 0, 0)); sh = cv2.GaussianBlur(A, (0, 0), 40)[..., None]; im = im*(1-.8*np.clip(sh*1.6, 0, 1)); g = cv2.resize(cv2.GaussianBlur(cv2.resize(A, (600, 900)), (0, 0), 14), (W, H)); im += g[..., None]*li*.42
    def put(lines, pal, sweep, mid, hh): 
        global im
        A, X, Y = M.letters(lines, (1, 0, 0)); im = im*(1-A[..., None])+M.metal(A, X, Y, 0, pal, sweep, mid, hh)*1.08
    put(L[:1], 'gold', W*.56, H/2+L[0][3], 300); put(L[1:], 'gold', W*.44, H/2+L[1][3], 110); im += M.flare(W*.565, H/2+L[0][3]-105, .55, li)
    def flat(t, s, tr, yy, a=.92, wt=600, c='ffe6c4'):
        global im
        A = M.letters([(t, s, tr, yy*H-H/2)], (1, 0, 0), wt=wt)[0][..., None]; im = im*(1-A*a)+A*a*M.hexc(c)
    flat('SOME PLACES ARE ON NO MAP', 78, 20, .040); flat('FOR A REASON', 78, 34, .067); flat('PART ONE', 74, 44, .888); flat('AN ORIGINAL ANIMATED ADVENTURE', 42, 14, .911, .6, 500); flat('COMING SOON', 80, 40, .979)
    for s in (-1, 1): im += (np.clip(1.6-np.abs(YY-.888*H), 0, 1)*(np.abs(XX-W/2-s*640) < 230))[..., None]*M.hexc('ffc27a')*.8
    m = M.logo(); s = .050*W*1.0*H/W*.62/m.shape[0]; a = cv2.warpAffine(m, np.float32([[s, 0, W/2-m.shape[1]*s/2], [0, s, .921*H]]), (W, H), flags=cv2.INTER_AREA)[..., None]; im = im*(1-a)+a*.93; n = cv2.resize(r.randn(H//2, W//2).astype(np.float32), (W, H))[..., None]; im += n*.016
elif what == 'wide':      # the same poster lying down: the name on the left, them on the right
    W, H = 3840, 2160; M.W, M.H = W, H; M.YY, M.XX = np.mgrid[0:H, 0:W].astype(np.float32); YY, XX = M.YY, M.XX; C = .232*W; dx = C-W/2; im = cv2.resize(cv2.imread(src), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    l = im.mean(2, keepdims=True); im = np.clip((l+(im-l)*1.12-.5)*1.12+.505, 0, 1.3); im *= np.array([1.10, 1., .92], np.float32)*(1-l)+np.array([.92, 1., 1.06], np.float32)*l; b = cv2.GaussianBlur(cv2.resize(np.clip(im-.66, 0, 1), (480, 270)), (0, 0), 9); im += cv2.resize(b, (W, H))*.9
    k = np.clip((.50-XX/W)/.22, 0, 1); k = k*k*(3-2*k); im *= (1-.80*k)[..., None]; im *= (1-.6*np.clip((YY/H-.90)/.10, 0, 1))[..., None]*(1-.6*np.clip((.10-YY/H)/.10, 0, 1))[..., None]
    r = np.random.RandomState(8); em = np.zeros((H, W), np.float32)
    for _ in range(460): z = r.rand(); cv2.circle(em, (int(r.rand()*W), int(H*r.rand()**.8)), int(2+z**4*14), float((.25+.6*r.rand())/(1+3*(z > .9))), -1, cv2.LINE_AA)
    em = cv2.GaussianBlur(em, (0, 0), 2)+.6*cv2.GaussianBlur(em, (0, 0), 14); im += em[..., None]*M.hexc('ff9a4a')*.85; li = M.hexc('ffb24a')
    L = [('THE', 200, 60, -.205*H), ('ISLAND', 362, 14, -.065*H), ('NOBODY WAS', 124, 34, .068*H), ('SUPPOSED TO FIND', 124, 9, .134*H)]
    A = M.letters(L, (1, dx, 0))[0]; g = cv2.resize(cv2.GaussianBlur(cv2.resize(A, (960, 540)), (0, 0), 14), (W, H)); im = im*(1-.7*np.clip(cv2.resize(cv2.GaussianBlur(cv2.resize(A, (960, 540)), (0, 0), 9), (W, H))*1.6, 0, 1))[..., None]+g[..., None]*li*.42
    for q, sw, hh in ((L[0], C-60, 190), (L[1], C+250, 370), (L[2], C-160, 130), (L[3], C+240, 130)): A, X, Y = M.letters([q], (1, dx, 0)); im = im*(1-A[..., None])+M.metal(A, X, Y, 0, 'gold', sw, H/2+q[3], hh)*1.08
    im += M.flare(C+250, H/2+L[1][3]-125, .5, li)
    def flat(t, s, tr, yy, a=.92, wt=600, c='ffe6c4'):
        global im
        A = M.letters([(t, s, tr, yy*H-H/2)], (1, dx, 0), wt=wt)[0][..., None]; im = im*(1-A*a)+A*a*M.hexc(c)
    flat('SOME PLACES ARE ON NO MAP', 64, 13, .150); flat('FOR A REASON', 64, 26, .190); flat('PART ONE', 74, 40, .722); flat('AN ORIGINAL ANIMATED ADVENTURE', 40, 12, .768, .62, 500); flat('COMING SOON', 88, 36, .915)
    for s in (-1, 1): im += (np.clip(1.6-np.abs(YY-.722*H), 0, 1)*(np.abs(XX-C-s*570) < 190))[..., None]*M.hexc('ffc27a')*.8
    m = M.logo(); s = 150/m.shape[0]; a = cv2.warpAffine(m, np.float32([[s, 0, C-m.shape[1]*s/2], [0, s, .797*H]]), (W, H), flags=cv2.INTER_AREA)[..., None]; im = im*(1-a)+a*.93; im += cv2.resize(r.randn(H//2, W//2).astype(np.float32), (W, H))[..., None]*.016
else:
    im = cv2.resize(cv2.imread(src), (1920, 1080)).astype(np.float32)/255; YY, XX = np.mgrid[0:1080, 0:1920].astype(np.float32); l = im.mean(2, keepdims=True); im = np.clip((l+(im-l)*1.25-.5)*1.22+.50, 0, 1.3); d = np.sqrt(((XX-1010)/1150)**2+((YY-470)/720)**2); im *= (1-.72*np.clip(d-.52, 0, 1)*1.5).clip(.12, 1)[..., None]; b = cv2.GaussianBlur(np.clip(im-.7, 0, 1), (0, 0), 30); im += b*.8
    im *= (1-.62*np.clip((YY-650)/330, 0, 1)*np.clip((1250-XX)/500, 0, 1))[..., None]
cv2.imwrite(out, (np.clip(np.where(im > .85, .85+.15*np.tanh((im-.85)/.15), im), 0, 1)*255).astype(np.uint8))
