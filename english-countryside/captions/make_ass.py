"""Hinglish captions (white, key words in *yellow*). Times are seconds in the 100 s film.
usage: make_ass.py OUT.ass          9:16, 100 s film
       make_ass.py OUT.ass wide     16:9, two-minute film: one line each, moved along by the added scenes"""
import json, os, re, sys
WIDE = sys.argv[2:] == ["wide"]
def starts(name):             # where each scene begins, in played seconds
    f = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "remotion", "src", name))); k = f["fps"]/f["film"]["playFps"]; t = 0; r = {}
    for s in f["film"]["scenes"]: r[s["n"]] = t; t += s["seconds"]*k
    return r
LOW, MID = 1440, 800          # normal line, and the line used while the heart fills the lower half
C = [
(1.27, 2.60, "*Henry* ne ek saath"), (2.60, 4.25, "*6000 ped* laga diye…"),
(5.76, 7.00, "lekin beech mein"), (7.00, 8.35, "ek jagah *khaali* chhod di"),
(8.72, 10.95, "aur uski wajah bahut|*khoobsurat* thi"),
(11.28, 12.05, "*Henry*,"), (12.05, 14.40, "England ke ek|*seedhe-saade kisaan*"),
(14.57, 15.38, "aur *Emily*,"), (15.38, 17.00, "unki *poori duniya*"),
(18.43, 20.42, "*33 saal* ka saath"), (20.75, 22.70, "aur har subah,|*do cup chai*"),
(22.86, 24.42, "phir *1995* mein"), (24.42, 25.30, "ek din *achanak*"), (25.57, 26.65, "*Emily* guzar gayin"),
(27.25, 28.30, "aur table par reh gaya"), (28.55, 29.90, "bas *ek cup*"),
(31.00, 31.95, "kuch mahine baad"), (31.95, 33.75, "Henry ne ek|*khaali khet* chuna"),
(33.78, 34.98, "aur *doston* ke saath milkar"), (34.98, 36.62, "oak ka *pehla paudha* lagaya"),
(36.62, 37.25, "phir *doosra*"), (37.25, 38.25, "phir *teesra*…"), (38.33, 39.20, "aur dheere-dheere"), (39.35, 40.50, "poore *6000*"),
(40.70, 42.10, "ek *dost* ne|pyaar se poocha"), (42.24, 44.25, "“Henry, beech mein ye|*jagah* reh gayi kya?”"),
(44.38, 45.75, "Henry *muskuraye*|aur bole"), (45.93, 46.30, "“*Nahi*,"), (46.42, 47.95, "ye jagah *kisi ke liye* hai”"),
(48.05, 49.60, "unhone us jagah ke|chaaron taraf"), (49.60, 50.85, "*ghani jhaadiyan* lagayi"),
(50.85, 52.20, "andar *daffodils* ke phool"), (52.20, 53.42, "aur ek chhoti si *bench*"),
(53.42, 54.40, "ye *kiske liye* thi"), (54.40, 56.40, "ye bas unka *parivaar*|jaanta tha"),
(56.70, 57.80, "*saal* guzarte gaye"), (58.02, 59.48, "ped pehle *ghutnon* tak aaye"), (59.57, 60.40, "phir *kandhon* tak"), (60.52, 62.30, "aur phir *aasmaan* ko|chhoone lage"),
(62.68, 63.85, "*sadak* se dekhne par"), (63.85, 65.60, "wo bas ek *aam sa jungle*|lagta tha"),
(65.60, 66.50, "uska *raaz* to"), (66.50, 68.00, "sirf *aasmaan* ko pata tha"),
(68.08, 69.45, "phir *2012* mein"), (69.45, 71.20, "ek *hot air balloon*|wahan se guzra"),
(71.48, 72.60, "*pilot* ne neeche dekha…"), (72.80, 74.30, "aur bas *dekhti* reh gayin"),
(75.63, 77.40, "6000 pedon ke beech…"), (77.58, 78.35, "ek *dil*"),
(78.43, 79.55, "aur us dil ki *nok*", MID), (79.58, 81.15, "theek us *pahaadi*|ki taraf thi", MID), (81.15, 83.15, "jahan *Emily* ka|bachpan beeta tha", MID),
(83.72, 84.42, "*aaj bhi*,"), (84.42, 85.75, "jab wahan *phool* khilte hain"), (85.83, 87.75, "Henry usi *bench* par|aakar baithte hain"), (87.90, 89.75, "aur us *pahaadi* ko|dekhte rehte hain"),
(90.29, 91.05, "kyunki wo jagah"), (91.05, 92.65, "kabhi *khaali* thi hi nahi"), (92.80, 94.55, "wo hamesha se|*Emily* ki thi"),
(94.70, 96.15, "kya aapki *zindagi* mein bhi"), (96.15, 97.90, "koi *aisa* hai?"),
]
ts = lambda t: f"{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}"
H = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Poppins ExtraBold,94,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
if WIDE:
    A, B = starts("film.json"), starts("film_long.json")
    LATE = {42.24: .06, 44.38: .26, 45.93: .34, 46.42: .44, 62.68: .14, 63.85: .14, 65.60: .29, 66.50: .31}      # lines spoken a little slower in this cut (measured against its narration stem)
    def move(a, b): n = max((n for n in A if A[n] <= a+.05)); d = B[n]-A[n]+LATE.get(a, 0); return a+d, b+d
    C = [(*move(a, b), s.replace("|", " ")) for a, b, s, *_ in C]
    H = H.replace("PlayResX: 1080", "PlayResX: 1920").replace("PlayResY: 1920", "PlayResY: 1080").replace("ExtraBold,94,", "ExtraBold,84,").replace(",1,7,3,5,", ",1,5,2,5,")
X, LOW = (960, 965) if WIDE else (540, LOW)
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write(H); last = 0
    for a, b, s, *y in C:
        assert a >= last-1e-6 and b > a, (a, b, s); last = b
        s = re.sub(r"\*(.+?)\*", r"{\\1c&H1ED2FF&}\1{\\1c&HFFFFFF&}", s).replace("|", r"\N")
        f.write(f"Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{{\\pos({X},{y[0] if y else LOW})\\fad(60,50)\\fscx88\\fscy88\\t(0,110,\\fscx100\\fscy100)}}{s}\n")
print(len(C), "captions")
