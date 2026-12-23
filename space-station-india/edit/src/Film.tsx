import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame} from 'remotion';

import timeline from './timeline.json';

const FPS = 24;
// written by tools/timeline.py: [shot, first frame, end frame]
const SHOTS = timeline as [string, number, number][];
const at = (n: string, d = 0) => SHOTS.find((s) => s[0] === n)![1] / FPS + d;
const END = SHOTS[SHOTS.length - 1][2];
const f = (s: number) => Math.round(s * FPS);
const ease = Easing.bezier(0.16, 1, 0.3, 1);
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const h = delayRender('fonts');
Promise.all([['JK', 'InterDisplay-Bold.otf', '700'], ['JK', 'InterDisplay-Medium.otf', '500']].map(([n, u, w]) => new FontFace(n, `url(${staticFile(u)})`, {weight: w}).load().then((x) => document.fonts.add(x)))).then(() => continueRender(h));

const Place: React.FC<{name: string; sub: string; dur: number}> = ({name, sub, dur}) => {
  const t = useCurrentFrame();
  const a = interpolate(t, [2, 12], [0, 1], {...cl, easing: ease});
  const o = interpolate(t, [dur - 8, dur], [1, 0], cl);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 700, background: 'linear-gradient(to top, rgba(0,0,0,.42), rgba(0,0,0,0))', opacity: a}} />
      <div style={{position: 'absolute', left: 84, right: 84, bottom: 432, fontFamily: 'JK', color: '#fff', textShadow: '0 2px 24px rgba(0,0,0,.55)'}}>
        <div style={{overflow: 'hidden', paddingBottom: 6}}>
          <div style={{fontWeight: 700, fontSize: 104, lineHeight: 1.02, letterSpacing: -2.5, transform: `translateY(${(1 - a) * 112}%)`}}>{name}</div>
        </div>
        <div style={{fontWeight: 500, fontSize: 38, lineHeight: 1.3, marginTop: 8, opacity: interpolate(t, [9, 18], [0, 0.92], cl)}}>{sub}</div>
      </div>
    </AbsoluteFill>
  );
};
const PLACES: [string, string, number, number][] = [
  ['Mumbai', 'Marine Drive', at('fall', 0.7), at('marine', 2.4)], ['Pune', 'Mumbai–Pune highway', at('pune', 0.05), at('pune', 2.55)], ['Nagpur', 'Zero Mile', at('zeromile', 0.05), at('zeromile', 1.75)],
  ['New Delhi', 'India Gate', at('delhi', 0.05), at('delhi', 3.1)], ['Ahmedabad', 'Narendra Modi Stadium. Night match, live.', at('match', 0.05), at('match', 1.8)],
];
const Tag: React.FC<{dur: number; text: string}> = ({dur, text}) => {
  const t = useCurrentFrame();
  return <div style={{position: 'absolute', top: 212, left: 84, fontFamily: 'JK', fontWeight: 500, fontSize: 30, color: '#fff', opacity: 0.82 * interpolate(t, [0, 10, dur - 10, dur], [0, 1, 1, 0], cl), textShadow: '0 1px 12px rgba(0,0,0,.7)'}}>{text}</div>;
};
const EndCard: React.FC = () => {
  const t = useCurrentFrame();
  const a = interpolate(t, [0, 22], [0, 1], {...cl, easing: ease});
  return (
    <AbsoluteFill style={{alignItems: 'center'}}>
      <Img src={staticFile('logo.png')} style={{position: 'absolute', top: 560, width: 560, opacity: a, transform: `translateY(${(1 - a) * 26}px)`, filter: 'drop-shadow(0 4px 40px rgba(0,0,0,.6))'}} />
    </AbsoluteFill>
  );
};
const FACTS: [string, string, number, number][] = [
  ['What if it fell on your city?', '', at('hook', 0.3), at('hook', 2.95)],
  ['109 metres', 'Almost as big as a cricket field. It weighs about 420 tonnes.', at('scale', 0.5), at('scale', 3.45)],
  ['Skylab', 'In July 1979, NASA’s first station fell over Western Australia.', at('skylab', 0.2), at('skylab', 3.95)],
  ['A $400 fine', 'For littering. Nobody was hurt.', at('outback', 0.5), at('outback', 4.4)],
  ['Florida, 2024', 'A small piece from today’s station went through a roof.', at('roof', 1.0), at('roof', 3.45)],
  ['The real plan', 'NASA is paying up to $843 million for a ship that will guide it down.', at('deorbit', 0.4), at('deorbit', 4.2)],
  ['Point Nemo', 'South Pacific. The farthest place from any land.', at('nemo', 0.3), at('nemo', 3.9)],
];
const TAGS: [string, number, number][] = [
  ['CGI simulation. This has not happened.', at('hero', 0.2), at('run', 1.9)], ['CGI simulation. This has not happened.', at('hook', 0.3), at('hook', 2.95)], ['CGI reconstruction.', at('skylab', 0.2), at('roof', 3.45)],
];
// impacts, in seconds inside a shot: the frame is punched in and thrown, then settles
const HITS: [string, number, number][] = [
  ['strike', 1.26, 1.3], ['sealink', 1.0, 0.7], ['pune', 1.25, 0.8], ['ride', 0.62, 0.7], ['ride', 1.18, 0.7], ['ride', 1.8, 0.7], ['ride', 2.35, 0.7],
  ['crash', 1.16, 0.7], ['dash', 1.32, 1.1], ['dash', 2.04, 0.8], ['delhi', 1.55, 0.9], ['flee', 0.97, 0.7], ['stadium', 1.78, 1.2], ['turf', 0.5, 1.2], ['pitch', 1.36, 0.8], ['run', 1.0, 0.8], ['roof', 0.8, 0.7],
];
// whip cuts: the outgoing shot is dragged sideways into the incoming one
const WHIPS = ['sealink', 'pune', 'crash', 'zeromile', 'flee', 'pitch'].map((n) => SHOTS.find((s) => s[0] === n)![1]);
const Rig: React.FC<{children: React.ReactNode}> = ({children}) => {
  const t = useCurrentFrame();
  let z = 1, x = 0, y = 0, b = 0;
  for (const [n, d, v] of HITS) {
    const a = t - f(at(n, d));
    if (a >= 0 && a < 14) { const e = v * Math.exp(-a / 3.6); z += 0.085 * e; x += 20 * e * Math.sin(a * 2.3 + d * 9); y += 26 * e * Math.cos(a * 2.9 + d * 5); }
  }
  for (const w of WHIPS) {
    const a = t - w + 0.5; // symmetric about the cut
    if (Math.abs(a) < 4) { const e = 1 - Math.abs(a) / 4; z += 0.3 * e; x += -Math.sign(a) * -150 * e * e; b = Math.max(b, 95 * e); }
  }
  return (
    <AbsoluteFill>
      {b > 0 && <svg width="0" height="0" style={{position: 'absolute'}}><filter id="whip" x="0" y="0" width="1" height="1"><feGaussianBlur stdDeviation={`${b} 0`} edgeMode="duplicate" /></filter></svg>}
      <AbsoluteFill style={{transform: `translate(${x}px, ${y}px) scale(${z})`, filter: b > 0 ? 'url(#whip)' : undefined}}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};
const Rewind: React.FC<{dur: number}> = ({dur}) => {
  const t = useCurrentFrame();
  const k = interpolate(t, [4, 50], [0, 1], {...cl, easing: Easing.bezier(0.3, 0, 0.15, 1)});
  return (
    <AbsoluteFill style={{alignItems: 'center', opacity: interpolate(t, [0, 5, dur - 4, dur], [0, 1, 1, 0], cl)}}>
      <div style={{position: 'absolute', top: 1410, fontFamily: 'JK', fontWeight: 700, fontSize: 210, letterSpacing: -6, color: '#fff', fontVariantNumeric: 'tabular-nums'}}>{Math.round(2026 - 47 * k)}</div>
    </AbsoluteFill>
  );
};
export const Film: React.FC<{audio: string}> = ({audio}) => {
  const t = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Rig>
      {SHOTS.map(([n, a, b]) => (
        <Sequence key={n} from={a} durationInFrames={b - a} premountFor={12}>
          <OffthreadVideo muted src={staticFile(`clips/${n}.mp4`)} style={{width: 1080, height: 1920}} />
        </Sequence>
      ))}
      </Rig>
      <Sequence from={f(1.2)} durationInFrames={f(4.6) - f(1.2)}><Place name="408 km up" sub="International Space Station" dur={f(4.6) - f(1.2)} /></Sequence>
      {TAGS.map(([x, a, b]) => (
        <Sequence key={a} from={f(a)} durationInFrames={f(b) - f(a)}><Tag text={x} dur={f(b) - f(a)} /></Sequence>
      ))}
      {[...PLACES, ...FACTS].map(([n, s, a, b]) => (
        <Sequence key={n} from={f(a)} durationInFrames={f(b) - f(a)}><Place name={n} sub={s} dur={f(b) - f(a)} /></Sequence>
      ))}
      <Sequence from={f(at('rewind'))} durationInFrames={60}><Rewind dur={60} /></Sequence>
      <Sequence from={f(at('night', 4.6))}><EndCard /></Sequence>
      <AbsoluteFill style={{background: '#000', opacity: Math.max(interpolate(t, [0, 10], [1, 0], cl), interpolate(t, [END - 16, END - 1], [0, 1], cl))}} />
      <Audio src={staticFile(audio)} />
    </AbsoluteFill>
  );
};
