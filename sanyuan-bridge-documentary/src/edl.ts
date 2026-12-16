// The edit as a cut list over the rendered plate frames (production/edl.json, copied by
// tools/sync_data.py), each segment retimed by its 'warp' knots [source s, edit s] to fit the
// Hindi voiceover. Times written against the original 63.9 s timeline (or a new shot's own
// frame range) are mapped to edit time here, so labels, the bar and sounds move with the picture.
// Mirrors tools/warp.py.
import edl from "./data/edl.json";

type Seg = { name: string; from: number; to: number; timelapse?: boolean; warp?: number[][] };
export const SEGMENTS: (Seg & { out: number; n: number; warp: number[][] })[] = [];
let o = 0;
for (const s of (edl as { segments: Seg[] }).segments) {
  const len = (s.to - s.from + 1) / 30;
  const warp = s.warp ?? [[0, 0], [len, len]];
  const n = Math.round(warp[warp.length - 1][1] * 30);
  SEGMENTS.push({ ...s, warp, out: o, n });
  o += n;
}
export const EDIT_FRAMES = o;

const interp = (x: number, xs: number[], ys: number[]) => {
  for (let i = 1; i < xs.length; i++) {
    if (x <= xs[i] || i === xs.length - 1) {
      const u = (x - xs[i - 1]) / (xs[i] - xs[i - 1]);
      return ys[i - 1] + (ys[i] - ys[i - 1]) * u;
    }
  }
  return ys[ys.length - 1];
};

/** source plate frame -> edit frame (null if that frame is not in the cut) */
export const srcFrame = (f: number): number | null => {
  for (const s of SEGMENTS) {
    if (f >= s.from && f <= s.to + 1) {
      const t = (f - s.from) / 30;
      return s.out + 30 * interp(t, s.warp.map((k) => k[0]), s.warp.map((k) => k[1]));
    }
  }
  return null;
};
/** source seconds -> edit seconds */
export const srcSec = (t: number): number | null => {
  const f = srcFrame(t * 30);
  return f === null ? null : f / 30;
};
export const TIMELAPSE_FROM = SEGMENTS.find((s) => s.timelapse)?.out ?? EDIT_FRAMES;
