# Voiceover

- `vo_raw.mp3`: the user's ElevenLabs export (80.9 s). It holds the script twice by mistake.
- Final VO = `vo_raw.mp3` trimmed at 41.215 s (35 ms fade-out), i.e. the first take (0–39.93 s), its natural
  0.4 s pause, and the first word of the second take, "ज़्यादातर" (40.34–41.21 s), so the reel ends on the word it
  starts with and loops. Written to `video/public/tata/vo.wav`:

      ffmpeg -i vo_raw.mp3 -af "atrim=0:41.215,afade=t=out:st=41.18:d=0.035" -ar 48000 -ac 1 ../../video/public/tata/vo.wav

Sentence timings (s, from silence detection) used for the cuts in `video/src/tata/timeline.ts`:
0.06 ज़्यादातर… · 4.01 चलिए जानते हैं · 5.29 क्योंकि… · 9.43 भारत में… · 16.00 इसे बराबर बाँटें… · 20.09 उस एक्सल पर…
· 25.16 डुअल टायर… · 28.51 और हर टायर… · 32.49 कुछ ट्रकों में… (चौड़ा at 34.3) · 36.35 मकसद एक ही है… · 40.34 ज़्यादातर (end)
