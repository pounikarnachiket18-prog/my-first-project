// Voice blocks, word for word from docs/03_VO_SCRIPT_ELEVENLABS.md (approved text; do not edit here).
// at: earliest start in film seconds (storyboard). Each block starts at max(at, previous end + gap).
// When the MP3 exists in ../audio its real length is used; until then the length is estimated from the words.
// key: words shown in yellow in the Hindi captions. Marathi lines (D..) show as subtitles, not word captions.
export type VoBlock = {id: string; lang: "hi" | "mr"; at: number; text: string; key?: string[]};

export const VO: VoBlock[] = [
  {id: "N01", lang: "hi", at: 2.7, text: "सह्याद्रि की इन पहाड़ियों में… हर सुबह एक ट्रेन गुज़रती है।", key: ["ट्रेन"]},
  {id: "N02", lang: "hi", at: 10.1, text: "और ठीक चार बजकर बारह मिनट पर…", key: ["चार", "बारह"]},
  {id: "D01", lang: "mr", at: 15.3, text: "बाळा, वेळेवर जेवण करून घे रे!"},
  {id: "D02", lang: "mr", at: 18.1, text: "ऐकलंस का गं? आपला माधव आला."},
  {id: "N03", lang: "hi", at: 20.0, text: "न स्टेशन, न फाटक, न कोई मोड़… फिर ये तीन हॉर्न, किसके लिए?", key: ["तीन", "हॉर्न"]},
  {id: "N04", lang: "hi", at: 22.3, text: "आदित्य देशमुख। सत्ताईस साल। केशववाडी हॉल्ट पर पहली पोस्टिंग।", key: ["आदित्य", "देशमुख"]},
  {id: "N05", lang: "hi", at: 30.1, text: "पहली रात की ड्यूटी… घड़ी में चार बजकर बारह मिनट।", key: ["चार", "बारह"]},
  {id: "N06", lang: "hi", at: 38.2, text: "अगली सुबह आदित्य ने पॉइंट्समैन बापूराव पाटिल से पूछा। जवाब मिला — ये सात साल से हो रहा है।", key: ["सात"]},
  {id: "N07", lang: "hi", at: 44.1, text: "रजिस्टर में अलग-अलग लोको पायलटों के नाम थे… लेकिन हॉर्न हर बार वही तीन। हर बार पत्थर चार सौ अठारह पर।", key: ["तीन", "अठारह"]},
  {id: "N08", lang: "hi", at: 56.1, text: "अगली रात, पौने चार बजे… आदित्य कोहरे में पटरी के साथ-साथ चल पड़ा।", key: ["कोहरे"]},
  {id: "N09", lang: "hi", at: 66.2, text: "पास ही एक छोटा-सा कोंकणी घर था। खिड़की में एक दिया जल रहा था।", key: ["दिया"]},
  {id: "N10", lang: "hi", at: 73.1, text: "दरवाज़ा खुला… और एक बुज़ुर्ग जोड़ा बाहर आया।", key: ["बुज़ुर्ग"]},
  {id: "N11", lang: "hi", at: 76.0, text: "उनकी आँखें… देख नहीं सकती थीं।", key: ["देख"]},
  {id: "N12", lang: "hi", at: 78.3, text: "माँ ने बताया — उनका बेटा, माधव जाधव, इसी ट्रेन का लोको पायलट था।", key: ["माधव"]},
  {id: "N13", lang: "hi", at: 86.1, text: "सात साल पहले, घने कोहरे में माधव ने पटरी पर एक बड़ी चट्टान देखी। उसने इमरजेंसी ब्रेक लगा दिए।", key: ["चट्टान", "ब्रेक"]},
  {id: "N14", lang: "hi", at: 93.2, text: "ट्रेन रुक गई। बारह सौ यात्री बच गए… लेकिन माधव लौटकर नहीं आया।", key: ["बारह", "सौ"]},
  {id: "N15", lang: "hi", at: 100.2, text: "अगली सुबह, माधव का सबसे करीबी दोस्त निलेश वही ट्रेन चला रहा था। उसने तीन बार हॉर्न बजाया… और माँ ने बेटे को पुकारा।", key: ["निलेश", "तीन"]},
  {id: "N16", lang: "hi", at: 110.1, text: "उस दिन तीन दोस्तों ने एक वादा किया — जो भी महाराष्ट्र एक्सप्रेस चलाएगा, पत्थर चार सौ अठारह पर तीन लंबे हॉर्न बजाएगा।", key: ["वादा"]},
  {id: "N17", lang: "hi", at: 114.4, text: "और हर महीने, उनके नाम एक मनीऑर्डर पहुँचता है।", key: ["मनीऑर्डर"]},
  {id: "N18", lang: "hi", at: 118.1, text: "आदित्य फिर उस घर गया।", key: ["घर"]},
  {id: "D03", lang: "mr", at: 121.2, text: "पण हे तीन मुलं रोज आमच्यासाठी खोटं बोलतात. त्या तीन हॉर्नमध्ये आम्हाला आमचा माधव ऐकू येतो."},
  {id: "D04", lang: "mr", at: 129.2, text: "आमच्या डोळ्यांना दिसत नाही, पण कोणाचं प्रेम खरं आहे हे ओळखायला डोळ्यांची गरज नसते, बाळा."},
  {id: "N19", lang: "hi", at: 136.1, text: "माधव की सातवीं बरसी पर, आदित्य तीनों दोस्तों को लेकर उस घर पहुँचा।", key: ["बरसी"]},
  {id: "D05", lang: "mr", at: 139.2, text: "निलेश…? प्रकाश…? समीर…? तुम्ही तिघं आलात?"},
  {id: "D06", lang: "mr", at: 147.1, text: "माझा माधव तर गेला… पण तुम्ही तिघं मला सोडून जाणार नाही ना?"},
  {id: "D07", lang: "mr", at: 150.1, text: "आई… माधव आमचा मित्र होता. पण तुम्ही आमचेही आई-बाबा आहात."},
  {id: "D08", lang: "mr", at: 153.1, text: "मग आजपासून तुम्ही तिघं आमचे मुलगेच."},
  {id: "D09", lang: "mr", at: 156.1, text: "बाबा, माधव आमच्यासोबत नसला तरी त्याचं कुटुंब आमच्यासोबत आहे."},
  {id: "N20", lang: "hi", at: 160.1, text: "अगली सुबह… चार बजकर बारह मिनट।", key: ["चार", "बारह"]},
  {id: "D10", lang: "mr", at: 169.1, text: "ऐकलंस का गं? आपला माधव आला…"},
  {id: "D11", lang: "mr", at: 171.4, text: "हो… पण आता आपली तीन लेकरं पण आहेत."},
  {id: "D12", lang: "mr", at: 172.6, text: "हो आई… बाबा… आम्ही आहोत ना."},
  {id: "N21", lang: "hi", at: 175.1, text: "माधव ने अपनी जान देकर बारह सौ लोगों की ज़िंदगी बचाई थी। लेकिन जाते-जाते… वह अपने माँ-बाप के लिए तीन बेटे छोड़ गया था।", key: ["तीन", "बेटे"]},
  {id: "N22", lang: "hi", at: 181.1, text: "एक बेटा चला गया था… लेकिन उसके माँ-बाप कभी अकेले नहीं हुए।", key: ["अकेले"]},
  {id: "N23", lang: "hi", at: 185.6, text: "कुछ रिश्ते खून से नहीं… निभाए गए वादों से बनते हैं।", key: ["वादों"]},
];

