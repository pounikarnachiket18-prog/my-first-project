import { Easing, interpolate } from "remotion";

export type V3 = [number, number, number];
export const smooth = Easing.bezier(0.45, 0, 0.2, 1);

/** Keyframe a number: keys = [[frame, value], ...]. Eased per segment, clamped. */
export const kf = (f: number, keys: [number, number][], ease: (t: number) => number = smooth) =>
  keys.length === 1
    ? keys[0][1]
    : interpolate(
        f,
        keys.map((k) => k[0]),
        keys.map((k) => k[1]),
        { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease },
      );

/** Keyframe a vector. */
export const kv = (f: number, keys: [number, V3][], ease?: (t: number) => number): V3 =>
  [0, 1, 2].map((i) => kf(f, keys.map((k) => [k[0], k[1][i]] as [number, number]), ease)) as V3;

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));

/** Deterministic PRNG. */
export const rng = (seed: number) => {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};
