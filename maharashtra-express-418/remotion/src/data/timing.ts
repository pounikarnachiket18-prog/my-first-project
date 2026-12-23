import manifest from "./manifest.json";
import {SFX, VO, VoBlock} from "./vo";
import {SHOTS, Shot} from "./shots";

// The picture follows the voice. Every voice block and sound effect is tied to the storyboard shot it starts in
// (with the same offset into that shot). Shots keep their storyboard length, but a shot starts later — the shot
// before it holds longer — whenever the voice still needs the time. With the real recordings in ../audio the film
// takes their exact length; until then lengths are estimated from the words.
const M = manifest as unknown as {vo: Record<string, {file: string; duration: number}>};
const GAP = 0.3;

const estimate = (b: VoBlock) => {
  const words = b.text.split(/\s+/).length;
  const pauses = (b.text.match(/…|।|\?|—|\./g) || []).length;
  return words / (b.lang === "hi" ? 2.5 : 2.3) + pauses * 0.3 + 0.2;
};

const anchor = (at: number) => {
  const i = SHOTS.findIndex((s) => at >= s.from && at < s.to);
  return i < 0 ? SHOTS.length - 1 : i;
};

export type Scheduled = VoBlock & {start: number; dur: number; file?: string};

const build = () => {
  const blocks = VO.map((b) => {
    const rec = M.vo[b.id];
    return {b, k: anchor(b.at), off: b.at - SHOTS[anchor(b.at)].from,
      dur: rec && rec.duration > 0 ? rec.duration : estimate(b), file: rec?.file};
  });
  const timeline: Shot[] = [];
  const schedule: Scheduled[] = [];
  let T = 0, voEnd = 0;
  SHOTS.forEach((s, k) => {
    const mine = blocks.filter((x) => x.k === k);
    let start = T;
    if (mine.length) start = Math.max(start, voEnd + GAP - mine[0].off);
    if (k > 0 && start > T) timeline[k - 1] = {...timeline[k - 1], to: start};   // previous shot holds
    let t = start;
    for (const x of mine) {
      const st = Math.max(start + x.off, voEnd + GAP);
      schedule.push({...x.b, start: st, dur: x.dur, file: x.file});
      voEnd = st + x.dur;
      t = Math.max(t, voEnd);
    }
    const len = s.to - s.from;
    // a shot whose own words run past its storyboard length holds until they end (the title holds 1 s more)
    const end = Math.max(start + len, k === SHOTS.length - 1 ? voEnd + 1.5 : 0);
    timeline.push({...s, from: start, to: end});
    T = end;
  });
  const shift = (at: number) => {
    const k = anchor(at);
    return timeline[k].from + (at - SHOTS[k].from);
  };
  const sfx = SFX.map((x) => ({...x, at: shift(x.at)}));
  return {timeline, schedule, sfx, total: T};
};

const B = build();
export const TIMELINE = B.timeline;
export const SCHEDULE = B.schedule;
export const SFX_TIMED = B.sfx;
export const TOTAL_S = B.total;

// word timings inside a block, weighted by length, with a beat after punctuation
export const wordTimes = (b: Scheduled) => {
  const words = b.text.split(/\s+/);
  const w = words.map((x) => [...x].length + (/[…।?,—.!]$/.test(x) ? 4 : 1));
  const tot = w.reduce((a, c) => a + c, 0);
  let t = b.start;
  return words.map((word, i) => {
    const d = (w[i] / tot) * b.dur;
    const r = {word, start: t, end: t + d};
    t += d;
    return r;
  });
};
