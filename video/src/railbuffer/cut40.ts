// 40-second cut, built natively in Remotion (replaces the ffmpeg re-edit).
// Every shot plays a stretch of the 1:20 master timelines through a smooth
// (monotone cubic) time remap, so speed-ups ease in and out instead of jumping.
//
//   MACRO     0–100   slow macro push on the buffer pair ("magnet-like thing")
//   HOOK    100–150   train at speed, sped through the push-in to the gap (rail world)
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

// beats are synced to the voiceover (tools/railbuffer40_vo.py)
export const S40 = {
  buffer: 150,
  callout: 200, // "ये है Side Buffer"
  question: 310,
  crash: 375,
  slowmo: 445,
  override: 520,
  freeze: 585,
  rewind: 615,
  push: 640,
  explode: 676,
  compare: 970, // "बिना buffer — टक्कर"
  outro: 1090, // "अगली बार…"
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
export const MACRO_END = 100;
export const railA = remap([
  [MACRO_END, 22],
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
  [S40.compare + 32, 1825], // approach & brake
  [S40.compare + 104, 1897], // impacts at real speed (E 60–90)
  [S40.outro + 12, 1960],
]);

/** explode/studio local frame: real time through the part names, then eased
 *  slower so the spring demo lands on "spring दबती है… झटका सोख लेती है" */
const exMap = remap([
  [0, 0],
  [140, 140],
  [S40.compare + 10 - S40.explode, 234],
]);
export const exLocal = (o: number) => exMap(o - S40.explode);

// ---- opening macro on the hero buffer pair (custom camera, train creeping) ----
type V3 = [number, number, number];
const io = (t: number) => {
  const x = Math.min(1, Math.max(0, t));
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
const mix3 = (a: V3, b: V3, t: number) => a.map((v, i) => v + (b[i] - v) * t) as V3;
/** master rail frame for the macro: slow creep before the X-ray ghost (234) */
export const macroRail = (o: number) => 200 + (20 * o) / MACRO_END;
export const macroCam = (o: number) => {
  const t = io(o / (MACRO_END + 10));
  const pos = mix3([1.05, 1.5, 3.35], [0.62, 1.3, 2.6], t);
  return {
    pos: [pos[0] + 0.004 * Math.sin(o / 23), pos[1] + 0.004 * Math.sin(o / 31 + 1), pos[2]] as V3,
    tgt: mix3([0, 1.08, 0.82], [0, 1.105, 0.94], t),
    fov: 34 - 4 * t,
  };
};
