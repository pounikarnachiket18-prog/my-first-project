"""90 s Indian-context narration (Hinglish). Same format as narration_script.py.

Science checks
  * Rotation speed = 1,674 km/h x cos(latitude): equator ~1,670 km/h, New Delhi (28.6 N) ~1,470 km/h, Mumbai (19 N) ~1,580 km/h.
  * Without rotation one solar day lasts one year: about six months of day, then six months of night.
"""
from narration_script import LINES as L50

_by = {l["id"]: l for l in L50}


def _re(line_id, start, end):
    l = dict(_by[line_id]); l["start"] = start; l["end"] = end
    return l


LINES = [
    _re("hook", 0.35, 4.6),
    {
        "id": "delhi", "start": 5.0, "end": 11.6, "accent": "#ffb347",
        "tokens": [
            ("Ek", "एक"), ("normal", "नॉर्मल"), ("subah...", "सुबह", {"pause": 0.2}),
            ("New", "न्यू", {"emph": True}), ("Delhi.", "दिल्ली", {"emph": True, "pause": 0.2}),
            ("India", "इंडिया", {"emph": True}), ("Gate", "गेट", {"emph": True}), ("pe", "पे"), ("joggers,", "जॉगर्स,"),
            ("Kartavya", "कर्तव्य"), ("Path", "पथ"), ("pe", "पे"), ("traffic,", "ट्रैफ़िक,"),
            ("aur", "और"), ("Sansad", "संसद", {"emph": True}), ("Bhavan", "भवन", {"emph": True}),
            ("mein", "में"), ("ek", "एक"), ("aur", "और"), ("busy", "बिज़ी"), ("din.", "दिन"),
        ],
    },
    {
        "id": "speed", "start": 12.0, "end": 19.4, "accent": "#ffc24a",
        "tokens": [
            ("Lekin", "लेकिन"), ("hum", "हम"), ("sab", "सब"), ("ek", "एक"),
            ("invisible", "इनविज़िबल", {"emph": True}), ("speed", "स्पीड", {"emph": True}),
            ("par", "पर"), ("travel", "ट्रैवल"), ("kar", "कर"), ("rahe", "रहे"), ("hain...", "हैं", {"pause": 0.2}),
            ("Delhi", "दिल्ली"), ("mein", "में"), ("lagbhag", "लगभग"), ("1,470,", "चौदह सौ सत्तर,", {"emph": True}),
            ("aur", "और"), ("equator", "इक्वेटर"), ("par", "पर"), ("1,670", "सोलह सौ सत्तर", {"emph": True}),
            ("kilometres", "किलोमीटर्स", {"emph": True}), ("per", "पर", {"emph": True}), ("hour!", "आवर!", {"emph": True}),
        ],
    },
    _re("inertia", 19.8, 27.4),
    {
        "id": "delhistorm", "start": 27.9, "end": 35.3, "accent": "#ff6a3d",
        "tokens": [
            ("Kartavya", "कर्तव्य"), ("Path", "पथ"), ("par", "पर"),
            ("gaadiyan", "गाड़ियाँ"), ("khilaunon", "खिलौनों", {"emph": True}), ("ki", "की"), ("tarah", "तरह"),
            ("udengi,", "उड़ेंगी,", {"emph": True, "pause": 0.15}),
            ("aur", "और"), ("dhool", "धूल", {"emph": True}), ("ki", "की"), ("ek", "एक"), ("deewar", "दीवार", {"emph": True}),
            ("Sansad", "संसद"), ("Bhavan", "भवन"), ("ko", "को"), ("poori", "पूरी"), ("tarah", "तरह"),
            ("dhak", "ढक"), ("legi!", "लेगी!"),
        ],
    },
    _re("destruction", 35.7, 43.3),
    _re("yearday", 43.7, 52.3),
    _re("twist", 52.6, 59.4),
    {
        "id": "delhiextreme", "start": 59.8, "end": 68.2, "accent": "#ffd36b",
        "tokens": [
            ("Delhi", "दिल्ली"), ("mein", "में"), ("mahino", "महीनों", {"emph": True}), ("tak", "तक"),
            ("suraj", "सूरज", {"emph": True}), ("dhalega", "ढलेगा"), ("hi", "ही"), ("nahi...", "नहीं", {"pause": 0.25}),
            ("aur", "और"), ("phir", "फिर"), ("aayegi", "आएगी"), ("lambi", "लंबी", {"emph": True, "accent": "#8fd8ff"}),
            ("raat,", "रात,", {"emph": True, "accent": "#8fd8ff"}),
            ("jab", "जब"), ("India", "इंडिया"), ("Gate", "गेट"), ("bhi", "भी"),
            ("barf", "बर्फ़", {"emph": True, "accent": "#8fd8ff"}), ("mein", "में"), ("dhak", "ढक"), ("jaayega.", "जाएगा"),
        ],
    },
    _re("ending", 68.7, 74.6),
    {
        "id": "cta", "start": 75.2, "end": 83.4, "accent": "#ffe08a",
        "tokens": [
            ("India", "इंडिया"), ("Gate", "गेट"), ("se", "से"), ("Marine", "मरीन"), ("Drive", "ड्राइव"), ("tak,", "तक,"),
            ("har", "हर"), ("sunrise", "सनराइज़", {"emph": True}), ("isi", "इसी"),
            ("ghoomti", "घूमती", {"emph": True}), ("hui", "हुई"), ("Earth", "अर्थ", {"emph": True}), ("ka", "का"),
            ("gift", "गिफ़्ट", {"emph": True}), ("hai.", "है", {"pause": 0.3}),
            ("Aur", "और"), ("aise", "ऐसे"), ("hi", "ही"), ("'What", "व्हाट", {"emph": True}), ("If'", "इफ़", {"emph": True}),
            ("ke", "के"), ("liye...", "लिए", {"pause": 0.1}), ("follow", "फ़ॉलो", {"emph": True}), ("karo!", "करो!"),
        ],
    },
]
