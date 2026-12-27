"""The first officer and the young sailor in Hindi. python3 vo_crew_hi.py -> checks the times against each other, the narrator and the captain, writes vo_officer_hi.txt and vo_sailor_hi.txt"""
import os, re, reel, contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import vo_narrator_hi as nar, vo_captain_hi as cap
F = [('ots', .5, 3.4, 'shout', 'कप्तान! वो सीधा हमारी तरफ़ आ रहा है!'), ('pound', 3.42, 1.25, 'shout', 'जहाज़ टूट रहा है!'), ('drag', 1.85, 3.1, 'shout', 'कप्तान! तूफ़ान हमें पश्चिम में खींच रहा है!'), ('shaken', 2.5, 3.0, 'weak', 'कप्तान...? हम ज़िंदा हैं?'),
('mark', .2, 1.9, 'puzzled', 'यहाँ एक निशान है...'), ('mark', 4.6, 1.3, 'uneasy', 'वीरान टापू।'), ('clasp', .4, 2.5, 'relieved', 'हम बच गए, कप्तान!'), ('tracks', 2.4, 2.1, 'low', 'कप्तान... पैरों के निशान।'), ('stops', 1., 2.9, 'confused', 'निशान... यहीं ख़त्म हो गए।'),
('rears', .8, 2.6, 'whisper', 'ये... पेड़ नहीं है।'), ('climbout', .3, 2.8, 'strain', 'अपना हाथ दो! जल्दी!'), ('again', .7, 4.8, 'out of breath', 'कप्तान... हम यहाँ पहले भी आ चुके हैं।'), ('farhut', 1.6, 2.6, 'uneasy', 'तुम... यहाँ आ चुके हो।')]
Y = [('roughen', .6, 3.9, 'shout', 'कप्तान! उधर देखो! कुछ हो रहा है!'), ('cannonrun', .1, 3.2, 'shout', 'हटो! तोप खुल गई है!'), ('faces', .3, 2.2, 'whisper', 'कप्तान... ऊपर देखो।'), ('land', 1.6, 2.6, 'shout', 'ज़मीन! सामने ज़मीन है!'), ('gasp', .3, 2.1, 'gasp', 'यहाँ कोई आया था!'),
('creatures', .7, 3, 'whisper', 'ये... क्या चीज़ें हैं?'), ('fallen', .6, 3.2, 'relaxed', 'अरे, बस एक गिरा हुआ पेड़ है।'), ('dash', .2, 3.6, 'shout', 'जहाज़! हम आ गए! हम आ गए!'), ('horror', .7, 3.2, 'crying', 'कहाँ गया? हमारा जहाज़ कहाँ गया?'), ('sign', .8, 2.6, 'puzzled', 'इस... तरफ़?'), ('face', .8, 4.6, 'whisper', 'कप्तान... वो टोपी आपकी है।')]
def need(w): return len(re.findall(r'[^\s!?।,]+', w.replace('...', '')))/2.6+.4*len(re.findall(r'\.\.\.(?=.*\w)', w))+.3*len(re.findall(r'[!।?](?= )', w))
if __name__ == '__main__':
    A = [(reel.at(s, d), need(w), w, 9) for s, d, _, w in nar.L]+[(reel.at(s, d), need(w), w, f) for V in (cap.L, F, Y) for s, d, f, _, w in V]; A.sort(); bad = [(a[2], b[2]) for a, b in zip(A, A[1:]) if a[0]+a[1] > b[0]]+[w for t, n, w, f in A if n > f and f < 9]; print(len(A), 'lines; problems:', bad)
    here = os.path.dirname(os.path.abspath(__file__))
    for V, n in ((F, 'officer'), (Y, 'sailor')): open(f'{here}/vo_{n}_hi.txt', 'w').write(' '.join(w for *_, w in V)+'\n\n'+'\n'.join(f'{int(reel.at(s, d)//60)}:{reel.at(s, d)%60:04.1f}  [{t}] {w}' for s, d, _, t, w in V)+'\n'); print(open(f'{here}/vo_{n}_hi.txt').readline())
