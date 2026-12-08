# JUST KNOW IT × vox-motion-graphics — "Phone chori ho gaya?" (paper-diorama)

Ready-to-run plan for the `vox-motion-graphics` skill. Blocked on Higgsfield
credits (balance 0 on 2026-12-08). Estimated spend: 6 × seedance_2_0 720p
(45 cr) = 270 cr + 6 voice takes + subtitles ≈ 280–300 credits.

- Style: paper-diorama documentary, style key `0561c26f-ad53-44da-815d-a8796d32d864`
- 9:16, 6 blocks × 10 s = 60 s, seedance_2_0, genre noir, native SFX on
- Through-line object: a paper cut-out smartphone with a burnt-orange IMEI tag,
  snatched in block 1, chained/locked step by step, crushed into a "DABBA" box at the end
- Voice: Hinglish narration. Either a Higgsfield voice (text2speech_v2 / elevenlabs
  variant) or the user's own ElevenLabs take, cut into six ~9 s pieces
- Branding: JUST KNOW IT logo bug + end card added locally after assembly

## Script (Hinglish, ~9 s per block)

1. Phone chori ho gaya? Ghabrao mat. Bharat mein pachaas lakh se zyada chori aur khoye phone block ho chuke hain, aur iske sirf teen steps hain.
2. Step one. Turant SIM block karwao aur same number ki nayi SIM lo, kyunki OTP, UPI aur bank, sab usi number pe chalte hain.
3. Step two. Police complaint darj karo, online bhi ho jaati hai. Complaint number sambhaal ke rakho, aage yahi kaam aayega.
4. Step three. Sanchar Saathi portal pe IMEI aur complaint number daalo, aur aapka phone desh ke har network ki blacklist mein chala jaata hai.
5. Ab chor koi bhi SIM daale, network nahi milega, aur khabar police tak pahunchti hai. Sirf July mein sattattar hazaar phone waapas mile.
6. Isliye abhi star hash zero six hash dial karke IMEI note karo. Chor ke liye aapka phone, bas ek dabba. Follow karo Just Know It.

## Clip prompts (prepend the diorama STYLE tokens; aspect 9:16)

1. **STOLEN** — From black, extreme slow-mo macro of a paper cut-out smartphone with a burnt-orange tag lying on a sepia newsprint café table; a censor-barred cutout hand SNATCHES it, speed-ramp whip-pan chasing it through paper crowds of anonymous censor-barred figures; a burnt-orange stamp slams "STOLEN" on the empty table; camera dives into the torn gap, ending mid-dive motion-blurred. SFX: paper rustle, snatch whoosh, stamp punch, rushing wind. No text except "STOLEN".
2. **SIM BLOCKED** — Emerges from blur into a giant macro of a paper SIM card; a burnt-orange padlock slams shut through it, paper dust bursting; three tiny paper chains (coin, bank building, key) snap away from it; a fresh SIM card slides in on a paper conveyor; whip pan, ending motion-blurred. SFX: lock clank, chain snaps, conveyor slide. No text except "SIM BLOCKED".
3. **FIR** — From blur, FPV glide down a narrow paper corridor of newsprint filing cabinets to a miniature police desk; a censor-barred paper officer stamps a burnt-orange stamp "FIR" onto a complaint sheet, shockwave of paper dust; the sheet folds into a paper plane and the camera chases it, ending motion-blurred. SFX: footsteps on paper, stamp punch, paper plane whoosh. No text except "FIR".
4. **IMEI** — The paper plane carries a burnt-orange tag reading "IMEI" into a colossal paper data vault; the tag is pinned onto an endless wall of blacklist cards; crane up to reveal hundreds of paper telecom towers across a sepia diorama map turning burnt-orange one by one in a wave; ending in a fast dive, motion-blurred. SFX: vault door boom, pin punches, rising cascade of clicks. No text except "IMEI".
5. **NO SIGNAL** — Macro of the paper phone in a thief's censor-barred hand; a new SIM pushed in; the burnt-orange towers all around snap their antennas downward in sequence; the phone screen shows a burnt-orange "NO SIGNAL" letterpress card; a paper siren light spins and a paper police jeep rolls in; whip pan, motion-blurred. SFX: SIM click, cascading snaps, siren swell. No text except "NO SIGNAL".
6. **DABBA** — From blur, the paper phone is lowered by a crane into a plain cardboard box; the lid slams and a burnt-orange stamp punches "DABBA" across it; camera pulls back extremely fast to reveal the box is one of thousands stacked into a towering wall; ending in a burnt-orange flare. SFX: crane creak, lid slam, stamp punch, low boom. No text except "DABBA".

## Sources

- PIB / DoT: 50,48,516 handsets blocked, 10,25,928 recovered via CEIR (as of 29 Apr 2026) — https://pib.gov.in/PressReleasePage.aspx?PRID=2256945
- 77,692 handsets recovered in July 2026 — https://newsonair.gov.in/communications-minister-jyotiraditya-scindia-hails-record-recovery-of-lost-mobile-handsets/
- Process (upload device details + police complaint → DoT blacklists → unblock on recovery) — https://www.newsbytesapp.com/news/business/36-7l-missing-phones-traced-in-india-recovery-rate-just-33/story
