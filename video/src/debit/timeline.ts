// Shot list for "अपना कार्ड कभी स्वाइप मत कीजिए" — mirrors the reference reel's
// beats (65 s, 30 fps, 1080×1920). Frame numbers are absolute.
import * as THREE from "three";

export const FPS = 30;
export const W = 1080;
export const H = 1920;

export type ShotId =
  | "swipe" | "stripe" | "macro" | "same" | "pump" | "clone" | "chip"
  | "code" | "shift" | "nostripe" | "unused" | "dip" | "pumpErr" | "outro";

export const SHOTS: { id: ShotId; from: number; to: number }[] = [
  { id: "swipe", from: 0, to: 90 }, //      0–3  never swipe your card
  { id: "stripe", from: 90, to: 270 }, //   3–9  black stripe = weakest part, like tape
  { id: "macro", from: 270, to: 330 }, //   9–11 card number + expiry
  { id: "same", from: 330, to: 480 }, //   11–16 same data every swipe
  { id: "pump", from: 480, to: 630 }, //   16–21 skimmer in a petrol pump
  { id: "clone", from: 630, to: 780 }, //  21–26 written onto a blank card
  { id: "chip", from: 780, to: 900 }, //   26–30 the chip is a tiny computer
  { id: "code", from: 900, to: 1170 }, //  30–39 new code each payment
  { id: "shift", from: 1170, to: 1320 }, //  39–44 most Indian cards now chip
  { id: "nostripe", from: 1320, to: 1470 }, // 44–49 networks dropping the stripe
  { id: "unused", from: 1470, to: 1620 }, //  49–54 swipe = chip not used
  { id: "dip", from: 1620, to: 1770 }, //     54–59 dip or tap instead
  { id: "pumpErr", from: 1770, to: 1905 }, // 59–63.5 chip error → other machine
  { id: "outro", from: 1905, to: 1980 }, //   63.5–66 JUST KNOW IT
];
/** cut points (output frames) timed to the user's ElevenLabs take: each cut lands ~5 frames before its line */
const VO_CUTS = [0, 101, 300, 393, 521, 732, 922, 1041, 1373, 1527, 1647, 1750, 1878, 2038];
export const TOTAL = 2100;
/** output timeline: each shot is linearly time-warped from its authored length to its VO length */
export const CUTS: { id: ShotId; from: number; to: number; srcLen: number }[] = SHOTS.map((s, i) => ({
  id: s.id,
  from: VO_CUTS[i],
  to: i + 1 < VO_CUTS.length ? VO_CUTS[i + 1] : TOTAL,
  srcLen: s.to - s.from,
}));

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => {
  const t = clamp01(x);
  return t * t * (3 - 2 * t);
};
export const easeOut = (x: number) => 1 - Math.pow(1 - clamp01(x), 3);
export const easeInOut = (x: number) => {
  const t = clamp01(x);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
};
/** 0→1 over [a,b] with smoothstep */
export const ramp = (f: number, a: number, b: number) => smooth((f - a) / (b - a));
/** up over [a,b], down over [c,d] */
export const pulse = (f: number, a: number, b: number, c: number, d: number) => Math.min(ramp(f, a, b), 1 - ramp(f, c, d));

export type V3 = [number, number, number];
export type CamKey = { f: number; pos: V3; look: V3; fov?: number };

const lerp3 = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

/** camera path through keyframes, eased between each pair */
export const camAt = (f: number, keys: CamKey[]) => {
  if (f <= keys[0].f) return keys[0];
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (f <= b.f) {
      const t = easeInOut((f - a.f) / (b.f - a.f));
      return { f, pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: (a.fov ?? 30) + ((b.fov ?? 30) - (a.fov ?? 30)) * t };
    }
  }
  return keys[keys.length - 1];
};

export const v3 = (a: V3) => new THREE.Vector3(...a);
