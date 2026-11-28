"""v2 script, the single source of truth for narration, subtitles and the shot list.

HypoExplained style: calm, clear, Hinglish. Subtitles are Roman script ("show"); the TTS reads
Devanagari ("say"), because the Hindi voice can't pronounce Roman Hinglish. Phrases are split with
" | " (same count in both) and synthesised one by one, so the subtitle timing is exact.
"""

FPS = 24

# (shot, show (Roman Hinglish), say (TTS text), extra hold after the line in s[, lang])
LINES = [
    # --- HOOK -------------------------------------------------------------------------------
    ("S1a_cafe_wide",
     "Kal shaam aapne dost se | Goa trip ki baat ki.",
     "कल शाम आपने दोस्त से | गोवा ट्रिप की बात की।", 0.35),
    ("S1b_cafe_macro",
     "Phone table par pada tha. | Screen band.",
     "फ़ोन टेबल पर पड़ा था। | स्क्रीन बंद।", 0.45),
    ("S1c_bedside_overhead",
     "Aur agli subah… | Goa flights ka ad.",
     "और अगली सुबह, | गोवा फ़्लाइट्स का ऐड।", 0.9),
    ("S1d_notif_ecu",
     "Toh kya aapka phone | sach mein sun raha tha?",
     "तो क्या आपका फ़ोन | सच में सुन रहा था?", 0.5),
    # --- BODY 1: the microphone ----------------------------------------------------------------
    ("S2a_port_track",
     "Jawab phone ke andar hai. | Neeche ek chhota sa ched — | awaaz yahin se andar jaati hai.",
     "जवाब फ़ोन के अंदर है। | नीचे एक छोटा सा छेद, | आवाज़ यहीं से अंदर जाती है।", 0.3),
    ("S2b_mems_orbit",
     "Andar hai ek MEMS microphone — | chawal ke daane se bhi chhota.",
     "अंदर है एक मेम्स माइक्रोफ़ोन, | चावल के दाने से भी छोटा।", 0.4),
    # --- BODY 2: sound to numbers --------------------------------------------------------------
    ("S3a_diaphragm",
     "Awaaz asal mein | hawa ka dabaav hai. | Ek patli membrane | us dabaav se hilti hai.",
     "आवाज़ असल में | हवा का दबाव है। | एक पतली मेम्ब्रेन | उस दबाव से हिलती है।", 0.3),
    ("S3b_sampling",
     "Ye hilna ban jaata hai | electrical signal, | jise chip ek second mein | hazaaron baar naapti hai. | Aapki awaaz — ab sirf numbers.",
     "ये हिलना बन जाता है | इलेक्ट्रिकल सिग्नल, | जिसे चिप एक सेकंड में | हज़ारों बार नापती है। | आपकी आवाज़, अब सिर्फ़ नंबर्स।", 0.4),
    # --- BODY 3: permission and wake word -----------------------------------------------------
    ("S4a_permission",
     "Lekin ye numbers | har app ko nahi milte. | App ko permission chahiye, | aur mic chalte hi | upar ek indicator jalta hai.",
     "लेकिन ये नंबर्स | हर ऐप को नहीं मिलते। | ऐप को परमिशन चाहिए, | और माइक चलते ही | ऊपर एक इंडिकेटर जलता है।", 0.3),
    ("S4b_wakeword",
     "Voice assistant ka chip | bas kuch second ki awaaz | yaad rakhta hai, | baar-baar mitaata hai, | aur sirf wake word par jaagta hai.",
     "वॉइस असिस्टेंट का चिप | बस कुछ सेकंड की आवाज़ | याद रखता है, | बार-बार मिटाता है, | और सिर्फ़ वेक वर्ड पर जागता है।", 0.4),
    # --- BODY 4: where the ad really came from --------------------------------------------------
    ("S5a_hall_crane",
     "Toh ad aaya kahan se? | Aapki location. | Aapki searches. | Browsing history.",
     "तो ऐड आया कहाँ से? | आपकी लोकेशन। | आपकी सर्चेज़। | ब्राउज़िंग हिस्ट्री।", 0.2),
    ("S5b_cards_track",
     "Aur aap kiske paas | baithe the.",
     "और आप किसके पास | बैठे थे।", 0.3),
    ("S5c_auction",
     "Ye sab ek ad auction mein jaata hai, | aur second se bhi kam mein | tay hota hai | ki aapko kaunsa ad dikhega.",
     "ये सब एक ऐड ऑक्शन में जाता है, | और सेकंड से भी कम में | तय होता है | कि आपको कौन सा ऐड दिखेगा।", 0.4),
    # --- BODY 5: the experiment -------------------------------------------------------------
    ("S6a_lab",
     "2018 mein researchers ne | 17,000 se zyada apps test kiye. | Chupke se recording ka | koi saboot nahi mila.",
     "दो हज़ार अठारह में रिसर्चर्स ने | सत्रह हज़ार से ज़्यादा ऐप्स टेस्ट किए। | चुपके से रिकॉर्डिंग का | कोई सबूत नहीं मिला।", 0.4),
    ("S6b_gallery",
     "Aur din bhar hum | sainkdon ads dekhte hain — | yaad sirf wahi rehta hai | jo baat se match kare.",
     "और दिन भर हम | सैकड़ों ऐड्स देखते हैं, | याद सिर्फ़ वही रहता है | जो बात से मैच करे।", 0.4),
    # --- REVEAL + TAKEAWAY ----------------------------------------------------------------
    ("S7a_reveal",
     "Asal mein, usi din | aapke dost ne Goa search kiya tha. | Aap dono ek hi jagah the, | ek hi Wi-Fi par.",
     "असल में, उसी दिन | आपके दोस्त ने गोवा सर्च किया था। | आप दोनों एक ही जगह थे, | एक ही वाई-फ़ाई पर।", 0.5),
    ("S7b_close",
     "Aapka phone sunta nahi. | Use sunne ki zaroorat hi nahi.",
     "आपका फ़ोन सुनता नहीं। | उसे सुनने की ज़रूरत ही नहीं।", 0.9),
    # --- CALL TO ACTION ---------------------------------------------------------------------
    ("S7c_endcard",
     "Follow HypoExplained for more.",
     "Follow Hypo Explained for more.", 1.4, "en-us"),
]

LEAD_IN = 0.6
PHRASE_GAP = 0.04
COMMA_GAP = 0.10
LINE_GAP = 0.16
