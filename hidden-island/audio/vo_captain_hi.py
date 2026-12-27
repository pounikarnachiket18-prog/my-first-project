"""The captain in Hindi: (shot, seconds into it, seconds free, tone, words). python3 vo_captain_hi.py -> checks the times against each other and the narrator, writes vo_captain_hi.txt"""
import os, re, reel, contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import vo_narrator_hi as nar
L = [('north', .3, 2.8, 'calm', 'सीधे उत्तर की ओर चलो।'),
('fight', 1.6, 3.8, 'shout', 'पकड़े रहो! मैं इसे डूबने नहीं दूँगा!'),
('lip', 3.1, .9, 'shout', 'संभलो!'),
('cmpface', .4, 2.4, 'shocked', 'नहीं... ये नहीं हो सकता।'),
('flagwest', 1.15, 2.2, 'shocked', 'हम तो पश्चिम में बह रहे हैं!'),
('run_to', .6, 3.2, 'shout', 'उठो! उठो दोस्त! आँखें खोलो!'),
('orders', .75, 3.4, 'loud', 'सब अपनी जगह संभालो! हमें लकड़ी चाहिए।'),
('mapview', .6, 3.6, 'firm', 'नक़्शा देखो। कोई भी ज़मीन ढूँढो।'),
('navface', .3, 2.4, 'low', 'वीरान...? मगर क्यों?'),
('hole', 2.65, 2.0, 'grim', 'जहाज़ में इतना बड़ा छेद...'),
('order2', .6, 2.3, 'firm', 'छोटी नाव नीचे उतारो।'),
('command', .5, 3.3, 'firm', 'सब साथ रहो। मेरे पीछे आओ।'),
('lookround', 1.8, 3.4, 'whisper', 'कहाँ गए तुम...?'),
('alert_', .4, 3.4, 'low', 'चौकन्ने रहो। यहाँ कुछ गड़बड़ है।'),
('hurry', .1, 5.5, 'quick', 'ऊँचे पेड़ ढूँढो। लकड़ी लो, और निकलो यहाँ से।'),
('uneasy', .2, 4.6, 'low', 'ये टापू अजीब है। कोई... हमें देख रहा है।'),
('sundown', .5, 4.0, 'tired', 'सूरज डूब रहा है। आज रात यहीं रुकेंगे।'),
('watch_order', .4, 4.1, 'firm', 'अब सो जाओ। एक पहरा देगा। दो-दो घंटे।'),
('wakeup', 1.0, 2.9, 'firm', 'उठो सब। आगे बढ़ना है।'),
('chase', .1, 2.2, 'shout', 'भागो! भागो!'),
('passes', .7, 2.5, 'whisper', 'हिलना मत...'),
('pitorder', .4, 3.8, 'loud', 'बस! हमें ये टापू अभी छोड़ना होगा!'),
('console', 2.9, 3.1, 'gentle', 'घबराओ मत। हम रास्ता ढूँढ लेंगे।'),
('back', .4, 2.9, 'firm', 'वो पैरों के निशान ढूँढो।'),
('atdoor', 3.0, 2.6, 'low', 'चलो... अंदर चलते हैं।'),
('found', 3.0, 2.8, 'whisper', 'ये तो... हम हैं।')]
N = [(reel.at(s, d), reel.at(s, d)+len(w.replace('...', '').split())/2.4+.45*w.count('...')+.35*(w.count('।')-1), w) for s, d, _, w in nar.L]
o = []; last = 0
for s, d, free, tone, w in L:
    t = reel.at(s, d); b = re.sub(r'\.\.\.', '', w); need = len(re.findall(r'[^\s!?।,]+', b))/2.6+.4*len(re.findall(r'\.\.\.(?=.*\w)', w))+.3*len(re.findall(r'[!।?](?= )', w)); bad = [x for a, z, x in N if a < t+need and t < z]
    if need > free or t < last or bad: print('CHECK', s, round(need, 1), free, bad)
    last = t+need; o.append(f'{int(t//60)}:{t%60:04.1f}  [{tone}] {w}')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vo_captain_hi.txt'), 'w').write(' '.join(w for *_, w in L)+'\n\n'+'\n'.join(o)+'\n'); print(len(L), 'lines checked')
