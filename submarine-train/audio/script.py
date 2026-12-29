"""The submarine that blew up a train (USS Barb, 23 July 1945), about 70 s, 9:16. Film order: (voice, tone, words, pause after in s). python3 script.py -> times it and writes one paste-ready text per voice."""
import re, os
N, C, F, Y = 'narrator', 'captain', 'officer', 'sailor'
L = [(N, 'whisper', 'Ben के पास... सिर्फ़ कुछ सेकंड थे।', .3), (N, '', 'ये एक सच्ची घटना पर आधारित है।', .4),
(N, '', 'उन्नीस सौ पैंतालीस। ये trains दुश्मन के सैनिक और हथियार... जापान के बाक़ी हिस्सों तक पहुँचाती थीं।', .3),
(C, 'grim', 'इन्हें रोकना होगा! पर submarine से train... कैसे?', .4), (N, 'low', 'सब चुप। तभी Ben ने मेज़ पर रखा... एक अख़रोट।', .3),
(Y, 'eager', 'बचपन में मैं इन्हें पटरी के नीचे रखता था... train ख़ुद तोड़ देती थी!', .2), (Y, 'sly', 'तो bomb भी... train ख़ुद फोड़ेगी!', .5),
(N, 'low', 'आधी रात। आठ sailors नावों में उतरे।', .2), (C, 'low', 'पकड़े गए... तो मैं बचाने नहीं आ पाऊँगा।', .5), (N, 'low', 'वो खोद ही रहे थे... कि तभी...', .2), (F, 'whispered shout', 'Train आ रही है! छुप जाओ!', .8),
(N, 'whisper', 'Driver ने बाहर झाँका... ठीक Ben के ऊपर।', .8), (N, '', 'Train निकल गई। पर bomb का आख़िरी तार... अभी बाक़ी था।', .2), (F, 'shout', 'Ben! भागो!', .1), (Y, 'strained', 'बस... एक तार!', .5),
(N, '', 'तार जुड़ा... और दूसरी train आ गई।', .2), (C, 'shout', 'चप्पू चलाओ! तेज़! और तेज़!', 3.2), (C, 'counting, worried', 'पाँच... छह... सात...', 1.1), (Y, 'laughing', 'आठ, कप्तान!', .5),
(N, 'warm', 'और submarine के झंडे पर... एक train भी बन गई।', .3), (N, '', 'ऐसी और कहानियों के लिए follow कीजिए Just KnowIt।', .6)]
def need(w): return len(re.findall(r'[^\s!?।,]+', w.replace('...', '')))/2.6+.4*len(re.findall(r'\.\.\.(?=.*\w)', w))+.3*len(re.findall(r'[!।?](?= )', w))
if __name__ == '__main__':
    t = 0; h = os.path.dirname(os.path.abspath(__file__))
    for v, k, w, p in L: d = need(w); print(f'{t:5.1f}-{t+d:5.1f} {v:9s}{w}'); t += d+p
    print('total', round(t, 1))
    for v in (N, C, F, Y): open(f'{h}/{v}.txt', 'w').write(' '.join(w for q, _, w, _ in L if q == v)+'\n')
