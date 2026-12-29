"""The submarine that blew up a train (USS Barb, 23 July 1945), about 70 s, 9:16. Film order: (voice, tone, words, pause after in s). python3 script.py -> times it and writes one paste-ready text per voice."""
import re, os
N, C, F, Y = 'narrator', 'captain', 'officer', 'sailor'
L = [(N, 'hook', 'एक submarine ने... train उड़ा दी!', .5), (N, '', 'सुनने में नामुमकिन लगता है, लेकिन ये सच में हुआ था।', .4),
(N, '', 'साल उन्नीस सौ पैंतालीस। एक American submarine, दुश्मन के जहाज़ ढूँढ रही थी।', .3), (N, '', 'लेकिन समंदर ख़ाली था। तभी captain को किनारे पर दिखी... एक train।', .3),
(C, 'sly', 'जहाज़ नहीं मिला? तो train ही सही!', .4), (N, '', 'पर कैसे? एक sailor को बचपन की शरारत याद आई। वो पटरी के नीचे अख़रोट रखता था... और train उन्हें तोड़ देती थी।', .3),
(Y, 'excited', 'कप्तान! इस बार अख़रोट नहीं... bomb रखेंगे!', .5), (N, 'low', 'आधी रात। आठ sailors छोटी नावों में निकले। कोई रोशनी नहीं... कोई आवाज़ नहीं।', .4),
(N, 'low', 'वो पटरी के नीचे गड्ढा खोद ही रहे थे... कि तभी...', .2), (F, 'whispered shout', 'Train आ रही है! छुप जाओ!', 1.2),
(N, '', 'Train बिल्कुल पास से निकल गई। उन्होंने काम पूरा किया, और नावों की तरफ़ भागे।', .3), (N, '', 'वो अभी समंदर में ही थे... कि दूसरी train आ गई।', .2),
(C, 'shout', 'चप्पू चलाओ! तेज़! और तेज़!', 2.2), (N, '', 'एक धमाका... और पूरी train हवा में!', .5), (N, 'warm', 'आठ गए थे... और आठों ज़िंदा लौट आए।', .4),
(N, '', 'और submarine के झंडे पर, जहाज़ों के साथ... एक train भी बन गई।', .4), (N, '', 'ऐसी और कहानियों के लिए, follow कीजिए... Just KnowIt।', .6)]
def need(w): return len(re.findall(r'[^\s!?।,]+', w.replace('...', '')))/2.6+.4*len(re.findall(r'\.\.\.(?=.*\w)', w))+.3*len(re.findall(r'[!।?](?= )', w))
if __name__ == '__main__':
    t = 0; h = os.path.dirname(os.path.abspath(__file__))
    for v, k, w, p in L: d = need(w); print(f'{t:5.1f}-{t+d:5.1f} {v:9s}{w}'); t += d+p
    print('total', round(t, 1))
    for v in (N, C, F, Y): open(f'{h}/{v}.txt', 'w').write(' '.join(w for q, _, w, _ in L if q == v)+'\n')
