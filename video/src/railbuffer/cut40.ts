// 40-second cut, built natively in Remotion (replaces the ffmpeg re-edit).
// Every shot plays a stretch of the 1:20 master timelines through a smooth
// (monotone cubic) time remap, so speed-ups ease in and out instead of jumping.
//
//   HOOK      0–150   train at speed, push-in to the coach gap      (rail world)
//   BUFFER  150–310   close-up, X-ray, "Side Buffer" callout          (rail world)
//   QUESTION310–375   "what if there were no buffers?" — removed      (story world)
//   CRASH   375–445   brake, coaches slam together                    (story world)
//   SLOWMO  445–520   slow-motion replay at the gap                   (story world)
//   OVERRIDE520–615   coach rides over the next one → freeze          (story world)
//   REWIND  615–640   rewind, buffers come back                       (story world)
//   PUSH    640–684   back with buffers, camera dives into the gap    (rail world)
//   EXPLODE 676–910   cutaway → exploded view → spring demo           (studio)
//   COMPARE 904–1080  split screen: without vs with buffers           (story world)
//   OUTRO  1074–1200  JUST KNOW IT end card                           (studio)
export const D40 = 1200;

export const S40 = {
  buffer: 150,
  question: 310,
  crash: 375,
  slowmo: 445,
  override: 520,
  freeze: 585,
  rewind: 615,
  push: 640,
  explode: 676,
  compare: 904,
  outro: 1074,
  end: 1200,
};

/** monotone cubic (Fritsch–Carlson) through [out, master] keys: C1-smooth time remap */
export const remap = (keys: [number, number][]) => {
  const n = keys.length;
  const xs = keys.map((k) => k[0]);
  const ys = keys.map((k) => k[1]);
  const d: number[] = [];
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  const m: number[] = new Array(n);
  m[0] = d[0];
  m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) {
      m[i] = m[i + 1] = 0;
      continue;
    }
    const a = m[i] / d[i], b = m[i + 1] / d[i];
    const s = a * a + b * b;
    if (s > 9) {
      const t = 3 / Math.sqrt(s);
      m[i] = t * a * d[i];
      m[i + 1] = t * b * d[i];
    }
  }
  return (x: number) => {
    if (x <= xs[0]) return ys[0] + (x - xs[0]) * m[0];
    if (x >= xs[n - 1]) return ys[n - 1] + (x - xs[n - 1]) * m[n - 1];
    let i = 0;
    while (x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i];
    const t = (x - xs[i]) / h;
    const t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1];
  };
};

// ---- master-frame remaps per shot (input: absolute output frame) ----
/** rail world (RailWorld, master 0–840) for HOOK + BUFFER */
export const railA = remap([
  [0, 0],
  [150, 150],
  [190, 200], // A close-up: barely sped up
  [250, 345], // B X-ray glides by
  [310, 450], // C label
]);
/** story world (storyFrame, F 1155–1745) */
export const storyMap = (o: number) => {
  if (o < S40.crash) return remap([[S40.question - 8, 1152], [S40.crash, 1275]])(o);
  if (o < S40.slowmo) return remap([[S40.crash, 1290], [S40.slowmo, 1385]])(o);
  if (o < S40.override) return remap([[S40.slowmo, 1400], [S40.override, 1545]])(o);
  if (o < S40.rewind) return Math.min(1684.9, remap([[S40.override, 1570], [S40.freeze, 1665], [S40.rewind, 1684.9]])(o));
  return Math.min(1744.9, remap([[S40.rewind, 1685], [S40.push, 1745]])(o));
};
/** rail world again: the camera swings back into the gap (scene F, master 770–840) */
export const railB = remap([
  [S40.push - 6, 762],
  [S40.push + 40, 838],
  [S40.explode + 8, 842],
]);
/** split screen (splitFrame, F 1745–2055): fast approach, real-time impacts, quick settle */
export const splitMap = remap([
  [S40.compare, 1755],
  [S40.compare + 40, 1825], // approach & brake
  [S40.compare + 112, 1897], // impacts at real speed (E 60–90)
  [S40.outro + 12, 1990],
]);

/** explode/studio local frame */
export const exLocal = (o: number) => o - S40.explode;
