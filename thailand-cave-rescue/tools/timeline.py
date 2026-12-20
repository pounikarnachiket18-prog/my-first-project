"""Lay VO lines on the master timeline -> production/vo_timeline.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from script_hi import SCRIPT
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dur=json.load(open(f'{root}/audio/vo_temp/durations.json'))
INTRO_VO_START=11.0       # N00 plays over the chamber reveal, title at ~18s
PAUSE_LINE=0.45; PAUSE_CHAPTER=1.4
EXTRA={'N10':1.0,'N24':1.6,'N23b':0.6,'N33':1.8,'N35':0.8,'N40':1.0,'N45':0.6,'N48':1.5,'N49':0.8}
EXTRA_BEFORE={'N01':0.0,'N23a':0.3,'N24':0.4,'N32':0.6}
t=None; prev_ch=None; out=[]
for sid,ch,text,lang in SCRIPT:
    if sid=='N00': t=INTRO_VO_START
    elif sid=='N01': t=21.0
    else:
        t+= PAUSE_CHAPTER if ch!=prev_ch else PAUSE_LINE
    t+=EXTRA_BEFORE.get(sid,0)
    out.append(dict(id=sid,chapter=ch,start=round(t,2),dur=dur[sid],text=text,lang=lang))
    t+=dur[sid]+EXTRA.get(sid,0); prev_ch=ch
end=round(t+6.0,2)   # end card tail
os.makedirs(f'{root}/production',exist_ok=True)
json.dump(dict(lines=out,total=end,fps=30),open(f'{root}/production/vo_timeline.json','w'),ensure_ascii=False,indent=1)
for o in out: print(f"{o['id']:5s} {o['start']:7.2f} {o['dur']:5.2f} {o['chapter']}")
print('TOTAL',end)
