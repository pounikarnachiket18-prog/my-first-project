"""Temporary Hindi VO with local Kokoro (to be replaced by the user's ElevenLabs take)."""
import sys, json, os
sys.path.insert(0, os.path.dirname(__file__))
from script_hi import SCRIPT
from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
k=Kokoro(f'{root}/tools/models/kokoro-v1.0.onnx', f'{root}/tools/models/voices-v1.0.bin')
out=f'{root}/audio/vo_temp'; info={}
for sid,ch,text,lang in SCRIPT:
    if lang=='en':
        voice='am_michael' if sid=='N23a' else 'af_heart'   # diver / Adul
        s,sr=k.create(text, voice=voice, speed=0.95, lang='en-us')
    else:
        s,sr=k.create(text, voice='hm_omega', speed=1.08, lang='hi')
    # trim silence
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+1600]
    sf.write(f'{out}/{sid}.wav', s, sr); info[sid]=round(len(s)/sr,2); print(sid, info[sid], flush=True)
json.dump(info, open(f'{out}/durations.json','w'), indent=1)
print('TOTAL', round(sum(info.values()),1))
