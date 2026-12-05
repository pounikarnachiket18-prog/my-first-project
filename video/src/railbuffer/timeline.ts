// Indian Railways — Side Buffer explainer. All timing is frame-based at 30 fps.
// Scene map (see RAILBUFFER_STORYBOARD.md):
//   NEW HOOK   S1 train at speed .......... 0   – 90
//              S2 push-in to coach gap ..... 90  – 150
//   REFERENCE  A  buffer close-up ......... 150 – 240
//              B  red X-ray highlight ...... 240 – 330
//              C  "Side Buffer" label ...... 330 – 450
//              D  wide side view, moving ... 450 – 630
//              E  jolt / buffers compress .. 630 – 675
//              F  camera into the gap ...... 675 – 840
//              G  labelled cutaway ......... 840 – 1155
import * as THREE from "three";

export const FPS = 30;
export const W = 1080;
export const H = 1920;
export const T = {
  hookEnd: 90,
  pushEnd: 150,
  aEnd: 240,
  bEnd: 330,
  cEnd: 450,
  dEnd: 630,
  eEnd: 675,
  fEnd: 840,
  gEnd: 1155,
  total: 2400, // 1:20 with the story extension (see story.ts)
};

// ---------- geometry constants (metres, broad gauge) ----------
export const GAUGE = 1.676;
export const BUF_H = 1.105; // buffer axis height above rail
export const BUF_Z = 0.978; // half of 1956 mm buffer spacing
export const BUF_LEN = 0.655; // headstock → buffer face
export const COACH_L = 21.3;
export const LOCO_L = 19.0;

const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x: number) => {
  const t = clamp(x);
  return t * t * (3 - 2 * t);
};
export const easeInOut = (x: number) => {
  const t = clamp(x);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
};
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

// ---------- train speed (m/s) and distance travelled ----------
const speedKeys: [number, number][] = [
  [0, 30],
  [90, 30],
  [150, 7],
  [200, 2.2],
  [450, 2.2],
  [500, 12],
  [630, 12],
  [648, 5],
  [675, 4],
  [760, 2.5],
  [840, 2.5],
  [T.total, 0],
];
export const speedAt = (f: number) => {
  for (let i = 0; i < speedKeys.length - 1; i++) {
    const [f0, v0] = speedKeys[i];
    const [f1, v1] = speedKeys[i + 1];
    if (f <= f1) return lerp(v0, v1, smooth((f - f0) / (f1 - f0)));
  }
  return 0;
};
const DIST: number[] = (() => {
  const d = [0];
  for (let f = 1; f <= T.total + 2; f++) d.push(d[f - 1] + speedAt(f - 0.5) / FPS);
  return d;
})();
/** distance (m) the train has travelled at (fractional) frame f */
export const distAt = (f: number) => {
  const i = Math.max(0, Math.min(DIST.length - 2, Math.floor(f)));
  return lerp(DIST[i], DIST[i + 1], f - i);
};

// ---------- buffer compression per joint (m, 0 … ~0.12) ----------
const pulse = (f: number, start: number, len: number) => {
  const x = (f - start) / len;
  return x <= 0 || x >= 1 ? 0 : Math.sin(Math.PI * x) ** 1.4;
};
/** joint 0 = loco–coach A, 1 = coach A–B (the hero joint), 2 = B–C */
export const compressionAt = (f: number, joint: number) => {
  const lag = joint * 4;
  let c = 0.012 + 0.004 * Math.sin(f * 0.9 + joint); // running vibration
  // E: brake jolt rippling down the train, then a damped rebound
  const fe = f - 632 - lag;
  if (fe > 0) c += 0.105 * Math.exp(-fe / 16) * Math.max(0, Math.cos(fe / 7.5)) * smooth(fe / 4);
  // F: two slow-motion bunch-ups seen up close
  c += 0.1 * pulse(f, 712 + lag, 34);
  c += 0.1 * pulse(f, 782 + lag, 34);
  return Math.max(0, c);
};

// ---------- train layout: hero joint (A–B) sits at x≈0 ----------
export type Vehicle = { kind: "loco" | "coach"; x: number; len: number; id: number };
export const trainLayout = (f: number): Vehicle[] => {
  const gap = (j: number) => 2 * (BUF_LEN - compressionAt(f, j));
  return layoutFromGaps([gap(0), gap(1), gap(2)]);
};
/** vehicle centres from the three headstock gaps (loco–A, A–B, B–C) */
export const layoutFromGaps = ([g0, g1, g2]: number[]): Vehicle[] => {
  const a = g1 / 2 + COACH_L / 2;
  const b = -g1 / 2 - COACH_L / 2;
  const loco = g1 / 2 + COACH_L + g0 + LOCO_L / 2;
  const c = -g1 / 2 - COACH_L - g2 - COACH_L / 2;
  return [
    { kind: "loco", x: loco, len: LOCO_L, id: 0 },
    { kind: "coach", x: a, len: COACH_L, id: 1 },
    { kind: "coach", x: b, len: COACH_L, id: 2 },
    { kind: "coach", x: c, len: COACH_L, id: 3 },
  ];
};

