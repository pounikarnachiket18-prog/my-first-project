"""copy cut list, map tracks, soundtrack and fonts into the Remotion project"""
import re,json,os,shutil
H=os.path.dirname(os.path.abspath(__file__));V=H+'/../../video';S=eval(re.search(r'SHOTS=(\[.*?\])\n',open(H+'/shots.py').read()).group(1));o=0;d=[]
for n,f in S:d.append({'id':n,'from':o,'len':f});o+=f
json.dump(dict(total=o,shots=d),open(V+'/src/tirupati/cuts.json','w'),indent=1); shutil.copy(H+'/../data/track_s09.json',V+'/src/tirupati/track.json'); print('frames',o,o/30)
if os.path.exists(H+'/../audio/soundtrack.wav'): shutil.copy(H+'/../audio/soundtrack.wav',V+'/public/tirupati/soundtrack.wav')
