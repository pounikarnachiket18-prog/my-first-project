"""Generate docs/03_VO_SCRIPT_HINDI.md and docs/04_STORYBOARD.md from the data files."""
import json, os, sys
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,f'{root}/tools'); sys.path.insert(0,f'{root}/production')
from script_hi import SCRIPT
from shots import SHOTS
tl=json.load(open(f'{root}/production/vo_timeline.json'))
starts={l['id']:l['start'] for l in tl['lines']}
CH={'intro':'कोल्ड ओपन (टाइटल से पहले)','team':'1 · टीम','flood':'2 · बाढ़','search':'3 · तलाश','survival':'4 · अंधेरे में',
    'discovery':'5 · खोज','problem':'6 · मुश्किल','saman':'7 · समन कुनान','plan':'8 · प्लान','rescue':'9 · रेस्क्यू','end':'अंत'}
o=['# 03 · Hindi/Hinglish VO script (paste-ready for ElevenLabs)','',
 'Read calmly, like a documentary narrator, with natural pauses at every comma and full stop. The two English lines are the real recorded words of diver John Volanthen and Adul; keep them in English (a second voice can read them, or the narrator).',
 'Record the lines in order as **one take** if possible. The picture will be re-timed to your audio, so exact pace does not matter. Temporary-voice length: about 275 s of speech.','',
 '---','']
prev=None
for sid,ch,text,lang in SCRIPT:
    if ch!=prev: o+=['',f'**[{CH[ch]}]**','']; prev=ch
    o.append(f'{text}' if lang=='hi' else f'*(English)* {text}')
    o.append('')
o+=['---','','## One-block version (copy everything below into ElevenLabs)','','```']
prev=None; block=[]
for sid,ch,text,lang in SCRIPT:
    if ch!=prev and block: block.append('')
    block.append(text); prev=ch
o+=block+['```','']
open(f'{root}/docs/03_VO_SCRIPT_HINDI.md','w').write('\n'.join(o))
# storyboard
def at(s):
    a=s['at']; return starts[a] if isinstance(a,str) else float(a)
rows=[]; ss=sorted(SHOTS,key=at)
for i,s in enumerate(ss):
    t0=at(s); t1=at(ss[i+1]) if i+1<len(ss) else tl['total']
    s['t0'],s['t1']=round(t0,2),round(t1,2)
json.dump([{k:v for k,v in s.items()} for s in ss],open(f'{root}/production/shots.json','w'),ensure_ascii=False,indent=1)
o=['# 04 · Shot-by-shot storyboard','',f"16:9 · 1920×1080 · 30 fps · running time {tl['total']:.1f} s ({int(tl['total']//60)}:{int(tl['total']%60):02d}) on the temporary VO. Cut points are tied to VO line starts (`production/vo_timeline.json`), so the edit re-times automatically to the final recording.",'',
 'Kinds: **3d** = Blender render · **gfx** = Remotion motion graphics · **3d+gfx** = Blender plate with graphics composited in Remotion.','']
for s in ss:
    o+=[f"### {s['id']} · {s['t0']:.1f}–{s['t1']:.1f} s ({s['t1']-s['t0']:.1f} s) · {s['kind']}",
        f"**Story:** {s['story']}  ",
        f"**Environment:** {s['env']} · **Characters:** {s['chars']}  ",
        f"**Camera:** {s['cam']} · **Lens:** {s['lens']}  ",
        f"**Lighting:** {s['light']}  ",
        f"**Animation:** {s['anim']}  ",
        f"**Sound:** {s['sound']} · **Transition out:** {s['trans']}" + (f"  \n**Graphics:** `{s['gfx']}`" if s.get('gfx') else ''),'']
open(f'{root}/docs/04_STORYBOARD.md','w').write('\n'.join(o))
print('ok', len(ss), 'shots')
