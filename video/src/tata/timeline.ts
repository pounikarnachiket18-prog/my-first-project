/**
 * Shot timeline. `ref*` are frames of the reference cut (render frame numbers from blender/shots.py);
 * `out*` are frames of the finished reel. Until the voiceover arrives they are identical; once it does,
 * set each shot's out range to its VO sentence and render the extra frames (camera moves are linear in
 * time, so a longer shot just renders further along the same move).
 */
export type ShotId = "A" | "B" | "C" | "D" | "E" | "F" | "G";
export type Seg = { shot: ShotId; refStart: number; refEnd: number; outStart: number; outEnd: number };

// F→G is a white-flash swap; F renders to 937 and G from 925 so the two overlap.
export const SEGS: Seg[] = [
  { shot: "A", refStart: 0, refEnd: 110, outStart: 0, outEnd: 110 },
  { shot: "B", refStart: 110, refEnd: 215, outStart: 110, outEnd: 215 },
  { shot: "C", refStart: 215, refEnd: 510, outStart: 215, outEnd: 510 },
  { shot: "D", refStart: 510, refEnd: 661, outStart: 510, outEnd: 661 },
  { shot: "E", refStart: 661, refEnd: 863, outStart: 661, outEnd: 863 },
  { shot: "F", refStart: 863, refEnd: 932, outStart: 863, outEnd: 932 },
  { shot: "G", refStart: 932, refEnd: 1060, outStart: 932, outEnd: 1060 },
];

export const TOTAL = SEGS[SEGS.length - 1].outEnd;

/** reference frame → reel frame (labels are cued in reference frames) */
export const T = (ref: number) => {
  for (const s of SEGS) {
    if (ref < s.refEnd || s === SEGS[SEGS.length - 1]) {
      const k = (s.outEnd - s.outStart) / (s.refEnd - s.refStart);
      return Math.round(s.outStart + (ref - s.refStart) * k);
    }
  }
  return ref;
};

/** reel frame → (shot, render frame number) */
export const shotAt = (o: number): { seg: Seg; frame: number } => {
  const seg = SEGS.find((s) => o < s.outEnd) ?? SEGS[SEGS.length - 1];
  return { seg, frame: seg.refStart + (o - seg.outStart) };
};