// Sound effects (our own synthesized files in assets/audio/sfx). at/dur in film seconds.
export const SFX: {file: string; at: number; dur?: number; vol: number; fade?: number}[] = [
  {file: "horn_distant_orig.wav", at: 7.4, vol: 0.5},
  {file: "horn_x3_far.wav", at: 12.3, vol: 0.9},
  {file: "passby_close.wav", at: 19.0, vol: 0.6, fade: 1},
  {file: "approach_pass.wav", at: 33.0, dur: 5, vol: 0.5, fade: 1},
  {file: "horn_x3_far.wav", at: 36.0, vol: 0.85},
  {file: "horn_x3_valley.wav", at: 70.2, vol: 0.85},
  {file: "cab_interior_muffled.wav", at: 86.0, dur: 14, vol: 0.7, fade: 1},
  {file: "cab_interior_loop.wav", at: 100.0, dur: 7, vol: 0.5, fade: 1},
  {file: "horn_x3_near.wav", at: 104.3, vol: 0.9},
  {file: "horn_x3_valley.wav", at: 166.2, vol: 0.9},
  {file: "cab_interior_loop.wav", at: 172.0, dur: 3, vol: 0.4, fade: 0.8},
  {file: "horn_x3_valley.wav", at: 177.0, vol: 0.6},
];
