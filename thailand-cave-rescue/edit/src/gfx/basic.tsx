import React from 'react';
import {useCurrentFrame} from 'remotion';
import {C, F, shadow, rise, life, lerp} from '../theme';

export type GP = {t0: number; dur: number; arg: string};

const split = (arg: string) => {
  const [a = '', b = ''] = arg.split('|');
  return [a, b];
};

/** Wipe-in mask: reveals left→right with a soft edge. */
export const wipe = (p: number): React.CSSProperties => {
  const e = p * 130 - 15;
  const m = `linear-gradient(90deg, #000 ${e}%, transparent ${e + 15}%)`;
  return {WebkitMaskImage: m, maskImage: m};
};

/** Big statement number + sub line, lower left. */
export const Card: React.FC<GP & {delay?: number}> = ({dur, arg, delay = 6}) => {
  const f = useCurrentFrame();
  const [big, sub] = split(arg);
  const o = life(f - delay, dur - delay, 10, 16);
  const p = rise(f, delay, 22);
  return (
    <div style={{position: 'absolute', left: 130, bottom: 200, opacity: o, textShadow: shadow}}>
      <div style={{fontFamily: F.hi, fontWeight: 700, fontSize: 150, lineHeight: 1, color: C.ink, transform: `translateY(${(1 - p) * 24}px)`, ...wipe(p)}}>
        {big}
      </div>
      <div style={{height: 3, width: 420 * rise(f, delay + 8, 24), background: C.amber, margin: '18px 0 16px'}} />
      <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 50, color: C.dim, opacity: rise(f, delay + 14, 16)}}>{sub}</div>
    </div>
  );
};

/** Name lower-third. */
export const Lower: React.FC<GP & {delay?: number}> = ({dur, arg, delay = 10}) => {
  const f = useCurrentFrame();
  const [name, sub] = split(arg);
  const o = life(f - delay, dur - delay, 10, 14);
  const p = rise(f, delay, 20);
  return (
    <div style={{position: 'absolute', left: 130, bottom: 205, display: 'flex', gap: 26, opacity: o, textShadow: shadow}}>
      <div style={{width: 6, background: C.amber, transform: `scaleY(${p})`, transformOrigin: 'bottom'}} />
      <div>
        <div style={{fontFamily: F.hi, fontWeight: 700, fontSize: 64, color: C.ink, lineHeight: 1.1, ...wipe(p)}}>{name}</div>
        <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 36, color: C.dim, marginTop: 6, opacity: rise(f, delay + 10, 14)}}>{sub}</div>
      </div>
    </div>
  );
};

/** Small location tag, top left. */
export const Tag: React.FC<GP & {delay?: number}> = ({dur, arg, delay = 20}) => {
  const f = useCurrentFrame();
  const o = life(f - delay, dur - delay, 10, 20);
  const p = rise(f, delay, 20);
  return (
    <div style={{position: 'absolute', left: 120, top: 96, display: 'flex', alignItems: 'center', gap: 18, opacity: o, textShadow: shadow}}>
      <svg width="34" height="34" viewBox="0 0 34 34">
        <circle cx="17" cy="17" r={6} fill={C.amber} />
        <circle cx="17" cy="17" r={8 + 8 * ((f % 45) / 45)} fill="none" stroke={C.amber} strokeWidth="1.5" opacity={1 - (f % 45) / 45} />
      </svg>
      <div style={{fontFamily: F.hi, fontWeight: 500, fontSize: 46, color: C.ink, ...wipe(p)}}>{arg}</div>
    </div>
  );
};

/** Date stamp, top left: "2 जुलाई" + optional sub line. */
export const DateCard: React.FC<GP & {delay?: number}> = ({dur, arg, delay = 4}) => {
  const f = useCurrentFrame();
  const [d, sub] = split(arg);
  const o = life(f - delay, dur - delay, 8, 14);
  const p = rise(f, delay, 18);
  return (
    <div style={{position: 'absolute', left: 120, top: 90, opacity: o, textShadow: shadow}}>
      <div style={{height: 2, width: 90 * p, background: C.amber, marginBottom: 16}} />
      <div style={{fontFamily: F.hi, fontWeight: 700, fontSize: 84, color: C.ink, lineHeight: 1, ...wipe(p)}}>{d}</div>
      {sub ? <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 40, color: C.amber, marginTop: 10, opacity: rise(f, delay + 10, 14)}}>{sub}</div> : null}
      <div style={{fontFamily: F.lat, fontWeight: 500, fontSize: 20, letterSpacing: 6, color: C.faint, marginTop: 12, opacity: rise(f, delay + 14, 14)}}>2018</div>
    </div>
  );
};

const group = (n: number, digits: number) => {
  const s = Math.round(n).toString().padStart(digits, '0').replace(/^0+(?=\d)/, '');
  return s.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
};

/** Counting number, lower left. arg "10,000|लोग" ("+" suffix kept). */
export const Counter: React.FC<GP & {delay?: number; len?: number}> = ({dur, arg, delay = 4, len = 48}) => {
  const f = useCurrentFrame();
  const [num, sub] = split(arg);
  const plus = num.endsWith('+');
  const target = parseInt(num.replace(/[^\d]/g, ''), 10);
  const k = lerp(f, [delay, delay + len], [0, 1]);
  // count on a log scale for big numbers so every digit visibly rolls
  const v = target > 1e5 ? Math.pow(10, k * Math.log10(target)) * (k > 0 ? 1 : 0) : target * k;
  const o = life(f - delay, dur - delay, 8, 16);
  return (
    <div style={{position: 'absolute', left: 130, bottom: 200, opacity: o, textShadow: shadow}}>
      <div style={{fontFamily: F.lat, fontWeight: 700, fontSize: target > 1e5 ? 120 : 150, color: C.ink, lineHeight: 1, fontVariantNumeric: 'tabular-nums', letterSpacing: -3}}>
        {group(k >= 1 ? target : v, 1)}
        {plus ? <span style={{color: C.amber, opacity: k >= 1 ? 1 : 0.0}}>+</span> : null}
      </div>
      <div style={{height: 3, width: 420 * rise(f, delay + 6, 24), background: C.amber, margin: '18px 0 16px'}} />
      <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 50, color: C.dim, opacity: rise(f, delay + 12, 16)}}>{sub}</div>
    </div>
  );
};

/** Quiet, centred memorial card. */
export const Memorial: React.FC<GP & {delay?: number}> = ({dur, arg, delay = 0}) => {
  const f = useCurrentFrame();
  const [name, sub] = split(arg);
  const o = life(f - delay, dur - delay, 36, 30);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 230, textAlign: 'center', opacity: o, textShadow: shadow}}>
      <div style={{fontFamily: F.title, fontSize: 92, color: C.ink}}>{name}</div>
      <div style={{height: 1, width: 260, background: C.line, margin: '18px auto 16px'}} />
      <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 38, color: C.dim}}>{sub}</div>
    </div>
  );
};