// ---------- camera path ----------
type V3 = [number, number, number];
export type Key = { f: number; pos: V3; tgt: V3; fov: number; ease?: "io" | "lin" | "out" | "in" };
const camKeys: Key[] = [
  // S1 — low-angle tracking shot, 3/4 front of the locomotive
  { f: 0, pos: [48.5, 0.45, 7.2], tgt: [40.5, 2.2, 0.4], fov: 50 },
  { f: 38, pos: [44, 0.5, 7.6], tgt: [35, 2.2, 0], fov: 50, ease: "out" },
  // sweep back along the train (camera drifts slower than the train)
  { f: 92, pos: [9.5, 1.0, 7.4], tgt: [2.5, 1.6, 0], fov: 48, ease: "io" },
  // S2 — push in to the gap between coach A and B
  { f: 150, pos: [0.5, 1.55, 3.3], tgt: [0, 1.1, 0.6], fov: 50, ease: "io" },
  // A — settle into the reference framing: both buffer pairs visible
  { f: 240, pos: [-0.15, 2.35, 3.9], tgt: [0, 0.95, 0.1], fov: 52, ease: "io" },
  // B — X-ray highlight, slow drift
  { f: 330, pos: [0.15, 2.4, 3.8], tgt: [0, 0.95, 0.1], fov: 52, ease: "lin" },
  // C — closer on the near pair for the label
  { f: 450, pos: [0.05, 1.75, 2.9], tgt: [0, 1.05, 0.6], fov: 48, ease: "io" },
  // D — pull out to a wide side view of the moving coaches
  { f: 525, pos: [3.5, 3.8, 26], tgt: [0.5, 2.3, 0], fov: 45, ease: "io" },
  { f: 630, pos: [-1.5, 3.6, 25], tgt: [-0.5, 2.2, 0], fov: 44, ease: "lin" },
  // E — hold wide for the jolt
  { f: 675, pos: [-2, 3.5, 24], tgt: [-0.4, 2.2, 0], fov: 43, ease: "lin" },
  // F — swing around and into the gap
  { f: 748, pos: [0.9, 1.7, 3.3], tgt: [0, 1.08, 0.5], fov: 50, ease: "io" },
  { f: 828, pos: [0.25, 1.35, 2.3], tgt: [0, 1.1, 0.9], fov: 46, ease: "io" },
  { f: 840, pos: [0.06, 1.15, 1.6], tgt: [0, 1.105, 0.978], fov: 40, ease: "in" },
];

const ease = (e: Key["ease"], t: number) =>
  e === "lin" ? clamp(t) : e === "out" ? 1 - (1 - clamp(t)) ** 2 : e === "in" ? clamp(t) ** 2 : easeInOut(t);

/** interpolate a camera keyframe list at frame f */
export const camFromKeys = (keys: Key[], f: number) => {
  let k0 = keys[keys.length - 1], k1 = k0;
  for (let i = 0; i < keys.length - 1; i++) {
    if (f <= keys[i + 1].f) {
      k0 = keys[i];
      k1 = keys[i + 1];
      break;
    }
  }
  if (f <= keys[0].f) k0 = k1 = keys[0];
  const t = k1.f === k0.f ? 1 : ease(k1.ease, (f - k0.f) / (k1.f - k0.f));
  const pos = k0.pos.map((v, i) => lerp(v, k1.pos[i], t)) as V3;
  const tgt = k0.tgt.map((v, i) => lerp(v, k1.tgt[i], t)) as V3;
  return { pos, tgt, fov: lerp(k0.fov, k1.fov, t) };
};

/** add handheld shake to a camera state (amp in metres) */
export const shake = (cam: { pos: V3; tgt: V3; fov: number }, f: number, amp: number) => {
  const pos = [...cam.pos] as V3;
  pos[1] += amp * (Math.sin(f * 1.7) * 0.6 + Math.sin(f * 3.1 + 1) * 0.4);
  pos[0] += amp * 0.6 * Math.sin(f * 2.3 + 2);
  return { ...cam, pos };
};

export const camAt = (f: number) => {
  const cam = camFromKeys(camKeys, f);
  // handheld micro-shake: stronger at speed and on the jolt
  const sp = speedAt(f) / 30;
  const jolt = f > 630 && f < 680 ? Math.exp(-(f - 634) / 10) * (f > 632 ? 1 : 0) : 0;
  const amp = 0.006 + 0.02 * sp + 0.09 * jolt;
  const out = shake(cam, f, amp);
  return { ...out, fov: cam.fov + jolt * 0.8 };
};

/** project a world point to pixel coordinates for a given camera state */
const _cam = new THREE.PerspectiveCamera(40, W / H, 0.05, 2000);
export const project = (p: V3, cam: { pos: V3; tgt: V3; fov: number }, w = W, h = H) => {
  _cam.fov = cam.fov;
  _cam.aspect = w / h;
  _cam.position.set(...cam.pos);
  _cam.lookAt(...cam.tgt);
  _cam.updateProjectionMatrix();
  _cam.updateMatrixWorld();
  const v = new THREE.Vector3(...p).project(_cam);
  return { x: (v.x * 0.5 + 0.5) * w, y: (-v.y * 0.5 + 0.5) * h, z: v.z };
};
