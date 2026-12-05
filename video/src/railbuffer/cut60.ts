// 56-second cut (1680 frames @ 30 fps). The 40 s cut (cut40.ts) is replayed
// through a piecewise-linear time-warp, with a new cold-open hook in front and
// a "now you know" beat before the end card:
//
//   HOOK       0–180    macro on the buffer: "Have you ever wondered…?"   (rail world, custom camera)
//   40 s CUT 180–1406   train at speed → gap → buffer → what if → crash →
//                       rewind → exploded view (slowed ×0.71) → split (×0.74)
//   TAKEAWAY 1406–1530  hero buffer: "Now you know."                     (studio)
//   END CARD 1530–1680  JUST KNOW IT                                       (studio)
import { S40 } from "./cut40";

export const D60 = 1680;
export const HOOK60 = 180;

/** [output frame, 40 s cut frame] — piecewise linear */
export const WARP60: [number, number][] = [
  [HOOK60, 0],
  [HOOK60 + S40.explode, S40.explode], // real time up to the exploded view
  [1176, S40.compare], // exploded view: 228 → 320 frames
  [1406, S40.outro], // split screen: 170 → 230 frames
];
export const warp60 = (out: number) => {
  const k = WARP60;
  let i = 0;
  while (i < k.length - 2 && out > k[i + 1][0]) i++;
  const [x0, y0] = k[i], [x1, y1] = k[i + 1];
  return y0 + ((out - x0) * (y1 - y0)) / (x1 - x0);
};
/** inverse: 40 s cut frame → output frame */
export const unwarp60 = (o40: number) => {
  const k = WARP60;
  let i = 0;
  while (i < k.length - 2 && o40 > k[i + 1][1]) i++;
  const [x0, y0] = k[i], [x1, y1] = k[i + 1];
  return x0 + ((o40 - y0) * (x1 - x0)) / (y1 - y0);
};

export const S60 = {
  hook: 0,
  smash: HOOK60, // smash cut to the train at speed
  buffer: unwarp60(S40.buffer),
  question: unwarp60(S40.question),
  explode: unwarp60(S40.explode),
  compare: unwarp60(S40.compare),
  takeaway: 1406,
  endcard: 1530,
  end: D60,
};

/** hook: the train creeps (master frames, before the X-ray ghost starts at 234) */
export const hookRail = (h: number) => 196 + (36 * h) / HOOK60;
