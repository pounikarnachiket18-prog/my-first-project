import {Easing, interpolate} from 'remotion';
import vo from './data/vo.json';

export const FPS = 30;
export const W = 1920;
export const H = 1080;

export const C = {
  ink: '#F3EEE6',
  dim: 'rgba(243,238,230,0.72)',
  faint: 'rgba(243,238,230,0.35)',
  amber: '#E9B35C',
  red: '#D9553F',
  water: '#7FB0BF',
  panel: 'rgba(8,10,12,0.58)',
  line: 'rgba(243,238,230,0.22)',
};

export const F = {
  hi: 'Mukta, NotoDev, sans-serif',
  title: 'Tiro, Mukta, serif',
  lat: 'Inter, Mukta, sans-serif',
};

export const shadow = '0 2px 14px rgba(0,0,0,0.55), 0 0 2px rgba(0,0,0,0.6)';

export const ease = Easing.bezier(0.22, 1, 0.36, 1);
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** 0→1 over `len` frames starting at `delay`, eased. */
export const rise = (f: number, delay = 0, len = 18) =>
  interpolate(f - delay, [0, len], [0, 1], {...cl, easing: ease});

/** fade in over `a` frames, out over `b` frames before `dur`. */
export const life = (f: number, dur: number, a = 12, b = 12) =>
  interpolate(f, [0, a, Math.max(a + 1, dur - b), Math.max(a + 2, dur)], [0, 1, 1, 0], cl);

export const lerp = (f: number, r: number[], o: number[], easing = ease) =>
  interpolate(f, r, o, {...cl, easing});

type Line = {id: string; start: number; dur: number; text: string};
const LINES = vo as Line[];

/** Absolute time (s) at which `sub` is spoken in VO line `id` (character-proportional). */
export const said = (id: string, sub?: string): number => {
  const l = LINES.find((x) => x.id === id);
  if (!l) throw new Error('no VO line ' + id);
  if (!sub) return l.start;
  const i = l.text.indexOf(sub);
  if (i < 0) throw new Error(`"${sub}" not in ${id}`);
  return l.start + (l.dur * i) / l.text.length;
};

/** Same as `said`, as a frame offset local to a shot starting at `t0` seconds. */
export const saidF = (t0: number, id: string, sub?: string) => Math.round((said(id, sub) - t0) * FPS);
