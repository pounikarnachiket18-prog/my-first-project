/**
 * Timing + style helpers for the JUST KNOW IT reel "Phone chori ho gaya?".
 * All scene timing is in seconds; beats and word cues come from timeline.json
 * (written by scripts/stolen_timeline.py, estimated or aligned to the VO).
 */
import { useCurrentFrame } from "remotion";
import TL from "./timeline.json";

export const FPS = 30;
export const W = 1080;
export const H = 1920;

export const RED = "#ff2d3a"; // screen red for glows/highlights
export const RED_DEEP = "#c0010f"; // logo red
export const OK = "#3ddc84"; // success state only
export const INK = "#08080a";
export const PANEL = "rgba(22,22,26,0.92)";
export const STROKE = "rgba(255,255,255,0.13)";
export const DIM = "rgba(255,255,255,0.55)";

export const FONT = {
  sans: "'JKI Sans', 'Inter Tight', Inter, Arial, sans-serif",
  mono: "'JKI Mono', 'JetBrains Mono', ui-monospace, monospace",
};

export type Word = { w: string; hl: boolean; t: number };
export type Beat = { id: string; start: number; speechEnd: number; end: number; vo: string; words: Word[] };
export const TIMELINE = TL as unknown as { fps: number; duration: number; hasVO: boolean; beats: Beat[] };
export const BEATS = TIMELINE.beats;

export const beat = (id: string): Beat => {
  const b = BEATS.find((x) => x.id === id);
  if (!b) throw new Error(`no beat ${id}`);
  return b;
};

/** Time (s) the caption word containing `needle` is spoken in beat `id`. */
export const cue = (id: string, needle: string, nth = 0): number => {
  const b = beat(id);
  const hits = b.words.filter((w) => w.w.toLowerCase().includes(needle.toLowerCase()));
  const w = hits[nth] ?? hits[0];
  if (!w) throw new Error(`no word "${needle}" in beat ${id}`);
  return w.t;
};

/** Same cue, relative to the start of the beat. */
export const lcue = (id: string, needle: string, nth = 0) => cue(id, needle, nth) - beat(id).start;

export const useT = () => useCurrentFrame() / FPS;

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const easeOut = (t: number) => 1 - Math.pow(1 - clamp(t), 3);
export const easeIn = (t: number) => Math.pow(clamp(t), 3);
export const easeInOut = (t: number) => {
  const x = clamp(t);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
/** 0→1 over [a,b] with ease-in-out. */
export const ramp = (t: number, a: number, b: number) => easeInOut((t - a) / (b - a));
/** 0→1 over [a, a+d] with ease-out. */
export const rise = (t: number, a: number, d = 0.4) => easeOut((t - a) / d);
/** Springy pop 0→1 (slight overshoot) starting at `a`. */
export const pop = (t: number, a: number, speed = 1) => {
  const x = (t - a) * speed;
  if (x <= 0) return 0;
  return 1 - Math.exp(-7 * x) * Math.cos(11 * x);
};
/** Visible window: fades in at a, out at b. */
export const win = (t: number, a: number, b: number, f = 0.25) => clamp((t - a) / f) * (1 - clamp((t - b) / f));
