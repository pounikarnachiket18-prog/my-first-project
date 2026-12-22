"""Temporary local voice (Kokoro, Apache-2.0) used for timing until the ElevenLabs take arrives."""
import sys,json,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from script_hi import SCRIPT
from kokoro_onnx import Kokoro; import soundfile as sf,numpy as np
M="/home/user/data/tts/"; k=Kokoro(M+"kokoro-v1.0.onnx",M+"voices-v1.0.bin"); out=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"audio/vo_temp"); D={}
for i,_,t in SCRIPT:
    s,sr=k.create(t,voice="hm_omega",speed=.98,lang="hi"); a=np.where(np.abs(s)>.01)[0]; s=s[max(0,a[0]-500):a[-1]+1500]; sf.write(f"{out}/{i}.wav",s,sr); D[i]=round(len(s)/sr,2)
json.dump(D,open(out+"/durations.json","w"),indent=1); print(D,sum(D.values()))
