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

const EndCard: React.FC = () => {
  const t = useCurrentFrame();
  const a = interpolate(t, [0, 22], [0, 1], {...cl, easing: ease});
  return (
    <AbsoluteFill style={{alignItems: 'center'}}>
      <Img src={staticFile('logo.png')} style={{position: 'absolute', top: 560, width: 560, opacity: a, transform: `translateY(${(1 - a) * 26}px)`, filter: 'drop-shadow(0 4px 40px rgba(0,0,0,.6))'}} />
    </AbsoluteFill>
  );
};
// impacts, in seconds inside a shot: the frame is punched in and thrown, then settles
const HITS: [string, number, number][] = [
  ['strike', 1.26, 1.3], ['sealink', 1.0, 0.7], ['pune', 1.25, 0.8], ['ride', 0.62, 0.7], ['ride', 1.18, 0.7], ['ride', 1.8, 0.7], ['ride', 2.35, 0.7],
  ['crash', 1.16, 0.7], ['dash', 1.32, 1.1], ['dash', 2.04, 0.8], ['delhi', 1.55, 0.9], ['flee', 0.97, 0.7], ['stadium', 1.78, 1.2], ['turf', 0.5, 1.2], ['pitch', 1.36, 0.8], ['run', 1.0, 0.8], ['roof', 3.35, 0.7], ['deorbit', 0.45, 0.5], ['sea', 1.45, 0.6],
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
      <Sequence from={f(at('night', 6.9))}><EndCard /></Sequence>
      <AbsoluteFill style={{background: '#000', opacity: Math.max(interpolate(t, [0, 10], [1, 0], cl), interpolate(t, [END - 16, END - 1], [0, 1], cl))}} />
      <Audio src={staticFile(audio)} />
    </AbsoluteFill>
  );
};
