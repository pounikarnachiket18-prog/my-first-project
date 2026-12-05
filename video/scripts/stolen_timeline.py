"""
Timeline for the JUST KNOW IT reel "Phone chori ho gaya?" (src/stolen).

Each beat has the line the narrator says (vo) and the on-screen caption (cap).
In captions, {braces} mark the highlighted keyword pill.

Without a voiceover, beat lengths are estimated from a Hinglish speaking rate.
With a voiceover MP3 (public/stolen/vo.mp3), run with --align to transcribe it
(faster-whisper, word timestamps) and snap every beat to the real speech.

    python3 scripts/stolen_timeline.py            # estimated timing
    python3 scripts/stolen_timeline.py --align    # timing from public/stolen/vo.mp3
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src/stolen/timeline.json"
VO = ROOT / "public/stolen/vo.mp3"

BEATS = [
    ("hook", "Phone chori ho gaya? Ghabrao mat.",
     "Phone {chori} ho gaya? Ghabrao mat."),
    ("brick", "Bas teen steps, aur chor ke liye aapka phone sirf ek dabba ban jaayega.",
     "Bas {3 steps}, aur chor ke liye aapka phone sirf ek {dabba} ban jaayega."),
    ("s1", "Step one. Turant SIM block karwao, aur same number ki nayi SIM lo. Aapke OTP, UPI, bank, sab isi number pe hain.",
     "Step {one.} Turant {SIM block} karwao, aur same number ki {nayi SIM} lo. Aapke {OTP,} {UPI,} {bank,} sab isi number pe hain."),
    ("s2", "Step two. Police complaint karo, online bhi hoti hai. Complaint number sambhaal ke rakhna.",
     "Step {two.} {Police complaint} karo, {online} bhi hoti hai. {Complaint number} sambhaal ke rakhna."),
    ("s3", "Aur step three, sabse important. Sanchar Saathi portal kholo, Block Lost or Stolen Mobile chuno, IMEI aur complaint number daalo, aur submit.",
     "Aur step {three,} sabse {important.} {Sanchar Saathi} portal kholo, {Block Lost/Stolen Mobile} chuno, {IMEI} aur complaint number daalo, aur {submit.}"),
    ("inside", "Ab andar dekho. Aapka IMEI ek central list mein chala jaata hai, jo desh ke har network ke paas hai. Ab chor koi bhi SIM daale, network nahi milega.",
     "Ab {andar} dekho. Aapka IMEI ek {central list} mein chala jaata hai, jo desh ke {har network} ke paas hai. Ab chor koi bhi {SIM} daale, {network nahi} milega."),
    ("trace", "Aur koi use chalaaye, toh khabar police tak pahunch jaati hai.",
     "Aur koi use {chalaaye,} toh khabar {police} tak pahunch jaati hai."),
    ("unblock", "Phone mil gaya? Usi portal se unblock kar do.",
     "Phone {mil gaya?} Usi portal se {unblock} kar do."),
    ("tip", "Isliye abhi star hash zero six hash dial karo, aur apna IMEI note kar lo. Complaint mein yahi sabse pehle lagta hai.",
     "Isliye abhi {*#06#} dial karo, aur apna {IMEI note} kar lo. Complaint mein yahi {sabse pehle} lagta hai."),
    ("outro", "Save karo, family ko bhejo. Follow karo Just Know It.",
     "{Save} karo, {family} ko bhejo. Follow karo {JUST KNOW IT.}"),
]

# Extra hold after a beat so its visual payoff can land before the next cut.
PAD_AFTER = {"hook": 0.35, "brick": 0.5, "s1": 0.5, "s2": 0.4, "s3": 1.3, "inside": 0.8, "trace": 0.5, "unblock": 0.7, "tip": 0.6, "outro": 2.4}
WORDS_PER_SEC = 3.1
GAP = 0.25


def cap_tokens(cap: str):
    """Split a caption into tokens; a {braced group} is one highlighted token."""
    out = []
    for m in re.finditer(r"\{([^}]*)\}|(\S+)", cap):
        if m.group(1) is not None:
            out.append({"w": m.group(1), "hl": True})
        else:
            out.append({"w": m.group(2), "hl": False})
    return out


def weight(tok):
    w = len(tok["w"]) + 3
    if re.search(r"[.?!,:]$", tok["w"]):
        w += 6
    return w


def spread(tokens, t0, t1):
    total = sum(weight(t) for t in tokens)
    t = t0
    for tok in tokens:
        tok["t"] = round(t, 3)
        t += (t1 - t0) * weight(tok) / total


def estimate():
    beats, t = [], 0.3
    for bid, vo, cap in BEATS:
        n = len(vo.split())
        speak = n / WORDS_PER_SEC + vo.count(".") * 0.18 + vo.count(",") * 0.1
        toks = cap_tokens(cap)
        spread(toks, t, t + speak)
        end = t + speak + PAD_AFTER[bid]
        beats.append({"id": bid, "start": round(t, 3), "speechEnd": round(t + speak, 3), "end": round(end, 3), "vo": vo, "words": toks})
        t = end + GAP
    return beats


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def align():
    """Snap beats to the recorded VO using whisper word timestamps."""
    from faster_whisper import WhisperModel

    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(str(VO), language="hi", word_timestamps=True, initial_prompt=" ".join(b[1] for b in BEATS))
    heard = [(norm(w.word), w.start, w.end) for s in segs for w in s.words]
    heard = [h for h in heard if h[0]]
    beats, hi = [], 0
    for bid, vo, cap in BEATS:
        target = [norm(w) for w in vo.split()]
        # greedy forward match of this beat's words in the transcript
        times = []
        for w in target:
            for k in range(hi, min(hi + 8, len(heard))):
                if heard[k][0][:4] == w[:4] or heard[k][0] in w or w in heard[k][0]:
                    times.append((heard[k][1], heard[k][2]))
                    hi = k + 1
                    break
        if not times:
            raise SystemExit(f"could not align beat {bid}")
        t0, t1 = times[0][0], times[-1][1]
        toks = cap_tokens(cap)
        spread(toks, t0, t1)
        beats.append({"id": bid, "start": round(t0, 3), "speechEnd": round(t1, 3), "end": 0.0, "vo": vo, "words": toks})
    for i, b in enumerate(beats):
        nxt = beats[i + 1]["start"] - 0.05 if i + 1 < len(beats) else b["speechEnd"] + PAD_AFTER["outro"]
        b["end"] = round(nxt, 3)
    return beats


if __name__ == "__main__":
    beats = align() if "--align" in sys.argv else estimate()
    total = beats[-1]["end"] + 0.2
    data = {"fps": 30, "duration": round(total, 3), "hasVO": "--align" in sys.argv, "beats": beats}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    print(f"{len(beats)} beats, {total:.1f}s -> {OUT.relative_to(ROOT)}")
    for b in beats:
        print(f"  {b['id']:8s} {b['start']:6.2f} – {b['end']:6.2f}")
