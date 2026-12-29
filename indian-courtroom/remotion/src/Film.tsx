import React from 'react';
import {AbsoluteFill, Audio, Easing, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import film from './film.json';

type Bub = {src: string; from: number; cx: number; cy: number; rx: number; ry: number; tail: [number, number]; w: number; y: number};
// Thought bubbles, in frame pixels. They swell in puff by puff, drift gently, and close with the cut.
export const BUBBLES: Record<string, Bub> = {
  S07: {src: 'fam', from: 8, cx: 400, cy: 420, rx: 300, ry: 235, tail: [600, 770], w: 830, y: 14},
  S27: {src: 'bubw', from: 14, cx: 540, cy: 350, rx: 270, ry: 235, tail: [540, 830], w: 640, y: 30},
};
const circle = (x: number, y: number, rx: number, ry = rx) => `M${x - rx},${y} a${rx},${ry} 0 1,0 ${2 * rx},0 a${rx},${ry} 0 1,0 ${-2 * rx},0 Z`;
const cloud = (b: Bub, f: number, grow: number) => {
  const pop = (d: number) => interpolate(f - b.from - d, [0, 9], [0, 1], {easing: Easing.out(Easing.back(1.5)), extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const k = pop(6); let p = k > 0 ? circle(b.cx, b.cy, b.rx * k + grow * k, b.ry * k + grow * k) : '';
  for (let i = 0; i < 14; i++) {
    const t = (2 * Math.PI * i) / 14, q = pop(7 + (i % 5) * 0.8); if (q <= 0) continue;
    const r = (b.rx * 0.27 * (1 + 0.14 * Math.sin(i * 2.3)) + 3 * Math.sin(f / 16 + i * 1.9)) * q + grow * q;
    p += circle(b.cx + b.rx * 0.93 * Math.cos(t) * k, b.cy + b.ry * 0.93 * Math.sin(t) * k, r);
  }
  return {p, pop};
};
export const Bubble: React.FC<{b: Bub}> = ({b}) => {
  const f = useCurrentFrame(), drift = 5 * Math.sin(f / 22), inner = cloud(b, f, 0), outer = cloud(b, f, 13), y0 = b.cy + b.ry * 1.2;
  const dots = [[0.92, 13], [0.6, 21], [0.25, 31]].map(([t, r], i) => ({x: b.cx + (b.tail[0] - b.cx) * t, y: y0 + (b.tail[1] - y0) * t, r: Math.max(0, r * outer.pop(i * 2))}));
  return <AbsoluteFill style={{transform: `translateY(${drift}px)`}}>
    <svg width={1080} height={1920} style={{position: 'absolute', filter: 'drop-shadow(0 10px 26px rgba(20,12,8,.5))'}}>
      <path d={outer.p || 'M0,0'} fill="#faf7f0" />{dots.map((d, i) => <circle key={i} cx={d.x} cy={d.y} r={d.r} fill="#faf7f0" />)}
    </svg>
    <AbsoluteFill style={{clipPath: `path('${inner.p || 'M0,0 Z'}')`}}><OffthreadVideo muted src={staticFile(`shots/${b.src}.mp4`)} style={{position: 'absolute', width: b.w, left: b.cx - b.w / 2, top: b.cy + b.y, transform: 'translateY(-50%)'}} /></AbsoluteFill>
  </AbsoluteFill>;
};
const Finish: React.FC = () => {
  const f = useCurrentFrame(), dx = Math.floor(random(`x${f}`) * 200), dy = Math.floor(random(`y${f}`) * 200);
  const out = interpolate(f, [film.frames - 16, film.frames - 2], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <>
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 78% 72% at 50% 47%, rgba(0,0,0,0) 62%, rgba(10,5,3,.34) 100%)'}} />
    <svg width={1280} height={2120} style={{position: 'absolute', left: -dx, top: -dy, opacity: 0.045, mixBlendMode: 'overlay'}}><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves={2} seed={3} /><feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter="url(#g)" /></svg>
    <AbsoluteFill style={{background: '#000', opacity: out}} />
  </>;
};
export const Film: React.FC = () => <AbsoluteFill style={{background: '#000'}}>
  {film.shots.map((s) => <Sequence key={s.id} from={s.start} durationInFrames={s.frames}><OffthreadVideo muted src={staticFile(`shots/${s.id}.mp4`)} style={{width: 1080, height: 1920}} />{BUBBLES[s.id] ? <Bubble b={BUBBLES[s.id]} /> : null}</Sequence>)}
  <Finish />
  <Audio src={staticFile('audio/film.wav')} />
</AbsoluteFill>;
