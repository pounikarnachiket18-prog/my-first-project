"""The approved script: one source of truth for narration, subtitles and the shot list.

Each LINE is spoken in its SHOT. Phrases are split with " | " — each phrase is one subtitle
chunk and is synthesised on its own so its timing is exact. `tts` overrides the spoken text
where a spelling helps the Hindi TTS (display text stays readable).
"""

FPS = 30

# (shot, hindi display, english line, extra hold after the line in seconds)
LINES = [
    ("S01_tapri_goa",   "आपने दोस्त से | गोवा ट्रिप की बात की…",
     "You talk about a Goa trip with a friend…", 0.25),
    ("S02_notif_burst", "और अगले दिन, | फ़ोन पर गोवा के | ऐड्स ही ऐड्स!",
     "…and the next day, Goa ads everywhere!", 4.6),           # hold = the burst (reference 2)
    ("S03_listening",   "तो क्या आपका फ़ोन | चुपके से | आपकी बातें सुन रहा है?",
     "So is your phone secretly listening to you?", 0.5),
    ("S04_tapri_scooty", "सोचिए, आप दोस्त के साथ | चाय पी रहे हैं। | दोस्त ने बताया कि वो | नई स्कूटी लेने की | सोच रहा है।",
     "Imagine having chai with a friend, who mentions buying a new scooty.", 0.3),
    ("S05_night_ad",    "उसी रात | आपको स्कूटी का ऐड दिखता है। | आपने तो कभी | सर्च भी नहीं किया!",
     "That night you see a scooty ad. You never even searched for one!", 0.3),
    ("S06_search_empty", "लगता है, | फ़ोन ज़रूर सुन रहा था…",
     "Feels like the phone must have been listening…", 0.5),
    ("S07_app_grid",    "लेकिन रिसर्चर्स ने | हज़ारों ऐप्स जाँचे, | और ऐड्स के लिए | चुपके से रिकॉर्डिंग का | कोई सबूत नहीं मिला।",
     "But researchers tested thousands of apps and found no evidence of secret recording for ads.", 0.4),
    ("S08_tech_towers", "बड़ी टेक कंपनियाँ भी | यही कहती हैं।",
     "Big tech companies say the same.", 0.4),
    ("S09_how",         "तो ऐड को | पता कैसे चला? | असली खेल ये है।",
     "So how did the ad know? Here's the real game.", 0.3),
    ("S10_city_pins",   "आपका फ़ोन जानता है | आप कहाँ हैं, | और किसके साथ हैं।",
     "Your phone knows where you are, and who you're with.", 0.3),
    ("S11_tapri_circle", "दोनों फ़ोन | एक ही टपरी पर थे, | तो सिस्टम समझ गया | कि आप जुड़े हुए हो।",
     "Both phones were at the same tapri, so the system knows you're connected.", 0.3),
    ("S12_friend_search", "दोस्त ने | स्कूटी सर्च की, | तो सिस्टम ने मान लिया | कि शायद आपको भी चाहिए।",
     "Your friend searched for a scooty, so the system assumed you might want one too.", 0.3),
    ("S13_data_web",    "ऊपर से आपकी ब्राउज़िंग, | शॉपिंग, उम्र, | और आप जैसे लोग | क्या खरीदते हैं… | अंदाज़ा डरावना हद तक सही।",
     "Add your browsing, shopping, age and what people like you buy — the guesses get scarily accurate.", 0.4),
    ("S14_twist",       "लेकिन ट्विस्ट ये है: | ऐड्स को आपको सुनने की | ज़रूरत ही नहीं। | वो पहले से इतना जानते हैं | कि अंदाज़ा लगा लें | आप क्या बात करोगे।",
     "The twist: ads don't need to hear you. They already know enough to predict what you'll talk about.", 0.3),
    ("S15_mic_dot",     "और अगर कोई ऐप | माइक इस्तेमाल करे, | तो ज़्यादातर फ़ोन में ऊपर | एक छोटा रंगीन डॉट | दिखता है।",
     "If an app uses the mic, most phones show a small coloured dot at the top.", 0.4),
    ("S16_watching",    "तो वो ऐड | जो आपका मन पढ़ता लगा… | वो सुन नहीं रहा था। | वो बाकी सब | देख रहा था।",
     "That ad that seemed to read your mind wasn't listening. It was watching everything else.", 0.5),
    ("S17_question",    "क्या आपके साथ भी | कभी ऐसा हुआ है?",
     "Has this ever happened to you?", 0.3),
    ("S18_share",       "ये वीडियो | उस दोस्त को भेजो | जिसे लगता है | फ़ोन उसकी बातें सुनता है!",
     "Send this to the friend who thinks their phone is listening!", 1.2),
]

# spelling tweaks for the TTS only (display text is unchanged)
TTS_FIX = {
    "ऐड्स": "ऐड्ज़",
}

LEAD_IN = 0.35          # silence before the first line
PHRASE_GAP = 0.03       # pause between phrases inside a line
COMMA_GAP = 0.10        # extra pause after a phrase ending in , । ? ! …
LINE_GAP = 0.12         # pause between lines (plus the line's hold)

# Palette (sRGB hex) — deliberately unlike the reference (navy / orange / cyan)
PAL = {
    "bg": "#170C28",        # deep plum night
    "ground": "#2B1A47",
    "ground_hi": "#3A2560",
    "clay": "#7E6AA8",      # lilac clay figures
    "clay_dark": "#4C3B72",
    "pink": "#FF3D8B",      # mic / listening
    "mint": "#3DFFC2",      # data / tracking
    "gold": "#FFC14D",      # Goa sunset highlights
    "cream": "#FBF4EA",     # phone screens / cards
    "ink": "#1A1026",
    "lilac_text": "#B9A8DA",
}
