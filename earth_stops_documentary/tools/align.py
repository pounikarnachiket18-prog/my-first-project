import sys, numpy as np, librosa
S=sys.argv[1]; sr=16000; hop=160
orig,_=librosa.load(f"{S}/src/audio.wav",sr=sr)
vo,_=librosa.load(f"{S}/src/vo.mp3",sr=sr)
def feat(y):
    m=librosa.feature.mfcc(y=y,sr=sr,n_mfcc=20,hop_length=hop,n_fft=512)[1:]
    m=(m-m.mean(1,keepdims=True))/(m.std(1,keepdims=True)+1e-6)
    return m
A=feat(orig); 
for end in [float(x) for x in sys.argv[2:]]:
    B=feat(vo[:int(end*sr)])
    D,wp=librosa.sequence.dtw(X=B,Y=A,metric='cosine')
    wp=wp[::-1]
    print(end, D[-1,-1]/len(wp))
    np.save(f"{S}/src/wp_{end}.npy",wp)
