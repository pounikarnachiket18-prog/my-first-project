import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, Easing} from 'remotion';
import '@fontsource/fraunces/600.css';
import '@fontsource/martel/devanagari-800.css';
import english from './captions.json';
import hindi from './captions.hi.json';
import marker from './marker.json';

const IVORY = '#FBF3DF', BRASS = '#F2C46A';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** Narration, word by word: said words settle to soft ivory, the spoken word carries the brass. */
const Captions: React.FC<{lang: 'en' | 'hi'}> = ({lang}) => {
  const captions = lang === 'hi' ? hindi : english;
  const t = useCurrentFrame() / 30;
  const p = captions.find((c) => t >= c.start - 0.04 && t < c.end);
  if (!p) return null;
  const inn = interpolate(t, [p.start - 0.04, p.start + 0.12], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const out = interpolate(t, [p.end - 0.1, p.end], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', top: 262, left: 90, right: 90, textAlign: 'center', fontFamily: lang === 'hi' ? 'Martel' : 'Fraunces', fontWeight: lang === 'hi' ? 800 : 600, fontSize: lang === 'hi' ? 70 : 72, lineHeight: lang === 'hi' ? 1.45 : 1.16, letterSpacing: lang === 'hi' ? 0 : '-0.01em', opacity: inn * out, transform: `translateY(${(1 - inn) * 14}px)`, textShadow: '0 2px 5px rgba(0,18,22,.75), 0 0 34px rgba(0,22,28,.65)', textWrap: 'balance'}}>
      {p.words.map((w, i) => {
        const next = p.words[i + 1]?.s ?? p.end;
        const on = interpolate(t, [w.s - 0.05, w.s + 0.06], [0, 1], clamp);
        const now = t >= w.s - 0.05 && t < next - 0.05;
        return <React.Fragment key={i}><span style={{opacity: 0.16 + 0.84 * on, color: now ? BRASS : IVORY}}>{w.w}</span>{' '}</React.Fragment>;
      })}
    </div>
  );
};

/** Depth rule tracked to the building (35.6–41 s). */
const DepthRule: React.FC = () => {
  const f = useCurrentFrame();
  const m = (marker as unknown as Record<string, number[]>)[String(f)];
  if (!m || f < 1066 || f > 1236) return null;
  const g = interpolate(f, [1066, 1092], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const o = interpolate(f, [1066, 1072, 1216, 1234], [0, 1, 1, 0], clamp);
  const x = Math.min(m[0] * 1080, 1010), y0 = m[1] * 1920, y1 = y0 + (m[3] * 1920 - y0) * g;
  return (
    <AbsoluteFill style={{opacity: o}}>
      <svg width={1080} height={1920} style={{filter: 'drop-shadow(0 1px 4px rgba(0,20,25,.8))'}}>
        <path d={`M${x} ${y0}V${y1}M${x - 20} ${y0}h40M${x - 20} ${y1}h40`} stroke={BRASS} strokeWidth={5} strokeLinecap="round" fill="none" />
        {[...Array(7)].map((_, i) => { const y = y0 + ((m[3] - m[1]) * 1920 * (i + 1)) / 8; return y > y1 ? <path key={i} d={`M${x - 10} ${y}h20`} stroke={BRASS} strokeWidth={3} /> : null; })}
      </svg>
      <div style={{position: 'absolute', left: x - 130, top: y0 + 26, width: 190, textAlign: 'center', fontFamily: 'Fraunces', fontWeight: 600, fontSize: 68, color: IVORY, textShadow: '0 2px 6px rgba(0,18,22,.9), 0 0 30px rgba(0,22,28,.8)', fontVariantNumeric: 'tabular-nums'}}>{Math.round(80 * g)}<span style={{fontSize: 36}}> ft</span></div>
    </AbsoluteFill>
  );
};

export const Film: React.FC<{lang?: 'en' | 'hi'}> = ({lang = 'en'}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      <Img src={staticFile(`plates/p_${String(f).padStart(5, '0')}.jpg`)} style={{width: '100%', height: '100%'}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,20,26,.30) 0%, rgba(0,20,26,.16) 22%, transparent 34%)'}} />
      <DepthRule />
      <Captions lang={lang} />
    </AbsoluteFill>
  );
};
