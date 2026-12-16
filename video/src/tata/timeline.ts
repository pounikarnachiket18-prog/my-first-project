/**
 * Reel timeline, timed to the user's Hindi VO (public/tata/vo.wav, 41.2 s: the full script, then
 * "ज़्यादातर" again at the end so the loop joins back to the start).
 *
 * Each shot plays render frames renderStart, renderStart+1, … (blender/shots.py RENDER_END), so a
 * shot that is longer than in the reference simply continues its camera move at the same speed.
 * Cuts sit ~0.17 s before each sentence starts, as in the reference.
 */
export type ShotId = "A" | "B" | "C" | "D" | "E" | "F" | "G";
export type Seg = { shot: ShotId; renderStart: number; outStart: number; outEnd: number };

export const FPS = 30;
/** seconds of VO → reel frame */
export const S = (sec: number) => Math.round(sec * FPS);

export const SEGS: Seg[] = [
  { shot: "A", renderStart: 0, outStart: 0, outEnd: 154 }, //    0.00 ज़्यादातर … चलिए जानते हैं।
  { shot: "B", renderStart: 110, outStart: 154, outEnd: 278 }, // 5.29 क्योंकि भारी लोड …
  { shot: "C", renderStart: 215, outStart: 278, outEnd: 598 }, // 9.43 भारत में … / 16.00 इसे बराबर बाँटें …
  { shot: "D", renderStart: 510, outStart: 598, outEnd: 750 }, // 20.09 उस एक्सल पर चार टायर …
  { shot: "E", renderStart: 661, outStart: 750, outEnd: 970 }, // 25.16 डुअल टायर …
  { shot: "F", renderStart: 863, outStart: 970, outEnd: 1029 }, // 32.49 कुछ ट्रकों में …
  { shot: "G", renderStart: 925, outStart: 1029, outEnd: 1237 }, // 34.3 "चौड़ा" → wide single; ends after the closing ज़्यादातर
];

export const TOTAL = SEGS[SEGS.length - 1].outEnd;

/** reel frame → (shot, render frame number) */
export const shotAt = (o: number): { seg: Seg; frame: number } => {
  const seg = SEGS.find((s) => o < s.outEnd) ?? SEGS[SEGS.length - 1];
  return { seg, frame: seg.renderStart + (o - seg.outStart) };
};
