"""Hindi caption phrases timed to the fitted VO -> remotion/captions_hi.json.
Word times are spread over each sentence's span by spoken length, with a small
extra weight at commas / ellipses where the voice pauses."""
import json, re
LINES = [
 "अगर आपको एक बहुत बड़ा wind turbine blade पहाड़ी सड़क से ऊपर ले जाना है, तो आपको चाहिए एक blade lifter.",
 "लेकिन पहले ही तीखे मोड़ पर blade का सिरा बाहर घूमता है… और सीधा एक घर तोड़ देता है!",
 "तो आप पीछे एक hydraulic arm लगाते हैं, जो blade को आसमान की तरफ़ उठा देता है.",
 "यही है blade lifter.",
 "अब blade छतों के ऊपर से घूमता है, और आप बिना कुछ छुए मोड़ पार कर लेते हैं.",
 "लेकिन खड़ा blade हवा को पाल की तरह पकड़ लेता है… और पूरा truck पलट जाता है!",
 "तो आप blade की जड़ पर एक ring लगाते हैं, जो blade को घुमाकर उसका पतला किनारा हवा की तरफ़ कर देता है.",
 "अब हवा blade के पास से फिसल जाती है, और आप पहियों पर टिके रहते हैं.",
 "और सिरे पर लगा वो spinner? वो गलती नहीं है.",
 "वो हवा नापता है, ताकि पता चले कि blade को कब घुमाना है.",
 "एक बड़ा horn, एक sandwich, और एक oversize का board लगा दो.",
 "असली trucks ऐसे सत्तर मीटर से भी लंबे blades पहाड़ों से होकर ले जाते हैं.",
 "बधाई हो… आपने blade lifter बना लिया!",
]
HL = set("wind turbine blade lifter पहाड़ी तीखे मोड़ सिरा घर तोड़ hydraulic arm आसमान छतों पाल truck पलट ring जड़ पतला किनारा हवा फिसल पहियों spinner गलती नापता horn sandwich oversize board सत्तर मीटर बधाई blades".split())
timing = json.load(open("audio/hindi/timing.json"))
phrases = []
for line, tm in zip(LINES, timing):
    words = line.split()
    clean = [re.sub(r"[.,!?…]+$", "", w) for w in words]
    wt = [len(c) + 2 + (3 if re.search(r"[,…?]$", w) else 0) for w, c in zip(words, clean)]
    s0, s1 = tm["start"] + 0.05, tm["end"] - 0.1
    tot = sum(wt); acc = 0; times = []
    for x in wt:
        times.append(round(s0 + (s1 - s0) * acc / tot, 3)); acc += x
    # phrases of up to 3 words, broken after a pause mark
    cur = []
    def flush(end):
        if cur:
            phrases.append(dict(start=cur[0]["t"], end=end, words=list(cur))); cur.clear()
    for i, (w, c) in enumerate(zip(words, clean)):
        cur.append(dict(w=c + ("?" if w.endswith("?") else "!" if w.endswith("!") else ""), t=times[i],
                        hl=any(h in c for h in HL) and len(c) > 1))
        if len(cur) == 3 or re.search(r"[,…?]$", w):
            nxt = times[i + 1] if i + 1 < len(words) else tm["end"] + 0.15
            flush(nxt)
    flush(tm["end"] + 0.15)
# close any overlap: each phrase ends where the next starts
for a, b in zip(phrases, phrases[1:]):
    a["end"] = min(a["end"], b["start"])
json.dump(phrases, open("remotion/captions_hi.json", "w"), ensure_ascii=False, indent=0)
print(len(phrases), "phrases")
for p in phrases[:6]: print(p["start"], " ".join(w["w"] for w in p["words"]))
