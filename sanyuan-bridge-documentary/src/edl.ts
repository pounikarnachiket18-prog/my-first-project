// The edit as a cut list over the rendered plate frames (production/edl.json, copied by
// tools/sync_data.py). Times written against the original 63.9 s timeline (or a new shot's own
// frame range) are mapped to edit time here, so the 16 Dec re-cut (slower road closure and bend)
// moves every later label, bar and sound with the picture.
import edl from "./data/edl.json";

type Seg = { name: string; from: number; to: number; timelapse?: boolean };
export const SEGMENTS: (Seg & { out: number })[] = [];
let o = 0;
for (const s of (edl as { segments: Seg[] }).segments) {
  SEGMENTS.push({ ...s, out: o });
  o += s.to - s.from + 1;
}
export const EDIT_FRAMES = o;

/** source plate frame -> edit frame (null if that frame is not in the cut) */
export const srcFrame = (f: number): number | null => {
  for (const s of SEGMENTS) if (f >= s.from && f <= s.to + 1) return s.out + (f - s.from);
  return null;
};
/** source seconds -> edit seconds */
export const srcSec = (t: number): number | null => {
  const f = srcFrame(Math.round(t * 30));
  return f === null ? null : f / 30;
};
export const TIMELAPSE_FROM = SEGMENTS.find((s) => s.timelapse)?.out ?? EDIT_FRAMES;
